#!/usr/bin/env python
"""Render the 16 worked-exemplar figures (one per physics domain) as real PNGs.

The 7 line-art SCHEMATICS (apparatus / geometry / free-body) are drawn with
**pysketcher** — the same package the production figure path uses (§10 of
config/rcgs_v2_system_prompt_physics.md; cf. scripts/generate_rlvr_cases_physics.py).
The remaining 9 DATA PLOTS (spectra / curves) are still matplotlib for now; converting
them to pysketcher apparatus schematics needs a matching redesign of each example's
prompt + ground-truth read-off (a separate authoring pass), so they are left untouched
here. Figures carry INPUTS ONLY -- never a ground-truth output (R2 / plan2 §9.5).

Output: config/figures/<slug>.png  (+ copied to research/examples/figures/<slug>.png).
Run:  python scripts/render_physics_example_figures.py
"""
from __future__ import annotations

import math
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import pysketcher as ps
from pysketcher.backend.matplotlib import MatplotlibBackend as _PSB

_REPO = Path(__file__).resolve().parents[1]
_OUT = _REPO / "config" / "figures"
_OUT2 = _REPO / "full_evaluation_process" / "physics" / "research" / "examples" / "figures"

plt.rcParams.update({
    "figure.dpi": 140, "savefig.dpi": 140, "font.size": 11,
    "font.family": "DejaVu Sans", "axes.linewidth": 1.0, "lines.linewidth": 1.6,
})
_K = "black"

# --- pysketcher canvas-size / dpi / font-legibility normalisation -------------
# Mirrors _PYSKETCHER_RENDER_PATCH in scripts/generate_rlvr_cases_physics.py so these
# exemplars render exactly like production figures: pysketcher sizes the canvas at
# (coordinate-span * 3) inches and 18 pt labels vanish on it; we bound the longer edge
# to a human-scale canvas, save at a fixed dpi, and clamp text into a legible band.
_PS_TARGET_MAX_IN, _PS_DPI, _PS_FONT_MIN_PT, _PS_FONT_MAX_PT = 12.0, 200, 12.0, 36.0
_ps_init0 = _PSB.__init__


def _ps_init1(self, x_min, x_max, y_min, y_max):
    _ps_init0(self, x_min, x_max, y_min, y_max)
    sx, sy = abs(x_max - x_min), abs(y_max - y_min)
    s = _PS_TARGET_MAX_IN / max(sx, sy, 1e-9)
    self._fig.set_size_inches(max(sx * s, 0.5), max(sy * s, 0.5), forward=True)


def _ps_save1(self, filename):
    for t in list(getattr(self._axes, "texts", [])):
        t.set_fontsize(min(max(float(t.get_fontsize()), _PS_FONT_MIN_PT), _PS_FONT_MAX_PT))
    self._fig.savefig(filename, dpi=_PS_DPI, facecolor="white")


_PSB.__init__, _PSB.save = _ps_init1, _ps_save1

# pysketcher colour shorthands
_BLACK = ps.Style.Color.BLACK
_GREY = ps.Style.Color.GREY
_RED = ps.Style.Color.RED
_BLUE = ps.Style.Color.BLUE
_CYAN = ps.Style.Color.CYAN


# ---- pysketcher line-art helpers ---------------------------------------------
def _line(x0, y0, x1, y1, w=2, color=_BLACK, dashed=False, dotted=False):
    ln = ps.Line(ps.Point(x0, y0), ps.Point(x1, y1)).set_line_width(w).set_line_color(color)
    if dashed:
        ln.set_line_style(ps.Style.LineStyle.DASHED)
    if dotted:
        ln.set_line_style(ps.Style.LineStyle.DOTTED)
    return ln


def _arrow(x0, y0, x1, y1, w=2, color=_BLACK):
    return ps.Arrow(ps.Point(x0, y0), ps.Point(x1, y1)).set_line_width(w).set_line_color(color)


def _ddim(x0, y0, x1, y1, w=1, color=_BLACK):
    return ps.DoubleArrow(ps.Point(x0, y0), ps.Point(x1, y1)).set_line_width(w).set_line_color(color)


