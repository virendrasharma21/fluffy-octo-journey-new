// Package physicsgraph builds a deterministic interchange graph (IR) from the
// physics_functions corpus. It is the physics twin of internal/financegraph:
// finance code is left byte-for-byte intact; this package is a parallel
// implementation adapted for the physics docstring grammar (dynamical_uses,
// dynamical_problem_other_group_members), multi-line signatures, @enforce_units
// decorators, code-derived formulas, and SI unit/dimension typing from the F0
// unit_metadata.json sidecar.
package physicsgraph

import (
	"fmt"
	"os"
	"regexp"
	"strings"
)

// ParsedPhysicsFunction holds metadata extracted from one corpus function.
type ParsedPhysicsFunction struct {
	Name          string
	Params        []PyParam
	Domain        string
	SubDomain     string
	Function      string              // docstring "function:" narrative
	DynamicalUses string              // docstring "dynamical_uses:" prose -> use_case/scenarios
	ProblemGroups map[string][]string // dpogm: theme -> co-member func names
	YAsX          []string            // output feeds into these functions
	ReturnDesc    string              // :return: prose
	Decorators    []string            // raw decorator lines (e.g. @enforce_units(...))
	BodyLines     []string            // implementation lines (docstring excluded)
	StartLine     int
}

// PyParam is one signature parameter. Default is captured and PINNED downstream
// (B4) rather than sampled, so fabricated inputs honor real defaults.
type PyParam struct {
	Name       string
	Desc       string
	HasDefault bool
	Default    string
}

var (
	reDefStart  = regexp.MustCompile(`^def\s+\w+\s*\(`)
	reDefName   = regexp.MustCompile(`^def\s+(\w+)`)
	reDomain    = regexp.MustCompile(`(?i)domain:\s*\[(.+?)\]`)
	reSubdomain = regexp.MustCompile(`(?i)subdomain:\s*\[(.+?)\]`)
	reFunction  = regexp.MustCompile(`(?i)function:\s*"(.+?)"`)
	reYAsX      = regexp.MustCompile(`(?i)y_as_x:\s*\[(.*?)\]`)
	reParam     = regexp.MustCompile(`(?i):param\s+(\w+):\s*"(.+?)"`)
	reReturn    = regexp.MustCompile(`(?i):return:\s*"(.+?)"`)
	reDynUses   = regexp.MustCompile(`(?im)^\s*dynamical_uses:\s*"(.*)"\s*$`)
	reDpogm     = regexp.MustCompile(`(?im)^\s*dynamical_problem_other_group_members:\s*(\{.*\})\s*$`)
)

// skipFuncs are public utility functions in the corpus that are NOT physics
// equations (unit machinery). Private helpers (leading "_") are skipped too.
var skipFuncs = map[string]bool{
	"convert_units":          true,
	"enforce_units":          true,
	"unit_systems_reference": true,
}

func skipFunc(name string) bool {
	return strings.HasPrefix(name, "_") || skipFuncs[name]
}

// ParsePhysicsPyFunctions parses every top-level function from the corpus.
func ParsePhysicsPyFunctions(path string) ([]ParsedPhysicsFunction, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("open py: %w", err)
	}
	lines := strings.Split(strings.ReplaceAll(string(data), "\r\n", "\n"), "\n")

	var fns []ParsedPhysicsFunction
	var decoBuf []string
	i := 0
	for i < len(lines) {
		line := lines[i]
		if strings.HasPrefix(line, "@") { // top-level decorator
			decoBuf = append(decoBuf, strings.TrimSpace(line))
			i++
			continue
		}
		if reDefStart.MatchString(line) {
			name, paramStr, sigEnd := parseSignature(lines, i)
			startLine := i + 1
			// body = indented block until the next top-level def/decorator/class
			j := sigEnd + 1
			for j < len(lines) {
				lj := lines[j]
				if strings.HasPrefix(lj, "@") || strings.HasPrefix(lj, "def ") || strings.HasPrefix(lj, "class ") {
					break
				}
				j++
			}
			if skipFunc(name) { // internal helper / unit utility, not a physics equation
				decoBuf = nil
				i = j
				continue
			}
			docLines, bodyLines := splitDocBody(lines[sigEnd+1 : j])
			bodyLines = trimTrailingTrivia(bodyLines)

			fn := ParsedPhysicsFunction{
				Name:       name,
				Params:     parseSignatureParams(paramStr),
				Decorators: append([]string(nil), decoBuf...),
				BodyLines:  bodyLines,
				StartLine:  startLine,
			}
			parseDocstring(&fn, docLines)
			fns = append(fns, fn)
			decoBuf = nil
			i = j
			continue
		}
		if strings.TrimSpace(line) != "" {
			decoBuf = nil // stale decorators (a non-def top-level statement intervened)
		}
		i++
	}
	return fns, nil
}

