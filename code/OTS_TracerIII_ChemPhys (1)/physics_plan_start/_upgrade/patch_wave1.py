"""Patch wave-1 upgrades before applying:
  1. Undo 7 function-name drifts (agents renamed; restore original name in new+test).
  2. Restore rms_speed's dropped test setup (T, mp, vp).
  3. Add astrophysical constants (M_sun, R_sun, ...) as real oracle module globals.
Writes upgrades_wave1_patched.json."""
import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
LIVE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")

spec = json.load(open(os.path.join(UP, "upgrades_wave1.json"), encoding="utf-8"))
ups = spec["upgrades"]

# 1) name-drift: {original: drifted_name_the_agent_used}
DRIFT = {
    "astro_free_free_opacity": "astro_free_free_rosseland_opacity",
    "astro_supernova_remnant_radius": "astro_sedov_radius",
    "cosmo_supernova_hubble_diagram": "cosmo_distance_modulus",
    "biot_savart_vortex_filament": "biot_savart_induced_velocity",
    "kelvin_circulation_theorem": "kelvin_circulation_rate",
    "fluid_circulation_definition": "fluid_circulation",
    "fluid_mass_conservation_incompressible": "fluid_divergence",
}
fixed = 0
for u in ups:
    if u["name"] in DRIFT:
        dr = DRIFT[u["name"]]
        u["new"] = re.sub(r"\b" + re.escape(dr) + r"\b", u["name"], u["new"])
        u["test"] = re.sub(r"\b" + re.escape(dr) + r"\b", u["name"], u["test"])
        fixed += 1

# 2) rms_speed test setup
for u in ups:
    if u["name"] == "rms_speed":
        u["test"] = "T = 300.0\nmp = 4.65e-26\nvp = np.sqrt(2 * const.k * T / mp)\n" + u["test"]

# 3) astro constants header upgrade (anchor on the exact eV line)
src = open(LIVE, encoding="utf-8").read()
ev = re.search(r"^eV = const\.eV.*$", src, re.M).group(0)
astro = ev + """

# --- Astrophysical constants (IAU/CODATA nominal) ---
M_sun = 1.989e30               # solar mass, kg
R_sun = 6.957e8                # nominal solar radius, m
L_sun = 3.828e26               # nominal solar luminosity, W
M_earth = 5.9722e24            # Earth mass, kg
R_earth = 6.371e6              # mean Earth radius, m
M_jup = 1.89813e27             # Jupiter mass, kg
R_jup = 6.9911e7               # mean Jupiter radius, m
AU = 1.495978707e11            # astronomical unit, m
parsec = 3.0856775814913673e16 # parsec, m
light_year = 9.4607304725808e15 # light year, m"""
ups.insert(0, {
    "name": "header_astro_constants", "old": ev, "new": astro,
    "test": "assert abs(m.M_sun-1.989e30)<1e25 and abs(m.parsec-3.0857e16)<1e13 and abs(m.AU-1.496e11)<1e8",
})

json.dump({"upgrades": ups, "additions": []},
          open(os.path.join(UP, "upgrades_wave1_patched.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"name-drift fixed: {fixed}/7; rms_speed test patched; astro-constants header added")
print(f"total upgrades: {len(ups)}")
