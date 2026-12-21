"""Map a corpus function name -> its physics domain / subdomain taxonomy.

The trusted physics corpus (``data/File/physics_functions_*.py``) annotates every
function's docstring with two list fields, e.g.::

    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Diffraction']

This module parses that file ONCE (lazily, thread-safe — the 48-way driver pool all
share one cached index) into a ``func_name -> (domain, subdomain)`` map and exposes
:func:`domain_fields`, the per-case taxonomy keys the Alibaba artifacts carry::

    {"domain": "physics",
     "subdomain":       "<the function's corpus `domain`,    comma-joined>",
     "tertiary_domain": "<the function's corpus `subdomain`, comma-joined>",
     "graduate_level":  "PHD" | "GRAD"}      # only when ALIBABA_DOMAIN_EDC_LEVEL is on

``domain`` is the constant ``"physics"`` (this is the physics process); the function's
own corpus ``domain`` becomes ``subdomain`` and its corpus ``subdomain`` becomes
``tertiary_domain`` (per the data-spec). Multi-valued lists are joined with ``", "``
(e.g. ``subdomain: ['Signal Processing', 'Windowing']`` -> ``"Signal Processing,
Windowing"``). An unknown function yields empty ``subdomain`` / ``tertiary_domain``
(``domain`` stays ``"physics"``) and is reported once on stderr, so a gap is visible
rather than silent.

``graduate_level`` is emitted HERE, at record creation, rather than only by the later
``domain_tagging`` annotate sweep. It used to be added exclusively by that second pass,
so any record the sweep missed (lost append race on ``stumped.json``, a case dir created
after the sweep listed the directory, a crash mid-sweep) shipped with a complete-looking
taxonomy and a silently absent level — observed as 150/151 tagged in one delivered batch.
Writing it alongside the other three makes the key exactly as reliable as ``subdomain``:
both come from the same :func:`lookup` result, in one pass, with no window to miss. The
annotate sweep still runs and still overwrites, but is no longer the key's sole source.

Corpus location: ``PHYSICS_CORPUS_PATH`` env override, else the newest
``data/File/physics_functions_*.py`` under the repo root.
"""
from __future__ import annotations

import os
import re
import sys
import threading
from pathlib import Path

# alibaba_physics/ sits directly under the repo root (mirrors config.REPO_ROOT).
_REPO_ROOT = Path(__file__).resolve().parents[1]
_CORPUS_ENV = "PHYSICS_CORPUS_PATH"

# Each function's docstring carries, on their own lines, `domain: [...]` and
# `subdomain: [...]`; the def line names the function. Quotes may be ' or ".
_DEF_RE = re.compile(r"^\s*def\s+(\w+)\s*\(")
_DOMAIN_RE = re.compile(r"^\s*domain:\s*\[(.*)\]")
_SUBDOMAIN_RE = re.compile(r"^\s*subdomain:\s*\[(.*)\]")
_QUOTED_RE = re.compile(r"""['"]([^'"]*)['"]""")

_LOCK = threading.Lock()
_INDEX: dict[str, tuple[str, str]] | None = None
_MISSES: set[str] = set()


def _find_corpus() -> Path | None:
    """The physics corpus path: ``PHYSICS_CORPUS_PATH`` if set, else the most
    recently modified ``data/File/physics_functions_*.py`` under the repo root."""
    env = os.environ.get(_CORPUS_ENV, "").strip()
    if env and Path(env).exists():
        return Path(env)
    base = _REPO_ROOT / "data" / "File"
    try:
        cands = sorted(base.glob("physics_functions_*.py"), key=lambda p: p.stat().st_mtime)
    except OSError:
        return None
    return cands[-1] if cands else None


def _join_list(bracket_inner: str) -> str:
    """Comma-join the quoted entries inside a ``[...]`` list body (order preserved)."""
    items = [m.group(1).strip() for m in _QUOTED_RE.finditer(bracket_inner)]
    return ", ".join(i for i in items if i)


def _build_index() -> dict[str, tuple[str, str]]:
    """Parse the corpus once into ``func_name -> (domain, subdomain)`` (joined strings).

    Line-scans the file: a ``def NAME(`` line opens a function; the FIRST ``domain:``
    and FIRST ``subdomain:`` list lines seen before the next ``def`` are captured for
    it. A function missing one field still records (the other left empty)."""
    path = _find_corpus()
    if path is None:
        print(f"[domain_lookup] physics corpus not found (set {_CORPUS_ENV} or place "
              f"data/File/physics_functions_*.py)", file=sys.stderr)
        return {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"[domain_lookup] cannot read corpus {path}: {exc}", file=sys.stderr)
        return {}

    # Partial map allows None placeholders until both fields are seen for a function.
    partial: dict[str, list[str | None]] = {}
    cur: str | None = None
    for line in text.splitlines():
        m = _DEF_RE.match(line)
        if m:
            cur = m.group(1)
            continue
        if cur is None:
            continue
        slot = partial.get(cur)
        md = _DOMAIN_RE.match(line)
        if md and (slot is None or slot[0] is None):
            partial.setdefault(cur, [None, None])[0] = _join_list(md.group(1))
            continue
        ms = _SUBDOMAIN_RE.match(line)
        if ms and (slot is None or slot[1] is None):
            partial.setdefault(cur, [None, None])[1] = _join_list(ms.group(1))
            continue

    return {name: ((d or ""), (s or "")) for name, (d, s) in partial.items()}


def _get_index() -> dict[str, tuple[str, str]]:
    global _INDEX
    idx = _INDEX
    if idx is None:
        with _LOCK:
            if _INDEX is None:
                _INDEX = _build_index()
            idx = _INDEX
    return idx