// parseSignature accumulates a (possibly multi-line) signature starting at the
// def line and returns the function name, the raw parameter substring (between
// the outer parens, possibly spanning lines), and the index of the line holding
// the closing paren. Paren depth is tracked over '(' ')' only, so bracketed /
// tuple defaults (idx=(0,1,0,1)) don't terminate it early [C16].
func parseSignature(lines []string, defIdx int) (name, paramStr string, sigEndIdx int) {
	if m := reDefName.FindStringSubmatch(lines[defIdx]); m != nil {
		name = m[1]
	}
	var sb strings.Builder
	depth := 0
	seenOpen := false
	sigEndIdx = defIdx
	for k := defIdx; k < len(lines); k++ {
		sb.WriteString(lines[k])
		sb.WriteByte('\n')
		for _, ch := range lines[k] {
			if ch == '(' {
				depth++
				seenOpen = true
			} else if ch == ')' {
				depth--
			}
		}
		sigEndIdx = k
		if seenOpen && depth <= 0 {
			break
		}
	}
	joined := sb.String()
	open := strings.IndexByte(joined, '(')
	if open < 0 {
		return name, "", sigEndIdx
	}
	d := 0
	closeIdx := -1
	for idx := open; idx < len(joined); idx++ {
		switch joined[idx] {
		case '(':
			d++
		case ')':
			d--
			if d == 0 {
				closeIdx = idx
			}
		}
		if closeIdx >= 0 {
			break
		}
	}
	if closeIdx < 0 {
		closeIdx = len(joined)
	}
	paramStr = joined[open+1 : closeIdx]
	return name, paramStr, sigEndIdx
}

// parseSignatureParams splits the raw param substring on depth-0 commas and
// extracts each name + default. Handles bracketed/tuple defaults, annotations,
// *args/**kwargs, and the bare / and * markers [C16, B4].
func parseSignatureParams(paramStr string) []PyParam {
	var out []PyParam
	for _, raw := range splitTopLevel(paramStr, ',') {
		p := strings.TrimSpace(raw)
		if p == "" || p == "self" || p == "/" || p == "*" {
			continue
		}
		hasDef := false
		def := ""
		if eq := indexTopLevel(p, '='); eq >= 0 {
			hasDef = true
			def = strings.TrimSpace(p[eq+1:])
			p = p[:eq]
		}
		if colon := indexTopLevel(p, ':'); colon >= 0 { // strip type annotation
			p = p[:colon]
		}
		name := strings.TrimSpace(p)
		name = strings.TrimLeft(name, "*") // *args / **kwargs -> args / kwargs
		name = strings.TrimSpace(name)
		if name == "" || name == "self" {
			continue
		}
		out = append(out, PyParam{Name: name, HasDefault: hasDef, Default: def})
	}
	return out
}

// splitTopLevel splits s on sep at bracket-depth 0, treating quoted strings as
// opaque (so separators inside '...'/"..." or (...)/[...]/{...} are ignored).
func splitTopLevel(s string, sep byte) []string {
	var parts []string
	var cur strings.Builder
	depth := 0
	var quote byte
	for i := 0; i < len(s); i++ {
		c := s[i]
		if quote != 0 {
			cur.WriteByte(c)
			if c == quote && (i == 0 || s[i-1] != '\\') {
				quote = 0
			}
			continue
		}
		switch c {
		case '\'', '"':
			quote = c
			cur.WriteByte(c)
		case '(', '[', '{':
			depth++
			cur.WriteByte(c)
		case ')', ']', '}':
			depth--
			cur.WriteByte(c)
		case sep:
			if depth == 0 {
				parts = append(parts, cur.String())
				cur.Reset()
			} else {
				cur.WriteByte(c)
			}
		default:
			cur.WriteByte(c)
		}
	}
	if strings.TrimSpace(cur.String()) != "" || len(parts) > 0 {
		parts = append(parts, cur.String())
	}
	return parts
}

// indexTopLevel returns the first index of ch at bracket-depth 0 outside quotes,
// or -1. (For '=' it ignores '==' so annotations like x: int == ... are safe;
// signatures never contain '==' anyway.)
func indexTopLevel(s string, ch byte) int {
	depth := 0
	var quote byte
	for i := 0; i < len(s); i++ {
		c := s[i]
		if quote != 0 {
			if c == quote && (i == 0 || s[i-1] != '\\') {
				quote = 0
			}
			continue
		}
		switch c {
		case '\'', '"':
			quote = c
		case '(', '[', '{':
			depth++
		case ')', ']', '}':
			depth--
		case ch:
			if depth == 0 {
				if ch == '=' && i+1 < len(s) && s[i+1] == '=' {
					i++
					continue
				}
				if ch == '=' && i > 0 && (s[i-1] == '!' || s[i-1] == '<' || s[i-1] == '>') {
					continue
				}
				return i
			}
		}
	}
	return -1
}

