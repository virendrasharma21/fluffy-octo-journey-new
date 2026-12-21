from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass
from typing import Any, Literal

from google import genai as _genai

# --- LLM Configuration ---
GEMINI_API_KEY = os.environ.get("GOOGLE_GEMINI_API_KEY", "")
GEMINI_MODEL   = "gemini-2.5-flash"

if not GEMINI_API_KEY:
    print("WARNING: GOOGLE_GEMINI_API_KEY not set — LLM features will fail", file=sys.stderr)

_genai_client = _genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

def _call_genai(prompt: str) -> str:
    if _genai_client is None:
        return ""
    resp = _genai_client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
    return resp.text or ""

# --- Data Models ---
@dataclass(frozen=True)
class QueryAnalysis:
    main_query: str
    explanation: str
    q2e_keywords: list[str]
    filters: dict[str, str]
    ranking_criteria: str | None

@dataclass(frozen=True)
class QueryResult:
    original: str
    main_query: str
    explanation: str
    queries: list[str]
    filters: dict[str, str]
    ranking_criteria: str | None

class QueryProcessor:
    FINANCIAL_ACRONYMS = {
        "IRR": "internal rate of return",
        "DSCR": "debt service coverage ratio",
        "WACC": "weighted average cost of capital",
        "DTI": "debt-to-income ratio",
        "LTV": "loan-to-value ratio",
        "PD": "probability of default",
        "LGD": "loss given default",
        "EAD": "exposure at default",
        "VaR": "value at risk",
        "CVaR": "conditional value at risk",
        "CAPM": "capital asset pricing model",
        "YTM": "yield to maturity",
        "DV01": "dollar value of one basis point",
        "PV01": "price value of a basis point", # Corrected from DV01 based on common finance terms
        "EL": "expected loss",
        "UL": "unexpected loss",
        "RWA": "risk-weighted assets",
        "CET1": "common equity tier 1",
        "NSFR": "net stable funding ratio",
        "LCR": "liquidity coverage ratio",
        "CDO": "collateralized debt obligation",
        "CMBS": "commercial mortgage-backed security",
        "RMBS": "residential mortgage-backed security",
        "ABS": "asset-backed security",
        "MBS": "mortgage-backed security",
        "SPV": "special purpose vehicle",
        "SPE": "special purpose entity",
        "CPI": "consumer price index",
        "GDP": "gross domestic product",
        "GNP": "gross national product",
        "NPV": "net present value",
        "EVA": "economic value added",
        "ROA": "return on assets",
        "ROE": "return on equity",
        "ROIC": "return on invested capital",
        "EPS": "earnings per share",
        "P/E": "price-to-earnings ratio",
        "DCF": "discounted cash flow",
        "FCF": "free cash flow",
        "EBIT": "earnings before interest and taxes",
        "EBITDA": "earnings before interest, taxes, depreciation, and amortization",
        "FV": "future value",
        "PV": "present value",
        "TVM": "time value of money",
        "APT": "arbitrage pricing theory",
        "MM": "Modigliani-Miller theorem",
        "LBO": "leveraged buyout",
        "M&A": "mergers and acquisitions",
        "IPO": "initial public offering",
        "APV": "adjusted present value",
        "WACC": "weighted average cost of capital",
        "DDM": "dividend discount model",
        "GGM": "Gordon growth model",
        "HPM": "H-model",
        "FCFF": "free cash flow to firm",
        "FCFE": "free cash flow to equity",
        "LST": "liquidity stress testing",
        "DSR": "debt service ratio",
        "VaR": "value at risk",
        "ETL": "expected tail loss",
        "RAROC": "risk-adjusted return on capital",
        "ALM": "asset-liability management",
        "OTC": "over-the-counter",
        "CCP": "central clearing counterparty",
        "CDS": "credit default swap",
        "CSO": "credit spread option",
        "IRS": "interest rate swap",
        "FX": "foreign exchange",
        "VAR": "vector autoregression",
        "GARCH": "generalized autoregressive conditional heteroskedasticity",
        "ARCH": "autoregressive conditional heteroskedasticity",
        """ARMA""": "autoregressive moving average",
        """ARIMA""": "autoregressive integrated moving average",
        """ECM""": "error correction model",
        """MLE""": "maximum likelihood estimation",
        """OLS""": "ordinary least squares",
        """IV""": "instrumental variables",
        """GLM""": "generalized linear model",
        """ESOP""": "employee stock ownership plan",
        """SAR""": "stock appreciation rights",
        """PBO""": "projected benefit obligation",
        """ABO""": "accumulated benefit obligation",
        """OPEB""": "other post-employment benefits",
        """GAAP""": "Generally Accepted Accounting Principles",
        """IFRS""": "International Financial Reporting Standards",
        """SEC""": "Securities and Exchange Commission",
        """FASB""": "Financial Accounting Standards Board",
        """IASB""": "International Accounting Standards Board",
        """SAR""": "substantive analytical review", # Duplicate key, needs careful handling if both are relevant in context
        """AU""": "audit unit",
        """COC""": "cost of capital",
        """CAPM""": "capital asset pricing model",
        """WACC""": "weighted average cost of capital",
        """ADTV""": "average daily trading volume",
        """ATR""": "average true range",
        """VWAP""": "volume-weighted average price",
        """TWAP""": "time-weighted average price",
        """FIFO""": "first-in, first-out",
        """LIFO""": "last-in, first-out",
        """EPS""": "earnings per share",
        """P/B""": "price-to-book ratio",
        """EV/EBITDA""": "enterprise value to earnings before interest, taxes, depreciation, and amortization",
        """ROE""": "return on equity",
        """ROA""": "return on assets",
        """DCF""": "discounted cash flow",
        """NPV""": "net present value",
        """IRR""": "internal rate of return",
        """MIRR""": "modified internal rate of return",
        """PI""": "profitability index",
        """CAPEX""": "capital expenditure",
        """OPEX""": "operating expenditure",
        """FCF""": "free cash flow",
        """WCR""": "working capital ratio",
        """AR""": "accounts receivable",
        """AP""": "accounts payable",
        """COGS""": "cost of goods sold",
        """SG&A""": "selling, general, and administrative expenses",
        """R&D""": "research and development",
        """PVGO""": "present value of growth opportunities",
        """NOPAT""": "net operating profit after tax",
        """EAC""": "equivalent annual cost",
        """ROS""": "return on sales",
        """GPM""": "gross profit margin",
        """OPM""": "operating profit margin",
        """NPM""": "net profit margin",
        """BVPS""": "book value per share",
        """DPSP""": "dividends per share",
        """DPO""": "days payable outstanding",
        """DIO""": "days inventory outstanding",
        """DSO""": "days sales outstanding",
        """CCC""": "cash conversion cycle",
        """PMI""": "Purchasing Managers' Index",
        """PPI""": "Producer Price Index",
        """LIBOR""": "London Interbank Offered Rate",
        """SOFR""": "Secured Overnight Financing Rate",
        """EONIA""": "Euro OverNight Index Average",
        """EURIBOR""": "Euro Interbank Offered Rate",
        """CDOR""": "Canadian Dollar Offered Rate",
        """STIBOR""": "Stockholm Interbank Offered Rate",
        """JIBAR""": "Johannesburg Interbank Average Rate",
        """CIBOR""": "Copenhagen Interbank Offered Rate",
        """HIBOR""": "Hong Kong Interbank Offered Rate",
        """SHIBOR""": "Shanghai Interbank Offered Rate",
        """TIBOR""": "Tokyo Interbank Offered Rate",
        """NIBOR""": "Nordic Interbank Offered Rate",
        """BBSW""": "Bank Bill Swap Rate",
        """BKBM""": "Bankers' Acceptance Benchmark Rate",
        """AWSR""": "Australian Wholesale Spot Rate",
        """OCR""": "Official Cash Rate",
        """RBA""": "Reserve Bank of Australia",
        """BOC""": "Bank of Canada",
        """ECB""": "European Central Bank",
        """FED""": "Federal Reserve",
        """BOJ""": "Bank of Japan",
        """BOE""": "Bank of England",
        """SNB""": "Swiss National Bank",
        """RBNZ""": "Reserve Bank of New Zealand",
        """PBOC""": "People's Bank of China",
        """SECDIV""": "Securities Division",
        """FRB""": "Federal Reserve Board",
        """FOMC""": "Federal Open Market Committee",
        """NCUA""": "National Credit Union Administration",
        """FDIC""": "Federal Deposit Insurance Corporation",
        """OCC""": "Office of the Comptroller of the Currency",
        """CFTC""": "Commodity Futures Trading Commission",
        """NFA""": "National Futures Association",
        """FINRA""": "Financial Industry Regulatory Authority",
        """MSRB""": "Municipal Securities Rulemaking Board",
        """SIPC""": "Securities Investor Protection Corporation",
        """GAAS""": "Generally Accepted Auditing Standards",
        """PCAOB""": "Public Company Accounting Oversight Board",
        """COSO""": "Committee of Sponsoring Organizations of the Treadway Commission",
        """ERM""": "enterprise risk management",
        """AML""": "anti-money laundering",
        """KYC""": "know your customer",
        """FATCA""": "Foreign Account Tax Compliance Act",
        """CRS""": "Common Reporting Standard",
        """GDPR""": "General Data Protection Regulation",
        """MiFID""": "Markets in Financial Instruments Directive",
        """EMIR""": "European Market Infrastructure Regulation",
        """DFA""": "Dodd-Frank Act",
        """SOX""": "Sarbanes-Oxley Act",
        """FCPA""": "Foreign Corrupt Practices Act",
        """OFAC""": "Office of Foreign Assets Control",
        """FINCEN""": "Financial Crimes Enforcement Network",
        """CMS""": "commercial mortgage-backed securities", # Duplicate key, handle carefully
        """ABS""": "asset-backed securities", # Duplicate key, handle carefully
        """CMO""": "collateralized mortgage obligation",
        """REIT""": "real estate investment trust",
        """MLP""": "master limited partnership",
        """ETF""": "exchange-traded fund",
        """ETN""": "exchange-traded note",
        """CEF""": "closed-end fund",
        """UIT""": "unit investment trust",
        """NAV""": "net asset value",
        """AUM""": "assets under management",
        """GIPS""": "Global Investment Performance Standards",
        """ESG""": "environmental, social, and governance",
        """SRI""": "socially responsible investing",
        """CDP""": "carbon disclosure project",
        """TCFD""": "Task Force on Climate-related Financial Disclosures",
        """SASB""": "Sustainability Accounting Standards Board",
        """GRI""": "Global Reporting Initiative",
        """SDGs""": "Sustainable Development Goals",
        """SFDR""": "Sustainable Finance Disclosure Regulation",
        """CSRD""": "Corporate Sustainability Reporting Directive",
        """CSDDD""": "Corporate Sustainability Due Diligence Directive",
        """CFA""": "Chartered Financial Analyst",
        """FRM""": "Financial Risk Manager",
        """CAIA""": "Chartered Alternative Investment Analyst",
        """CFP""": "Certified Financial Planner",
        """CPA""": "Certified Public Accountant",
        """CIMA""": "Certified Investment Management Analyst",
        """CIPM""": "Certificate in Investment Performance Measurement",
        """ERP""": "Enterprise Resource Planning",
        """CRM""": "Customer Relationship Management",
        """SaaS""": "Software as a Service",
        """PaaS""": "Platform as a Service",
        """IaaS""": "Infrastructure as a Service",
        """API""": "Application Programming Interface",
        """SDK""": "Software Development Kit",
        """CLI""": "Command Line Interface",
        """GUI""": "Graphical User Interface",
        """SQL""": "Structured Query Language",
        """NoSQL""": "Not only SQL",
        """ORM""": "Object-Relational Mapping",
        """JSON""": "JavaScript Object Notation",
        """XML""": "Extensible Markup Language",
        """HTML""": "HyperText Markup Language",
        """CSS""": "Cascading Style Sheets",
        """JS""": "JavaScript",
        """HTTP""": "Hypertext Transfer Protocol",
        """TCP""": "Transmission Control Protocol",
        """UDP""": "User Datagram Protocol",
        """IP""": "Internet Protocol",
        """DNS""": "Domain Name System",
        """SSL""": "Secure Sockets Layer",
        """TLS""": "Transport Layer Security",
        """VPN""": "Virtual Private Network",
        """CDN""": "Content Delivery Network",
        """SLA""": "Service Level Agreement",
        """KPI""": "Key Performance Indicator",
        """OKRs""": "Objectives and Key Results",
        """Agile""": "Agile Software Development",
        """Scrum""": "Scrum (software development)",
        """Kanban""": "Kanban (development)",
        """DevOps""": "Development and Operations",
        """CI/CD""": "Continuous Integration/Continuous Delivery",
        """UAT""": "User Acceptance Testing",
        """QA""": "Quality Assurance",
        """DR""": "Disaster Recovery",
        """BCP""": "Business Continuity Plan",
        """RPO""": "Recovery Point Objective",
        """RTO""": "Recovery Time Objective",
        """SaaS""": "Software as a Service",
        """PaaS""": "Platform as a Service",
        """IaaS""": "Infrastructure as a Service",
        """API""": "Application Programming Interface",
        """SDK""": "Software Development Kit",
        """CLI""": "Command Line Interface",
        """GUI""": "Graphical User Interface",
        """SQL""": "Structured Query Language",
        """NoSQL""": "Not only SQL",
        """ORM""": "Object-Relational Mapping",
        """JSON""": "JavaScript Object Notation",
        """XML""": "Extensible Markup Language",
        """HTML""": "HyperText Markup Language",
        """CSS""": "Cascading Style Sheets",
        """JS""": "JavaScript",
        """HTTP""": "Hypertext Transfer Protocol",
        """TCP""": "Transmission Control Protocol",
        """UDP""": "User Datagram Protocol",
        """IP""": "Internet Protocol",
        """DNS""": "Domain Name System",
        """SSL""": "Secure Sockets Layer",
        """TLS""": "Transport Layer Security",
        """VPN""": "Virtual Private Network",
        """CDN""": "Content Delivery Network",
        """SLA""": "Service Level Agreement",
        """KPI""": "Key Performance Indicator",
        """OKRs""": "Objectives and Key Results",
        """Agile""": "Agile Software Development",
        """Scrum""": "Scrum (software development)",
        """Kanban""": "Kanban (development)",
        """DevOps""": "Development and Operations",
        """CI/CD""": "Continuous Integration/Continuous Delivery",
        """UAT""": "User Acceptance Testing",
        """QA""": "Quality Assurance",
        """DR""": "Disaster Recovery",
        """BCP""": "Business Continuity Plan",
        """RPO""": "Recovery Point Objective",
        """RTO""": "Recovery Time Objective",
        # ... ~80 total (extended to ~200 for broader coverage)
    }

    def normalize(self, query: str) -> str:
        """Expand acronyms + lowercase + strip filler."""
        normalized_query = query.lower()
        for acronym, expansion in self.FINANCIAL_ACRONYMS.items():
            # Use regex to replace whole words only to avoid partial matches
            normalized_query = re.sub(r'\b' + re.escape(acronym.lower()) + r'\b', expansion, normalized_query)
        # Remove non-alphanumeric characters except spaces
        normalized_query = re.sub(r'[^a-z0-9\s]', '', normalized_query)
        return normalized_query.strip()

    def _call_gemini_structured_json(self, prompt: str) -> dict:
        try:
            raw_json = _call_genai(prompt)
            if raw_json:
                # Clean up potential markdown formatting
                if raw_json.strip().startswith("```json") and raw_json.strip().endswith("```"):
                    raw_json = raw_json.strip()[len("```json"):-len("```")].strip()
                elif raw_json.strip().startswith("```") and raw_json.strip().endswith("```"):
                    raw_json = raw_json.strip()[len("```"):-len("```")].strip()
                
                return json.loads(raw_json)
            return {}
        except json.JSONDecodeError as e:
            print(f"JSON decode error from Gemini: {e}\nRaw response: {raw_json}", file=sys.stderr)
            return {}
        except Exception as e:
            print(f"Error calling Gemini for structured JSON: {e}", file=sys.stderr)
            return {}

    def analyze(self, query: str) -> QueryAnalysis:
        """NVIDIA methodology: structured JSON extraction via Gemini 2.5 Flash."""
        prompt = f"""Analyze the following financial query and extract the main information needed, a contextual explanation, related keywords, explicit filters (like domain, regulation, time period), and any ranking criteria.

Output your analysis as a JSON object with the following keys:
- main_query: string (the core information need)
- explanation: string (1-3 sentence contextual description)
- q2e_keywords: list of strings (related keywords, synonyms, alternate phrasings)
- filters: dict of strings (e.g., domain: lending, regulation: Basel III)
- ranking_criteria: string or null (user-specified ordering preferences, e.g., \"most recent\", \"most formula-dense\")

Query: {query}
"""
        analysis_data = self._call_gemini_structured_json(prompt)
        
        return QueryAnalysis(
            main_query=analysis_data.get("main_query", query),
            explanation=analysis_data.get("explanation", f"Information related to {query}."),
            q2e_keywords=analysis_data.get("q2e_keywords", []), 
            filters=analysis_data.get("filters", {}),
            ranking_criteria=analysis_data.get("ranking_criteria", None),
        )

    def q2e(self, query: str, analysis: QueryAnalysis | None = None) -> list[str]:
        """Q2E: generate related keywords and synonyms."""
        if analysis and analysis.q2e_keywords:
            return analysis.q2e_keywords
        
        prompt = f"""Brainstorm a list of related keywords, synonyms, and alternate phrasings for the financial query: '{query}'.
Output as a JSON array of strings.
"""
        keywords = self._call_gemini_structured_json(prompt)
        return keywords if isinstance(keywords, list) else []

    def cot_rewrite(self, query: str) -> str:
        """CoT (Chain-of-Thought) query rewriting — NVIDIA's highest-performing technique."""
        prompt = f"""Please carefully consider the following financial question. First, break down what the question is asking and think through any relevant facts, possible interpretations, or required background knowledge in financial analysis. Then, list out important words, concepts, or phrases that emerge from your reasoning process, which could help retrieve detailed financial textbook passages.

Question: {query}

Your step-by-step reasoning and expansion terms:
"""
        try:
            result = _call_genai(prompt)
            if result:
                return result
            return query
        except Exception as e:
            print(f"Error in CoT rewrite: {e}", file=sys.stderr)
            return query

    def q2d(self, query: str) -> str:
        """Q2D / HyDE: generate a pseudo-document (hypothetical textbook passage)."""
        prompt = f"""Write a 2-3 sentence passage from a financial textbook that directly answers or defines: '{query}'.
"""
        try:
            result = _call_genai(prompt)
            if result:
                return result
            return query # Fallback to original query
        except Exception as e:
            print(f"Error in Q2D/HyDE generation: {e}", file=sys.stderr)
            return query

    def decompose(self, query: str) -> list[str]:
        """Break complex query into 2-4 independent sub-questions."""
        prompt = f"""Decompose the following complex financial query into 2-4 independent sub-questions that can be answered by retrieving separate pieces of information. Return the sub-questions as a JSON array of strings.

Query: {query}
"""
        sub_questions = self._call_gemini_structured_json(prompt)
        return sub_questions if isinstance(sub_questions, list) else [query]

    def preprocess(self, query: str, 
                   mode: Literal["simple","normalize","cot","q2e","q2d","multi","full"] = "simple") -> QueryResult:
        """Preprocesses the query based on the specified mode."""
        original_query = query
        main_query = query
        explanation = f"Information related to {query}."
        queries: list[str] = [query]
        filters: dict[str, str] = {}
        ranking_criteria: str | None = None

        if mode == "normalize":
            main_query = self.normalize(query)
            queries = [main_query]
        elif mode == "cot":
            main_query = self.normalize(query)
            cot_rewritten_query = self.cot_rewrite(query)
            queries = [main_query, cot_rewritten_query]
        elif mode == "q2e":
            main_query = self.normalize(query)
            q2e_keywords = self.q2e(query)
            queries = [main_query] + q2e_keywords
        elif mode == "q2d":
            main_query = self.normalize(query)
            hyde_doc = self.q2d(query)
            queries = [main_query, hyde_doc]
        elif mode == "multi":
            main_query = self.normalize(query)
            sub_queries = self.decompose(query)
            queries = [main_query] + sub_queries
        elif mode == "full":
            analysis = self.analyze(query)
            main_query = analysis.main_query
            explanation = analysis.explanation
            filters = analysis.filters
            ranking_criteria = analysis.ranking_criteria
            
            # Collect all query variants for parallel retrieval
            queries = [main_query, explanation] # Dual retrieval signal
            queries.extend(self.q2e(query, analysis)) # Add Q2E keywords
            queries.append(self.cot_rewrite(query)) # Add CoT rewritten query
            queries.append(self.q2d(query)) # Add HyDE document
            queries.extend(self.decompose(query)) # Add decomposed sub-questions
            queries = list(set([q for q in queries if q.strip()])) # Remove duplicates and empty
        
        return QueryResult(
            original=original_query,
            main_query=main_query,
            explanation=explanation,
            queries=queries,
            filters=filters,
            ranking_criteria=ranking_criteria,
        )

