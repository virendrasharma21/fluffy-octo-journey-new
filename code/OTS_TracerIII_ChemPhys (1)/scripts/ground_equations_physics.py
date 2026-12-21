#!/usr/bin/env python3
"""Phase Gr (physics): CITE an authoritative source for each IR equation and
optionally APPROVE that the equation is correct.

Reads ``data/graph/physics_graph_ir.json`` (Phase F) and, per equation, walks a
*source priority chain* until it lands on the RIGHT on-topic article/page, then
(optionally) asks an LLM judge whether the equation is a correct, standard
physics formula AND the cited source is an appropriate reference for it. The
result is an overlay artifact keyed by IR equation id that
``scripts/decompose_and_enrich_physics.py`` merges into the terminal DKG
(``eq.grounding``), plus a ``grounding_summary_physics.json`` roll-up.

SIMPLIFIED DESIGN (requirement change):
  We need only (1) a CITATION of the correct authoritative source and (2) an
  APPROVAL verdict that the equation is correct. We DO NOT extract a verbatim
  verifying quote, and we DO NOT match the exact equation block in the source.
  All of the <math>-block / sympy formula-comparison machinery is gone.

  * Source priority chain (license-tagged, kept for WHICH source to cite):
      1. OpenStax University Physics  (CC BY 4.0)        -- intro/UG forms
      2. LibreTexts Physics           (CC BY-NC-SA 3.0)  -- deki API, long-tail
      3. Wikipedia                    (CC BY-SA 4.0)     -- MediaWiki API, oldid-pinned
                                                            (+ revision_date stamp), with
                                                            rich book/journal/citation harvest
      4. NIST/CODATA constants        (Public Domain)    -- numeric-constant lane only
  * Query building (FIX: land on the RIGHT article, e.g. quantum vs classical):
      built from the equation's one-line ``function_docstring`` lead + ``func_name``
      + a ``domain``/``sub_domain`` qualifier, so "harmonic oscillator energy"
      resolves to the QUANTUM article, not the classical one.
  * Evidence gate (no false provenance): a source is cited ONLY when it was
    actually FETCHED and is on-topic (title/concept match). We no longer need to
    find the exact equation inside it.
  * Citation richness (every source fully trackable): each source descriptor
    carries the five core keys {title, author, url, license, revision_id} PLUS
    any available bibliographic fields -- year/publisher/edition/isbn/page/
    chapter/journal/volume/doi/location harvested from the article's
    {{cite book}}/{{cite journal}}/{{citation}} templates, the Wikipedia
    primary's ``revision_date`` ("as of <ISO date>" of the pinned oldid), and a
    ``section`` locator for OpenStax/LibreTexts pages. Empty fields are omitted;
    the core keys are always present (backward-compatible). Equation NUMBERS are
    intentionally out of scope (exact-equation matching was abandoned).
  * Approval judge (the only model-dependent step) -- SPLIT semantics:
      The judge decides TWO INDEPENDENT things and never conflates them:
        - ``formula_correct`` in {"yes","no","uncertain"}: is the equation a
          correct, STANDARD physics formula? Judged from the equation ALONE
          (func_name, formula, function_docstring, domain, return_unit) using
          physics knowledge -- independent of whether any source was found.
          "uncertain" ONLY when the IR formula is opaque/un-checkable (RHS is a
          passthrough token like ``val`` / ``g`` / ``float(g)``).
        - ``source_appropriate`` in {"yes","no"}: ONLY when a candidate source
          exists -- does THAT specific source genuinely cover THIS equation
          (on-topic, right article/book), not a namesake / biography /
          disambiguation / generic page?
      A CORRECT equation paired with an off-topic auto-retrieved article is
      ``formula_correct=yes`` + ``source_appropriate=no`` -> verdict "correct",
      bad source DROPPED (``sources: []``). We never cite a wrong source for a
      correct equation, and we no longer mark a correct equation "incorrect"
      just because the citation missed.
      Backends:
      - anthropic (claude-opus-4-8, no temperature param): returns the two fields
        above plus a SHORT one-line ``approval_note`` (its own justification --
        NOT a source quote; for an incorrect formula the note says WHY).
      - auto (DEFAULT): use anthropic iff ANTHROPIC_API_KEY is present; otherwise
        emit grounding_status="uncertain" with formula_confirmed=null (sources
        kept as-is, not judged). No sympy / key-free verification anymore.
      - none: cite sources only, no verdict (formula_confirmed=null).
  * Determinism (HTTP): every HTTP response is disk-cached by URL; Wikipedia
    revisions are pinned by ``oldid``.
  * Robust: a single equation NEVER aborts the run (broad try/except per
    equation); the output is rewritten atomically (temp file + os.replace) after
    EVERY equation so the run is checkpoint-resumable -- ids already cited/judged
    are skipped on restart.

MODES:
  * (default) RETRIEVE + JUDGE: walk the source chain per equation, then judge.
  * --rejudge: LLM-only RE-JUDGE in place of an EXISTING --output, NO retrieval.
    Re-uses each record's already-recorded ``sources`` to evaluate
    ``source_appropriate``. Records already in the new schema
    (grounding_status in {correct,incorrect,uncertain}) are skipped on restart.
    Old "confirmed" records (had a good primary source) are migrated to
    grounding_status="correct" / formula_confirmed="yes" with NO LLM call. Old
    "ungrounded" records (no source) are judged formula-only, sources stay [].
  * --report PATH: scan the output and write a Markdown report of every equation
    whose formula is actually WRONG (formula_confirmed=="no"): func_name, domain,
    formula, and the approval_note (why), plus a count. Always also writes the
    summary roll-up.

This script performs RETRIEVAL + APPROVAL only. It does not execute any equation;
ground truth for the eval pipeline is the function EXECUTED on fabricated inputs
(Cluster D). The grounding verdict is provenance / communication metadata.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

try:
    import requests
except ImportError:  # pragma: no cover - hard dependency, but fail soft with guidance
    requests = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Constants / config
# ---------------------------------------------------------------------------

DEFAULT_IR = "data/graph/physics_graph_ir.json"
DEFAULT_OUTPUT = "data/graph/grounding_sources_physics.json"
DEFAULT_SUMMARY = "data/graph/grounding_summary_physics.json"
DEFAULT_USER_AGENT = "tracer-iii-grounder/1.0 (YNaor@innodata.com)"
DEFAULT_SLEEP_MS = 200
DEFAULT_MAX_SOURCES = 3

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_MODEL = "claude-opus-4-8"
ANTHROPIC_VERSION = "2023-06-01"

HTTP_TIMEOUT = 30.0
HTTP_CACHE_DIR = Path("data/graph/.grounding_http_cache")

SOURCE_PRIORITY = ["openstax", "libretexts", "wikipedia", "nist"]

# License tags per source. All four are redistributable-with-attribution (CC/PD).
# We no longer store verbatim quotes, but the tag still rides on each source so
# downstream consumers know the citation's redistribution terms.
LICENSE_BY_SOURCE = {
    "openstax": "CC BY 4.0",
    "libretexts": "CC BY-NC-SA 3.0",
    "wikipedia": "CC BY-SA 4.0",
    "nist": "Public Domain (NIST/CODATA)",
}

# grounding_status values (NEW schema -- split formula vs source):
#   correct    -> the equation is a correct, standard physics formula
#                 (formula_confirmed == "yes"). It may have a good source OR an
#                 empty ``sources: []`` (the only candidate was off-topic and was
#                 DROPPED) -- a correct equation with no good source is still
#                 "correct".
#   incorrect  -> the equation's FORMULA is actually wrong
#                 (formula_confirmed == "no"); approval_note says WHY.
#   uncertain  -> formula_correct could not be decided (formula_confirmed ==
#                 "uncertain"), e.g. the IR RHS is an opaque passthrough token,
#                 OR no LLM judge ran (key absent / --judge none; formula_confirmed
#                 == null, sources kept as-is).
GROUNDING_STATUSES = {"correct", "incorrect", "uncertain"}
# Records already in the NEW schema are "migrated" and skipped on a --rejudge
# restart (checkpoint-resume).
MIGRATED_STATUSES = GROUNDING_STATUSES

# LEGACY grounding_status values (pre-split run; retired in favor of the above):
#   confirmed / contradicted / cited / ungrounded. The --rejudge migration maps
#   these to the new schema (confirmed -> correct without an LLM call; the rest
#   are re-judged with the split semantics).
LEGACY_STATUSES = {"confirmed", "contradicted", "uncertain", "cited", "ungrounded"}
# On a fresh RETRIEVE+JUDGE restart, an equation already in any terminal state is
# "done" and skipped (covers both new and legacy labels, minus the never-terminal
# "ungrounded"/"uncertain"-without-source which a re-walk could still improve via
# retrieval). A record already migrated to the new schema is always resumable.
RESUME_STATUSES = ({"correct", "incorrect", "uncertain"}
                   | {"confirmed", "contradicted", "cited"})

# formula_confirmed -> NEW grounding_status.
_FORMULA_TO_STATUS = {"yes": "correct", "no": "incorrect", "uncertain": "uncertain"}

# Domain -> OpenStax University Physics volume. V1 mechanics/waves/thermo-intro,
# V2 thermo+E&M, V3 optics+modern/quantum. Coarse mapping; a 404 simply falls
# through to the next source.
OPENSTAX_VOLUME_BY_DOMAIN = {
    "Basic Physics": 1,
    "Fluid Dynamics": 1,
    "Statistical Mechanics": 2,
    "Magnetohydrodynamics": 2,
    "Photonics & Laser Physics": 3,
    "Quantum Physics": 3,
    "Condensed Matter Physics": 3,
    "High Energy & Particle Physics": 3,
    "Special Relativity": 3,
    "Medical Physics": 3,
}

NIST_CONSTANTS_URL = "https://physics.nist.gov/cuu/Constants/Table/allascii.txt"
# Symbols whose numeric value NIST/CODATA can confirm inside a formula.
NIST_CONSTANT_TOKENS = {
    "c", "h", "hbar", "k_b", "k_boltzmann", "e_charge", "m_e", "m_p", "m_n",
    "n_a", "g", "epsilon_0", "mu_0", "sigma_sb", "r_gas", "alpha_fs", "a_0",
    "mu_b", "mu_n", "phi_0",
}
# Map each internal constant token to candidate CODATA table names (lowercased
# substrings). A constant is only reported as NIST-confirmed when one of its
# names is actually present in the FETCHED allascii.txt table (no fabrication).
NIST_TOKEN_TABLE_NAMES = {
    "c": ("speed of light",),
    "h": ("planck constant",),
    "hbar": ("planck constant",),  # reduced Planck listed under "Planck constant"
    "k_b": ("boltzmann constant",),
    "k_boltzmann": ("boltzmann constant",),
    "e_charge": ("elementary charge",),
    "m_e": ("electron mass",),
    "m_p": ("proton mass",),
    "m_n": ("neutron mass",),
    "n_a": ("avogadro constant",),
    "g": ("standard acceleration of gravity", "newtonian constant of gravitation"),
    "epsilon_0": ("vacuum electric permittivity", "electric constant"),
    "mu_0": ("vacuum mag. permeability", "magnetic constant", "vacuum magnetic permeability"),
    "sigma_sb": ("stefan-boltzmann constant",),
    "r_gas": ("molar gas constant",),
    "alpha_fs": ("fine-structure constant",),
    "a_0": ("bohr radius",),
    "mu_b": ("bohr magneton",),
    "mu_n": ("nuclear magneton",),
    "phi_0": ("magnetic flux quantum",),
}

LOG_PREFIX = "[ground]"


def _log(msg: str) -> None:
    print(f"{LOG_PREFIX} {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------------------
# Disk-cached HTTP (determinism: same URL -> same bytes across runs)
# ---------------------------------------------------------------------------


def _cache_path(url: str) -> Path:
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:32]
    return HTTP_CACHE_DIR / f"{digest}.json"


def http_get(url: str, *, user_agent: str, sleep_ms: int,
             params: dict | None = None, expect_json: bool = False) -> dict | None:
    """GET *url* with disk caching keyed by the fully-resolved URL.

    Returns ``{"status": int, "text": str, "url": str}`` on success, or ``None``
    when the resource is unavailable (404 / timeout / connection error / missing
    ``requests``). A cache hit short-circuits the network call (no sleep). Errors
    are swallowed so a single source never aborts the per-equation walk.
    """
    if params:
        sep = "&" if ("?" in url) else "?"
        url = url + sep + urllib.parse.urlencode(params)
    cache_file = _cache_path(url)
    if cache_file.exists():
        try:
            return json.loads(cache_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass  # corrupt cache -> refetch
    if requests is None:
        return None
    try:
        resp = requests.get(url, headers={"User-Agent": user_agent}, timeout=HTTP_TIMEOUT)
    except Exception as exc:  # noqa: BLE001 - network errors fall through to next source
        _log(f"http_get failed ({type(exc).__name__}) for {url[:120]}")
        if sleep_ms > 0:
            time.sleep(sleep_ms / 1000.0)
        return None
    if sleep_ms > 0:
        time.sleep(sleep_ms / 1000.0)
    if resp.status_code != 200:
        return None
    record = {"status": resp.status_code, "text": resp.text, "url": url}
    if expect_json:
        try:
            record["json"] = resp.json()
        except ValueError:
            record["json"] = None
    try:
        HTTP_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass  # caching is best-effort; determinism degrades gracefully
    return record


# ---------------------------------------------------------------------------
# Optional dependency shim: mwparserfromhell (Wikipedia citation harvest)
# ---------------------------------------------------------------------------

try:
    import mwparserfromhell as _mwp  # type: ignore
except ImportError:
    _mwp = None

_CITE_TEMPLATE_RE = re.compile(
    r"\{\{\s*(?:cite\s+(?:book|journal)|citation)\b(.*?)\}\}", re.IGNORECASE | re.DOTALL
)
_TEMPLATE_FIELD_RE = re.compile(r"\|\s*([a-zA-Z0-9_\-]+)\s*=\s*([^|}]+)")


def harvest_citations_regex(wikitext: str, limit: int = 3) -> list[dict]:
    """Extract {{cite book|journal}} / {{citation}} templates via regex.

    Fallback for when ``mwparserfromhell`` is unavailable. Returns a list of
    bibliographic dicts (see ``_citation_from_fields`` for the full key set;
    missing fields are omitted).
    """
    out: list[dict] = []
    for m in _CITE_TEMPLATE_RE.finditer(wikitext):
        fields: dict[str, str] = {}
        for fm in _TEMPLATE_FIELD_RE.finditer(m.group(1)):
            fields[fm.group(1).strip().lower()] = fm.group(2).strip()
        cite = _citation_from_fields(fields)
        if cite:
            out.append(cite)
        if len(out) >= limit:
            break
    return out


def harvest_citations(wikitext: str, limit: int = 3) -> list[dict]:
    """Harvest book/journal/citation references from wikitext.

    Prefers ``mwparserfromhell`` (robust template parsing); falls back to a regex
    scan if the optional dependency is missing. Recognizes ``{{cite book}}``,
    ``{{cite journal}}`` and ``{{citation}}`` templates (the last is the generic
    CS2 form used interchangeably for books and journal articles).
    """
    if _mwp is None:
        return harvest_citations_regex(wikitext, limit=limit)
    try:
        parsed = _mwp.parse(wikitext)
    except Exception:  # noqa: BLE001 - any parse hiccup -> regex fallback
        return harvest_citations_regex(wikitext, limit=limit)
    out: list[dict] = []
    for tmpl in parsed.filter_templates():
        name = str(tmpl.name).strip().lower()
        if name not in ("cite book", "cite journal", "citation"):
            continue
        fields: dict[str, str] = {}
        for param in tmpl.params:
            fields[str(param.name).strip().lower()] = str(param.value).strip()
        cite = _citation_from_fields(fields)
        if cite:
            out.append(cite)
        if len(out) >= limit:
            break
    return out


def _author_from_fields(fields: dict[str, str]) -> str:
    """Best-effort author string from CS1/CS2 template fields.

    Handles the common shapes, in priority order:
      * ``|author=`` / ``|authors=`` (verbatim);
      * ``|last=`` + ``|first=`` -> "Last, First";
      * numbered ``|last1=``/``|first1=`` (..|last2=..) -> "Last1, First1; Last2,..";
      * bare ``|last=`` with no first name.
    Returns "" when no author component is present.
    """
    if fields.get("author"):
        return fields["author"].strip()
    if fields.get("authors"):
        return fields["authors"].strip()
    parts: list[str] = []
    # Unnumbered last/first (treated as index 0) plus numbered last1/first1, ...
    indices: list[str] = [""] + [str(n) for n in range(1, 9)]
    for n in indices:
        last = fields.get(f"last{n}") or fields.get(f"surname{n}") or ""
        first = fields.get(f"first{n}") or fields.get(f"given{n}") or ""
        last, first = last.strip(), first.strip()
        if not (last or first):
            continue
        parts.append(f"{last}, {first}" if (last and first) else (last or first))
    return "; ".join(parts)


def _citation_from_fields(fields: dict[str, str]) -> dict | None:
    """Build a rich bibliographic source dict from one cite-template's fields.

    Captures the full trackable record (when present; empties omitted): title,
    author, doi, url, and the added bibliographic fields ``year`` (from
    ``year``/``date``), ``publisher``, ``edition``, ``isbn``, ``page`` (from
    ``page``/``pages``), ``chapter``, ``journal`` (from ``journal``/``work``/
    ``periodical``), ``volume`` and ``location`` (from ``location``/``place``).
    Field names are normalized to that canonical set. Returns None only when there
    is no anchor at all (no title and no doi).
    """
    title = fields.get("title") or fields.get("chapter") or ""
    author = _author_from_fields(fields)
    doi = (fields.get("doi") or "").strip()
    url = fields.get("url") or (f"https://doi.org/{doi}" if doi else "")
    if not (title or doi):
        return None
    cite: dict[str, str] = {"title": title.strip()}
    if author:
        cite["author"] = author
    if doi:
        cite["doi"] = doi
    if url:
        cite["url"] = url.strip()
    # Added bibliographic richness (normalized names; only non-empty values).
    #   year      <- year, else date (publication date as written)
    #   page      <- page, else pages
    #   journal   <- journal, else work / periodical (CS2 aliases)
    #   location  <- location, else place
    extras = {
        "year": fields.get("year") or fields.get("date"),
        "publisher": fields.get("publisher"),
        "edition": fields.get("edition"),
        "isbn": fields.get("isbn"),
        "page": fields.get("page") or fields.get("pages"),
        "chapter": fields.get("chapter"),
        "journal": fields.get("journal") or fields.get("work") or fields.get("periodical"),
        "volume": fields.get("volume"),
        "location": fields.get("location") or fields.get("place"),
    }
    for key, val in extras.items():
        val = (val or "").strip()
        if val and key not in cite:
            cite[key] = val
    return cite


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

_NP_PREFIX_RE = re.compile(r"\b(np|numpy|math|scipy|sp)\.")
_WS_RE = re.compile(r"\s+")
_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def symbol_tokens(text: str) -> set[str]:
    """Lowercased identifier tokens, excluding common function names / noise."""
    drop = {
        "np", "numpy", "math", "scipy", "sp", "sin", "cos", "tan", "exp", "log",
        "ln", "sqrt", "pi", "abs", "frac", "cdot", "times", "left", "right",
        "the", "is", "of", "a", "and", "to", "for", "in", "where",
    }
    return {t.lower() for t in _TOKEN_RE.findall(text or "") if t.lower() not in drop}


def python_formula_to_bare(formula: str) -> str:
    """Strip ``np.``/``math.`` prefixes from a Python RHS for symbol extraction."""
    return _NP_PREFIX_RE.sub("", formula or "")


def clean_text_snippet(text: str, max_len: int = 600) -> str:
    """Strip HTML tags, collapse whitespace, unescape entities, truncate.

    Used to build a short on-topic EXTRACT of the cited page that grounds the
    LLM approval (so the judge sees real source context, not just the title).
    """
    s = _HTML_TAG_RE.sub(" ", text or "")
    s = html.unescape(s)
    s = _WS_RE.sub(" ", s).strip()
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip() + "…"
    return s


# Domain -> a disambiguating qualifier word prepended to the search query when the
# equation's own name does not already carry it. This is what makes "harmonic
# oscillator energy" resolve to the QUANTUM article rather than the classical one,
# and keeps quantum/atomic queries off statistics/engineering namesakes.
_DOMAIN_QUALIFIER = {
    "Quantum Physics": "quantum",
    "High Energy & Particle Physics": "particle physics",
    "Special Relativity": "relativistic",
    "General Relativity": "general relativity",
    "Cosmology": "cosmology",
    "Astrophysics": "astrophysics",
    "Statistical Mechanics": "statistical mechanics",
    "Condensed Matter Physics": "solid state",
    "Photonics & Laser Physics": "optics",
    "Magnetohydrodynamics": "plasma",
    "Fluid Dynamics": "fluid",
    "Medical Physics": "medical physics",
    "Soft Matter Physics": "soft matter",
}

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.;])\s+")


def _docstring_lead(eq: dict, max_len: int = 220) -> str:
    """First sentence(s) of the one-line ``function_docstring`` (description fallback).

    The IR carries a rich ``function_docstring`` per equation; its opening clause
    names the concept precisely (e.g. "quantized energy eigenvalues of the 1D
    quantum harmonic oscillator"). Used to disambiguate the search query and to
    give the LLM judge context. Truncated on a sentence boundary near *max_len*.
    """
    doc = (eq.get("function_docstring") or eq.get("description") or "").strip()
    if not doc:
        return ""
    doc = _WS_RE.sub(" ", doc)
    if len(doc) <= max_len:
        return doc
    head = doc[:max_len]
    # Prefer to cut on the last sentence boundary inside the window.
    parts = _SENTENCE_SPLIT_RE.split(head)
    if len(parts) > 1:
        return " ".join(parts[:-1]).strip() or head.rsplit(" ", 1)[0]
    return head.rsplit(" ", 1)[0]


def _domain_qualifier(eq: dict) -> str:
    """Disambiguating qualifier for the search query, or "" when already implied."""
    domain = (eq.get("domain") or "").split(",")[0].strip()
    qual = _DOMAIN_QUALIFIER.get(domain, "")
    if not qual:
        return ""
    haystack = ((eq.get("human_name") or "") + " "
                + (eq.get("func_name") or "")).lower()
    # Don't double up if the qualifier (or its head word) is already in the name.
    if qual.split()[0] in haystack:
        return ""
    return qual


# Parenthetical alias right after the subject in a docstring, e.g.
# "...infinite square well (particle in a box), the canonical..." -> the phrase
# in parens is frequently the actual Wikipedia article title.
_PAREN_ALIAS_RE = re.compile(r"\(([a-z][a-z0-9 \-]{3,40})\)")


def equation_alias_phrases(eq: dict) -> list[str]:
    """Distinctive multi-word name aliases mined from the docstring lead.

    Textbook docstrings name the canonical object and its common alias up front
    (``... infinite square well (particle in a box) ...``). The parenthetical
    alias is very often the real Wikipedia article title, so surfacing it both
    steers the search query and rewards the right article when the human name uses
    a synonym. Returns lowercased phrases (longest first), generic ones dropped.
    """
    lead = _docstring_lead(eq, max_len=240).lower().replace("-", " ")
    out: list[str] = []
    for m in _PAREN_ALIAS_RE.finditer(lead):
        phrase = _WS_RE.sub(" ", m.group(1)).strip()
        # Strip leading filler ("the", "textbook", "so called", adjectives that
        # are not part of the article name) so "the textbook particle in a box"
        # -> "particle in a box".
        toks = phrase.split()
        while toks and toks[0] in {"the", "a", "an", "textbook", "so", "called",
                                   "canonical", "ordinary", "usual", "standard"}:
            toks = toks[1:]
        phrase = " ".join(toks)
        words = [w for w in toks if w not in _GENERIC_NAME_WORDS]
        # Keep multi-word, reasonably distinctive phrases only.
        if len(toks) >= 2 and words:
            out.append(phrase)
    # Longest first so the most specific alias is tried/weighted first.
    out.sort(key=len, reverse=True)
    return out[:2]


# Generic terms inside a sub_domain string that add no disambiguating signal to a
# search query (they are organizational labels, not article names).
_SUBDOMAIN_DROP = {
    "foundations", "foundation", "physics", "mechanics", "theory", "general",
    "fundamentals", "basics", "introduction", "topics", "applications",
    "phenomena", "effects", "methods", "models", "and",
}


def _subdomain_terms(eq: dict) -> str:
    """Distinctive multi-word phrase mined from ``sub_domain`` for query steering.

    ``sub_domain`` is a comma-separated path (e.g. "Quantum Mechanics Foundations,
    Hydrogen Atom"); its trailing segment is usually the most specific concept
    ("Hydrogen Atom"). We surface that segment (minus generic labels) so the query
    leans toward the right sub-topic article when the func name is terse.
    """
    raw = (eq.get("sub_domain") or "").strip()
    if not raw:
        return ""
    segs = [s.strip() for s in raw.split(",") if s.strip()]
    if not segs:
        return ""
    seg = segs[-1].lower()
    words = [w for w in re.findall(r"[a-z0-9]+", seg) if w not in _SUBDOMAIN_DROP]
    # Only contribute a *distinctive* multi-word phrase (single generic word adds
    # noise; the func name already covers the headline concept).
    return " ".join(words) if len(words) >= 2 else ""


def equation_search_terms(eq: dict) -> str:
    """Build a concise, disambiguated search query for an equation.

    Strategy (land on the right ARTICLE, e.g. quantum vs classical):
      * LEAD with the canonical docstring alias when present (e.g. "particle in a
        box") -- it is very often the exact Wikipedia article title, so putting it
        first dominates search rank toward the right page;
      * then the human name (or func name, underscores -> spaces);
      * prepend a domain qualifier ("quantum", "relativistic", ...) when the name
        does not already carry it, so "harmonic oscillator energy" becomes
        "quantum harmonic oscillator energy" and hits the quantum article;
      * append a distinctive sub_domain phrase ("hydrogen atom") as a final nudge.
    Unit words ("joules") are already stripped from the name's concept terms.
    Stays a short keyword query (MediaWiki/deki search rank degrades on long text).
    """
    human = (eq.get("human_name") or "").strip()
    base = human if (human and human.lower() != (eq.get("func_name") or "").lower()) \
        else (eq.get("func_name") or "").replace("_", " ").strip()
    qual = _domain_qualifier(eq)
    base_q = f"{qual} {base}".strip() if qual else base
    base_low = base_q.lower()
    # LEAD with the top docstring alias (usually the article title) when it is not
    # already implied by the name -- ranks the right article first.
    parts: list[str] = []
    for alias in equation_alias_phrases(eq):
        if alias not in base_low and alias.split()[0] not in base_low:
            parts.append(alias)
            break
    parts.append(base_q)
    query = " ".join(parts)
    q_low = query.lower()
    # Append a distinctive sub_domain phrase if not already present.
    sub = _subdomain_terms(eq)
    if sub and sub not in q_low and sub.split()[0] not in q_low:
        query = f"{query} {sub}"
    return _WS_RE.sub(" ", query).strip()


# Generic physics words that are too common to count as distinctive evidence that
# a page is *about* a specific equation (they appear on nearly every physics page).
# Includes UNIT words (``joules``, ``kelvin``, ...): a unit in the human name is a
# representation detail, not a topic, and pollutes both the query and the concept
# match (it dragged "hydrogen atom energy joules" onto the element article).
_GENERIC_NAME_WORDS = {
    "law", "laws", "equation", "equations", "formula", "formulae", "theorem",
    "constant", "constants", "value", "values", "coefficient", "factor",
    "number", "angle", "length", "time", "energy", "force", "field", "wave",
    "wavelength", "frequency", "velocity", "speed", "pressure", "temperature",
    "density", "mass", "charge", "current", "power", "potential", "model",
    "function", "general", "total", "relation", "rule", "effect", "the", "of",
    "a", "and", "to", "for", "in", "with", "from", "by", "per", "vs",
    # Unit names / unit-ish words (drop from concept + query).
    "joule", "joules", "ev", "electronvolt", "electronvolts", "kelvin", "kelvins",
    "watt", "watts", "newton", "newtons", "pascal", "pascals", "tesla", "teslas",
    "hertz", "volt", "volts", "ampere", "amperes", "coulomb", "coulombs", "meter",
    "meters", "metre", "metres", "second", "seconds", "kilogram", "kilograms",
    "si", "units", "unit",
}
# Function names / math noise that do not constitute formula-symbol evidence.
_FORMULA_SYM_DROP = {
    "np", "numpy", "math", "scipy", "sp", "sin", "cos", "tan", "arcsin",
    "arccos", "arctan", "sinh", "cosh", "tanh", "exp", "log", "ln", "log10",
    "sqrt", "cbrt", "abs", "pi", "e", "inf", "nan", "min", "max", "sum",
    "real", "imag", "conj",
}


def equation_concept_terms(eq: dict) -> set[str]:
    """Distinctive name tokens (>=3 chars, minus generic physics words).

    These are the words whose presence in a fetched passage / title is strong
    evidence the page is actually about THIS equation (e.g. ``bragg``,
    ``carnot``), as opposed to generic words like ``law`` / ``energy`` that match
    anything.
    """
    raw = ((eq.get("human_name") or "") + " "
           + (eq.get("func_name") or "").replace("_", " "))
    toks = {t.lower() for t in _TOKEN_RE.findall(raw)}
    return {t for t in toks if len(t) >= 3 and t not in _GENERIC_NAME_WORDS}


def equation_formula_symbols(eq: dict) -> set[str]:
    """Multi-letter variable tokens from the formula (function names dropped).

    Used as the secondary evidence channel: if a fetched passage names enough of
    the formula's distinctive variables, treat it as on-topic even when the human
    name does not appear verbatim.
    """
    s = python_formula_to_bare(eq.get("formula") or "")
    out = set()
    for t in _TOKEN_RE.findall(s):
        low = t.lower()
        if low in _FORMULA_SYM_DROP:
            continue
        if len(low) >= 2:  # single letters are too ambiguous in prose
            out.add(low)
    return out


def article_match_score(title: str, snippet: str, eq: dict) -> float:
    """Score a candidate ARTICLE (search hit) for being about THIS equation.

    Combines distinctive concept-term coverage in the title (weighted high) and
    snippet, plus a bonus when the domain qualifier (e.g. "quantum") appears -- so
    "Quantum harmonic oscillator" outranks the classical "Harmonic oscillator".
    Title hits count double; snippet hits count once. Returns a float >= 0.
    """
    concept = equation_concept_terms(eq)
    title_low = (title or "").lower()
    snip_low = _HTML_TAG_RE.sub(" ", (snippet or "")).lower()
    score = 0.0
    for c in concept:
        if c in title_low:
            score += 2.0
        elif c in snip_low:
            score += 1.0
    # Canonical alias phrase from the docstring (e.g. "particle in a box"): a title
    # match here is the strongest single signal -- it IS often the article name.
    for alias in equation_alias_phrases(eq):
        if alias in title_low:
            score += 3.0
        elif alias in snip_low:
            score += 1.0
    # Distinctive sub_domain phrase (e.g. "hydrogen atom"): a title match nudges
    # toward the right SUB-TOPIC article ("Hydrogen atom") over a broader namesake
    # ("Hydrogen" the element). Kept MODEST so it cannot override a strong concept
    # match and pick an over-specific variant ("Stronger uncertainty relations"
    # should not beat the canonical "Uncertainty principle").
    sub = _subdomain_terms(eq)
    if sub:
        if sub in title_low:
            score += 1.0
        elif sub in snip_low:
            score += 0.5
    qual = _domain_qualifier(eq) or _DOMAIN_QUALIFIER.get(
        (eq.get("domain") or "").split(",")[0].strip(), "")
    if qual:
        q0 = qual.split()[0]
        if q0 in title_low:
            score += 1.5
        elif q0 in snip_low:
            score += 0.5
    # Prefer exact-ish title equality with the (qualified) concept phrase.
    if concept and concept.issubset(set(_TOKEN_RE.findall(title_low))):
        score += 1.0
    # A title whose token set is EXACTLY the concept terms (no extra words) is the
    # most-specific page for the concept; nudge it above supersets/namesakes.
    title_toks = {t for t in _TOKEN_RE.findall(title_low) if t not in _GENERIC_NAME_WORDS}
    if concept and title_toks == concept:
        score += 1.5
    return score


def page_is_on_topic(text: str, eq: dict) -> bool:
    """True iff *text* (a FETCHED passage / title) is plausibly ABOUT this equation.

    Evidence discipline (risk: false provenance): a citation is never emitted
    without fetched text that is on-topic. We accept the passage when it contains
    either (a) at least one distinctive concept term from the name, or (b) a
    substantial overlap of the formula's multi-letter variable symbols. Empty /
    missing text -> False (no evidence -> fall through to the next source).

    NOTE (simplified spec): this is an ON-TOPIC test only. We no longer require
    the exact equation to appear -- the LLM judge approves correctness separately.
    """
    if not text:
        return False
    low = text.lower()
    concept = equation_concept_terms(eq)
    if concept and any(c in low for c in concept):
        return True
    syms = equation_formula_symbols(eq)
    if syms:
        hits = sum(1 for s in syms
                   if re.search(r"\b" + re.escape(s) + r"\b", low))
        if hits >= max(2, len(syms) - 1):
            return True
    return False


# ---------------------------------------------------------------------------
# Candidate container
# ---------------------------------------------------------------------------


class Candidate:
    """A cited source plus a short on-topic extract used to ground the approval."""

    __slots__ = ("source", "extract", "sources")

    def __init__(self, source: str, extract: str, sources: list[dict]):
        self.source = source            # priority-chain key (openstax/...)
        self.extract = extract          # short on-topic page extract (for the judge)
        self.sources = sources          # source descriptor dicts (core 5 keys +
                                        # optional biblio: year/publisher/isbn/...)


# Optional bibliographic keys a source line MAY carry (omitted when empty), so
# every cited source is fully trackable. The five core keys (title, author, url,
# license, revision_id) are ALWAYS present for backward compatibility.
_BIBLIO_KEYS = (
    "year", "publisher", "edition", "isbn", "page", "chapter", "journal",
    "volume", "doi", "location", "section", "revision_date",
)


def _source_descriptor(source: str, *, title: str, url: str,
                       author: str = "", revision_id: str | None = None,
                       extra: dict | None = None) -> dict:
    """Build a source line.

    Core schema (always present): ``{title, author, url, license, revision_id}``.
    Any non-empty values in *extra* whose key is in ``_BIBLIO_KEYS`` are appended
    (e.g. ``year``, ``publisher``, ``isbn``, ``page``, ``revision_date``,
    ``section``), so the citation is fully trackable while staying
    backward-compatible with consumers that only read the core keys.
    """
    src = {
        "title": title,
        "author": author,
        "url": url,
        "license": LICENSE_BY_SOURCE.get(source, ""),
        "revision_id": revision_id,
    }
    if extra:
        for key in _BIBLIO_KEYS:
            val = extra.get(key)
            if isinstance(val, str):
                val = val.strip()
            if val:
                src[key] = val
    return src


# ---------------------------------------------------------------------------
# Source: Wikipedia (MediaWiki API) -- primary fallback + citation harvester
# ---------------------------------------------------------------------------

_WIKI_API = "https://en.wikipedia.org/w/api.php"


def _pick_best_article(hits: list[dict], eq: dict) -> str | None:
    """Pick the best-matching article title among search hits.

    Scores each hit's title+snippet with ``article_match_score``. Among titles
    within a small epsilon of the top score, prefers the one with FEWER extra
    (non-concept, non-sub, non-qualifier) title words -- canonical pages have
    terser titles ("Uncertainty principle") than over-specific variants ("Stronger
    uncertainty relations"). Search rank is the final tiebreak. Falls back to the
    first hit when nothing scores.
    """
    concept = equation_concept_terms(eq)
    sub_toks = set(_subdomain_terms(eq).split())
    qual = _domain_qualifier(eq) or _DOMAIN_QUALIFIER.get(
        (eq.get("domain") or "").split(",")[0].strip(), "")
    qual_toks = set(qual.split())
    expected = concept | sub_toks | qual_toks

    def _extra_words(title: str) -> int:
        toks = {t for t in _TOKEN_RE.findall((title or "").lower())
                if t not in _GENERIC_NAME_WORDS}
        return len(toks - expected)

    scored: list[tuple[float, int, int, str]] = []
    for rank, h in enumerate(hits):
        t = h.get("title")
        if not t:
            continue
        s = article_match_score(t, h.get("snippet", ""), eq)
        scored.append((s, rank, _extra_words(t), t))
    if not scored:
        return hits[0].get("title") if hits else None
    top = max(s for s, _r, _e, _t in scored)
    # Candidates within 1.0 of the top score are "near-ties": break by fewest extra
    # title words, then by original search rank.
    near = [c for c in scored if c[0] >= top - 1.0]
    near.sort(key=lambda c: (c[2], c[1]))  # (extra_words, rank)
    return near[0][3]


def _wiki_search(query: str, *, user_agent: str, sleep_ms: int,
                 limit: int = 6) -> list[dict]:
    """Run one MediaWiki list=search and return the hit dicts (title+snippet)."""
    if not query:
        return []
    res = http_get(
        _WIKI_API, user_agent=user_agent, sleep_ms=sleep_ms, expect_json=True,
        params={"action": "query", "list": "search", "srsearch": query,
                "srlimit": limit, "format": "json", "formatversion": 2,
                "srprop": "snippet"},
    )
    if not res or not res.get("json"):
        return []
    return (((res["json"].get("query") or {}).get("search")) or [])


def _best_article_for_eq(eq: dict, *, user_agent: str, sleep_ms: int) -> str | None:
    """Find the best on-topic Wikipedia article for *eq*, with focused fallbacks.

    The primary keyword search sometimes ranks a near-namesake above the canonical
    page and omits the canonical page from the top hits entirely (e.g. the infinite
    square well's "Particle in a box" is absent for the long descriptive query
    while "Finite potential well" is present; "Hydrogen atom" is absent while the
    element "Hydrogen" is present). So we collect canonical CONCEPT PHRASES -- the
    docstring alias(es) and the distinctive sub_domain phrase, both of which are
    very often the exact article title -- and, when the current best does not match
    any of them, run a focused search on each phrase and merge the hits before
    re-scoring. De-dups by title; preserves first-seen rank.
    """
    hits = _wiki_search(equation_search_terms(eq), user_agent=user_agent,
                        sleep_ms=sleep_ms)
    best = _pick_best_article(hits, eq) if hits else None
    # Canonical concept phrases that are likely the exact article title.
    phrases = list(equation_alias_phrases(eq))
    sub = _subdomain_terms(eq)
    if sub and sub not in phrases:
        phrases.append(sub)
    best_low = (best or "").lower()
    if phrases and not any(p in best_low for p in phrases):
        seen = {h.get("title") for h in hits}
        for phrase in phrases:
            for h in _wiki_search(phrase, user_agent=user_agent, sleep_ms=sleep_ms,
                                  limit=4):
                if h.get("title") and h["title"] not in seen:
                    hits.append(h)
                    seen.add(h["title"])
        best = _pick_best_article(hits, eq) if hits else best
    return best


def fetch_wikipedia(eq: dict, *, user_agent: str, sleep_ms: int,
                    max_sources: int) -> Candidate | None:
    """Search Wikipedia, fetch the article (pinned by oldid), cite it + harvest cites.

    Lands on the RIGHT article (best-scored title, not blindly hits[0]); pins the
    revision id for reproducibility; emits a citation ONLY when the fetched
    content is on-topic. No equation extraction -- the judge approves correctness.
    """
    if not equation_search_terms(eq):
        return None
    # 1) Pick the best on-topic ARTICLE (best-scored title, not blindly hits[0]),
    #    with an alias-led fallback search. Scoring the title+snippet against the
    #    equation's distinctive concept terms is what lands "harmonic oscillator
    #    energy" on the QUANTUM article instead of the classical namesake.
    title = _best_article_for_eq(eq, user_agent=user_agent, sleep_ms=sleep_ms)
    if not title:
        return None
    # 2) pin the current revision id for reproducibility AND capture its timestamp
    #    so the citation can be stamped "as of <ISO date>" (revision_date). We
    #    already request the pinned revision -- ``rvprop=ids|timestamp`` adds the
    #    timestamp in the same call (a distinct URL -> its own cache entry).
    rev = http_get(
        _WIKI_API, user_agent=user_agent, sleep_ms=sleep_ms, expect_json=True,
        params={"action": "query", "prop": "revisions", "rvprop": "ids|timestamp",
                "titles": title, "format": "json", "formatversion": 2},
    )
    oldid = None
    revision_date = None
    if rev and rev.get("json"):
        pages = ((rev["json"].get("query") or {}).get("pages")) or []
        if pages and pages[0].get("revisions"):
            rev0 = pages[0]["revisions"][0]
            oldid = str(rev0.get("revid") or "") or None
            # MediaWiki returns an ISO-8601 timestamp, e.g. "2025-09-12T14:03:11Z".
            revision_date = (str(rev0.get("timestamp") or "").strip() or None)
    # 3) fetch the plain-text intro extract (on-topic evidence + judge context).
    #    action=query&prop=extracts gives clean prose; pin to the title (extracts
    #    does not take oldid, but the URL the citation stores IS oldid-pinned).
    ext = http_get(
        _WIKI_API, user_agent=user_agent, sleep_ms=sleep_ms, expect_json=True,
        params={"action": "query", "prop": "extracts", "exintro": 1,
                "explaintext": 1, "titles": title, "format": "json",
                "formatversion": 2, "redirects": 1},
    )
    intro = ""
    if ext and ext.get("json"):
        pages = ((ext["json"].get("query") or {}).get("pages")) or []
        if pages:
            intro = pages[0].get("extract", "") or ""
    extract = clean_text_snippet(intro) if intro else ""

    # Evidence gate (no false provenance): the list=search hit may be an unrelated
    # page. Require the FETCHED intro (or the matched title) to be on-topic before
    # emitting any citation.
    if not (page_is_on_topic(intro, eq) or page_is_on_topic(title, eq)):
        return None

    page_url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
    if oldid:
        page_url = (f"https://en.wikipedia.org/w/index.php?title="
                    f"{urllib.parse.quote(title.replace(' ', '_'))}&oldid={oldid}")

    sources = [_source_descriptor(
        "wikipedia", title=title, url=page_url,
        author="Wikipedia contributors", revision_id=oldid,
        extra={"revision_date": revision_date},  # "as of <ISO date>" of the pinned oldid
    )]
    # Harvest a book/journal citation as an extra (read-only) source line. We
    # still fetch wikitext for this (cheap, cached) but no longer scan for <math>.
    parse_params = {"action": "parse", "prop": "wikitext", "format": "json",
                    "formatversion": 2}
    if oldid:
        parse_params["oldid"] = oldid
    else:
        parse_params["page"] = title
    parsed = http_get(_WIKI_API, user_agent=user_agent, sleep_ms=sleep_ms,
                      expect_json=True, params=parse_params)
    wikitext = ""
    if parsed and parsed.get("json"):
        wikitext = (((parsed["json"].get("parse") or {}).get("wikitext")) or "")
        if isinstance(wikitext, dict):  # formatversion 1 quirk
            wikitext = wikitext.get("*", "")
    for cite in harvest_citations(wikitext, limit=max(0, max_sources - 1)):
        extra = {
            "title": cite.get("title", ""),
            "author": cite.get("author", ""),
            "url": cite.get("url", cite.get("doi", "")),
            # Harvested upstream books are NOT necessarily CC: tag as cited-only.
            "license": "cited (see source)",
            "revision_id": None,
        }
        # Carry the harvested bibliographic richness (year/publisher/isbn/page/
        # chapter/journal/volume/doi/edition/location) so the upstream book or
        # journal article is fully trackable, not just title+author.
        for key in _BIBLIO_KEYS:
            val = cite.get(key)
            if isinstance(val, str):
                val = val.strip()
            if val and key not in extra:
                extra[key] = val
        if extra["title"] or extra["url"]:
            sources.append(extra)
        if len(sources) >= max_sources:
            break

    return Candidate("wikipedia", extract, sources[:max_sources])


# ---------------------------------------------------------------------------
# Source: OpenStax (CC BY) -- best-effort CMS search
# ---------------------------------------------------------------------------

_OPENSTAX_SEARCH = "https://openstax.org/apps/cms/api/v2/pages/"


def fetch_openstax(eq: dict, *, user_agent: str, sleep_ms: int,
                   max_sources: int) -> Candidate | None:
    """Best-effort OpenStax University Physics lookup.

    Attempts the public CMS search API and, on any miss/404, falls through to the
    next source. A citation is emitted ONLY when a real page is located AND its
    fetched text is on-topic -- otherwise return None rather than fabricate
    provenance.
    """
    domain = (eq.get("domain") or "").split(",")[0].strip()
    vol = OPENSTAX_VOLUME_BY_DOMAIN.get(domain)
    if vol is None:
        return None  # not an intro/UG domain mapped to a UP volume -> skip cleanly
    terms = equation_search_terms(eq)
    if not terms:
        return None
    book_slug = f"university-physics-volume-{vol}"
    # OpenStax CMS search endpoint (keyless). Treat any failure as fall-through.
    res = http_get(
        _OPENSTAX_SEARCH, user_agent=user_agent, sleep_ms=sleep_ms, expect_json=True,
        params={"type": "books.Page", "search": terms, "fields": "title,slug", "limit": 1},
    )
    # Require a REAL search hit. No item -> no evidence -> fall through (never
    # synthesize a citation from the bare search terms).
    if not res or not res.get("json"):
        return None
    items = (res["json"].get("items") or [])
    if not items:
        return None
    item = items[0]
    section_title = item.get("title", "") or ""
    meta = item.get("meta")
    slug = (meta.get("slug", "") if isinstance(meta, dict) else item.get("slug", "")) or ""
    if not slug:
        return None  # cannot resolve a concrete page URL -> no fabricated link
    page_url = f"https://openstax.org/books/{book_slug}/pages/{slug}"

    # Fetch the resolved section and require the page text to be on-topic (concept
    # term or formula-symbol overlap). The search index can return tangential
    # sections; the page body is the real evidence.
    page = http_get(page_url, user_agent=user_agent, sleep_ms=sleep_ms)
    page_text = page.get("text", "") if page else ""
    evidence_text = f"{section_title}\n{page_text}"
    if not page_is_on_topic(evidence_text, eq):
        return None

    # Section label is the natural locator for an OpenStax page; surface it as both
    # ``section`` and ``page`` (the section title IS the citable page reference).
    # The page URL already rides on the core ``url`` key.
    biblio: dict[str, str] = {}
    if section_title:
        biblio["section"] = section_title
        biblio["page"] = section_title
    src = _source_descriptor(
        "openstax",
        title=f"University Physics Volume {vol}" + (f" - {section_title}" if section_title else ""),
        url=page_url, author="OpenStax", extra=biblio,
    )
    extract = clean_text_snippet(f"{section_title}. {page_text}")
    return Candidate("openstax", extract, [src][:max_sources])


# ---------------------------------------------------------------------------
# Source: LibreTexts (CC BY-NC-SA) -- MindTouch deki API
# ---------------------------------------------------------------------------

_LIBRE_QUERY = "https://phys.libretexts.org/@api/deki/site/query"


def fetch_libretexts(eq: dict, *, user_agent: str, sleep_ms: int,
                     max_sources: int) -> Candidate | None:
    """Search LibreTexts Physics via the keyless deki query API."""
    terms = equation_search_terms(eq)
    if not terms:
        return None
    res = http_get(
        _LIBRE_QUERY, user_agent=user_agent, sleep_ms=sleep_ms, expect_json=True,
        params={"q": terms, "format": "json", "limit": 1},
    )
    if not res:
        return None
    page_title, page_url = "", ""
    data = res.get("json")
    # deki returns a 'pages'/'results' structure; be defensive about shape.
    if isinstance(data, dict):
        results = data.get("results") or data.get("page") or {}
        if isinstance(results, list) and results:
            results = results[0]
        if isinstance(results, dict):
            page_title = (results.get("title") or "")
            uri = results.get("uri.ui") or results.get("path") or ""
            if isinstance(page_title, dict):
                page_title = page_title.get("#text", "")
            page_url = uri if isinstance(uri, str) else ""
    # Require a REAL resolved page URL. A bare ``?q=`` search-results link is not
    # evidence the equation is on the page, so we no longer fabricate one.
    if not (isinstance(page_url, str)
            and page_url.startswith("https://phys.libretexts.org/")
            and "@api" not in page_url and "?q=" not in page_url):
        return None
    # Fetch the page xhtml: it is the on-topic evidence text + judge context.
    enc = urllib.parse.quote(page_url.split("libretexts.org/", 1)[-1], safe="")
    contents_url = f"https://phys.libretexts.org/@api/deki/pages/=={enc}/contents?format=xhtml"
    page = http_get(contents_url, user_agent=user_agent, sleep_ms=sleep_ms)
    page_text = page.get("text", "") if page else ""
    # No fetched body and a title that does not match -> no evidence -> fall through.
    if not (page_is_on_topic(page_text, eq) or page_is_on_topic(page_title, eq)):
        return None
    # The resolved page title is the natural section locator on LibreTexts; surface
    # it as ``section`` (and ``page`` -- the section title is the citable locator).
    biblio: dict[str, str] = {}
    if page_title:
        biblio["section"] = page_title
        biblio["page"] = page_title
    src = _source_descriptor(
        "libretexts",
        title=page_title or f"LibreTexts Physics: {terms}",
        url=page_url, author="LibreTexts", extra=biblio,
    )
    extract = clean_text_snippet(f"{page_title}. {page_text}")
    return Candidate("libretexts", extract, [src][:max_sources])


# ---------------------------------------------------------------------------
# Source: NIST/CODATA constants -- numeric-constant confirmation lane only
# ---------------------------------------------------------------------------


def fetch_nist(eq: dict, *, user_agent: str, sleep_ms: int,
               max_sources: int) -> Candidate | None:
    """Cite the NIST/CODATA table when the formula references a fundamental constant.

    Never confirms the *form* of the formula -- only that a CODATA constant token
    is present, attaching the NIST constants table as a (Public Domain) source.
    """
    formula = eq.get("formula") or ""
    toks = symbol_tokens(python_formula_to_bare(formula))
    present = sorted(toks & NIST_CONSTANT_TOKENS)
    if not present:
        return None
    res = http_get(NIST_CONSTANTS_URL, user_agent=user_agent, sleep_ms=sleep_ms)
    if not res or not res.get("text"):
        return None
    # Evidence discipline: only report constants whose CODATA name is ACTUALLY in
    # the fetched table.
    table_low = res["text"].lower()
    confirmed = [
        tok for tok in present
        if any(name in table_low for name in NIST_TOKEN_TABLE_NAMES.get(tok, ()))
    ]
    if not confirmed:
        return None  # token in formula but not located in the table -> fall through
    src = _source_descriptor(
        "nist",
        title="CODATA Recommended Values of the Fundamental Physical Constants",
        url=NIST_CONSTANTS_URL, author="NIST",
    )
    extract = f"Fundamental constants present in formula: {', '.join(confirmed)}."
    return Candidate("nist", extract, [src][:max_sources])


SOURCE_FETCHERS = {
    "openstax": fetch_openstax,
    "libretexts": fetch_libretexts,
    "wikipedia": fetch_wikipedia,
    "nist": fetch_nist,
}


# ---------------------------------------------------------------------------
# Approval judge (LLM)
# ---------------------------------------------------------------------------


def _anthropic_first_text(data: dict) -> str | None:
    """Return the first ``type=="text"`` block's text from a Messages response.

    Robust to thinking / tool_use blocks preceding the answer (extended-thinking
    models put a ``thinking`` block at ``content[0]``, so blind ``content[0].text``
    would KeyError and the judge would wrongly fall to "uncertain"). Returns None
    when no text block is present.
    """
    if not isinstance(data, dict):
        return None
    content = data.get("content")
    if not isinstance(content, list):
        return None
    for block in content:
        if isinstance(block, dict) and block.get("type") == "text":
            txt = block.get("text")
            if isinstance(txt, str) and txt.strip():
                return txt
    # Fallback: some shapes omit a "type" but still carry "text".
    for block in content:
        if isinstance(block, dict) and isinstance(block.get("text"), str):
            return block["text"]
    return None


def _norm_verdict(value) -> str:
    """Map a model's confirmation value to one of {"yes","no","uncertain"}."""
    if isinstance(value, bool):
        return "yes" if value else "no"
    s = str(value or "").strip().lower()
    if s in ("yes", "true", "confirmed", "correct", "y"):
        return "yes"
    if s in ("no", "false", "incorrect", "wrong", "contradicted", "n"):
        return "no"
    return "uncertain"


def _norm_source_appropriate(value) -> str:
    """Map the model's source_appropriate value to {"yes","no"} (binary).

    Unlike the formula verdict there is no "uncertain" bucket: a source we cannot
    affirmatively confirm as on-topic is treated as inappropriate ("no") so we
    never keep an unvalidated citation on a record.
    """
    if isinstance(value, bool):
        return "yes" if value else "no"
    s = str(value or "").strip().lower()
    if s in ("yes", "true", "appropriate", "on-topic", "on topic", "relevant", "y"):
        return "yes"
    return "no"


def judge_anthropic(eq: dict, candidate: Candidate | None, *,
                    api_key: str) -> tuple[str, str | None, str]:
    """SPLIT LLM judge over the equation and (optionally) its cited source.

    Returns ``(formula_correct, source_appropriate, note)`` where:
      * ``formula_correct`` in {"yes","no","uncertain"}: is the equation a correct,
        standard physics formula? Judged from the equation ALONE, independent of
        any source. "uncertain" ONLY when the IR formula is opaque/un-checkable.
      * ``source_appropriate`` in {"yes","no"} when a candidate source exists, else
        ``None`` (formula-only judging for source-less / "ungrounded" records):
        does THAT specific source genuinely cover THIS equation, not a namesake /
        biography / disambiguation / generic page?
      * ``note``: the judge's own short one-line justification (NOT a source
        quote), <=160 chars; for an incorrect formula it says WHY.
    Any API / parse error degrades to ``("uncertain", <src or None>, "<reason>")``
    -- never raises. The caller is responsible for the key-absent fallback; this
    assumes *api_key* is non-empty.
    """
    has_source = bool(candidate is not None and candidate.sources)
    if requests is None:
        return "uncertain", ("no" if has_source else None), "requests unavailable"

    primary = ((candidate.sources[0] if (candidate and candidate.sources) else {}) or {})
    src_title = primary.get("title", "")
    src_url = primary.get("url", "")
    doc_lead = _docstring_lead(eq, max_len=320)
    extract = ((candidate.extract if candidate else "") or "")[:1200]

    system = (
        "You are a physics reference checker. Decide TWO INDEPENDENT things; do NOT "
        "let one influence the other:\n"
        "(1) formula_correct: is the EQUATION a correct, STANDARD physics formula "
        "(allowing standard symbol and unit conventions)? Judge from the equation "
        "ITSELF (name, formula, what it computes, domain, result unit) using your "
        "physics knowledge -- IGNORE whether any source was found. Use \"uncertain\" "
        "ONLY when the formula as written is opaque / un-checkable (e.g. the "
        "right-hand side is just a passthrough token like val, g, or float(g) with "
        "no actual expression to verify). A standard formula written in standard "
        "form is \"yes\" even if no source is provided.\n"
        "(2) source_appropriate: ONLY if a cited source is given below, does THAT "
        "specific source genuinely cover THIS equation (the right on-topic "
        "article/book)? Answer \"no\" if the source is a namesake/biography of a "
        "person, a disambiguation page, an unrelated topic that merely shares a "
        "word (e.g. an economics 'Lorenz curve' for a physics 'Lorenz number'), or "
        "a generic page that does not actually treat this equation. If NO source is "
        "given, omit this field.\n"
        "Reply ONLY with strict JSON, no prose around it:\n"
        '{"formula_correct": "yes"|"no"|"uncertain", "source_appropriate": '
        '"yes"|"no", "approval_note": "<your own one-line justification, <=160 '
        "chars, NOT a quote from the source; if formula_correct is no, say WHY it "
        "is wrong>\"}.\n"
        "Do not use any tools."
    )
    user = (
        f"Equation name: {eq.get('human_name') or eq.get('func_name')}\n"
        f"Function id: {eq.get('func_name', '')}\n"
        f"Formula (Python RHS): {eq.get('formula', '')}\n"
        f"Result unit: {eq.get('return_unit', '')}\n"
        f"Domain / sub-domain: {(eq.get('domain') or '')} / {(eq.get('sub_domain') or '')}\n"
        + (f"What it computes: {doc_lead}\n" if doc_lead else "")
        + (
            (
                "\nCited source (judge source_appropriate against THIS):\n"
                f"  title: {src_title}\n"
                f"  url: {src_url}\n"
                + (f"  extract: {extract}\n" if extract else "")
                + "\nIs the EQUATION a correct standard physics formula, and does "
                "the cited source genuinely cover THIS equation?"
            )
            if has_source else
            (
                "\n(No source was found for this equation.)\n"
                "\nIs the EQUATION a correct standard physics formula? "
                "(Judge from the equation alone; omit source_appropriate.)"
            )
        )
    )
    try:
        resp = requests.post(
            ANTHROPIC_URL,
            headers={
                "x-api-key": api_key,
                "anthropic-version": ANTHROPIC_VERSION,
                "content-type": "application/json",
            },
            json={
                "model": ANTHROPIC_MODEL,
                "max_tokens": 400,
                # NOTE: ``temperature`` is intentionally OMITTED. The pinned model
                # (claude-opus-4-8) rejects an explicit ``temperature`` field with
                # a 400 ("temperature is deprecated for this model"); that 400 was
                # the prior pilot's "uncertain for everything" bug. The model's
                # default sampling is deterministic enough for this verification
                # task (single strict-JSON verdict), so omitting it = temperature 0
                # in effect while keeping the request valid.
                "system": system,
                "messages": [{"role": "user", "content": user}],
            },
            timeout=HTTP_TIMEOUT,
        )
        data = resp.json()
    except Exception as exc:  # noqa: BLE001
        _log(f"anthropic judge failed ({type(exc).__name__}); -> uncertain")
        return "uncertain", ("no" if has_source else None), f"judge error: {type(exc).__name__}"
    src_default = "no" if has_source else None
    if not isinstance(data, dict):
        _log("anthropic judge: non-dict response; -> uncertain")
        return "uncertain", src_default, "judge returned non-dict"
    if "error" in data:
        err = data.get("error")
        msg = err.get("message") if isinstance(err, dict) else err
        _log(f"anthropic judge API error: {msg}; -> uncertain")
        return "uncertain", src_default, f"API error: {str(msg)[:120]}"
    text = _anthropic_first_text(data)
    if not text:
        _log(f"anthropic judge: no text block (stop_reason="
             f"{data.get('stop_reason')}); -> uncertain")
        return "uncertain", src_default, "judge returned no text"
    parsed = _loads_first_json(text)
    if not parsed:
        # No JSON object -> last-ditch keyword scan so a bare "yes"/"no" still lands
        # the FORMULA verdict; source_appropriate cannot be recovered -> "no" if a
        # source exists (don't keep an unvalidated citation), else None.
        _log("anthropic judge: response not strict JSON; keyword fallback")
        return _norm_verdict(text), src_default, clean_text_snippet(text, max_len=160)
    # Tolerate both the new key and the legacy single key on input.
    formula = _norm_verdict(parsed.get("formula_correct",
                                       parsed.get("formula_confirmed")))
    if has_source:
        sa = _norm_source_appropriate(parsed.get("source_appropriate"))
    else:
        sa = None  # no source to judge
    note = str(parsed.get("approval_note") or "").strip()
    note = _WS_RE.sub(" ", note)[:160]
    if not note:
        note = f"formula {formula}" + (f"; source {sa}" if sa else "")
    return formula, sa, note


def _loads_first_json(text: str) -> dict | None:
    """Extract the first balanced {...} JSON object from *text* (LLM output)."""
    depth = 0
    start = -1
    in_str = False
    esc = False
    for i, ch in enumerate(text or ""):
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if in_str:
            continue
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                try:
                    return json.loads(text[start:i + 1])
                except json.JSONDecodeError:
                    return None
    return None


# ---------------------------------------------------------------------------
# Per-equation grounding
# ---------------------------------------------------------------------------

def _unjudged_record(func_name: str, note: str, sources: list | None = None) -> dict:
    """A record with no LLM verdict (no key / --judge none / source-less + no judge).

    grounding_status="uncertain", formula_confirmed=null. ``sources`` is kept
    as-is (un-vetted) -- a key-free run does not vet citations, so it neither
    confirms nor drops them.
    """
    return {
        "func_name": func_name,
        "formula_confirmed": None,
        "approval_note": note,
        "grounding_status": "uncertain",
        "sources": list(sources or []),
    }


def _build_record(func_name: str, formula: str, source_appropriate: str | None,
                  note: str, candidate_sources: list) -> dict:
    """Assemble a NEW-schema record from a SPLIT judge result.

    Applies the core rule: keep ``candidate_sources`` ONLY when
    ``source_appropriate == "yes"``; otherwise DROP them (``sources: []``) so we
    never cite a wrong source for a correct equation. ``grounding_status`` is
    derived from the FORMULA verdict alone (correct / incorrect / uncertain).
    """
    keep_sources = list(candidate_sources or []) if source_appropriate == "yes" else []
    return {
        "func_name": func_name,
        "formula_confirmed": formula,                       # "yes"|"no"|"uncertain"
        "approval_note": note,                              # judge's one-line note
        "grounding_status": _FORMULA_TO_STATUS.get(formula, "uncertain"),
        "sources": keep_sources,
    }


def ground_one(eq: dict, *, judge: str, api_key: str, user_agent: str,
               sleep_ms: int, max_sources: int) -> dict:
    """Walk the source priority chain for one equation, cite it, optionally judge.

    Returns a grounding record (NEW schema; see module docstring). Wrapped by the
    caller in a try/except so a single equation never aborts the run; this
    function is itself defensive and should not raise under normal operation.

    SPLIT semantics: the FORMULA verdict drives grounding_status; the source is
    kept only when the judge finds it appropriate, otherwise dropped. A correct
    equation with no good source is still grounding_status="correct", sources [].
    """
    func_name = eq.get("func_name", "")

    # 1) CITATION: walk the chain, take the FIRST on-topic source.
    chosen: Candidate | None = None
    for src in SOURCE_PRIORITY:
        fetcher = SOURCE_FETCHERS.get(src)
        if fetcher is None:
            continue
        try:
            cand = fetcher(eq, user_agent=user_agent, sleep_ms=sleep_ms,
                           max_sources=max_sources)
        except Exception as exc:  # noqa: BLE001 - one source failing != abort
            _log(f"source '{src}' raised for {func_name}: {type(exc).__name__}")
            cand = None
        if cand is None:
            continue
        chosen = cand
        break  # first on-topic source in priority order wins

    cand_sources = chosen.sources if chosen else []

    # 2) JUDGE: split formula-correctness from source-appropriateness.
    if judge == "anthropic":
        formula, source_ok, note = judge_anthropic(eq, chosen, api_key=api_key)
        return _build_record(func_name, formula, source_ok, note, cand_sources)

    # judge == "none" (or "auto" with no key): no verdict. Keep any found source.
    note = ("source cited; not judged (no LLM judge)" if cand_sources
            else "no source found; not judged (no LLM judge)")
    return _unjudged_record(func_name, note, cand_sources)


# ---------------------------------------------------------------------------
# Atomic, checkpoint-resumable output
# ---------------------------------------------------------------------------


def atomic_write_json(path: Path, obj: dict) -> None:
    """Write *obj* as pretty JSON via temp file + os.replace (atomic on same fs)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)  # atomic rename


def load_existing(path: Path) -> dict:
    """Load a prior grounding artifact for resume; tolerate absence / corruption."""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data.get("grounding", {}) if isinstance(data, dict) else {}


def build_summary(grounding: dict, *, domain_filter: str | None) -> dict:
    """Roll up per-equation records into the summary schema (NEW split counts).

    Reports correct / incorrect / uncertain, and -- because a correct equation may
    legitimately have NO source (the only candidate was off-topic and dropped) --
    how many "correct" have a good source vs none. Also tolerates any leftover
    LEGACY-status records (counted under ``legacy``) so the roll-up never crashes
    on a partially-migrated file.
    """
    total = len(grounding)
    correct = incorrect = uncertain = legacy = 0
    correct_with_source = correct_without_source = 0
    by_source: dict[str, int] = {}
    for rec in grounding.values():
        st = rec.get("grounding_status", "uncertain")
        srcs = rec.get("sources") or []
        if st == "correct":
            correct += 1
            if srcs:
                correct_with_source += 1
            else:
                correct_without_source += 1
        elif st == "incorrect":
            incorrect += 1
        elif st == "uncertain":
            uncertain += 1
        else:  # leftover legacy label (confirmed/contradicted/cited/ungrounded)
            legacy += 1
        if srcs:
            # Count ONLY the primary (first) source's priority-chain identity, so
            # the tally is a per-equation roll-up (sum(by_source) <= total).
            key = _source_key_from_license(srcs[0].get("license", ""))
            by_source[key] = by_source.get(key, 0) + 1
    grounded_with_sources = sum(1 for r in grounding.values() if r.get("sources"))
    coverage = round(100.0 * grounded_with_sources / total, 1) if total else 0.0
    summary = {
        "total_equations": total,
        "grounded": grounded_with_sources,
        "correct": correct,
        "incorrect": incorrect,
        "uncertain": uncertain,
        "correct_with_source": correct_with_source,
        "correct_without_source": correct_without_source,
        "coverage_pct": coverage,
        "by_source": by_source,
        "domain_filter": domain_filter,
    }
    if legacy:
        # Surface (but do not hide) any un-migrated records still in the old schema.
        summary["legacy_unmigrated"] = legacy
    return summary


_LICENSE_TO_SOURCE = {v: k for k, v in LICENSE_BY_SOURCE.items()}


def _source_key_from_license(lic: str) -> str:
    return _LICENSE_TO_SOURCE.get(lic, "other")


# ---------------------------------------------------------------------------
# --rejudge: LLM-only re-judge in place (NO retrieval), checkpoint-resumable
# ---------------------------------------------------------------------------

DEFAULT_REPORT = "data/graph/grounding_wrong_formulas.md"


def build_ir_index(ir: dict) -> dict[str, dict]:
    """Map IR equation id AND func_name -> the equation dict (for --rejudge lookup).

    The grounding file is keyed by IR id; we need the full equation back to feed
    the judge (formula / docstring / domain / unit). Falls back to func_name keys
    so records keyed either way resolve.
    """
    index: dict[str, dict] = {}
    for eq in (ir.get("equations") or []):
        eid = eq.get("id")
        fname = eq.get("func_name")
        if eid:
            index[eid] = eq
        if fname and fname not in index:
            index[fname] = eq
    return index


def _eq_for_record(eq_id: str, rec: dict, ir_index: dict[str, dict]) -> dict | None:
    """Resolve the IR equation for a grounding record (by id, then func_name)."""
    return ir_index.get(eq_id) or ir_index.get(rec.get("func_name") or "")


def _candidate_from_record(rec: dict) -> Candidate | None:
    """Rebuild a Candidate from a record's already-recorded sources (NO retrieval).

    The extract is not persisted, so the re-judge sees title+url only for the
    primary source (sufficient to decide source_appropriate -- a namesake /
    biography / off-topic title is recognizable from the title+url alone, which is
    exactly the failure mode we are correcting). Returns None when the record has
    no source (formula-only re-judge).
    """
    sources = rec.get("sources") or []
    if not sources:
        return None
    primary = sources[0] if isinstance(sources[0], dict) else {}
    extract_bits = [primary.get("title", ""), primary.get("url", "")]
    extract = clean_text_snippet(" - ".join(b for b in extract_bits if b), max_len=300)
    return Candidate("recorded", extract, list(sources))


def migrate_record(eq_id: str, rec: dict, ir_index: dict[str, dict], *,
                   judge: str, api_key: str) -> tuple[dict, bool]:
    """Re-judge ONE legacy record into the NEW schema (LLM only, NO retrieval).

    Returns ``(new_record, called_llm)``. Rules (see module docstring):
      * Already migrated (grounding_status in {correct,incorrect,uncertain}):
        returned unchanged, no LLM call.
      * Legacy "confirmed" (had a good primary source): fast-path migrate to
        grounding_status="correct" / formula_confirmed="yes", KEEP its sources --
        no LLM call.
      * Everything else (contradicted / cited / ungrounded / legacy uncertain):
        re-judge with the SPLIT judge, reusing the record's recorded sources to
        evaluate source_appropriate. A correct formula with an off-topic recorded
        source -> "correct" with sources dropped. Source-less ("ungrounded")
        records are judged formula-only and keep sources [].
      * If no LLM judge is available, leave the record in grounding_status=
        "uncertain" (sources kept as-is) rather than guess.
    """
    func_name = rec.get("func_name", "")
    status = rec.get("grounding_status")

    # Already in the new schema -> nothing to do (resume skip).
    if status in MIGRATED_STATUSES:
        return rec, False

    # Legacy "confirmed": judge already approved both formula and source -> correct,
    # keep sources, no LLM call needed.
    if status == "confirmed":
        note = rec.get("approval_note") or "migrated: previously confirmed"
        return ({
            "func_name": func_name,
            "formula_confirmed": "yes",
            "approval_note": note,
            "grounding_status": "correct",
            "sources": list(rec.get("sources") or []),
        }, False)

    # No LLM available -> cannot re-judge; demote to schema-valid "uncertain"
    # (keep recorded sources un-vetted) so the record migrates without a guess.
    if judge != "anthropic" or not api_key:
        return (_unjudged_record(
            func_name,
            "migrated without judge (no LLM); formula not verified",
            rec.get("sources"),
        ), False)

    # Re-judge with the split judge. Reuse recorded sources (NO retrieval).
    eq = _eq_for_record(eq_id, rec, ir_index)
    if eq is None:
        # Cannot resolve the IR equation -> nothing to judge formula from.
        return (_unjudged_record(
            func_name,
            "migrated: IR equation not found for re-judge",
            rec.get("sources"),
        ), False)
    candidate = _candidate_from_record(rec)
    formula, source_ok, note = judge_anthropic(eq, candidate, api_key=api_key)
    return _build_record(func_name, formula, source_ok, note,
                         (candidate.sources if candidate else [])), True


def run_rejudge(args: argparse.Namespace, *, judge: str, api_key: str) -> int:
    """--rejudge: LLM-only RE-JUDGE in place of an existing output (NO retrieval).

    Reads the existing --output, re-judges every record not already migrated to
    the new schema (reusing recorded sources for source_appropriate), writes back
    atomically after EVERY record (checkpoint-resumable: migrated records are
    skipped on restart), then rewrites the summary (and report if requested).
    """
    output_path = Path(args.output)
    summary_path = Path(args.summary)
    grounding = load_existing(output_path)
    if not grounding:
        _log(f"FATAL: --rejudge needs an existing --output to read: {output_path}")
        return 2

    # IR is needed to recover each equation's formula/docstring for the judge.
    ir_path = Path(args.ir)
    ir_index: dict[str, dict] = {}
    if ir_path.exists():
        try:
            ir_index = build_ir_index(json.loads(ir_path.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError) as exc:
            _log(f"WARNING: cannot read IR for --rejudge ({type(exc).__name__}); "
                 "records whose formula needs the IR will migrate to 'uncertain'")
    else:
        _log(f"WARNING: IR not found ({ir_path}); records needing the IR formula "
             "will migrate to 'uncertain'")

    domain_filter = args.domain.strip() or None

    already = sum(1 for r in grounding.values()
                  if r.get("grounding_status") in MIGRATED_STATUSES)
    if already:
        _log(f"resume: {already} records already in new schema (will skip)")

    # Preserve meta if present; refresh the judge stamp.
    meta = {
        "created": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "domain_filter": domain_filter,
        "ir_source": str(ir_path).replace("\\", "/"),
        "judge": judge,
        "mode": "rejudge",
        "source_priority": SOURCE_PRIORITY,
    }

    def flush() -> None:
        atomic_write_json(output_path, {"meta": meta, "grounding": grounding})

    items = list(grounding.items())
    total = len(items)
    rejudged = migrated_fast = skipped = 0
    for i, (eq_id, rec) in enumerate(items, 1):
        if rec.get("grounding_status") in MIGRATED_STATUSES:
            skipped += 1
            continue
        try:
            new_rec, called = migrate_record(eq_id, rec, ir_index,
                                              judge=judge, api_key=api_key)
        except Exception as exc:  # noqa: BLE001 - one record never aborts the run
            _log(f"ERROR re-judging {eq_id} ({type(exc).__name__}): {exc}")
            new_rec, called = _unjudged_record(
                rec.get("func_name", ""),
                f"re-judge raised: {type(exc).__name__}", rec.get("sources")), False
        grounding[eq_id] = new_rec
        if called:
            rejudged += 1
        else:
            migrated_fast += 1
        flush()  # atomic checkpoint after EVERY record
        if (rejudged + migrated_fast) % 25 == 0:
            _log(f"progress: {i}/{total} (rejudged={rejudged}, "
                 f"fast={migrated_fast}, skipped={skipped})")

    flush()
    summary = build_summary(grounding, domain_filter=domain_filter)
    atomic_write_json(summary_path, summary)
    _log(f"rejudge done: total={summary['total_equations']} "
         f"correct={summary['correct']} incorrect={summary['incorrect']} "
         f"uncertain={summary['uncertain']} "
         f"(correct_with_source={summary['correct_with_source']}, "
         f"correct_without_source={summary['correct_without_source']}); "
         f"llm_rejudged={rejudged}, fast_migrated={migrated_fast}, "
         f"already={skipped}")
    _log(f"wrote {output_path} and {summary_path}")

    if args.report:
        n = write_wrong_formula_report(grounding, ir_index, Path(args.report))
        _log(f"wrote {args.report} ({n} wrong-formula equations)")
    return 0


# ---------------------------------------------------------------------------
# --report: Markdown listing of equations whose FORMULA is actually wrong
# ---------------------------------------------------------------------------


def write_wrong_formula_report(grounding: dict, ir_index: dict[str, dict],
                               path: Path) -> int:
    """Write a Markdown report of every equation with formula_confirmed=="no".

    For each wrong equation: func_name, domain, the formula, and the approval_note
    (why it is wrong). Returns the count. ``ir_index`` (may be empty) is used to
    recover domain/formula when a record does not already carry them.
    """
    rows: list[tuple[str, str, str, str]] = []
    for eq_id, rec in grounding.items():
        if rec.get("formula_confirmed") != "no":
            continue
        func_name = rec.get("func_name") or eq_id
        eq = ir_index.get(eq_id) or ir_index.get(func_name) or {}
        domain = (eq.get("domain") or rec.get("domain") or "").strip()
        formula = (eq.get("formula") or rec.get("formula") or "").strip()
        note = (rec.get("approval_note") or "").strip()
        rows.append((func_name, domain, formula, note))
    rows.sort(key=lambda r: (r[1].lower(), r[0].lower()))  # domain, then func_name

    lines: list[str] = []
    lines.append("# Wrong-formula equations (grounding re-judge)")
    lines.append("")
    lines.append(f"Generated: {_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    lines.append("")
    lines.append(f"**Equations whose FORMULA is judged incorrect "
                 f"(formula_confirmed == \"no\"): {len(rows)}**")
    lines.append("")
    if not rows:
        lines.append("_None: no equation was judged formula-incorrect._")
    else:
        lines.append("| # | func_name | domain | formula | why it is wrong |")
        lines.append("| - | --------- | ------ | ------- | --------------- |")
        for n, (func_name, domain, formula, note) in enumerate(rows, 1):
            # Escape pipes/newlines so the Markdown table stays well-formed.
            def _cell(s: str) -> str:
                return _WS_RE.sub(" ", (s or "")).replace("|", "\\|").strip() or "—"
            lines.append(f"| {n} | `{func_name}` | {_cell(domain)} | "
                         f"`{_cell(formula)}` | {_cell(note)} |")
        lines.append("")
        # Also a detailed block per equation (full formula/note, no table clipping).
        lines.append("## Details")
        lines.append("")
        for n, (func_name, domain, formula, note) in enumerate(rows, 1):
            lines.append(f"### {n}. `{func_name}`")
            lines.append(f"- **domain:** {domain or '—'}")
            lines.append(f"- **formula:** `{formula or '—'}`")
            lines.append(f"- **why wrong:** {note or '—'}")
            lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return len(rows)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        prog="ground_equations_physics.py",
        description="Cite an authoritative source for each physics IR equation "
                    "(OpenStax -> LibreTexts -> Wikipedia -> NIST) and optionally "
                    "APPROVE its correctness with an LLM judge. Checkpoint-"
                    "resumable, license-tagged, HTTP disk-cached.",
    )
    ap.add_argument("--ir", default=DEFAULT_IR,
                    help=f"input IR JSON (default: {DEFAULT_IR})")
    ap.add_argument("--output", default=DEFAULT_OUTPUT,
                    help=f"grounding overlay JSON (default: {DEFAULT_OUTPUT})")
    ap.add_argument("--summary", default=DEFAULT_SUMMARY,
                    help=f"summary roll-up JSON (default: {DEFAULT_SUMMARY})")
    ap.add_argument("--domain", default="",
                    help="ground only equations whose primary domain == STR "
                         "(SAMPLE mode); omit/empty = all domains")
    ap.add_argument("--checkpoint", default="",
                    help="resume file (default: --output). Equations already "
                         "cited/judged are skipped on restart")
    ap.add_argument("--rejudge", action="store_true",
                    help="RE-JUDGE mode: LLM-only, NO retrieval. Read the existing "
                         "--output and re-judge in place (reuse each record's "
                         "recorded sources to score source_appropriate). Old "
                         "'confirmed' records fast-migrate to 'correct' with no "
                         "LLM call; checkpoint-resumable (records already in the "
                         "new schema are skipped). Writes --output, --summary, and "
                         "--report (if given).")
    ap.add_argument("--report", nargs="?", const=DEFAULT_REPORT, default="",
                    help="write a Markdown report of equations whose FORMULA is "
                         "wrong (formula_confirmed=='no') to PATH "
                         f"(default if flag given without value: {DEFAULT_REPORT}). "
                         "Works standalone (scan existing --output) or alongside "
                         "--rejudge.")
    ap.add_argument("--limit", type=int, default=0,
                    help="cap number of equations processed (debug; 0 = all)")
    ap.add_argument("--max-sources", type=int, default=DEFAULT_MAX_SOURCES,
                    help=f"max sources attached per equation (default: {DEFAULT_MAX_SOURCES})")
    ap.add_argument("--judge", choices=["auto", "anthropic", "none"], default="auto",
                    help="approval judge: 'auto' (DEFAULT -> anthropic if "
                         "ANTHROPIC_API_KEY is set, else cite-only), 'anthropic' "
                         "(LLM approval; falls back to cite-only if key absent), "
                         "'none' (cite sources only, no verdict)")
    ap.add_argument("--user-agent", default=DEFAULT_USER_AGENT,
                    help="HTTP User-Agent (be a good API citizen)")
    ap.add_argument("--sleep-ms", type=int, default=DEFAULT_SLEEP_MS,
                    help=f"politeness throttle between live HTTP calls in ms "
                         f"(default: {DEFAULT_SLEEP_MS}; cache hits do not sleep)")
    return ap.parse_args(argv)


def resolve_judge(requested: str, api_key: str) -> str:
    """Resolve the 'auto' judge: anthropic iff key present, else 'none' (cite-only)."""
    if requested == "auto":
        return "anthropic" if api_key else "none"
    if requested == "anthropic" and not api_key:
        _log("WARNING: --judge anthropic but ANTHROPIC_API_KEY is unset; "
             "falling back to cite-only (grounding_status='uncertain', unjudged)")
        return "none"
    return requested


def run_report_only(args: argparse.Namespace) -> int:
    """--report WITHOUT --rejudge: scan the existing --output and write the report.

    No retrieval, no LLM. Also refreshes the summary roll-up. Uses the IR (when
    present) only to recover domain/formula for the report rows.
    """
    output_path = Path(args.output)
    grounding = load_existing(output_path)
    if not grounding:
        _log(f"FATAL: --report needs an existing --output to scan: {output_path}")
        return 2
    ir_path = Path(args.ir)
    ir_index: dict[str, dict] = {}
    if ir_path.exists():
        try:
            ir_index = build_ir_index(json.loads(ir_path.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            pass
    summary = build_summary(grounding, domain_filter=(args.domain.strip() or None))
    atomic_write_json(Path(args.summary), summary)
    n = write_wrong_formula_report(grounding, ir_index, Path(args.report))
    _log(f"report: {n} wrong-formula equations; wrote {args.report} and {args.summary}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if requests is None:
        _log("FATAL: the 'requests' package is required (pip install requests)")
        return 2

    api_key = os.environ.get("ANTHROPIC_API_KEY", "")

    # --rejudge: LLM-only re-judge in place (no retrieval). Handles its own IO.
    if args.rejudge:
        judge = resolve_judge(args.judge, api_key)
        _log(f"--rejudge: judge resolved to '{judge}'"
             + ("" if judge != "anthropic" else f" (model {ANTHROPIC_MODEL})"))
        return run_rejudge(args, judge=judge, api_key=api_key)

    # --report WITHOUT --rejudge: scan existing output, no retrieval / no LLM.
    if args.report:
        return run_report_only(args)

    ir_path = Path(args.ir)
    if not ir_path.exists():
        _log(f"FATAL: IR not found: {ir_path}")
        return 2
    try:
        ir = json.loads(ir_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        _log(f"FATAL: cannot read IR ({type(exc).__name__}): {ir_path}")
        return 2

    equations = ir.get("equations", [])
    domain_filter = args.domain.strip() or None
    if domain_filter:
        equations = [e for e in equations
                     if (e.get("domain") or "").split(",")[0].strip() == domain_filter]
        _log(f"domain filter '{domain_filter}': {len(equations)} equations")
    if args.limit and args.limit > 0:
        equations = equations[: args.limit]

    judge = resolve_judge(args.judge, api_key)
    _log(f"judge resolved to '{judge}'"
         + ("" if judge != "anthropic" else f" (model {ANTHROPIC_MODEL})"))

    output_path = Path(args.output)
    summary_path = Path(args.summary)
    checkpoint_path = Path(args.checkpoint) if args.checkpoint else output_path

    # Resume: load prior grounding; skip ids already cited/judged.
    grounding: dict = load_existing(checkpoint_path)
    resumed = sum(1 for r in grounding.values()
                  if r.get("grounding_status") in RESUME_STATUSES)
    if resumed:
        _log(f"resume: {resumed} equations already cited/judged (will skip)")

    meta = {
        "created": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "domain_filter": domain_filter,
        "ir_source": str(ir_path).replace("\\", "/"),
        "judge": judge,
        "source_priority": SOURCE_PRIORITY,
    }

    def flush() -> None:
        atomic_write_json(output_path, {"meta": meta, "grounding": grounding})

    processed = skipped = 0
    total = len(equations)
    for i, eq in enumerate(equations, 1):
        eq_id = eq.get("id") or eq.get("func_name") or f"eq_{i}"
        existing = grounding.get(eq_id)
        if existing and existing.get("grounding_status") in RESUME_STATUSES:
            skipped += 1
            continue
        try:
            rec = ground_one(
                eq, judge=judge, api_key=api_key, user_agent=args.user_agent,
                sleep_ms=args.sleep_ms, max_sources=max(1, args.max_sources),
            )
        except Exception as exc:  # noqa: BLE001 - bulletproof: one eq never aborts run
            _log(f"ERROR grounding {eq_id} ({type(exc).__name__}): {exc}")
            rec = _unjudged_record(eq.get("func_name", ""),
                                   f"grounding raised: {type(exc).__name__}")
        grounding[eq_id] = rec
        processed += 1
        # Atomic checkpoint after EVERY equation (resumable mid-domain).
        flush()
        if processed % 25 == 0:
            _log(f"progress: {i}/{total} (processed={processed}, skipped={skipped})")

    flush()
    summary = build_summary(grounding, domain_filter=domain_filter)
    atomic_write_json(summary_path, summary)

    _log(f"done: total={summary['total_equations']} correct={summary['correct']} "
         f"incorrect={summary['incorrect']} uncertain={summary['uncertain']} "
         f"(correct_with_source={summary['correct_with_source']}, "
         f"correct_without_source={summary['correct_without_source']}) "
         f"coverage={summary['coverage_pct']}%")
    _log(f"wrote {output_path} and {summary_path}")
    # NOTE: --report without --rejudge is handled as a standalone scan earlier in
    # main() (run_report_only); the retrieval path never reaches here with a report
    # request, so no report is emitted from this branch.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