def _arc(cx, cy, r, a0_deg, a1_deg, w=1, color=_BLACK):
    return ps.Arc(ps.Point(cx, cy), r, math.radians(a0_deg),
                  math.radians(a1_deg - a0_deg)).set_line_width(w).set_line_color(color)


def _circle(x, y, r, w=2, color=_BLACK, fill=None):
    c = ps.Circle(ps.Point(x, y), r).set_line_width(w).set_line_color(color)
    if fill is not None:
        c.set_fill_color(fill)
    return c


def _rect(x, y, w_, h_, w=2, color=_BLACK, fill=None):
    r = ps.Rectangle(ps.Point(x, y), w_, h_).set_line_width(w).set_line_color(color)
    if fill is not None:
        r.set_fill_color(fill)
    return r


def _tri(p1, p2, p3, w=2, color=_BLACK, fill=None):
    t = ps.Triangle(ps.Point(*p1), ps.Point(*p2), ps.Point(*p3)).set_line_width(w).set_line_color(color)
    if fill is not None:
        t.set_fill_color(fill)
    return t


def _curve(points, w=2, color=_BLACK, dashed=False, fill=None):
    c = ps.Curve([ps.Point(x, y) for (x, y) in points]).set_line_width(w).set_line_color(color)
    if dashed:
        c.set_line_style(ps.Style.LineStyle.DASHED)
    if fill is not None:
        c.set_fill_color(fill)
    return c


def _txt(s, x, y, size=14, color=_BLACK, align="center"):
    t = ps.Text(s, ps.Point(x, y))
    t.style.font_size = size
    t.set_line_color(color)
    if align == "left":
        t.set_alignment(ps.TextStyle.Alignment.LEFT)
    elif align == "right":
        t.set_alignment(ps.TextStyle.Alignment.RIGHT)
    return t


def _ps_render(slug, x0, x1, y0, y1, shapes, title=None):
    if title:
        shapes = dict(shapes)
        shapes["__title"] = _txt(title, (x0 + x1) / 2, y1 - (y1 - y0) * 0.04, size=15)
    fig = ps.Figure(x0, x1, y0, y1, backend=_PSB)
    fig.add(ps.Composition(shapes))
    fig.save(str(_OUT / f"{slug}.png"))


# ---- 7 SCHEMATICS (pysketcher black line-art) --------------------------------
def applied():  # monostatic radar engagement geometry
    s = {
        "ground": _line(-0.5, 0, 9, 0, w=2),
        "dish": _curve([(0.4 * v * v, v + 0.9) for v in np.linspace(-0.8, 0.8, 40)], w=2),
        "mast": _line(0, 0, 0, 0.9, w=2),
        "beam1": _line(0.3, 0.9, 7.6, 2.4, w=1, dashed=True),
        "beam2": _line(0.3, 0.9, 8.0, 1.2, w=1, dashed=True),
        "arc": _arc(0.4, 0.9, 0.95, 3, 22, w=1),
        "arclab": _txt(r"$\theta_{3\mathrm{dB}}$", 2.05, 1.2, size=13),
        "ddim": _ddim(-0.55, 0.1, -0.55, 1.7, w=1),
        "dlab": _txt("$D$ = 2.4 m", -1.55, 0.9, size=12),
        "sphere": _circle(7.8, 1.9, 0.42, w=2),
        "spherelab": _txt("sphere ($a$ = 1.5 m)", 7.8, 2.65, size=11),
        "rdim": _ddim(0.45, 0.5, 7.7, 1.5, w=1),
        "rlab": _txt("slant range  $R$ = 20 km", 3.7, 0.55, size=12),
        "flab": _txt("$f$ = 9.4 GHz  (monostatic)", -2.4, 2.85, size=12, align="left"),
    }
    _ps_render("applied", -2.6, 9.5, -0.5, 3.5, s, "Monostatic radar engagement (far field)")