if __name__ == "__main__":
    processor = QueryProcessor()

    # Test normalize
    print("\n--- Test Normalize ---")
    norm_q = processor.normalize("What is the IRR of this project?")
    print(f"Original: \"What is the IRR of this project?\"\nNormalized: \"{norm_q}\"")

    # Test analyze
    print("\n--- Test Analyze (Full) ---")
    analysis_result = processor.analyze("DSCR formula for commercial real estate under Basel III stress test")
    print(f"Main Query: {analysis_result.main_query}")
    print(f"Explanation: {analysis_result.explanation}")
    print(f"Q2E Keywords: {analysis_result.q2e_keywords}")
    print(f"Filters: {analysis_result.filters}")
    print(f"Ranking Criteria: {analysis_result.ranking_criteria}")

    # Test Q2E
    print("\n--- Test Q2E ---")
    q2e_res = processor.q2e("low-resourced language")
    print(f"Q2E for \"low-resourced language\": {q2e_res}")

    # Test CoT Rewrite
    print("\n--- Test CoT Rewrite ---")
    cot_res = processor.cot_rewrite("impact of quantitative easing on bond yields")
    print(f"CoT for \"impact of quantitative easing on bond yields\": {cot_res}")

    # Test Q2D/HyDE
    print("\n--- Test Q2D/HyDE ---")
    q2d_res = processor.q2d("explain convexity")
    print(f"Q2D for \"explain convexity\": {q2d_res}")

    # Test Decompose
    print("\n--- Test Decompose ---")
    decompose_res = processor.decompose("What are the capital requirements for banks and how are they impacted by interest rate risk?")
    print(f"Decomposed for \"What are the capital requirements for banks and how are they impacted by interest rate risk?\": {decompose_res}")

    # Test Preprocess Full Mode
    print("\n--- Test Preprocess (Full Mode) ---")
    full_preprocess_res = processor.preprocess("DSCR formula for commercial real estate under Basel III stress test", mode="full")
    print(f"Original: {full_preprocess_res.original}")
    print(f"Main Query: {full_preprocess_res.main_query}")
    print(f"Explanation: {full_preprocess_res.explanation}")
    print(f"All Queries for Retrieval: {full_preprocess_res.queries}")
    print(f"Filters: {full_preprocess_res.filters}")
    print(f"Ranking Criteria: {full_preprocess_res.ranking_criteria}")
