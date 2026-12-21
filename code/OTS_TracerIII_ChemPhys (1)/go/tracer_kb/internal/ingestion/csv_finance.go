package ingestion

import (
	"bufio"
	"encoding/csv"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// LoadFinanceEquationsCSV reads a finance_equations_subcategorized-style CSV:
// leading # comment lines, a header row (containing "equation name"), an optional
// separator row of ---, then one RFC 4180-style record per line.
//
// Each row becomes a RawFragment with Text suited for Pass 2 parsing and
// NotebookLMRowContext containing the full row so NotebookLM queries target that entry.
//
// limit <= 0 ingests all data rows.
func LoadFinanceEquationsCSV(path string, limit int) ([]RawFragment, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, fmt.Errorf("open csv: %w", err)
	}
	defer f.Close() //nolint:errcheck

	base := filepath.Base(path)
	sc := bufio.NewScanner(f)
	// Long formulas / notes
	sc.Buffer(make([]byte, 0, 64*1024), 1024*1024)

	var (
		out       []RawFragment
		sawHeader bool
		dataRows  int
	)
	for sc.Scan() {
		line := strings.TrimRight(sc.Text(), "\r")
		trim := strings.TrimSpace(line)
		if trim == "" {
			continue
		}
		if strings.HasPrefix(trim, "#") {
			continue
		}

		rec, err := parseCSVLine(line)
		if err != nil || len(rec) < 6 {
			if sawHeader {
				continue
			}
			if strings.Contains(strings.ToLower(line), "equation name") &&
				strings.Contains(strings.ToLower(line), "math") {
				sawHeader = true
			}
			continue
		}

		if !sawHeader {
			if strings.Contains(strings.ToLower(strings.Join(rec, ",")), "equation name") {
				sawHeader = true
			}
			continue
		}

		if isSeparatorCSVRow(rec) {
			continue
		}

		field := strings.TrimSpace(rec[0])
		name := strings.TrimSpace(rec[1])
		math := strings.TrimSpace(rec[2])
		pkg := strings.TrimSpace(rec[3])
		fn := strings.TrimSpace(rec[4])
		url := strings.TrimSpace(rec[5])
		notes := ""
		if len(rec) > 6 {
			notes = strings.TrimSpace(strings.Join(rec[6:], ", "))
		}

		if name == "" && math == "" {
			continue
		}

		if limit > 0 && len(out) >= limit {
			break
		}
		dataRows++

		domain := domainFromFinancialField(field)
		uri := url
		if !strings.HasPrefix(uri, "http://") && !strings.HasPrefix(uri, "https://") {
			uri = fmt.Sprintf("csv://%s#row-%d", base, dataRows)
		}

		rowCtx := formatFinanceRowForNotebookLM(field, name, math, pkg, fn, url, notes)

		var textB strings.Builder
		fmt.Fprintf(&textB, "Equation name: %s\n", name)
		fmt.Fprintf(&textB, "Mathematical form: %s\n", math)
		if field != "" {
			fmt.Fprintf(&textB, "Category: %s\n", field)
		}
		if pkg != "" {
			fmt.Fprintf(&textB, "Python package: %s\n", pkg)
		}
		if fn != "" {
			fmt.Fprintf(&textB, "Python implementation: %s\n", fn)
		}
		if url != "" {
			fmt.Fprintf(&textB, "Source URL: %s\n", url)
		}
		if notes != "" {
			fmt.Fprintf(&textB, "Notes: %s\n", notes)
		}

		out = append(out, RawFragment{
			URI:                  uri,
			Domain:               domain,
			Text:                 textB.String(),
			NotebookLMRowContext: rowCtx,
		})
	}
	if err := sc.Err(); err != nil {
		return nil, fmt.Errorf("read csv: %w", err)
	}
	return out, nil
}

func parseCSVLine(line string) ([]string, error) {
	r := csv.NewReader(strings.NewReader(line))
	r.LazyQuotes = true
	r.TrimLeadingSpace = true
	return r.Read()
}

func isSeparatorCSVRow(rec []string) bool {
	if len(rec) == 0 {
		return false
	}
	for _, f := range rec {
		t := strings.TrimSpace(f)
		if t != "" && t != "---" {
			return false
		}
	}
	return true
}

func domainFromFinancialField(financialField string) string {
	s := strings.TrimSpace(financialField)
	if idx := strings.Index(s, "—"); idx > 0 {
		return strings.TrimSpace(s[:idx])
	}
	if s != "" {
		return s
	}
	return "Corporate Finance"
}

func formatFinanceRowForNotebookLM(field, name, math, pkg, fn, url, notes string) string {
	var b strings.Builder
	b.WriteString("Finance equation catalog row:\n")
	fmt.Fprintf(&b, "- Financial field: %s\n", field)
	fmt.Fprintf(&b, "- Equation name: %s\n", name)
	fmt.Fprintf(&b, "- Math form: %s\n", math)
	fmt.Fprintf(&b, "- Python package: %s\n", pkg)
	fmt.Fprintf(&b, "- Python function / implementation: %s\n", fn)
	fmt.Fprintf(&b, "- Source URL: %s\n", url)
	if notes != "" {
		fmt.Fprintf(&b, "- Notes: %s\n", notes)
	}
	b.WriteString("\nRetrieve and explain material in the notebook that pertains to this specific row (name and math form), not only the generic concept name.")
	return b.String()
}