def basic_physics():  # tilted lane + free-body diagram of ball at release
    th = math.radians(9.0)  # exaggerated for clarity (lane tilt ~0.5deg in text)
    ct, st = math.cos(th), math.sin(th)
    L = 7.0
    bx, by = 2.4 * ct, 2.4 * st + 0.35
    s = {
        "lane": _line(0, 0, L * ct, L * st, w=2),
        "horiz": _line(0, 0, L, 0, w=1, dashed=True, color=_GREY),
        "arc": _arc(0, 0, 1.3, 0, 9, w=1),
        "anglab": _txt(r"$\theta$ = 0.5$^\circ$", 2.15, 0.16, size=12),
        "ball": _circle(bx, by, 0.33, w=2),
        "balllab": _txt(r"$m,\ R$", bx + 0.75, by + 0.15, size=12),
        "W": _arrow(bx, by, bx, by - 1.3, w=2),
        "Wlab": _txt(r"$\vec{W}$", bx + 0.28, by - 1.05, size=14),
        "N": _arrow(bx, by, bx - st * 1.1, by + ct * 1.1, w=2),
        "Nlab": _txt(r"$\vec{N}$", bx - st * 1.1 - 0.3, by + ct * 1.1 + 0.12, size=14),
        "f": _arrow(bx, by, bx - ct * 1.0, by - st * 1.0, w=2),
        "flab": _txt(r"$\vec{f}\ (\mu_s,\mu_k)$", bx - ct * 1.0 - 0.55, by - st - 0.42, size=12),
        "v0": _arrow(bx + 0.5, by, bx + 0.5 + ct * 1.4, by + st * 1.4, w=2),
        "v0lab": _txt(r"$v_0$ = 3.0 m/s", bx + 0.5 + ct * 1.4 + 0.95, by + st * 1.4 + 0.12, size=12),
    }
    _ps_render("basic_physics", -1.0, 8.2, -1.9, 3.4, s,
               "Ball released on a slightly tilted lane (free-body)")


def computational():  # 6x6 Ising microstate with periodic boundary + J
    rng = np.random.default_rng(7)
    n = 6
    spins = rng.choice([-1, 1], size=(n, n))
    s = {}
    for i in range(n):
        for j in range(n):
            x, y = float(j), float(n - 1 - i)
            if spins[i, j] > 0:
                s[f"sp_{i}_{j}"] = _arrow(x, y - 0.32, x, y + 0.32, w=2, color=_RED)
            else:
                s[f"sp_{i}_{j}"] = _arrow(x, y + 0.32, x, y - 0.32, w=2, color=_BLUE)
    s["bond"] = _line(0, n - 1, 1, n - 1, w=1)
    s["bondlab"] = _txt("$J$", 0.5, n - 0.5, size=13)
    for k in range(n):
        s[f"pbcR_{k}"] = _arrow(n - 0.2, k, n - 0.7, k, w=1, color=_GREY)
        s[f"pbcL_{k}"] = _arrow(-0.8, k, -0.3, k, w=1, color=_GREY)
    s["pbclab"] = _txt("periodic (toroidal) boundary", n / 2 - 0.5, -1.2, size=11, color=_GREY)
    s["latlab"] = _txt(r"6$\times$6 lattice,  coupling $J$ on each bond", n / 2 - 0.5, n + 0.2, size=11)
    _ps_render("computational", -1.4, n + 0.6, -1.7, n + 1.2, s,
               "2D Ising spin microstate (read off the figure)")


