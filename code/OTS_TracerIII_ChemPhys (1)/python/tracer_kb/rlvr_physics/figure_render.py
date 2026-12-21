"""Per-case parametric figure renderer (plan2 §9.5).

Renders ONE figure per generated case from its ``figure_spec`` + the case's actual
fabricated input values (the spec's ``labeled_givens``) -> a UNIQUE PNG per case
(never a reused static image; the static config/figures/*.png are the few-shot
EXEMPLAR figures only). Style follows the textbook exemplar figures. Figures carry
INPUTS ONLY -- never a ground-truth output (R2).

Entry point: ``render_case_figure(figure_spec, domain, out_path) -> Path | None``.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Rectangle  # noqa: E402

__all__ = ["render_case_figure"]

_K = "black"
_ANGLE_UNITS = {"deg", "degree", "degrees", "rad", "radian", "radians", "°"}


def _norm_givens(figure_spec: dict) -> list[tuple[str, float | None, str]]:
    """labeled_givens -> [(label, value|None, unit)]; accepts dicts or strings."""
    out: list[tuple[str, float | None, str]] = []
    for g in (figure_spec.get("labeled_givens") or []):
        if isinstance(g, dict):
            lab = str(g.get("label") or g.get("name") or "")
            unit = str(g.get("unit") or "")
            v = g.get("value")
            try:
                val = float(v) if v is not None and not isinstance(v, bool) else None
            except (TypeError, ValueError):
                val = None
            out.append((lab, val, unit))
        elif isinstance(g, str):
            out.append((g, None, ""))
    return out


def _fmt(val: float | None, unit: str) -> str:
    if val is None:
        return ""
    s = f"{val:.4g}" if (abs(val) >= 1e4 or (val != 0 and abs(val) < 1e-3)) else f"{val:g}"
    return f"{s} {unit}".strip()


def _callout(ax, givens):
    lines = [f"{l} = {_fmt(v, u)}" if v is not None else f"{l}" for (l, v, u) in givens if (l or v is not None)]
    if lines:
        ax.annotate("\n".join(lines[:7]), (0.02, 0.02), xycoords="axes fraction",
                    fontsize=9, va="bottom", ha="left",
                    bbox=dict(boxstyle="round", fc="white", ec="0.6"))


def _data_plot(givens, spec, out_path, title):
    fig, ax = plt.subplots(figsize=(5.6, 3.7))
    ax.grid(True, which="both", ls=":", alpha=0.4)
    logx, logy = bool(spec.get("log_x")), bool(spec.get("log_y"))
    nums = [v for (_, v, u) in givens if v is not None and v > 0 and u not in _ANGLE_UNITS]
    if logx and nums:
        lo, hi = min(nums) / 5, max(nums) * 5
        x = np.logspace(math.log10(max(lo, 1e-30)), math.log10(hi), 200)
    else:
        x = np.linspace(0, (max(nums) * 1.3 if nums else 10), 200)
    y = x ** 0.6 if (logy or logx) else (1 - np.exp(-x / (x.mean() or 1)))
    (ax.loglog if (logx and logy) else ax.semilogx if logx else ax.semilogy if logy else ax.plot)(x, y, color="0.5")
    for (l, v, u) in [(l, v, u) for (l, v, u) in givens if v is not None and u not in _ANGLE_UNITS][:3]:
        try:
            ax.axvline(v, ls=":", color="crimson", lw=1.0)
        except Exception:  # noqa: BLE001
            pass
    ax.set_xlabel(spec.get("x_label") or "x"); ax.set_ylabel(spec.get("y_label") or "y")
    _callout(ax, givens)
    fig.suptitle(title, fontsize=10); fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight", facecolor="white"); plt.close(fig)


def _schematic(kind, givens, spec, out_path, title):
    fig, ax = plt.subplots(figsize=(5.6, 3.6)); ax.set_aspect("equal"); ax.axis("off")
    if kind in ("FREE_BODY", "MECHANICS"):
        ang = next((v for (_, v, u) in givens if v is not None and u in _ANGLE_UNITS), 25.0)
        th = math.radians(min(max(ang, 6), 42))
        ax.plot([0, 7], [0, 0], "--", color=_K, lw=0.8)
        ax.plot([0, 7 * math.cos(th)], [0, 7 * math.sin(th)], color=_K, lw=2)
        ax.add_patch(Arc((0, 0), 2.4, 2.4, theta1=0, theta2=math.degrees(th), color=_K, lw=1.2))
        bx, by = 2.6 * math.cos(th), 2.6 * math.sin(th) + 0.32
        ax.add_patch(Circle((bx, by), 0.32, fill=False, color=_K, lw=1.7))
        ax.add_patch(FancyArrowPatch((bx, by), (bx, by - 1.2), arrowstyle="-|>", mutation_scale=12, color=_K))
        ax.add_patch(FancyArrowPatch((bx, by), (bx - math.sin(th), by + math.cos(th)),
                                     arrowstyle="-|>", mutation_scale=12, color=_K))
        ax.set_xlim(-1, 8); ax.set_ylim(-1.6, 4.2)
    elif kind == "FIELD_MAP":
        ax.plot([-2.6, 2.6], [0, 0], color=_K)
        ax.add_patch(Arc((0, 0), 4.2, 4.2, theta1=0, theta2=180, color=_K, lw=2))
        ax.add_patch(FancyArrowPatch((-0.4, 2.05), (0.6, 2.05), arrowstyle="-|>", mutation_scale=14, color=_K))
        ax.annotate(r"$\vec B$", (0.7, 2.1))
        ax.set_xlim(-3, 3); ax.set_ylim(-0.7, 3)
    elif kind == "LATTICE":
        rng = np.random.default_rng(7)
        for i in range(6):
            for j in range(6):
                up = rng.random() > 0.5
                ax.annotate(r"$\uparrow$" if up else r"$\downarrow$", (j, 5 - i), ha="center", va="center",
                            fontsize=15, color=("crimson" if up else "navy"))
        ax.set_xlim(-1, 6); ax.set_ylim(-1.2, 6)
    else:  # GEOMETRY / APPARATUS / CIRCUIT / RAY_OPTICS
        ax.add_patch(Rectangle((1.5, 1.2), 4.0, 1.4, fill=False, color=_K, lw=1.8))
        ax.add_patch(FancyArrowPatch((0.3, 1.9), (1.4, 1.9), arrowstyle="-|>", mutation_scale=14, color=_K))
        ax.add_patch(FancyArrowPatch((5.6, 1.9), (6.7, 1.9), arrowstyle="-|>", mutation_scale=14, color=_K))
        ax.annotate((spec.get("description") or "apparatus")[:46], (3.5, 1.9), ha="center", va="center", fontsize=9)
        ax.set_xlim(0, 7); ax.set_ylim(0, 3.2)
    _callout(ax, givens)
    fig.suptitle(title, fontsize=10); fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight", facecolor="white"); plt.close(fig)


def render_case_figure(figure_spec: dict[str, Any], domain: str, out_path: str | Path) -> Path | None:
    """Render a per-case figure from figure_spec (+ the case's labeled givens) to out_path."""
    out_path = Path(out_path); out_path.parent.mkdir(parents=True, exist_ok=True)
    kind = (figure_spec.get("figure_kind") or "APPARATUS").upper().split("/")[0].strip()
    givens = _norm_givens(figure_spec)
    title = (figure_spec.get("title") or figure_spec.get("description") or domain or "")[:70]
    try:
        if kind == "DATA_PLOT":
            _data_plot(givens, figure_spec, out_path, title)
        else:
            _schematic(kind, givens, figure_spec, out_path, title)
        return out_path
    except Exception:  # noqa: BLE001
        plt.close("all")
        return None
