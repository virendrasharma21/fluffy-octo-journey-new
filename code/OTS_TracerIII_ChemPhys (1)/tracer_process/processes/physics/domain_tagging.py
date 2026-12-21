"""Domain tagging for the physics pipelines -- corpus lookup + canonical taxonomy remap.

MOVED VERBATIM out of ``pipeline_alibaba_physics.py`` so BOTH drivers can use it: the alibaba
driver (which always had it) and ``general_case/pipeline_physics_general.py`` (which shipped every
case untagged, so the corpus was not sliceable by physics area). Importing the alibaba driver just
to reach these functions is not an option -- it runs a module-level path/DKG bootstrap and pulls in
the whole orchestration stack.

The module sits in the SAME directory as the driver it came from, so ``_THIS.parents[3]`` still
resolves to the repo root and the ``alibaba_physics`` import below works unchanged.

Switch: ``_canonical_enabled()`` reads ``ALIBABA_DOMAIN_CANONICAL`` (env wins), else the
``ENABLE_ALIBABA_DOMAIN_CANONICAL`` constant here. The general driver exports that env var from
``domain_tagging.canonical_remap`` in its config -- but only when it is not already set, so an
operator's shell export always wins.

NOTHING IN THIS MODULE MAY RAISE INTO A CALLER. Tagging is a slice field, not part of the
ground-truth or scoring contract: a failure must log and leave the case written.
"""
from __future__ import annotations

from pathlib import Path
import contextlib
import json
import os
import re
import sys
import tempfile

import pandas as pd

_THIS = Path(__file__).resolve()
_REPO_ROOT = _THIS.parents[3]
for _path_entry in (str(_REPO_ROOT), str(_REPO_ROOT / "python"), str(_THIS.parent)):
    if _path_entry not in sys.path:
        sys.path.insert(0, _path_entry)

from alibaba_physics.domain_lookup import lookup as _corpus_domains
from alibaba_physics.domain_lookup import (   # ONE level table, shared with the creating writer
    _DOMAIN_LEVEL,          # noqa: F401  (re-exported: external callers grade off this)
    _LEVEL_GRAD,            # noqa: F401
    _LEVEL_PHD,             # noqa: F401
    _edc_level_enabled,
    graduate_level_for,
)
from alibaba_physics.template_export import UnifiedStoreCorrupt

# Module default; the ALIBABA_DOMAIN_CANONICAL env var overrides it (see _canonical_enabled).
ENABLE_ALIBABA_DOMAIN_CANONICAL = True


# --------------------------------------------------------------------------- #
# Canonical Alibaba taxonomy remap (alibaba_domains/physics_domains.xlsx).
#
# Alibaba wants the SUBDOMAIN + TERTIARY DOMAIN drawn from their canonical taxonomy
# spreadsheet (Domain -> Subdomain -> Tertiary Domain). After the raw (corpus domain,
# corpus subdomain) pair is computed for a seed equation (alibaba_physics.domain_lookup),
# an LLM (Opus 4.8 -- physics trusts only Opus) -- given the raw subdomain AND the case's
# prompt.md (the corpus subdomain alone is too coarse to separate the tertiaries) -- picks the
# CLOSEST-in-meaning canonical TERTIARY domain from the sheet; the SUBDOMAIN is then that
# tertiary's parent (1-1 on the current sheet; if a future sheet shares a tertiary across
# subdomains, the parent nearest the raw subdomain is chosen). The mapping is computed PER CASE
# (each case carries its own prompt) -- there is NO result cache, so two cases that share a raw
# pair may map to different tertiaries when their problems differ.
#
# FALLBACK CHAIN (the LLM is NEVER load-bearing): if the LLM fails for ANY reason -- no
# ANTHROPIC_API_KEY, import error, call error, unparseable/empty reply, or a choice outside
# the taxonomy -- a deterministic token-overlap match (_fuzzy_best_tertiary) is used instead;
# if THAT finds no confident match the raw pair is kept unchanged. So the remap can never
# raise and never blocks case output. It runs OUTSIDE the stumped_v3 file lock (the caller
# pre-resolves before locking, since the LLM call must not run while the lock is held).
# --------------------------------------------------------------------------- #