def fluid_dynamics():  # Pitot-static probe + U-tube manometer
    s = {
        "fluid_base": _rect(4.5, 0.2, 1.8, 0.55, w=0, color=_CYAN, fill=_CYAN),
        "fluid_l": _line(4.5, 0.2, 4.5, 1.15, w=6, color=_CYAN),
        "fluid_r": _line(6.3, 0.2, 6.3, 0.45, w=6, color=_CYAN),
        "probe": _rect(1.0, 1.7, 3.0, 0.5, w=2),
        "nose": _tri((1.0, 1.7), (1.0, 2.2), (0.4, 1.95), w=2),
        "stag": _txt("stagnation port", -0.05, 2.6, size=10, align="left"),
        "static": _txt("static ports", 2.6, 2.5, size=10),
        "tick1": _line(2.4, 2.2, 2.4, 2.35, w=1),
        "tick2": _line(2.7, 2.2, 2.7, 2.35, w=1),
        "flow": _arrow(-0.6, 1.95, 0.1, 1.95, w=2),
        "flowlab": _txt("flow $v$", -1.1, 2.2, size=11, align="left"),
        "utube": _curve([(4.5, 1.7), (4.5, 0.2), (6.3, 0.2), (6.3, 1.7)], w=2),
        "conn_l": _line(4.2, 1.7, 4.5, 1.7, w=2),
        "conn_r": _line(6.3, 1.7, 6.6, 1.7, w=2),
        "dh": _ddim(6.75, 0.45, 6.75, 1.15, w=1),
        "dhlab": _txt(r"$\Delta h$", 7.05, 0.8, size=12),
        "water": _txt("water manometer", 5.4, -0.2, size=10),
        "air": _txt(r"air: $\rho,\ T,\ P_{\mathrm{atm}}$", 0.2, 0.7, size=11, align="left"),
    }
    _ps_render("fluid_dynamics", -1.5, 7.6, -0.5, 3.2, s,
               "Pitot-static probe with U-tube manometer")


def mhd():  # coronal magnetic-flux loop with B / J / k / theta
    s = {
        "photosphere": _line(-2.6, 0, 2.6, 0, w=1),
        "loop": _arc(0, 0, 2.1, 0, 180, w=2),
        "B": _arrow(-0.5, 2.05, 0.5, 2.05, w=2),
        "Blab": _txt(r"$\vec{B}$", 0.72, 2.18, size=14),
        "k": _arrow(1.5, 1.45, 2.05, 2.0, w=2),
        "klab": _txt(r"$\vec{k}$", 2.3, 2.28, size=14),
        "J": _arrow(-1.7, 1.1, -1.7, 1.8, w=2),
        "Jlab": _txt(r"$\vec{J}$", -2.05, 1.55, size=14),
        "arc": _arc(1.5, 1.45, 0.62, 12, 57, w=1),
        "arclab": _txt(r"$\theta_{kB}$", 2.02, 1.62, size=12),
        "footL": _txt("foot", -2.05, 0.22, size=10),
        "footR": _txt("foot", 1.75, 0.22, size=10),
        "Ldim": _ddim(-2.1, -0.4, 2.1, -0.4, w=1),
        "Llab": _txt("loop length $L$", 0.0, -0.72, size=11),
        "given": _txt(r"$n_e,\ T_e,\ T_i,\ B$ given", -3.0, 2.7, size=11, align="left"),
    }
    _ps_render("mhd", -3.2, 3.3, -0.95, 3.2, s,
               "Coronal magnetic-flux loop (MHD wave geometry)")


def other():  # squid axon cable segment + leaky-RC equivalent + scale bar
    s = {
        "axon": _rect(0.4, 1.4, 5.2, 1.1, w=2),
        "axoplasm": _txt("axoplasm", 3.0, 1.95, size=12),
        "segdim": _ddim(0.4, 2.75, 5.6, 2.75, w=1),
        "seglab": _txt("segment", 3.0, 2.95, size=11),
        "rdim": _ddim(0.1, 1.4, 0.1, 2.5, w=1),
        "rlab": _txt("$2R$", -0.3, 1.95, size=11),
        "rail": _line(1.4, -0.2, 4.6, -0.2, w=2),
        "rmcm": _txt(r"$R_m,\ C_m$ (per area)", 5.0, 0.4, size=11, align="left"),
        "raxial": _txt(r"$r_{\mathrm{axial}}$", 2.2, 1.58, size=11),
        "ions": _txt(r"ions: $[K^+],[Na^+],[Cl^-]_{\mathrm{in/out}}$ at $T$", 0.2, 3.4, size=11, align="left"),
        "scalebar": _line(0.4, -0.55, 1.4, -0.55, w=2),
        "scalelab": _txt("1 mm", 0.9, -0.82, size=10),
    }
    for idx, x in enumerate((1.4, 3.0, 4.6)):
        s[f"lead_{idx}"] = _line(x, 1.4, x, 0.7, w=1)
        s[f"rm_{idx}"] = _rect(x - 0.18, 0.35, 0.36, 0.35, w=1)
        s[f"cma_{idx}"] = _line(x - 0.25, 0.2, x + 0.25, 0.2, w=3)
        s[f"cmb_{idx}"] = _line(x - 0.25, 0.08, x + 0.25, 0.08, w=3)
        s[f"lead2_{idx}"] = _line(x, 0.0, x, -0.2, w=1)
    _ps_render("other", -0.6, 6.6, -1.0, 3.9, s,
               "Unmyelinated axon cable segment (leaky-RC)")


