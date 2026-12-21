import ast, re, sys
sys.stdout.reconfigure(encoding='utf-8')
path = 'data/File/physics_functions_01-06-2026.py'
src = open(path, encoding='utf-8').read()
names = {n.name for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}

# dangling target -> intended existing function (from 16-domain expert audit)
rename_map = {
    'hall_voltage': 'hall_sensor_voltage',
    'skyrmion_radius': 'skyrmion_radius_estimate',
    'structure_factor': 'structure_factor_fcc',
    'thermionic_emission': 'thermionic_emission_current',
    'langevin_paramagnetism': 'langevin_function',
    'bohr_radius': 'bohr_radius_value',
    'electron_diffraction': 'electron_diffraction_wavelength',
    'entanglement_entropy': 'entanglement_entropy_bipartite',
    'hydrogen_transition_wavelength': 'qm_hydrogen_transition_wavelength',
    'quantum_state_fidelity': 'quantum_fidelity',
    'spontaneous_emission_rate': 'einstein_a_coefficient',
    'stark_effect_quadratic': 'stark_effect_quadratic_hydrogen',
    'cosmological_redshift': 'cosmological_redshift_to_scale_factor',
    'synchrotron_radiation_power': 'synchrotron_radiation_power_relativistic',
    'mean_speed': 'mean_speed_maxwell',
    'nuclear_binding_energy': 'semi_empirical_mass_formula',
    'youngs_modulus': 'youngs_modulus_from_bulk_shear',
    'link_budget': 'link_budget_db',
    'drag_coefficient_sphere': 'drag_coefficient_sphere_empirical',
    'gravity_wave_phase_velocity': 'fluid_gravity_wave_phase',
    'kelvin_helmholtz_growth_rate': 'helmholtz_instability_growth',
    'cassie_baxter_equation': 'cassie_baxter_contact_angle',
    'accretion_disk_temperature': 'shakura_sunyaev_temperature',
    'hernquist_rotation_curve': 'astro_hernquist_rotation_curve',
    'character_orthogonality': 'other_character_orthogonality',
    'angular_diameter_distance': 'angular_diameter_distance_from_comoving',
    'lookback_time': 'lookback_time_lcdm',
    'luminosity_distance': 'luminosity_distance_from_comoving',
    'sz_thermal_decrement': 'sunyaev_zeldovich_temperature_decrement',
    'elastic_constant_hill_average': 'elastic_constant_voigt_average',  # closest existing (Voigt); Hill avg approximated
}

# verify targets exist; drop & report any that don't
valid, invalid = {}, {}
for k, v in rename_map.items():
    (valid if v in names else invalid)[k] = v
print("targets NOT found (skipped, treat as missing):", invalid if invalid else "none")

# apply ONLY within y_as_x: lines (single-line lists in this file)
lines = src.splitlines(keepends=True)
nrepl = 0
for i, ln in enumerate(lines):
    if re.match(r'\s*y_as_x:', ln):
        for k, v in valid.items():
            for q in ("'%s'" % k, '"%s"' % k):
                if q in ln:
                    ln = ln.replace(q, "'%s'" % v)
                    nrepl += 1
        lines[i] = ln
open(path, 'w', encoding='utf-8').write("".join(lines))
print(f"applied {nrepl} y_as_x token replacements ({len(valid)} rename rules)")

# recount dangling
src2 = open(path, encoding='utf-8').read()
names2 = {n.name for n in ast.parse(src2).body if isinstance(n, ast.FunctionDef)}
dangle = set()
for n in ast.parse(src2).body:
    if isinstance(n, ast.FunctionDef):
        doc = ast.get_docstring(n) or ""
        m = re.search(r"y_as_x:\s*(\[[^\]]*\])", doc)
        if m:
            for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", m.group(1)):
                t = a or b
                if t not in names2:
                    dangle.add(t)
print(f"dangling y_as_x targets remaining: {len(dangle)}")
print(sorted(dangle))