def lookup(func_name: str) -> tuple[str, str]:
    """``(corpus domain, corpus subdomain)`` for *func_name*, comma-joined; ``("", "")``
    when the name is empty or unknown (the miss is logged once)."""
    name = (func_name or "").strip()
    if not name:
        return "", ""
    hit = _get_index().get(name)
    if hit is None:
        with _LOCK:
            if name not in _MISSES:
                _MISSES.add(name)
                print(f"[domain_lookup] no domain/subdomain for function {name!r}",
                      file=sys.stderr)
        return "", ""
    return hit


# --- graduate_level (EDC level) -------------------------------------------------------------
# Routes a case to PHD or GRAD from its physics domain. The criterion: can a strong physics
# graduate student solve it from standard first/second-year GRADUATE coursework (GRAD), or does it
# need specialised post-qualifier / research-frontier training (PHD)?
#
# PHD: the domain's working tools are themselves graduate-elective prerequisites -- QFT for
# particle physics, differential geometry for GR, GR itself for cosmology, polymer/colloid theory
# for soft matter, radiative transfer and stellar structure for astrophysics.
# GRAD: standard core (QM, stat mech, condensed matter at Ashcroft-Mermin level), advanced
# undergraduate material, or applied/professional tracks.
#
# Anything unlisted defaults to GRAD -- the conservative direction, since over-claiming PHD on an
# unrecognised domain inflates the apparent difficulty of the set.
#
# THIS IS THE ONE TABLE. It lives here, in the corpus-parsing module, because the level is a pure
# function of the RAW corpus domain -- the very string :func:`lookup` returns -- so both the
# record-creating writer (template_export / report) and the later annotate sweep
# (tracer_process...domain_tagging, which re-exports these names) grade off one definition.
_LEVEL_PHD = "PHD"
_LEVEL_GRAD = "GRAD"
_DOMAIN_LEVEL: dict[str, str] = {
    # --- PHD: specialised / research-frontier ---
    "general relativity": _LEVEL_PHD,
    "cosmology": _LEVEL_PHD,
    "high energy & particle physics": _LEVEL_PHD,
    "high energy and particle physics": _LEVEL_PHD,
    "black hole thermodynamics": _LEVEL_PHD,
    "topological matter": _LEVEL_PHD,
    "magnetohydrodynamics": _LEVEL_PHD,
    "plasma physics": _LEVEL_PHD,
    "soft matter physics": _LEVEL_PHD,
    "astrophysics": _LEVEL_PHD,
    # --- GRAD: core / advanced-undergraduate / applied ---
    "quantum physics": _LEVEL_GRAD,
    "statistical mechanics": _LEVEL_GRAD,
    "condensed matter physics": _LEVEL_GRAD,
    "fluid dynamics": _LEVEL_GRAD,
    "photonics & laser physics": _LEVEL_GRAD,
    "photonics and laser physics": _LEVEL_GRAD,
    "applied physics": _LEVEL_GRAD,
    "computational physics": _LEVEL_GRAD,
    "medical physics": _LEVEL_GRAD,
    "basic physics": _LEVEL_GRAD,
    "special relativity": _LEVEL_GRAD,
    "nonlinear dynamics": _LEVEL_GRAD,
    "other physics": _LEVEL_GRAD,
}


def _edc_level_enabled() -> bool:
    """True when the pipeline asked for the `graduate_level` key (config domain_tagging.edc_level).

    Defaults to FALSE: the key is additive to a delivered schema, so it appears only when the run
    explicitly requests it, mirroring how `canonical_remap` is gated."""
    v = os.environ.get("ALIBABA_DOMAIN_EDC_LEVEL")
    if v is not None:
        return v.strip().lower() not in {"0", "false", "no", "off"}
    return False


def graduate_level_for(subdomain: str) -> str:
    """PHD / GRAD for a physics domain string.

    Handles the comma-joined multi-domain values the corpus emits (e.g.
    "Condensed Matter Physics, Topological Matter") by taking the MAXIMUM level across the parts:
    a case that touches topological matter is PHD even though plain condensed matter is GRAD.
    Unknown domains fall back to GRAD."""
    parts = [p.strip().lower() for p in (subdomain or "").split(",") if p.strip()]
    if any(_DOMAIN_LEVEL.get(p) == _LEVEL_PHD for p in parts):
        return _LEVEL_PHD
    return _LEVEL_GRAD


def domain_fields(func_name: str) -> dict[str, str]:
    """The per-case taxonomy fields for *func_name*: constant ``domain="physics"`` plus the
    function's corpus ``domain`` -> ``subdomain`` and corpus ``subdomain`` -> ``tertiary_domain``
    (comma-joined; empty when unknown).

    When ``ALIBABA_DOMAIN_EDC_LEVEL`` is on, a fourth key ``graduate_level`` (PHD / GRAD) is
    appended, graded from the RAW corpus domain -- i.e. ``subdomain`` as returned here, BEFORE any
    canonical remap. That is the same input ``domain_tagging.graduate_level_for_dir`` uses, and it
    matters: the remap rewrites ``subdomain`` into the client taxonomy's vocabulary, which the
    level table does not share, so grading a remapped value would silently default nearly
    everything to GRAD. Key order matches the annotate sweep's, so a later overwrite is a no-op.

    An unknown function still gets a level (``graduate_level_for`` falls back to GRAD) -- the key
    is never absent once enabled, which is the whole point of emitting it at creation time."""
    dom, sub = lookup(func_name)
    out = {"domain": "physics", "subdomain": dom, "tertiary_domain": sub}
    if _edc_level_enabled():
        out["graduate_level"] = graduate_level_for(dom)
    return out