def photonics():  # diode-pumped microchip laser cavity
    s = {
        "pump": _rect(0.2, 1.0, 0.5, 0.8, w=2),
        "pumplab": _txt("pump\ndiode", 0.45, 0.5, size=10),
        "pumparr": _arrow(0.8, 1.4, 1.6, 1.4, w=2),
        "pumpP": _txt("pump $P$", 1.2, 1.62, size=11),
        "hr": _line(1.8, 0.7, 1.8, 2.1, w=3),
        "hrlab": _txt("HR\nmirror", 1.75, 2.4, size=10),
        "gain": _rect(2.2, 0.9, 1.8, 1.0, w=2),
        "gainlab": _txt("gain\ncrystal", 3.1, 1.4, size=11),
        "oc": _line(4.5, 0.7, 4.5, 2.1, w=3),
        "oclab": _txt("output coupler $R_{oc}$", 4.55, 2.45, size=10, align="left"),
        "outarr": _arrow(4.6, 1.4, 5.6, 1.4, w=2),
        "outlab": _txt("output", 5.75, 1.62, size=11, align="left"),
        "ldim": _ddim(1.8, 0.5, 4.5, 0.5, w=1),
        "llab": _txt("cavity $L$", 3.15, 0.25, size=11),
        "datasheet": _txt(r"$\tau_c,\ \sigma,\ \tau_2,\ \Lambda$ on datasheet", 0.1, 2.78, size=11, align="left"),
    }
    _ps_render("photonics", -0.2, 6.7, 0.0, 3.4, s, "Diode-pumped microchip laser cavity")


# ---- 9 DATA PLOTS (matplotlib — unchanged; pending apparatus redesign) --------
def _plot_ax(figsize=(5.4, 3.6)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.grid(True, which="both", ls=":", alpha=0.4)
    return fig, ax


def _save(fig, slug, title=None):
    if title:
        fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(_OUT / f"{slug}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def astrophysics():  # AGN spectral energy distribution (observed)
    fig, ax = _plot_ax()
    lognu = np.linspace(13, 19, 400)
    sed = (-0.0 - 0.5 * (lognu - 15.5) ** 2 + 0.9 * np.exp(-((lognu - 16.3) ** 2) / 0.6))
    ax.plot(lognu, sed, color="0.4", lw=1.2)
    pts = np.array([13.5, 14.6, 15.4, 16.3, 17.2, 18.4])
    ax.plot(pts, (-0.0 - 0.5 * (pts - 15.5) ** 2 + 0.9 * np.exp(-((pts - 16.3) ** 2) / 0.6)),
            "o", color="navy", ms=6, label="observed")
    ax.set_xlabel(r"$\log_{10}\,\nu$ [Hz]"); ax.set_ylabel(r"$\log_{10}\,\nu F_\nu$ (arb.)")
    ax.legend(loc="lower center", fontsize=9)
    _save(fig, "astrophysics", "AGN broadband SED  (M$_{BH}$, $\\dot M$ given separately)")


def condensed_matter():  # molar heat capacity C(T), log-log, two readable points
    fig, ax = _plot_ax()
    T = np.logspace(0, 2.7, 300); thetaD = 320.0
    C = 1944.0 * (T / thetaD) ** 3 / (1 + (T / thetaD) ** 3) * 3  # smooth Debye-like toward 3R
    C = np.minimum(C, 24.9)
    ax.loglog(T, C, color="0.4")
    for Tp in (12.0, 150.0):
        Cp = float(np.interp(Tp, T, C)); ax.plot(Tp, Cp, "s", color="crimson", ms=7)
        ax.annotate(f"({Tp:.0f} K, read C)", (Tp, Cp), fontsize=8, xytext=(4, -10), textcoords="offset points")
    ax.set_xlabel("T [K]"); ax.set_ylabel(r"molar $C$ [J mol$^{-1}$K$^{-1}$]")
    _save(fig, "condensed_matter", "Measured molar heat capacity (read two points)")


def cosmology():  # two-panel: Cepheid P-L + Type Ia light curve
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.3))
    P = np.logspace(0.3, 1.8, 40); Mw = -3.1 * np.log10(P / 10) - 2.43
    a1.semilogx(P, Mw, "-", color="0.5")
    a1.semilogx(P, Mw + np.random.default_rng(3).normal(0, 0.12, P.size), "o", ms=4, color="navy")
    a1.invert_yaxis(); a1.set_xlabel("Period [days]"); a1.set_ylabel(r"$M_W$ [mag]")
    a1.set_title("Cepheid P–L (Leavitt)", fontsize=9); a1.grid(True, ls=":", alpha=0.4)
    t = np.linspace(-15, 40, 200); m = 12.0 + 1.2 * (1 - np.exp(-((t) ** 2) / 80)) + 0.02 * np.clip(t, 0, None)
    a2.plot(t, m, color="0.4"); a2.plot(t[::12], m[::12], "o", ms=4, color="crimson")
    a2.invert_yaxis(); a2.set_xlabel("days from peak"); a2.set_ylabel("B mag")
    a2.set_title(r"Type Ia light curve ($\Delta m_{15}$)", fontsize=9); a2.grid(True, ls=":", alpha=0.4)
    _save(fig, "cosmology", "Distance-ladder inputs: P–L law + SN Ia light curve")


