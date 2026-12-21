// Command notebooklm_enterprise_push_finance uploads finance equation cards from a
// financial_functions_*.py file into a NotebookLM Enterprise notebook as text sources
// (Discovery Engine REST sources:batchCreate). Requires ADC (gcloud auth
// application-default login or workload identity).
//
// This does not call any undocumented Q&A endpoint; it only ingests corpus text.
package main

import (
	"context"
	"flag"
	"fmt"
	"log"
	"os"
	"strings"
	"time"
	"unicode/utf8"

	"tracer-iii/orchestrator/tracer_kb/internal/ingestion"
	"tracer-iii/orchestrator/tracer_kb/internal/notebooklmenterprise"
)

const maxSourceContentRunes = 120_000

func main() {
	var (
		projectNumber = flag.String("project", "", "GCP project number (digits), e.g. 159721496205")
		location      = flag.String("location", "global", "Discovery location segment (global, us, eu, …)")
		host          = flag.String("host", "discoveryengine.googleapis.com", "API host (must match location region)")
		notebookID    = flag.String("notebook", "", "Notebook ID (UUID from URL or API)")
		pyPath        = flag.String("py", "", "Path to financial_functions_*.py")
		limit         = flag.Int("limit", 0, "Max functions to push (0 = all)")
		batchSize     = flag.Int("batch", 1, "Sources per batchCreate request (1 is safest)")
		sleep         = flag.Duration("sleep", 250*time.Millisecond, "Pause between batchCreate calls")
		dryRun        = flag.Bool("dry-run", false, "Print counts and first card only; no API calls")
	)
	flag.Parse()
	if *projectNumber == "" || *notebookID == "" || *pyPath == "" {
		flag.Usage()
		os.Exit(2)
	}
	if *batchSize < 1 {
		log.Fatal("-batch must be >= 1")
	}

	fns, err := ingestion.ParseFinancePyFunctions(*pyPath)
	if err != nil {
		log.Fatal(err)
	}
	if *limit > 0 && len(fns) > *limit {
		fns = fns[:*limit]
	}
	log.Printf("parsed %d function(s) from %s", len(fns), *pyPath)

	if *dryRun {
		if len(fns) > 0 {
			name := sanitizeSourceName(fns[0].Name)
			log.Printf("dry-run example display_name=%q content_len=%d", name, utf8.RuneCountInString(equationCardText(fns[0])))
			fmt.Println(equationCardText(fns[0]))
		}
		return
	}

	ctx := context.Background()
	cli, err := notebooklmenterprise.NewClient(ctx, notebooklmenterprise.Config{
		ProjectNumber: *projectNumber,
		Location:      *location,
		Host:          *host,
	})
	if err != nil {
		log.Fatal(err)
	}

	var batch []notebooklmenterprise.TextSource
	flush := func() error {
		if len(batch) == 0 {
			return nil
		}
		resp, err := cli.BatchCreateTextSources(ctx, *notebookID, batch)
		if err != nil {
			return err
		}
		for _, s := range resp.Sources {
			log.Printf("created source id=%s title=%q", s.SourceID.ID, s.Title)
		}
		batch = batch[:0]
		return nil
	}

	for i, fn := range fns {
		content := equationCardText(fn)
		if c := utf8.RuneCountInString(content); c > maxSourceContentRunes {
			content = truncateRunes(content, maxSourceContentRunes)
			log.Printf("truncate %s: was %d runes", fn.Name, c)
		}
		batch = append(batch, notebooklmenterprise.TextSource{
			DisplayName: sanitizeSourceName(fn.Name),
			Content:     content,
		})
		if len(batch) >= *batchSize {
			if err := flush(); err != nil {
				log.Fatalf("batch at %d: %v", i, err)
			}
			time.Sleep(*sleep)
		}
	}
	if err := flush(); err != nil {
		log.Fatal(err)
	}
	log.Printf("done: uploaded %d source(s)", len(fns))
}

func sanitizeSourceName(name string) string {
	var b strings.Builder
	for _, r := range strings.TrimSpace(name) {
		switch {
		case r >= 'a' && r <= 'z', r >= 'A' && r <= 'Z', r >= '0' && r <= '9':
			b.WriteRune(r)
		case r == '_' || r == '-' || r == '.':
			b.WriteRune(r)
		default:
			b.WriteRune('_')
		}
	}
	s := b.String()
	if s == "" {
		return "unnamed_equation"
	}
	if len(s) > 200 {
		s = s[:200]
	}
	return s
}

func equationCardText(fn ingestion.ParsedPyFunction) string {
	var sb strings.Builder
	fmt.Fprintf(&sb, "TRACER_FINANCE_EQUATION\n")
	fmt.Fprintf(&sb, "name: %s\n", fn.Name)
	fmt.Fprintf(&sb, "source_file_line: %d\n", fn.StartLine)
	if fn.Domain != "" {
		fmt.Fprintf(&sb, "domain: %s\n", fn.Domain)
	}
	if fn.SubDomain != "" {
		fmt.Fprintf(&sb, "subdomain: %s\n", fn.SubDomain)
	}
	fmt.Fprintf(&sb, "\n--- DEFINITION (plain language) ---\n")
	if fn.Function != "" {
		fmt.Fprintf(&sb, "%s\n", fn.Function)
	} else {
		fmt.Fprintf(&sb, "(no function: line in docstring)\n")
	}
	if fn.ReturnDesc != "" {
		fmt.Fprintf(&sb, "Returns: %s\n", fn.ReturnDesc)
	}
	if len(fn.Params) > 0 {
		fmt.Fprintf(&sb, "Parameters:\n")
		for _, p := range fn.Params {
			if p.Desc != "" {
				fmt.Fprintf(&sb, "  - %s: %s\n", p.Name, p.Desc)
			} else {
				fmt.Fprintf(&sb, "  - %s\n", p.Name)
			}
		}
	}
	if len(fn.YAsX) > 0 {
		fmt.Fprintf(&sb, "y_as_x (downstream inputs): %s\n", strings.Join(fn.YAsX, ", "))
	}
	fmt.Fprintf(&sb, "\n--- IMPLEMENTATION (Python excerpt) ---\n")
	for _, line := range fn.BodyLines {
		sb.WriteString(line)
		sb.WriteByte('\n')
	}
	return sb.String()
}

func truncateRunes(s string, max int) string {
	if utf8.RuneCountInString(s) <= max {
		return s
	}
	var b strings.Builder
	n := 0
	for _, r := range s {
		if n >= max-1 {
			break
		}
		b.WriteRune(r)
		n++
	}
	b.WriteString("…")
	return b.String()
}
