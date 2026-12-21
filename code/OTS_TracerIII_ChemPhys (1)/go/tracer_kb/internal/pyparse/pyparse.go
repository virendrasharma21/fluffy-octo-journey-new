// Package pyparse extracts Python function metadata from financial_functions_*.py
// corpus files. It is dependency-free (stdlib only) so that consumers like
// financegraph can use it without pulling in CGO-heavy dependencies (e.g. DuckDB)
// that the ingestion package transitively requires.
package pyparse

import (
	"bufio"
	"fmt"
	"os"
	"regexp"
	"strings"
)

// ParsedPyFunction holds metadata extracted from one Python function with a structured docstring.
type ParsedPyFunction struct {
	Name       string
	Params     []PyParam
	Domain     string
	SubDomain  string
	Function   string   // docstring "function:" field — what it computes
	YAsX       []string // cross-references: this function's output appears as input in these
	ReturnDesc string
	BodyLines  []string // raw implementation lines (excluding docstring)
	StartLine  int
}

// PyParam is one :param extracted from the docstring.
type PyParam struct {
	Name string
	Desc string
}

var (
	reDefLine   = regexp.MustCompile(`^def\s+(\w+)\s*\(([^)]*)\)\s*:`)
	reDomain    = regexp.MustCompile(`(?i)domain:\s*\[(.+?)\]`)
	reSubdomain = regexp.MustCompile(`(?i)subdomain:\s*\[(.+?)\]`)
	reFunction  = regexp.MustCompile(`(?i)function:\s*"(.+?)"`)
	reYAsX      = regexp.MustCompile(`(?i)y_as_x:\s*\[(.+?)\]`)
	reParam     = regexp.MustCompile(`(?i):param\s+(\w+):\s*"(.+?)"`)
	reReturn    = regexp.MustCompile(`(?i):return:\s*"(.+?)"`)
)

// ParseFinancePyFunctions parses every top-level Python function (with structured docstrings)
// from a financial_functions_*.py corpus file.
func ParseFinancePyFunctions(path string) ([]ParsedPyFunction, error) {
	return parsePyFunctions(path)
}

func parsePyFunctions(path string) ([]ParsedPyFunction, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, fmt.Errorf("open py: %w", err)
	}
	defer f.Close()

	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 0, 64*1024), 2*1024*1024)

	var (
		fns       []ParsedPyFunction
		current   *ParsedPyFunction
		inDoc     bool
		docLines  []string
		bodyLines []string
		lineNum   int
	)

	commitCurrent := func() {
		if current == nil {
			return
		}
		parseDocstring(current, docLines)
		end := len(bodyLines)
		for end > 0 {
			t := strings.TrimSpace(bodyLines[end-1])
			if t == "" || strings.HasPrefix(t, "#") {
				end--
			} else {
				break
			}
		}
		current.BodyLines = bodyLines[:end]
		fns = append(fns, *current)
		current = nil
		docLines = nil
		bodyLines = nil
		inDoc = false
	}

	for sc.Scan() {
		lineNum++
		line := sc.Text()
		trimmed := strings.TrimSpace(line)

		if m := reDefLine.FindStringSubmatch(line); m != nil {
			commitCurrent()
			current = &ParsedPyFunction{
				Name:      m[1],
				StartLine: lineNum,
			}
			rawParams := m[2]
			for _, p := range strings.Split(rawParams, ",") {
				p = strings.TrimSpace(p)
				if eqIdx := strings.Index(p, "="); eqIdx > 0 {
					p = strings.TrimSpace(p[:eqIdx])
				}
				if p != "" && p != "self" {
					current.Params = append(current.Params, PyParam{Name: p})
				}
			}
			continue
		}

		if current == nil {
			continue
		}

		if !inDoc && (trimmed == "'''" || trimmed == `"""`) {
			inDoc = true
			continue
		}
		if inDoc {
			if trimmed == "'''" || trimmed == `"""` {
				inDoc = false
				continue
			}
			docLines = append(docLines, line)
			continue
		}

		bodyLines = append(bodyLines, line)
	}
	commitCurrent()

	if err := sc.Err(); err != nil {
		return nil, fmt.Errorf("read py: %w", err)
	}
	return fns, nil
}

func parseDocstring(fn *ParsedPyFunction, lines []string) {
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
	for _, pm := range reParam.FindAllStringSubmatch(joined, -1) {
		name := pm[1]
		desc := pm[2]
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
	items := ParseBracketedList(raw)
	return strings.Join(items, ", ")
}

// ParseBracketedList splits a bracketed comma-separated list into trimmed items.
func ParseBracketedList(raw string) []string {
	raw = strings.TrimSpace(raw)
	if raw == "" {
		return nil
	}
	var out []string
	for _, item := range strings.Split(raw, ",") {
		item = strings.TrimSpace(item)
		item = strings.Trim(item, "'\"")
		item = strings.TrimSpace(item)
		if item != "" {
			out = append(out, item)
		}
	}
	return out
}