def general_relativity():  # cumulative periastron-time shift (discrete points only)
    fig, ax = _plot_ax()
    yr = np.linspace(0, 30, 16)
    shift = -0.0042 * yr ** 2  # parabolic trend, but only discrete observed points are drawn
    ax.plot(yr, shift + np.random.default_rng(5).normal(0, 0.03, yr.size), "o", color="navy", ms=5)
    ax.set_xlabel("epoch [yr]"); ax.set_ylabel("cumulative shift of periastron [s]")
    ax.annotate(r"$P_b,\ e,\ m_1, m_2$ given", (0.5, ax.get_ylim()[0] * 0.5), fontsize=9)
    _save(fig, "general_relativity", "Binary-pulsar periastron timing (observed points)")


def hep():  # fusion cross-section sigma(E_cm) log-log + calibration point
    fig, ax = _plot_ax()
    E = np.logspace(1.4, 3.0, 200)  # keV
    sigma = 1e-9 * np.exp(-31.0 / np.sqrt(E)) * 1e6  # Gamow-like rise (barn, arb.)
    ax.loglog(E, sigma, color="0.4")
    Ec = 100.0; sc = float(np.interp(Ec, E, sigma))
    ax.plot(Ec, sc, "s", color="crimson", ms=8)
    ax.annotate("calibration point\n(read E, σ)", (Ec, sc), fontsize=8, xytext=(6, -22), textcoords="offset points")
    ax.set_xlabel(r"$E_{cm}$ [keV]"); ax.set_ylabel(r"$\sigma$ [barn]")
    _save(fig, "hep", r"$^{14}$N(p,$\gamma$)$^{15}$O cross-section (underground accelerator)")


def medical():  # proton Bragg depth-dose curve
    fig, ax = _plot_ax()
    d = np.linspace(0, 22, 400); R = 18.0
    dose = 0.25 + 0.02 * d
    peak = np.exp(-((d - (R - 0.6)) ** 2) / (2 * 0.7 ** 2))
    dose = np.where(d < R, dose + 1.0 * peak, 1.0 * peak * np.exp(-(d - R) ** 2 / 0.2))
    ax.plot(d, dose, color="crimson")
    ax.axvline(R, ls=":", color="0.5"); ax.annotate("range R", (R, 0.1), fontsize=9)
    ax.set_xlabel("depth in water [cm]"); ax.set_ylabel("relative dose")
    ax.annotate(r"$E_0$ (beam energy) given", (1, 1.25), fontsize=9)
    _save(fig, "medical", "Pristine proton Bragg depth-dose curve")