_CANON_XLSX = _THIS.parent / "alibaba_domains" / "physics_domains.xlsx"
_CANON_TAXO: dict | None = None              # parsed sheet: tert_to_subs / tertiaries / hierarchy_text (lazy)
_DOMAIN_KEYS = ("domain", "subdomain", "tertiary_domain", "graduate_level")


# --- graduate_level (EDC level) -------------------------------------------------------------
# `_DOMAIN_LEVEL`, `graduate_level_for` and `_edc_level_enabled` MOVED to
# alibaba_physics.domain_lookup (imported above and re-exported from here, so every existing
# `from ...domain_tagging import graduate_level_for` keeps working). They live there because that
# is where a case's RAW corpus domain is produced: `domain_fields` now stamps `graduate_level` at
# RECORD CREATION alongside domain/subdomain/tertiary_domain.
#
# Why that matters: this module's annotate sweep used to be the key's ONLY writer, while the three
# sibling keys were written by the creating writer. Any record the sweep missed -- lost append race
# on stumped.json, a case dir created after the sweep listed the directory, a crash mid-sweep --
# therefore shipped fully tagged EXCEPT for the level, silently (observed: 150/151 in one batch).
# One table, two writers, first one at creation: the key can no longer go missing, and the sweep
# below now only ever overwrites a value that is already correct.


def graduate_level_for_dir(dir_path) -> str:
    """PHD / GRAD for a split case dir, from its seed function's **RAW corpus domain**.

    THE LEVEL MUST NEVER BE READ OFF THE REMAPPED SUBDOMAIN. ``_DOMAIN_LEVEL`` is keyed on the
    CORPUS domain vocabulary ("High Energy & Particle Physics", "General Relativity", ...), while
    ``canonical_remap`` rewrites `subdomain` into the CLIENT taxonomy's 16 names ("High Energy
    Physics", "Theoretical Physics", "Other Disciplines in Physics", ...). Those two vocabularies
    barely overlap, so levelling the remapped value silently defaults nearly everything to GRAD --
    a PHD-scoped run would ship tagged GRAD. This resolves the level from the corpus pair the remap
    starts FROM, so the tag is identical whether canonical_remap is on or off.

    ``""`` when the dir has no resolvable seed function (caller then falls back)."""
    func = _func_name_for_dir(Path(dir_path))
    if not func:
        return ""
    raw_sub, _raw_tert = _corpus_domains(func)
    return graduate_level_for(raw_sub) if raw_sub else ""


def _canonical_enabled() -> bool:
    """True unless ALIBABA_DOMAIN_CANONICAL explicitly disables it (env wins; else the module
    ENABLE_ALIBABA_DOMAIN_CANONICAL constant). Works for the pipeline run AND direct imports."""
    v = os.environ.get("ALIBABA_DOMAIN_CANONICAL")
    if v is not None:
        return v.strip().lower() not in {"0", "false", "no", "off"}
    return ENABLE_ALIBABA_DOMAIN_CANONICAL


