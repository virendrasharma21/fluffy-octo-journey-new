// Command reg_fetch downloads regulatory source text from eCFR, EUR-Lex,
// and legislation.gov.uk for the Basel III capital adequacy pilot.
//
// Usage:
//
//	go run ./cmd/reg_fetch --output ../../data/regulatory/sources
//	go run ./cmd/reg_fetch --requests requests.json --output ../../data/regulatory/sources
package main

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"os"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/regulatoryfetch"
)

// baselPilotRequests are hardcoded fetch targets for the Basel III pilot.
var baselPilotRequests = []regulatoryfetch.FetchRequest{
	{RuleID: "us-12cfr217", Source: regulatoryfetch.SourceECFR,
		URL: "https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-217",
		Description: "12 CFR Part 217 — Capital Adequacy of Bank Holding Companies"},
	{RuleID: "us-12cfr249", Source: regulatoryfetch.SourceECFR,
		URL: "https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-249",
		Description: "12 CFR Part 249 — Liquidity Risk Measurement Standards"},
	{RuleID: "us-12cfr252", Source: regulatoryfetch.SourceECFR,
		URL: "https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-252",
		Description: "12 CFR Part 252 — Enhanced Prudential Standards"},
	{RuleID: "eu-crr-575-2013", Source: regulatoryfetch.SourceEURLex,
		URL: "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32013R0575",
		Description: "CRR — Regulation (EU) No 575/2013"},
	{RuleID: "eu-crd-iv-2013-36", Source: regulatoryfetch.SourceEURLex,
		URL: "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32013L0036",
		Description: "CRD IV — Directive 2013/36/EU"},
	{RuleID: "eu-crr-iii-2024-1623", Source: regulatoryfetch.SourceEURLex,
		URL: "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1623",
		Description: "CRR III — Regulation (EU) 2024/1623"},
	{RuleID: "uk-crr-onshored", Source: regulatoryfetch.SourceLegislationUK,
		URL: "https://www.legislation.gov.uk/eur/2013/575/contents",
		Description: "UK CRR — onshored Regulation 575/2013"},
}

func main() {
	outputDir := flag.String("output", "data/regulatory/sources", "output directory")
	requestsFile := flag.String("requests", "", "optional JSON array of FetchRequest (overrides built-in)")
	flag.Parse()

	log, _ := zap.NewDevelopment()
	defer log.Sync()

	requests := baselPilotRequests
	if *requestsFile != "" {
		data, err := os.ReadFile(*requestsFile)
		if err != nil {
			fmt.Fprintln(os.Stderr, "reg_fetch: read requests:", err)
			os.Exit(1)
		}
		if err := json.Unmarshal(data, &requests); err != nil {
			fmt.Fprintln(os.Stderr, "reg_fetch: parse requests:", err)
			os.Exit(1)
		}
	}

	fetcher := regulatoryfetch.NewFetcher(*outputDir, log)
	results := fetcher.FetchAll(context.Background(), requests)

	successful := 0
	for _, r := range results {
		if r.Error == "" && r.HTTPStatus >= 200 && r.HTTPStatus < 300 {
			successful++
		} else {
			log.Warn("fetch issue", zap.String("rule", r.RuleID), zap.String("error", r.Error), zap.Int("status", r.HTTPStatus))
		}
	}

	summary, _ := json.MarshalIndent(results, "", "  ")
	summaryPath := *outputDir + "/fetch_summary.json"
	_ = os.WriteFile(summaryPath, summary, 0o644)
	fmt.Printf("reg_fetch: %d/%d successful → %s\n", successful, len(results), summaryPath)
}