def quantum():  # drive-amplitude calibration: E0 vs AWG code (linear)
    fig, ax = _plot_ax()
    code = np.arange(50, 1000, 70)
    E0 = 0.236 * code + np.random.default_rng(2).normal(0, 4, code.size)
    ax.plot(code, E0, "o", color="navy", ms=5)
    cc = np.array([code.min(), code.max()]); ax.plot(cc, 0.236 * cc, "-", color="0.5")
    ax.set_xlabel("AWG drive code [a.u.]"); ax.set_ylabel(r"peak field $E_0$ [V/m]")
    ax.annotate(r"dipole $d_{fi}$, detuning, $t$ given", (60, E0.max() * 0.92), fontsize=9)
    _save(fig, "quantum", "Control-line drive-amplitude calibration")


def soft_matter():  # zero-shear viscosity vs Mw, log-log master curve
    fig, ax = _plot_ax()
    Mw = np.logspace(3.5, 6.2, 300); Me = 2.0e4
    eta = np.where(Mw < Me, 1e-6 * Mw ** 1.0, 1e-6 * Me ** 1.0 * (Mw / Me) ** 3.4)
    ax.loglog(Mw, eta, color="0.4")
    ax.axvline(Me, ls=":", color="0.5"); ax.annotate(r"$M_e$ (entanglement)", (Me, eta.min() * 5), fontsize=8, rotation=90)
    Mop = 2.0e5; ax.plot(Mop, float(np.interp(Mop, Mw, eta)), "s", color="crimson", ms=7)
    ax.annotate("operating $M_w$", (Mop, float(np.interp(Mop, Mw, eta))), fontsize=8, xytext=(5, -16), textcoords="offset points")
    ax.set_xlabel(r"$M_w$ [g/mol]"); ax.set_ylabel(r"$\eta_0$ [Pa·s]")
    ax.annotate("slopes 1.0 → 3.4", (5e3, eta.max() * 0.3), fontsize=9)
    _save(fig, "soft_matter", "Zero-shear viscosity vs molecular weight")


def stat_mech():  # BEC cooling curves: N0/N and Cv/NkB vs T/Tc
    fig, ax = _plot_ax()
    t = np.linspace(0.05, 1.8, 300)
    n0 = np.where(t < 1, 1 - t ** 1.5, 0.0)
    cv = np.where(t < 1, 1.925 * t ** 1.5, 1.5 + 0.2 / t)
    ax.plot(t, n0, color="navy", label=r"$N_0/N$")
    ax.plot(t, cv / cv.max() * 0.9, color="crimson", label=r"$C_V/Nk_B$ (scaled)")
    ax.axvline(1.0, ls=":", color="0.5"); ax.annotate(r"$T_c$", (1.0, 0.05), fontsize=10)
    ax.set_xlabel(r"$T/T_c$"); ax.set_ylabel("value"); ax.legend(fontsize=9)
    ax.annotate("N, trap/box given", (0.1, 0.2), fontsize=9)
    _save(fig, "stat_mech", "Ideal Bose gas cooling curves")


_RENDERERS = {
    "applied": applied, "basic_physics": basic_physics, "computational": computational,
    "fluid_dynamics": fluid_dynamics, "mhd": mhd, "other": other, "photonics": photonics,
    "astrophysics": astrophysics, "condensed_matter": condensed_matter, "cosmology": cosmology,
    "general_relativity": general_relativity, "hep": hep, "medical": medical,
    "quantum": quantum, "soft_matter": soft_matter, "stat_mech": stat_mech,
}


def main() -> None:
    _OUT.mkdir(parents=True, exist_ok=True)
    _OUT2.mkdir(parents=True, exist_ok=True)
    for slug, fn in _RENDERERS.items():
        fn()
        shutil.copy(_OUT / f"{slug}.png", _OUT2 / f"{slug}.png")
        print(f"  rendered {slug}.png")
    print(f"done: {len(_RENDERERS)} figures -> {_OUT} (+ copy to {_OUT2})")


if __name__ == "__main__":
    main()
