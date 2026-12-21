"""Targeted rewrite of specific functions' `_return` literal (audit corrections).
FIXES maps func_name -> the exact new Python source for the _return value.
Edits are AST offset splices applied in reverse; validated by re-parse."""
import ast, io, sys

SRC = "data/File/physics_functions_01-06-2026.py"

FIXES = {
    # --- scalar unit corrections (adversarial audit, severity=wrong) ---
    "born_lande_lattice_energy": "'J/mol'",          # multiplies by N_A -> molar energy
    "phonon_dispersion_monatomic": "'rad/s'",        # angular frequency omega
    "phonon_dispersion_diatomic_acoustic": "'rad/s'",
    "phonon_dispersion_diatomic_optical": "'rad/s'",
    "lippmann_schwinger_equation": "'m'",            # scattering amplitude has length dim
    "cyclotron_frequency_em": "'rad/s'",             # omega_c = qB/m (angular)
    "em_divergence": "'V/m^2'",                      # div E; consistent with em_curl
    "alfven_wave_dispersion": "'rad/s'",             # omega = k*v_A (angular)
    "vlasov_complex_root": "'rad/s'",                # complex eigen-omega (angular)
    "jet_cone_radius": "'dimensionless'",            # m_jet/E_jet ratio
    "hertz_knudsen_evaporation": "'m^-2*s^-1'",      # molecular flux
    "specific_speed_pump": "'rpm*m^0.75*s^-0.5'",    # dimensional engineering N_s (matches twin)
    "bgk_relaxation": "'s^2*m^-6'",                  # df/dt of phase-space density (matches sibling)
    "imrt_dose_rate": "'Gy/min'",                    # dose RATE not dose
    "solar_neutrino_flux": "'m^-2*s^-1'",            # number flux density
    "photon_index_xray": "'cm^-2*s^-1*keV^-1'",      # photon flux density
    # --- misclassified multi-output (tuple) returner ---
    "power_spectral_density_welch": "('Hz', None)",  # scipy welch -> (f[Hz], Pxx[signal^2/Hz, unknown])
}


def line_starts(text):
    starts = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            starts.append(i + 1)
    return starts


def span(starts, node):
    return (starts[node.lineno - 1] + node.col_offset,
            starts[node.end_lineno - 1] + node.end_col_offset)


def main():
    src = io.open(SRC, encoding="utf-8").read()
    tree = ast.parse(src)
    starts = line_starts(src)
    edits = []
    done = set()
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or fn.name not in FIXES:
            continue
        call = None
        for d in fn.decorator_list:
            if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units":
                call = d
                break
        kw_ret = None
        for kw in (call.keywords if call else []):
            if kw.arg == "_return":
                kw_ret = kw
        if kw_ret is None:
            print(f"WARN {fn.name}: no _return kw found")
            continue
        s, e = span(starts, kw_ret.value)
        if src[s:e] != ast.get_source_segment(src, kw_ret.value):
            raise RuntimeError(f"{fn.name}: span mismatch")
        edits.append((s, e, FIXES[fn.name]))
        done.add(fn.name)

    for s, e, txt in sorted(edits, key=lambda t: t[0], reverse=True):
        src = src[:s] + txt + src[e:]
    ast.parse(src)
    io.open(SRC, "w", encoding="utf-8", newline="").write(src)
    print(f"applied {len(edits)} fixes")
    missing = set(FIXES) - done
    if missing:
        print("NOT FOUND:", missing)
    return 0


if __name__ == "__main__":
    sys.exit(main())