def _load_canonical_taxonomy() -> dict:
    """Parse physics_domains.xlsx (columns Domain, Subdomain, Tertiary Domain) once and build
    the lookup structures (cached). Returns a taxonomy with empty ``tertiaries`` if the sheet
    cannot be read -- in which case the remap is a transparent no-op (raw pair kept)."""
    global _CANON_TAXO
    if _CANON_TAXO is None:
        tert_to_subs: dict[str, list[str]] = {}
        sub_to_terts: dict[str, list[str]] = {}
        subdomains: list[str] = []
        try:
            df = pd.read_excel(_CANON_XLSX).fillna("")
            for _, r in df.iterrows():
                sub = str(r.get("Subdomain", "")).strip()
                tert = str(r.get("Tertiary Domain", "")).strip()
                if sub and sub not in subdomains:
                    subdomains.append(sub)
                    sub_to_terts.setdefault(sub, [])
                if tert:
                    tert_to_subs.setdefault(tert, [])
                    if sub and sub not in tert_to_subs[tert]:
                        tert_to_subs[tert].append(sub)
                    if sub:
                        sub_to_terts.setdefault(sub, []).append(tert)
        except Exception:  # noqa: BLE001 - missing/locked/oddly-shaped sheet -> empty taxonomy
            pass
        lines: list[str] = []
        pick_lines: list[str] = []   # only subdomains that HAVE tertiaries (the selectable rows)
        for sub in subdomains:
            terts = sub_to_terts.get(sub, [])
            if terts:
                lines.append(f"- {sub}:")
                lines.extend(f"    - {t}" for t in terts)
                pick_lines.append(f"- {sub}:")
                pick_lines.extend(f"    - {t}" for t in terts)
            else:
                lines.append(f"- {sub}: (no tertiary domains)")
        _CANON_TAXO = {
            "tert_to_subs": tert_to_subs,
            "sub_to_terts": sub_to_terts,           # incl. catch-all subdomains -> [] (no tertiary)
            "tertiaries": list(tert_to_subs.keys()),
            "subdomains": subdomains,
            "hierarchy_text": "\n".join(lines),
            # Selectable taxonomy shown to the LLM: omits the 4 catch-all subdomains that have no
            # tertiary, so the model cannot answer with a bare subdomain name (e.g. "Computational
            # Physics") -- it must pick a real Tertiary Domain.
            "hierarchy_text_pickable": "\n".join(pick_lines),
        }
    return _CANON_TAXO


# Generic words present in most physics taxonomy names; dropped from overlap scoring so a match
# is driven by the distinctive terms ("Acoustics", "Quantum", ...), not by "Physics".
_CANON_STOPWORDS = frozenset({"physics", "physical", "other", "disciplines", "including",
                              "general", "domain", "domains", "etc", "formerly", "and"})


def _tokset(s: str) -> set[str]:
    """Content-word token set (lowercased, alnum, length > 2, taxonomy stopwords dropped)."""
    return {w for w in re.split(r"[^a-z0-9]+", (s or "").lower())
            if len(w) > 2 and w not in _CANON_STOPWORDS}


def _fuzzy_best_tertiary(raw_sub: str, raw_tert: str, taxo: dict, *, min_score: float = 0.5) -> str:
    """Deterministic closest canonical tertiary: a literal substring match (a canonical name
    contained in the raw tertiary) wins; otherwise token-Jaccard over content words. This is the
    no-LLM safety net; the LLM is the intended mapper.

    ``min_score`` gates the result: at the default 0.5 a weak match returns "" (so the caller can
    try harder); with ``min_score=0.0`` the single closest tertiary is ALWAYS returned (the output
    is then guaranteed to be a real taxonomy row, never the raw corpus pair)."""
    cands = taxo.get("tertiaries") or []
    if not cands:
        return ""
    q = _tokset(raw_tert) | _tokset(raw_sub)
    rt = (raw_tert or "").lower()
    best, best_score = cands[0], -1.0   # seed with a real candidate so a forced pick is never ""
    for t in cands:
        ts = _tokset(t)
        score = len(q & ts) / (len(q | ts) or 1)
        if t.lower() in rt:          # canonical name appears verbatim in the raw list -> confident
            score += 1.0
        if score > best_score:
            best, best_score = t, score
    return best if best_score >= min_score else ""


def _pick_subdomain_for_tertiary(tertiary: str, raw_sub: str, taxo: dict) -> str:
    """The canonical subdomain that owns ``tertiary``. 1-1 on the current sheet; if a tertiary
    name is shared across subdomains, pick the parent whose name is nearest the raw subdomain."""
    subs = (taxo.get("tert_to_subs") or {}).get(tertiary) or []
    if not subs:
        return ""
    if len(subs) == 1:
        return subs[0]
    q = _tokset(raw_sub)
    return max(subs, key=lambda s: len(q & _tokset(s)))


def _canon_exact(value: str, choices: list[str]) -> str:
    """Return the entry of *choices* equal to *value* (exact first, else case-insensitive), or ""."""
    v = (value or "").strip()
    if not v:
        return ""
    if v in choices:
        return v
    return {c.lower(): c for c in choices}.get(v.lower(), "")