// splitDocBody separates the leading triple-quoted docstring (if any) from the
// implementation lines.
func splitDocBody(seg []string) (docLines, bodyLines []string) {
	inDoc := false
	doneDoc := false
	var q string
	for _, line := range seg {
		t := strings.TrimSpace(line)
		if !doneDoc && !inDoc {
			if strings.HasPrefix(t, "'''") || strings.HasPrefix(t, `"""`) {
				q = t[:3]
				rest := t[3:]
				if strings.Contains(rest, q) { // single-line docstring
					docLines = append(docLines, strings.TrimSuffix(rest, q))
					doneDoc = true
					continue
				}
				inDoc = true
				if rest != "" {
					docLines = append(docLines, rest)
				}
				continue
			}
			if t == "" {
				continue
			}
			doneDoc = true
			bodyLines = append(bodyLines, line)
			continue
		}
		if inDoc {
			if idx := strings.Index(line, q); idx >= 0 {
				before := line[:idx]
				if strings.TrimSpace(before) != "" {
					docLines = append(docLines, before)
				}
				inDoc = false
				doneDoc = true
				continue
			}
			docLines = append(docLines, line)
			continue
		}
		bodyLines = append(bodyLines, line)
	}
	return docLines, bodyLines
}

func trimTrailingTrivia(lines []string) []string {
	end := len(lines)
	for end > 0 {
		t := strings.TrimSpace(lines[end-1])
		if t == "" || strings.HasPrefix(t, "#") {
			end--
		} else {
			break
		}
	}
	return lines[:end]
}

func parseDocstring(fn *ParsedPhysicsFunction, lines []string) {
	joined := strings.Join(lines, "\n")
	if m := reDomain.FindStringSubmatch(joined); m != nil {
		fn.Domain = CleanBracketedList(m[1])
	}
	if m := reSubdomain.FindStringSubmatch(joined); m != nil {
		fn.SubDomain = CleanBracketedList(m[1])
	}
	if m := reFunction.FindStringSubmatch(joined); m != nil {
		fn.Function = m[1]
	}
	if m := reYAsX.FindStringSubmatch(joined); m != nil {
		fn.YAsX = ParseBracketedList(m[1])
	}
	if m := reReturn.FindStringSubmatch(joined); m != nil {
		fn.ReturnDesc = m[1]
	}
	if m := reDynUses.FindStringSubmatch(joined); m != nil {
		fn.DynamicalUses = strings.TrimSpace(m[1])
	}
	if m := reDpogm.FindStringSubmatch(joined); m != nil {
		fn.ProblemGroups = parseDpogm(m[1])
	}
	for _, pm := range reParam.FindAllStringSubmatch(joined, -1) {
		name, desc := pm[1], pm[2]
		for i := range fn.Params {
			if fn.Params[i].Name == name {
				fn.Params[i].Desc = desc
				break
			}
		}
	}
}

// CleanBracketedList joins a comma-separated bracketed list into a clean string.
func CleanBracketedList(raw string) string {
	return strings.Join(ParseBracketedList(raw), ", ")
}

// ParseBracketedList splits a quoted/bracketed comma list into trimmed items,
// treating quoted strings as opaque so commas inside an item are preserved.
func ParseBracketedList(raw string) []string {
	var out []string
	for _, item := range splitTopLevel(strings.TrimSpace(raw), ',') {
		item = strings.TrimSpace(item)
		item = strings.Trim(item, "'\"")
		item = strings.TrimSpace(item)
		if item != "" {
			out = append(out, item)
		}
	}
	return out
}

// parseDpogm parses a Python dict literal {'theme': ['fn', ...], ...} into a
// map, with a quote-aware tokenizer that treats single/double-quoted strings as
// opaque atoms so colons/commas/apostrophes inside theme labels don't break it
// [C9].
func parseDpogm(s string) map[string][]string {
	toks := tokenizeDictish(s)
	out := map[string][]string{}
	i := 0
	expect := func(p string) bool {
		if i < len(toks) && toks[i].kind == "punct" && toks[i].val == p {
			i++
			return true
		}
		return false
	}
	if !expect("{") {
		return out
	}
	for i < len(toks) {
		if expect("}") {
			break
		}
		if i >= len(toks) || toks[i].kind != "str" {
			i++ // skip unexpected token, stay tolerant
			continue
		}
		key := toks[i].val
		i++
		if !expect(":") {
			continue
		}
		var vals []string
		if expect("[") {
			for i < len(toks) {
				if expect("]") {
					break
				}
				if toks[i].kind == "str" {
					vals = append(vals, toks[i].val)
					i++
				} else {
					i++ // skip stray punct (commas)
				}
			}
		}
		out[key] = vals
		expect(",")
	}
	return out
}

type dtoken struct {
	kind string // "str" | "punct"
	val  string
}

func tokenizeDictish(s string) []dtoken {
	var toks []dtoken
	for i := 0; i < len(s); i++ {
		c := s[i]
		switch {
		case c == '\'' || c == '"':
			q := c
			var sb strings.Builder
			i++
			for i < len(s) {
				if s[i] == '\\' && i+1 < len(s) {
					sb.WriteByte(s[i+1])
					i += 2
					continue
				}
				if s[i] == q {
					break
				}
				sb.WriteByte(s[i])
				i++
			}
			toks = append(toks, dtoken{"str", sb.String()})
		case c == '{' || c == '}' || c == '[' || c == ']' || c == ':' || c == ',':
			toks = append(toks, dtoken{"punct", string(c)})
		default:
			// whitespace / other -> ignore
		}
	}
	return toks
}