def _llm_pick_row(raw_sub: str, raw_tert: str, taxo: dict, prompt_text: str) -> tuple[str, str]:
    """Ask Opus 4.8 to classify the case into ONE taxonomy ROW, TERTIARY-FIRST by ESSENCE, using
    the case's raw subdomain AND its prompt.md (the actual problem statement) as context.

    Step 1 (primary): pick the single Tertiary Domain -- from ALL tertiaries across every
    subdomain -- whose ESSENCE best describes the problem (not by shared words). Step 2: the
    subdomain is that tertiary's parent; only when a tertiary is listed under more than one
    subdomain does the LLM choose which parent best fits the problem's essence (1-1 on the current
    sheet, so this is usually automatic). Returns ``(subdomain, tertiary)`` copied verbatim from
    the sheet, or ``("", "")`` on any import/call/parse failure / unmappable answer -- the caller
    then falls back to the deterministic matcher."""
    tertiaries = taxo.get("tertiaries") or []
    tert_to_subs = taxo.get("tert_to_subs") or {}
    if not tertiaries:
        return "", ""
    try:
        from alibaba_physics.template_export import _call_opus
    except Exception:  # noqa: BLE001 - package not importable -> deterministic fallback
        return "", ""
    system = (
        "You classify a physics problem into a FIXED taxonomy of Tertiary Domains, each belonging "
        "to a Subdomain. You are given the taxonomy (the ONLY allowed answers), the equation's "
        "TRUSTED SOURCE TAGS (its DOMAIN and SUBDOMAIN from the curated physics library), and the "
        "PROBLEM STATEMENT.\n"
        "THE SOURCE TAGS ARE VITAL: the equation's DOMAIN + SUBDOMAIN come from a trusted, "
        "hand-curated library and AUTHORITATIVELY identify the physics field/system. Use them as "
        "the PRIMARY signal for the field in STEP 1, and the PROBLEM STATEMENT to confirm them and "
        "to choose the specific tertiary WITHIN that field. They are your sanity check -- do not "
        "drift to an unrelated field that contradicts them (e.g. SUBDOMAIN 'Molecular Dynamics' "
        "means the molecular field even if the problem looks like a generic numerical task).\n"
        "STEP 1 (primary -- choose the TERTIARY by ESSENCE): pick the SINGLE Tertiary Domain from "
        "the taxonomy whose ESSENCE best describes the physics of the problem -- the field, "
        "phenomenon, or system it is really about (anchored on the SOURCE TAGS). Consider tertiaries "
        "under EVERY subdomain and choose the closest in meaning.\n"
        "RULES:\n"
        "1. FIRST identify the physical SYSTEM/FIELD from the SOURCE TAGS (confirmed by the problem), "
        "then pick a tertiary UNDER THAT FIELD'S subdomain:\n"
        "     atoms / molecules / molecular dynamics / molecular modeling -> Atomic and Molecular Physics;\n"
        "     nuclei / nuclear reactions -> Nuclear Physics;\n"
        "     plasmas, incl. space, solar & fusion plasma, MHD -> Plasma Physics;\n"
        "     solids / materials / metals / semiconductors / polymers / soft matter -> Condensed Matter Physics;\n"
        "     light / lasers / photons / optical cavities -> Optics;\n"
        "     charges / capacitors / static & dynamic EM fields -> Electromagnetism;\n"
        "     heat / thermodynamic equilibrium / heat transfer -> Thermology;\n"
        "     sound / vibration -> Acoustics;   RF / antennas / transmission lines -> Radio Physics;\n"
        "     elementary particles / cosmology / detectors -> High Energy Physics.\n"
        "   Use the 'Theoretical Physics' subdomain ONLY for problems genuinely about ABSTRACT "
        "theory or a pure MATHEMATICAL method with NO specific physical system (e.g. a Laplace "
        "transform, a Heaviside step, relativity/field theory, generic quantum mechanics). A "
        "molecular-dynamics simulation is about MOLECULES -> Atomic and Molecular Physics, NOT "
        "generic 'Other Disciplines in Theoretical Physics'.\n"
        "2. WITHIN the chosen field, pick the MOST SPECIFIC tertiary that genuinely fits; use that "
        "field's own 'Other Disciplines in <field>' ONLY if no specific tertiary fits -- but STAY "
        "in the correct field's subdomain (never fall back to a different field's 'Other "
        "Disciplines', and never to generic 'Other Disciplines in Theoretical Physics' when a "
        "real physical field applies).\n"
        "3. Classify by the PHYSICS FIELD/phenomenon, NOT the mathematical operation: a solar-wind "
        "density ~1/r^2 is PLASMA physics not 'Mathematical Physics'; a coronal-loop cooling time "
        "is SOLAR/PLASMA physics not generic 'Thermodynamics'.\n"
        "4. Judge by ESSENCE, never by shared words: a 'molecular dynamics' CONSTRAINT ALGORITHM "
        "is NOT 'Molecular Spectroscopy'.\n"
        "5. You MUST return one Tertiary Domain copied EXACTLY from the list. NEVER answer with a "
        "bare Subdomain name -- those are not valid answers.\n"
        "STEP 2 (the SUBDOMAIN): it is the parent of the tertiary you picked; only if that Tertiary "
        "Domain is listed under more than one Subdomain, choose the parent whose essence fits best.\n"
        'Return STRICT JSON and nothing else: {"tertiary_domain": "<one Tertiary Domain from the '
        'list>", "subdomain": "<its parent Subdomain>"}.\n\n'
        "TAXONOMY (Subdomain -> selectable Tertiary Domains):\n"
        + (taxo.get("hierarchy_text_pickable") or taxo.get("hierarchy_text") or "")
    )
    problem = (prompt_text or "").strip()
    if len(problem) > 8000:                # defensive cap -- physics prompts are short
        problem = problem[:8000] + "\n…(truncated)"
    user = (
        "TRUSTED SOURCE TAGS for this equation (from the curated physics library -- VITAL: they "
        "authoritatively identify the physics field; anchor your choice on them):\n"
        f"  - source DOMAIN:    {raw_sub or '(none)'}\n"
        f"  - source SUBDOMAIN: {raw_tert or '(none)'}\n\n"
        "PROBLEM STATEMENT (the case's prompt.md -- use it to CONFIRM the field above and to pick "
        f"the specific tertiary within that field):\n{problem or '(none provided)'}\n\n"
        "Return the JSON now."
    )

    def _ask(extra: str) -> dict | None:
        txt = _call_opus(system + extra, user, max_tokens=4096)
        if not txt:
            return None
        mm = re.search(r"\{.*}", txt, re.S)
        if not mm:
            return None
        try:
            o = json.loads(mm.group(0))
            return o if isinstance(o, dict) else None
        except json.JSONDecodeError:
            return None

    # First attempt; if the tertiary is not a real list entry, retry ONCE with a correction (a
    # bad answer falling through to fuzzy gives keyword junk, so a constrained retry is better).
    obj = _ask("")
    tert = _canon_exact(str((obj or {}).get("tertiary_domain", "")), tertiaries)
    if not tert:
        bad = str((obj or {}).get("tertiary_domain", "")).strip()
        obj = _ask(f'\n\nYour previous answer {bad!r} is NOT one of the listed Tertiary Domains. '
                   "Choose the closest Tertiary Domain that appears VERBATIM in the taxonomy above.")
        tert = _canon_exact(str((obj or {}).get("tertiary_domain", "")), tertiaries)
    if not tert:
        return "", ""

    parents = tert_to_subs.get(tert, [])
    if len(parents) == 1:                       # unique parent (every row on the current sheet)
        return parents[0], tert
    if len(parents) > 1:                        # tertiary shared across subdomains -> honor LLM's pick
        sub = _canon_exact(str((obj or {}).get("subdomain", "")), parents)
        return (sub or _pick_subdomain_for_tertiary(tert, raw_sub, taxo)), tert
    return _pick_subdomain_for_tertiary(tert, raw_sub, taxo), tert  # parentless (shouldn't happen)


def _canonical_domains(raw_sub: str, raw_tert: str, prompt_text: str = "") -> tuple[str, str]:
    """Map a raw (subdomain, tertiary) to the closest canonical pair from physics_domains.xlsx,
    using the case's ``prompt.md`` as the LLM's primary signal.

    Returns the raw pair unchanged if canonicalization is disabled, the sheet is unreadable, the
    raw pair is empty, or nothing matches. The mapping is computed PER CASE and is NOT cached:
    the LLM (Opus) is primary -- it picks the best Tertiary Domain BY ESSENCE, then that tertiary's
    parent subdomain; IF IT FAILS FOR ANY REASON the deterministic token-overlap fallback is used.
    NEVER raises (every failure degrades, ultimately to the raw pair)."""
    if not _canonical_enabled():
        return raw_sub, raw_tert
    if not (raw_tert or raw_sub):
        return raw_sub, raw_tert
    taxo = _load_canonical_taxonomy()
    if not taxo.get("tertiaries"):
        return raw_sub, raw_tert

    # LLM primary (Opus): best Tertiary by essence + its parent subdomain. ANY failure -> fuzzy.
    try:
        sub, tert = _llm_pick_row(raw_sub, raw_tert, taxo, prompt_text)
        if sub and tert:                     # valid xlsx row (essence-chosen tertiary + its parent)
            return sub, tert
    except Exception:  # noqa: BLE001 - the LLM is never load-bearing; fall through to fuzzy
        pass

    # Deterministic fallback (LLM unavailable / failed; prompt-independent). Prefer a CONFIDENT
    # token-overlap match; if none clears the bar, FORCE the single closest tertiary so the output
    # is ALWAYS a real (subdomain, tertiary) row from the sheet -- the client requires xlsx-sourced
    # values, never the raw corpus pair. (The sheet was already confirmed non-empty above, so the
    # forced pick always returns a row; the trailing raw return is unreachable when it does.)
    try:
        tert = _fuzzy_best_tertiary(raw_sub, raw_tert, taxo) or \
            _fuzzy_best_tertiary(raw_sub, raw_tert, taxo, min_score=0.0)
        if tert:
            return _pick_subdomain_for_tertiary(tert, raw_sub, taxo) or raw_sub, tert
    except Exception:  # noqa: BLE001 - even the fuzzy match must never break the run
        pass
    return raw_sub, raw_tert


def _resolve_domains(func_name: str, prompt_text: str = "") -> tuple[str, str]:
    """Final (subdomain, tertiary_domain) for a seed equation func_name: the raw corpus pair
    (alibaba_physics.domain_lookup) remapped to the canonical Alibaba taxonomy, with the case's
    ``prompt.md`` as LLM context. Call this OUTSIDE any shared-file lock (it may issue an LLM call)."""
    raw_sub, raw_tert = _corpus_domains(func_name)
    return _canonical_domains(raw_sub, raw_tert, prompt_text)


def _func_name_from_results(data: dict) -> str:
    """Seed equation func_name from a results.json dict (questions[0].qa.source_func_name)."""
    questions = (data or {}).get("questions") or []
    if questions:
        return str(((questions[0] or {}).get("qa") or {}).get("source_func_name") or "")
    return ""


def _func_name_from_gt_dir(dir_path: Path) -> str:
    """Fallback seed func_name from a dir's ground_truth.json steps[0].func_name."""
    try:
        gt = json.loads((Path(dir_path) / "ground_truth.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    steps = gt.get("steps") or []
    return str((steps[0] or {}).get("func_name") or "") if steps else ""


def _func_name_for_dir(dir_path: Path) -> str:
    """Resolve the seed equation func_name for a split case dir: results.json first
    (questions[0].qa.source_func_name), then ground_truth.json steps[0].func_name."""
    dir_path = Path(dir_path)
    try:
        data = json.loads((dir_path / "results.json").read_text(encoding="utf-8"))
        fn = _func_name_from_results(data)
        if fn:
            return fn
    except (OSError, json.JSONDecodeError):
        pass
    return _func_name_from_gt_dir(dir_path)


def _read_prompt_md(dir_path: Path) -> str:
    """The case's ``prompt.md`` text (the problem statement shown to the model), ``""`` if absent.
    This is the per-case signal the canonical remap feeds the LLM alongside the raw subdomain."""
    try:
        return (Path(dir_path) / "prompt.md").read_text(encoding="utf-8")
    except OSError:
        return ""


def _resolve_domains_for_dir(dir_path: Path) -> tuple[str, str]:
    """Canonical (subdomain, tertiary_domain) for a split case dir: its seed func_name remapped
    with the dir's OWN ``prompt.md`` as LLM context. Call OUTSIDE any shared-file lock (LLM call)."""
    dir_path = Path(dir_path)
    return _resolve_domains(_func_name_for_dir(dir_path), _read_prompt_md(dir_path))


def _insert_domain_keys(obj: dict, subdomain: str, tertiary: str, level: str = "") -> dict:
    """Return a copy of *obj* with ``domain`` / ``subdomain`` / ``tertiary_domain`` placed right
    after ``case_id`` (else prepended), ahead of any large body field. Any prior copies of those
    keys are dropped first, so the result is idempotent (same whether or not *obj* was already
    annotated -- e.g. with the package-written RAW keys); all other keys keep their order/values.

    ``level`` is the PHD/GRAD tag resolved from the case's RAW corpus domain
    (:func:`graduate_level_for_dir`). PASS IT whenever the caller knows the case dir: without it
    this falls back to levelling *subdomain*, which is only correct while ``canonical_remap`` is
    off -- once the remap runs, ``subdomain`` is in the client vocabulary and levels wrong."""
    def _level() -> str:
        return level or graduate_level_for(subdomain)

    out: dict = {}
    inserted = False
    for k, v in obj.items():
        if k in _DOMAIN_KEYS:
            continue  # drop stale copies (e.g. package-written raw); re-inserted fresh below
        out[k] = v
        if k == "case_id" and not inserted:
            out["domain"] = "physics"
            out["subdomain"] = subdomain
            out["tertiary_domain"] = tertiary
            if _edc_level_enabled():
                out["graduate_level"] = _level()
            inserted = True
    if not inserted:
        head = {"domain": "physics", "subdomain": subdomain, "tertiary_domain": tertiary}
        if _edc_level_enabled():
            head["graduate_level"] = _level()
        out = {**head, **out}
    return out


def _atomic_write_json(dest: Path, obj) -> None:
    """Write JSON via a PRIVATE temp file + atomic rename.

    Mirrors ``alibaba_physics.template_export._atomic_write_json`` -- deliberately, because these
    two functions write the SAME ``stumped.json``. Both used to compute a fixed
    ``<dest>.tmp``, so two concurrent writers interleaved bytes into one temp file and
    ``os.replace`` then published the wreckage; the rename is atomic but the write into a shared
    temp is not. mkstemp in ``dest.parent`` keeps the rename same-filesystem, hence atomic."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dest.parent, prefix=dest.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, ensure_ascii=False)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, dest)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def _augment_results_json(results_path: Path, subdomain: str, tertiary: str,
                          level: str = "") -> bool:
    """Overwrite ONE results.json's domain keys with the (already-resolved) CANONICAL pair, in
    place (atomic). Returns True iff rewritten. The caller resolves the pair once per dir (with
    that dir's prompt.md) so results.json and the stumped entry share it. ``level`` is the
    raw-corpus-derived PHD/GRAD tag (see :func:`graduate_level_for_dir`)."""
    results_path = Path(results_path)
    try:
        data = json.loads(results_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if not isinstance(data, dict):
        return False
    out = _insert_domain_keys(data, subdomain, tertiary, level)
    _atomic_write_json(results_path, out)
    return True


def _augment_summary_results(summary: dict) -> dict[str, tuple[str, str]]:
    """Resolve the CANONICAL (subdomain, tertiary_domain) for every dir produced by ONE alibaba
    run -- ONCE per dir, using that dir's ``prompt.md`` as LLM context -- and overwrite its
    results.json domain keys (domain stays ``"physics"``).

    Returns ``{str(dir): (subdomain, tertiary)}`` so the SAME pair can annotate the stumped entry
    without a second LLM call. The remap runs PER CASE (no cache), so two cases sharing a raw pair
    can still map differently when their prompts differ. One dir's failure never aborts the run
    (the domain tag is a slice field, not GT/scoring)."""
    resolved: dict[str, tuple[str, str]] = {}
    for d in summary.get("dirs", []) or []:
        dd = Path(d)
        try:
            sub, tert = _resolve_domains_for_dir(dd)
            resolved[str(dd)] = (sub, tert)
            rp = dd / "results.json"
            if rp.exists():
                # The level comes from the dir's RAW corpus domain, NOT from `sub` -- `sub` may
                # already be remapped into the client taxonomy, which levels wrong.
                _augment_results_json(rp, sub, tert, graduate_level_for_dir(dd))
        except Exception as exc:  # noqa: BLE001 - annotation must never break the run
            print(f"    !! results.json domain-annotation failed for {dd.name}: {exc!r}")
    return resolved


def _augment_stumped_entry(stumped_path: Path, entry_id, subdomain: str, tertiary: str,
                           case_dir=None) -> bool:
    """Overwrite the stumped_v3.json entry with ``id == entry_id`` with the (already-resolved)
    CANONICAL subdomain/tertiary_domain. In place (atomic). Returns True iff rewritten.

    ``case_dir`` is the split case dir the entry came from. Pass it whenever it is in scope: the
    PHD/GRAD tag is then resolved from that dir's RAW corpus domain instead of from *subdomain*,
    which is wrong once ``canonical_remap`` rewrites *subdomain* into the client taxonomy. The
    lookup is a cached corpus read -- no LLM, no network -- so it is safe under the file lock this
    runs inside. Omitted -> the legacy fallback (correct only while the remap is off).

    Domains are resolved by the CALLER *before* locking (the remap may issue an LLM call, which
    must never run while the cross-process stumped file lock is held). The CALLER must already
    hold the stumped thread + file locks for this read-modify-write.

    That contract was silently broken in the general_case driver, which closed the ``with`` block
    after the append and called this in the block AFTER it. Every stump then triggered one
    unsynchronized whole-file rewrite; on 2026-08-05 that erased 124 of 192 entries. The two
    sibling call sites in ``pipeline_alibaba_physics`` always had it right -- copy those.

    A corrupt read RAISES rather than returning False. Under the contract above this runs
    immediately after an append that just wrote the file holding the same locks, so unparseable
    bytes here are an alarm, not a missing optional annotation."""
    stumped_path = Path(stumped_path)
    try:
        raw = stumped_path.read_text(encoding="utf-8")
    except OSError:
        return False
    try:
        arr = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise UnifiedStoreCorrupt(
            f"unified stumped file unreadable during domain tagging ({exc}); refusing to "
            f"rewrite it -- the entries already appended would be lost."
        ) from exc
    if not isinstance(arr, list):
        return False
    _level = graduate_level_for_dir(case_dir) if case_dir is not None else ""
    changed = False
    for i, e in enumerate(arr):
        if isinstance(e, dict) and e.get("id") == entry_id:
            arr[i] = _insert_domain_keys(e, subdomain, tertiary, _level)
            changed = True
            break
    if not changed:
        return False
    _atomic_write_json(stumped_path, arr)
    return True



# --------------------------------------------------------------------------- #
# Public aliases -- new callers import these, not the underscore names.
# --------------------------------------------------------------------------- #
canonical_enabled = _canonical_enabled
resolve_domains = _resolve_domains
resolve_domains_for_dir = _resolve_domains_for_dir
augment_results_json = _augment_results_json
augment_summary_results = _augment_summary_results
augment_stumped_entry = _augment_stumped_entry
insert_domain_keys = _insert_domain_keys

__all__ = [
    "canonical_enabled", "resolve_domains", "resolve_domains_for_dir",
    "augment_results_json", "augment_summary_results", "augment_stumped_entry",
    "insert_domain_keys", "ENABLE_ALIBABA_DOMAIN_CANONICAL",
]
