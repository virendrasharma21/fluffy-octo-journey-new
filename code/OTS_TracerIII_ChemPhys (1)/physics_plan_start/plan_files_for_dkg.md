# Physics DKG Pipeline Plan

**Goal:** Replicate the finance DKG pipeline for physics. Produce the two input artifacts — `data/File/physics_functions_*.py` and `data/rag_checkpoints/*.pdf.json` — so the existing `orchestrate_knowledge_graph.py` pipeline can build the full DKG, constraint graph, and evaluation infrastructure.

**Date:** 2026-06-01
**Status:** Plan

---

## 1. What We Manually Create (Pipeline Inputs Only)

The `orchestrate_knowledge_graph.py` pipeline produces enrichment checkpoints, `dkg_enriched.json`, constraint graphs, and analyzed graphs automatically. We only supply:

| Artifact | Location | Format |
|---|---|---|
| **Equation file** | `data/File/physics_functions_*.py` | Single `.py`, one function per equation, domain/subdomain/function/y_as_x docstrings |
| **RAG book checkpoints** | `data/rag_checkpoints/*.pdf.json` | One JSON per reference PDF, per-function param enrichment |

Everything else (enrichment checkpoints, DKG, constraint graph, IR, analyzed graph) is pipeline output.

### Equation function format (matching finance exactly):

```python
def planck_radiation_law(frequency, temperature):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics', 'Blackbody Radiation']
    function: "Computes spectral radiance B(v,T) of a blackbody: B = (2hv^3/c^2) / (exp(hv/k_BT) - 1)"
    y_as_x: ['stefan_boltzmann_total_power', 'wien_peak_frequency', 'rayleigh_jeans_approximation']
    :param frequency: "Radiation frequency v in Hz"
    :param temperature: "Absolute temperature T of the blackbody in Kelvin"
    :return: "Spectral radiance B(v,T) in W/(m^2 sr Hz)"
    '''
    h = 6.62607015e-34
    c = 2.99792458e8
    k_B = 1.380649e-23
    return (2 * h * frequency**3 / c**2) / (np.exp(h * frequency / (k_B * temperature)) - 1)
```

### RAG checkpoint format (matching finance exactly):

```json
[
  {
    "function_name": "planck_radiation_law",
    "function_context": "Computes spectral radiance B(v,T) of a blackbody ...",
    "params": {
      "temperature": {
        "precise_description": "Absolute temperature of the blackbody in Kelvin ...",
        "canonical_names": ["temperature", "T", "blackbody temperature", "thermodynamic temperature"],
        "source_type": "measured",
        "physical_type": "temperature",
        "is_not": ["not color temperature", "not effective temperature", "not brightness temperature"],
        "valid_range": {"min": 0.01, "max": 1e8, "note": "From near absolute zero to stellar cores"},
        "edge_range": {"min": 1e-6, "max": 1e12, "note": "Extreme astrophysical or lab conditions"},
        "invalid_conditions": ["Temperature cannot be zero (division by zero in exponent)", "Negative temperature is unphysical for blackbody"]
      }
    }
  }
]
```

**Key field adaptation:** `economic_type` becomes `physical_type` with values: `length`, `time`, `mass`, `energy`, `temperature`, `velocity`, `acceleration`, `force`, `pressure`, `frequency`, `angular_frequency`, `wave_number`, `electric_field`, `magnetic_field`, `current`, `voltage`, `resistance`, `capacitance`, `inductance`, `charge`, `flux`, `cross_section`, `luminosity`, `power`, `entropy`, `angular_momentum`, `moment_of_inertia`, `density`, `viscosity`, `conductivity`, `permittivity`, `permeability`, `dimensionless`, `rate`, `probability`, `information`, `action`.

---

## 2. The 16 Physics Domains — Full Equation Catalog

### Domain 1: Condensed Matter Physics (~220 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Crystal Structure & Diffraction** | 20 | Bragg's law, structure factor, Debye-Waller factor, d-spacing (cubic/hexagonal/tetragonal/orthorhombic), atomic form factor, Laue condition, Ewald sphere, reciprocal lattice vectors, packing fraction (FCC/BCC/HCP/diamond), coordination number, Madelung constant, lattice energy (Born-Lande), pair distribution function, Scherrer equation (crystallite size), powder diffraction peak intensity, systematic absence rules, Bravais lattice volume, Wigner-Seitz cell volume, interplanar angle |
| **Electronic Band Theory** | 30 | Free electron dispersion, nearly-free electron gap, tight-binding dispersion (1D/2D/3D), Kronig-Penney model, Bloch theorem normalization, effective mass tensor, density of states (1D/2D/3D free electron), Fermi energy, Fermi velocity, Fermi wavelength, Fermi-Dirac distribution, chemical potential (T-dependence), Sommerfeld expansion, band gap (direct/indirect), Varshni equation (T-dependent gap), k.p effective mass, Kane model, Luttinger parameters, Van Hove singularity, joint density of states, optical absorption edge, Urbach tail, Moss rule, Burstein-Moss shift, Anderson localization length, mobility edge, Mott minimum metallic conductivity, Lifshitz transition |
| **Phonons & Lattice Dynamics** | 25 | Monatomic chain dispersion, diatomic chain dispersion (acoustic/optical), Debye model heat capacity, Einstein model heat capacity, Debye temperature, Debye cutoff frequency, phonon density of states (Debye), Gruneisen parameter, thermal expansion (Gruneisen), thermal conductivity (Callaway model), Umklapp scattering rate, phonon mean free path, Debye-Waller factor (temperature), Bose-Einstein phonon occupation, phonon group velocity, sound velocity from elastic constants, elastic constants (Voigt/Reuss/Hill averages), Christoffel equation, Klemens model (thermal resistance), anharmonic phonon lifetime, two-phonon density of states, isotope scattering rate, boundary scattering (Casimir limit), Kapitza resistance |
| **Superconductivity** | 25 | BCS energy gap (zero T), BCS gap equation (finite T), London penetration depth, Pippard coherence length, GL coherence length, GL order parameter equation, Ginzburg-Landau free energy, critical temperature (BCS), thermodynamic critical field Hc, lower critical field Hc1, upper critical field Hc2, Hc2 temperature dependence (WHH), flux quantum, fluxoid quantization, Josephson DC current, Josephson AC frequency, Josephson junction energy, SQUID critical current, SQUID voltage, Abrikosov vortex lattice spacing, vortex core energy, Bean critical state model, critical current density, McMillan formula (Tc), Allen-Dynes formula, Eliashberg coupling, specific heat jump (BCS), Meissner magnetization, penetration depth temperature dependence |
| **Magnetism** | 30 | Curie law susceptibility, Curie-Weiss law, Langevin function (paramagnetism), Brillouin function, Weiss molecular field, mean field Tc, Heisenberg exchange energy, Ising model energy, spin wave dispersion (ferromagnet), magnon heat capacity (T^3/2), Bloch T^(3/2) law, Stoner criterion, Stoner enhancement factor, RKKY interaction, Kondo temperature, Kondo resistivity, magnetic anisotropy energy (uniaxial/cubic), domain wall width, domain wall energy, coercive field (SW model), hysteresis loop area (energy loss), demagnetization factor, shape anisotropy, exchange length, exchange stiffness, ferromagnetic resonance frequency, spin-orbit coupling energy, Dzyaloshinskii-Moriya interaction, skyrmion radius, topological Hall effect, magnetic susceptibility (Pauli/Landau/Van Vleck), de Haas-van Alphen frequency |
| **Transport Phenomena** | 25 | Drude DC conductivity, Drude AC conductivity, Drude dielectric function, Hall coefficient, Hall mobility, Hall angle, magnetoresistance (classical/Kohler), Boltzmann conductivity (relaxation time), Seebeck coefficient, Peltier coefficient, Thomson coefficient, Kelvin relations, thermoelectric figure of merit ZT, thermoelectric efficiency, Mott formula (thermopower), Wiedemann-Franz law, Lorenz number, electrical resistivity (Bloch-Gruneisen), residual resistivity ratio, Matthiessen's rule, Fuchs-Sondheimer (thin film), quantum of conductance, Landauer formula, Sharvin resistance, tunnel magnetoresistance, giant magnetoresistance, anomalous Hall effect, spin Hall angle, Onsager reciprocal coefficients |
| **Semiconductor Physics** | 30 | Intrinsic carrier concentration, law of mass action, Fermi level (intrinsic/n-type/p-type), donor ionization fraction, acceptor ionization fraction, carrier mobility (lattice/impurity/total), Matthiessen's rule (mobility), drift velocity, diffusion coefficient (Einstein relation), diffusion length, minority carrier lifetime, recombination rate (SRH/Auger/radiative), surface recombination velocity, p-n junction built-in potential, depletion width (abrupt/graded), junction capacitance, diffusion capacitance, Shockley diode equation, reverse saturation current, ideality factor, breakdown voltage, Zener tunneling probability, avalanche multiplication, heterojunction band offset, quantum well energy levels, 2DEG density, quantum Hall resistance, Landau level energy, cyclotron effective mass, Shubnikov-de Haas oscillation frequency |
| **Dielectrics & Ferroelectrics** | 15 | Clausius-Mossotti relation, Lorentz local field, polarizability (electronic/ionic/orientational), dielectric constant (Debye model), dielectric loss tangent, Lyddane-Sachs-Teller relation, soft mode frequency, Curie-Weiss (ferroelectric), spontaneous polarization, piezoelectric coefficient, pyroelectric coefficient, electrocaloric effect, ferroelectric hysteresis, coercive field, electrostrictive coefficient |
| **Surfaces & Interfaces** | 10 | Work function, contact potential, Schottky barrier height, image charge potential, surface energy, surface tension, Young equation (contact angle), Kelvin equation (capillarity), Gibbs adsorption, surface plasmon dispersion |
| **Topological Matter** | 10 | Berry phase, Berry curvature, Chern number, Z2 invariant, quantum spin Hall conductance, topological surface state dispersion, Dirac cone velocity, Majorana zero mode energy, anomalous Hall conductivity (Berry), Thouless pump charge |

### Domain 2: Quantum Physics (~230 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Foundations & Formalism** | 30 | Time-independent Schrodinger equation, time-dependent Schrodinger equation, infinite square well energies/wavefunctions, finite square well (transcendental equation), harmonic oscillator energies/wavefunctions, hydrogen atom energies/wavefunctions, expectation value, variance, uncertainty principle (Heisenberg), generalized uncertainty relation, commutator of x and p, creation/annihilation operators, number operator eigenvalues, coherent state overlap, Ehrenfest theorem, probability current, continuity equation, density matrix (pure state), density matrix (mixed state), von Neumann entropy, purity, trace distance, fidelity, Wigner function, position-momentum Fourier pair, completeness relation, resolution of identity, Baker-Campbell-Hausdorff, Zassenhaus formula, Hellmann-Feynman theorem |
| **Angular Momentum & Spin** | 20 | Angular momentum eigenvalues (L^2, Lz), spherical harmonics, Clebsch-Gordan coefficients, Wigner 3j symbols, Wigner 6j symbols, Wigner-Eckart theorem, spin-1/2 matrices (Pauli), spin-1 matrices, spinor rotation, singlet/triplet states, spin addition, tensor operators, reduced matrix element, Lande g-factor, Zeeman splitting, Paschen-Back splitting, spin-orbit coupling, fine structure, Thomas precession, nuclear magneton |
| **Perturbation Theory** | 20 | First-order energy correction (non-degenerate), second-order energy correction, first-order wavefunction correction, degenerate perturbation (secular equation), Stark effect (linear hydrogen), Stark effect (quadratic), Zeeman effect (weak field), fine structure (hydrogen), hyperfine splitting (hydrogen), Lamb shift (leading order), Fermi golden rule, transition rate (dipole), selection rules (dipole), time-dependent perturbation (first order amplitude), Rabi oscillation frequency, Rabi formula (probability), Dyson series, interaction picture propagator, adiabatic theorem (Berry phase), Landau-Zener transition probability |
| **Scattering Theory** | 20 | Born approximation (first order), Born approximation (second order), partial wave expansion, phase shift, optical theorem, total cross-section from phase shifts, differential cross-section, Rutherford scattering, Mott scattering, Coulomb scattering amplitude, Breit-Wigner resonance, resonance width, s-wave scattering length, effective range expansion, Lippmann-Schwinger equation, T-matrix, S-matrix unitarity, scattering amplitude (Yukawa), hard sphere scattering, Ramsauer-Townsend effect, Levinson theorem |
| **WKB & Tunneling** | 12 | WKB wavefunction (classically allowed), WKB wavefunction (classically forbidden), WKB quantization condition, Bohr-Sommerfeld quantization, tunneling probability (rectangular barrier), tunneling probability (arbitrary barrier, WKB), Gamow factor, alpha decay lifetime, resonant tunneling (double barrier), tunnel current (Simmons), Fowler-Nordheim tunneling, Schwinger pair production rate |
| **Identical Particles & Second Quantization** | 15 | Slater determinant, exchange energy, Hartree-Fock equation, Koopman's theorem, Pauli exclusion (Fermi-Dirac), Bose-Einstein distribution, creation/annihilation (fermion anticommutator), creation/annihilation (boson commutator), field operator, number operator, Fock state, occupation number, Wick's theorem, normal ordering, BCS ground state |
| **Atomic & Molecular Physics** | 25 | Hydrogen-like atom energy, Rydberg constant, Rydberg formula, Bohr radius, Bohr velocity, transition dipole moment, oscillator strength, Einstein A coefficient, Einstein B coefficient, spontaneous emission rate, stimulated emission rate, absorption cross-section (line), natural linewidth, Doppler broadening, Voigt profile, pressure broadening (Lorentzian), Stark broadening, Saha ionization equation, Thomas-Fermi screening length, Thomas-Fermi energy, ionization energy (Hartree-Fock), electron affinity, electronegativity (Mulliken), molecular orbital energy (LCAO), Born-Oppenheimer potential energy, Franck-Condon factor, rotational energy levels, vibrational energy (harmonic), vibrational energy (Morse), rotational-vibrational coupling |
| **Quantum Information & Computing** | 25 | Qubit state (Bloch sphere parametrization), Pauli-X/Y/Z gates, Hadamard gate, phase gate, T gate, CNOT gate, Toffoli gate, controlled-U gate, swap gate, quantum teleportation fidelity, superdense coding capacity, entanglement entropy (bipartite), concurrence, negativity, Schmidt decomposition, Bell state, GHZ state, W state, Grover amplitude amplification, quantum Fourier transform, Shor period finding, quantum error correction (Steane code distance), depolarizing channel, amplitude damping channel, dephasing channel, quantum capacity, Holevo bound, no-cloning bound, entanglement distillation rate, quantum key distribution rate (BB84) |
| **Quantum Optics** | 18 | Jaynes-Cummings Hamiltonian, vacuum Rabi splitting, photon number distribution (coherent state), Poisson photon statistics, Mandel Q parameter, second-order correlation g^(2)(0), photon antibunching criterion, Hong-Ou-Mandel visibility, squeezed state variance, squeezing parameter, Wigner function (coherent state), Wigner function (Fock state), master equation (Lindblad), Purcell factor, cavity QED cooperativity, strong coupling condition, Dicke superradiance rate, Mollow triplet splitting |
| **Path Integrals** | 10 | Feynman path integral propagator, free particle propagator, harmonic oscillator propagator, semiclassical approximation, instanton action, partition function (path integral), Euclidean action, Wilson loop (lattice), Aharonov-Bohm phase, geometric phase (Pancharatnam) |
| **Relativistic Quantum Mechanics** | 15 | Klein-Gordon equation, Dirac equation, Dirac spinor, gamma matrices, Dirac current, spin-orbit (Dirac), Zitterbewegung frequency, Klein paradox (transmission), Dirac hydrogen energy levels, Lamb shift, anomalous magnetic moment (Schwinger), Compton scattering (Klein-Nishina), pair production threshold, positronium energy levels, Breit interaction |

### Domain 3: Basic Physics (~300 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Newtonian Mechanics** | 30 | Newton's second law, friction force (static/kinetic), drag force (Stokes/turbulent), projectile range, projectile max height, projectile time of flight, simple pendulum period, physical pendulum period, simple harmonic oscillator (x(t), v(t), energy), damped harmonic oscillator (underdamped/overdamped/critical), driven harmonic oscillator (amplitude, phase, resonance), Q-factor (oscillator), spring constant (series/parallel), center of mass, reduced mass, impulse-momentum theorem, work-energy theorem, power, mechanical advantage, moment of inertia (rod/disk/sphere/cylinder/hoop), parallel axis theorem, perpendicular axis theorem, torque, angular momentum, precession rate (gyroscope), rolling condition, Atwood machine acceleration, coupled pendulums (normal modes), elastic collision (1D velocities), inelastic collision |
| **Gravitation & Orbital Mechanics** | 20 | Newton's gravitational force, gravitational potential energy, gravitational field, gravitational potential, shell theorem, escape velocity, orbital velocity (circular), Kepler's third law, orbital period, orbital energy, vis-viva equation, Hohmann transfer delta-v, specific angular momentum, eccentricity, semi-major axis from energy, Roche limit, tidal force, tidal acceleration, gravitational binding energy, Lagrange point distances (L1/L2 approximate) |
| **Lagrangian & Hamiltonian Mechanics** | 25 | Lagrangian (T-V), Euler-Lagrange equation, generalized momentum, cyclic coordinate conservation, Hamiltonian (Legendre transform), Hamilton's equations, Poisson bracket, canonical commutation, Hamilton-Jacobi equation, action integral, Hamilton's principle, Noether current, energy conservation (time symmetry), momentum conservation (translation symmetry), angular momentum conservation (rotation symmetry), Liouville theorem, phase space density, adiabatic invariant, canonical transformation (generating function), normal mode frequencies, small oscillation matrix, Lagrangian (relativistic particle), Euler angles (kinetic energy), rigid body Euler equations, symmetric top precession |
| **Acoustics** | 25 | Speed of sound (ideal gas), speed of sound (solid rod), speed of sound (bulk solid), speed of sound (liquid), sound intensity, sound intensity level (dB), sound pressure level, acoustic impedance (specific), reflection coefficient (normal incidence), transmission coefficient (normal incidence), Doppler effect (moving source), Doppler effect (moving observer), Doppler effect (general), Mach number, Mach cone angle, resonant frequencies (open pipe), resonant frequencies (closed pipe), resonant frequencies (string), beat frequency, standing wave ratio, acoustic radiation pressure, Sabine reverberation time, Helmholtz resonator frequency, absorption coefficient, acoustic attenuation (viscous), sound transmission loss, coincidence frequency, acoustic near field distance, directivity index, sound power level |
| **Thermodynamics** | 35 | Ideal gas law, van der Waals equation, virial equation (second virial), compressibility factor, internal energy (ideal gas), enthalpy, work (isobaric/isochoric/isothermal/adiabatic), heat capacity (Cp, Cv), Cp - Cv (ideal gas), Cp/Cv ratio, adiabatic P-V relation, adiabatic T-V relation, polytropic process, Carnot efficiency, COP (refrigerator), COP (heat pump), entropy change (reversible), entropy change (ideal gas), Clausius inequality, Helmholtz free energy, Gibbs free energy, Maxwell relations (4), Clausius-Clapeyron equation, Antoine equation (vapor pressure), Joule-Thomson coefficient, inversion temperature, throttling (enthalpy conservation), mixing entropy (ideal), chemical potential, Gibbs phase rule, Gibbs-Duhem relation, fugacity, activity coefficient, osmotic pressure (van't Hoff), colligative properties (boiling point elevation, freezing point depression) |
| **Geometrical Optics** | 20 | Snell's law, critical angle, Brewster angle, thin lens equation, lensmaker's equation, magnification (lateral/angular), mirror equation, numerical aperture, f-number, depth of field, diopter power, thick lens equation, principal plane positions, nodal point positions, ABCD matrix (free space/thin lens/mirror/interface), ray transfer (system), Gaussian beam (waist/divergence/Rayleigh range/Gouy phase), beam parameter product, M-squared, Lagrange invariant |
| **Wave Optics** | 25 | Single slit diffraction (intensity), single slit minima, double slit interference (intensity), diffraction grating maxima, diffraction grating resolving power, circular aperture (Airy disk), Rayleigh criterion, Abbe diffraction limit, Michelson interferometer fringe spacing, Fabry-Perot free spectral range, Fabry-Perot finesse, Fabry-Perot transmission (Airy function), coherence length, coherence time, temporal coherence (linewidth), spatial coherence (van Cittert-Zernike), Fresnel equations (s-pol reflectance), Fresnel equations (p-pol reflectance), Fresnel equations (s-pol transmittance), Fresnel equations (p-pol transmittance), Malus law, Jones matrix (polarizer/waveplate/rotator), Stokes parameters, Mueller matrix, optical path length |
| **Electromagnetics — Statics** | 25 | Coulomb's law, electric field (point charge), electric field (dipole, on axis/perpendicular), electric field (infinite line), electric field (infinite plane), electric field (ring on axis), electric field (disk on axis), electric potential (point charge), electric potential (dipole), Gauss's law (sphere/cylinder/plane), capacitance (parallel plate/cylindrical/spherical), capacitance (series/parallel), energy stored in capacitor, energy density (electric field), dielectric constant, polarization, bound charge density, Biot-Savart law (wire segment), magnetic field (infinite wire), magnetic field (solenoid), magnetic field (toroid), magnetic field (loop on axis), magnetic field (Helmholtz coils), Ampere's law, magnetic vector potential |
| **Electromagnetics — Dynamics & Waves** | 30 | Faraday's law (EMF), motional EMF, inductance (solenoid/toroid/coaxial), mutual inductance, energy stored in inductor, energy density (magnetic field), LC oscillator frequency, RC time constant, RL time constant, RLC circuit (series resonance/impedance/Q-factor/bandwidth), RLC circuit (parallel resonance), impedance (R/L/C/series/parallel), phase angle, power factor, average power (AC), transformer voltage/current ratio, Maxwell's equations (differential/integral), wave equation (EM), EM wave velocity (medium), Poynting vector, radiation pressure, skin depth, waveguide cutoff frequency (rectangular TE/TM), waveguide phase/group velocity, characteristic impedance (transmission line), reflection coefficient (transmission line), VSWR, Smith chart (impedance transformation), antenna gain, dipole radiation power (Larmor formula), cyclotron frequency, plasma frequency |
| **Special Relativity** | 20 | Lorentz factor, time dilation, length contraction, relativistic velocity addition, relativistic momentum, relativistic kinetic energy, mass-energy equivalence, four-momentum, invariant mass, Mandelstam variables (s,t,u), Doppler effect (relativistic), relativistic beaming, aberration of light, Thomas precession, proper time, spacetime interval, Lorentz transformation (boost), rapidity, threshold energy (particle production), Compton wavelength |

### Domain 4: Applied Physics (~200 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Radio Physics & Antennas** | 25 | Friis transmission equation, radar range equation, antenna gain (directivity × efficiency), effective aperture, half-wave dipole impedance, half-wave dipole radiation pattern, antenna beamwidth, antenna bandwidth, link budget, free-space path loss, two-ray ground reflection, Okumura-Hata model, knife-edge diffraction loss, Fresnel zone radius, skin depth (conductor), waveguide cutoff (TE/TM modes), cavity resonator frequency, quality factor (cavity/circuit), modulation index (AM), Carson bandwidth (FM), Shannon channel capacity, Nyquist rate, noise figure, noise temperature, Planck noise formula |
| **Electronics Physics** | 30 | Shockley diode equation, diode reverse saturation current, diode junction capacitance, BJT Ebers-Moll model, BJT current gain (alpha/beta), BJT Early effect, MOSFET drain current (linear/saturation), MOSFET threshold voltage, MOSFET transconductance, MOSFET channel length modulation, subthreshold swing, CMOS inverter threshold, op-amp gain (inverting/non-inverting), gain-bandwidth product, slew rate, RC low-pass cutoff, RC high-pass cutoff, RLC bandpass Q-factor, Butterworth filter response, Chebyshev filter response, Johnson-Nyquist noise (voltage/power), shot noise, flicker noise (1/f), total noise (SNR), ADC quantization noise, DAC settling time, phase-locked loop bandwidth, VCO gain, Barkhausen criterion (oscillation), Colpitts oscillator frequency |
| **Plasma Physics** | 30 | Debye length, plasma frequency (electron/ion), Langmuir wave dispersion, ion acoustic wave dispersion, cyclotron frequency (electron/ion), Larmor radius (electron/ion), magnetic mirror ratio, plasma beta, Alfven velocity, Alfven wave dispersion, magnetosonic wave velocity, whistler wave dispersion, Bohm diffusion coefficient, classical diffusion (collisional), Spitzer resistivity, Spitzer conductivity, Coulomb collision frequency, Coulomb logarithm, Lawson criterion (DT fusion), fusion triple product, DT fusion cross-section (peak), bremsstrahlung power density, synchrotron radiation (cyclotron), plasma skin depth, Saha ionization equation, Debye number, plasma coupling parameter (Gamma), Landau damping rate, Vlasov equation (linearized), plasma dispersion function, child-Langmuir law (space charge), Paschen's law (breakdown), Townsend ionization coefficient |
| **Materials Science & Engineering** | 25 | Hooke's law (stress-strain), Young's modulus, shear modulus, bulk modulus, Poisson's ratio, elastic moduli relations, Voigt-Reuss-Hill averages, yield strength (Hall-Petch), Peierls-Nabarro stress, dislocation energy, Frank-Read source stress, creep rate (Arrhenius), diffusion coefficient (Arrhenius), Fick's first law (flux), Fick's second law (concentration profile), error function solution (diffusion), thermal conductivity (Wiedemann-Franz), Fourier heat conduction, thermal diffusivity, thermal stress, coefficient of thermal expansion, Griffith fracture criterion, stress intensity factor, fracture toughness, fatigue life (Basquin/Coffin-Manson), corrosion rate (Faraday), Nernst equation (corrosion potential) |
| **Semiconductor Devices** | 30 | p-n junction I-V, p-n junction built-in potential, depletion width (one-sided/symmetric), junction capacitance (voltage dependence), diffusion capacitance, breakdown voltage (avalanche/Zener), BJT collector current, BJT base current, BJT current gain, MOSFET threshold (body effect), MOSFET subthreshold current, MOSFET gate capacitance, MOSFET cutoff frequency, CMOS power dissipation (static/dynamic), CMOS propagation delay, solar cell I-V curve, solar cell open circuit voltage, solar cell short circuit current, solar cell fill factor, solar cell efficiency, Shockley-Queisser limit, LED internal quantum efficiency, LED external quantum efficiency, LED emission wavelength, laser threshold current, laser slope efficiency, photodetector responsivity, photodetector detectivity, photodetector NEP, quantum well laser gain |
| **Sensors & Transducers** | 15 | Thermocouple Seebeck voltage, RTD resistance (Callendar-Van Dusen), thermistor resistance (Steinhart-Hart), strain gauge factor, piezoresistive coefficient, piezoelectric voltage (d-coefficient), pyroelectric responsivity, bolometer NEP, Hall sensor voltage, capacitive sensor (gap/area), LVDT output, accelerometer sensitivity (MEMS), MEMS resonator frequency, optical encoder resolution, Geiger-Muller dead time |
| **Photovoltaics (detailed)** | 15 | Detailed balance efficiency, photocurrent density (AM1.5 spectrum integration), dark current density (diffusion model), open circuit voltage (temperature dependence), series resistance effect on fill factor, shunt resistance effect, spectral response, external quantum efficiency, internal quantum efficiency, tandem cell current matching, concentrator cell efficiency, temperature coefficient (Voc, Isc, efficiency), degradation rate, energy yield (kWh/kWp), performance ratio |
| **Nuclear Engineering** | 15 | Four-factor formula (k-eff), six-factor formula, neutron diffusion equation, diffusion length, migration length, criticality condition, buckling (geometric/material), reflector savings, Doppler coefficient, void coefficient, xenon poisoning (equilibrium concentration), fuel burnup, decay heat (Way-Wigner), shielding (attenuation), dose rate (point source) |

### Domain 5: High Energy & Particle Physics (~180 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Nuclear Structure** | 25 | Semi-empirical mass formula (Bethe-Weizsacker — volume/surface/Coulomb/asymmetry/pairing terms), binding energy per nucleon, separation energy (proton/neutron), Q-value, nuclear radius, nuclear density, Coulomb barrier height, Gamow tunneling factor, Geiger-Nuttall law, liquid drop fission barrier, shell model energy levels, spin-orbit splitting, magic numbers, nuclear magnetic moment (Schmidt), electric quadrupole moment, nuclear form factor, charge distribution (Woods-Saxon), neutron-proton ratio (stability), Weisskopf single-particle estimates (E1/M1/E2), nuclear level density (Fermi gas), pairing energy, mirror nuclei mass difference |
| **Radioactive Decay** | 20 | Decay constant, half-life, mean lifetime, activity, specific activity, Bateman equations (decay chain), secular equilibrium, transient equilibrium, alpha decay energy, alpha decay half-life (Viola-Seaborg), beta decay Q-value, beta spectrum (Fermi theory), ft value, electron capture Q-value, gamma transition rate (Weisskopf), internal conversion coefficient, isomeric transition, branching ratio, cumulative yield, dose from intake (committed dose) |
| **Nuclear Reactions** | 20 | Reaction Q-value, threshold energy (lab frame), center-of-mass energy, cross-section (geometric), Breit-Wigner cross-section (resonance), 1/v law (thermal neutron capture), Rutherford scattering cross-section, Mott scattering (nuclear), Coulomb excitation probability, compound nucleus formation, evaporation spectrum, fission fragment mass distribution, prompt neutron multiplicity, fission energy release, fusion cross-section (parameterized), Gamow peak energy, Gamow window width, S-factor, astrophysical reaction rate, thermonuclear reaction rate |
| **QED** | 20 | QED vertex factor, electron propagator, photon propagator, Compton scattering (Klein-Nishina), Thomson scattering cross-section, Rayleigh scattering cross-section, pair production cross-section, Bremsstrahlung cross-section, Bethe-Heitler formula, Moller scattering, Bhabha scattering, electron self-energy (one-loop), vacuum polarization (Uehling), anomalous magnetic moment (Schwinger correction), Lamb shift (leading log), running coupling constant (QED), Landau pole, Delbrück scattering, photon-photon scattering (Euler-Heisenberg), Schwinger critical field |
| **QCD & Hadrons** | 20 | QCD running coupling (one-loop/two-loop), Lambda_QCD, asymptotic freedom condition, quark model (constituent masses), hadron mass (constituent quark), meson mass formula, baryon mass formula, Gell-Mann-Okubo mass formula, color factor (Casimir), Altarelli-Parisi splitting functions (leading order), DGLAP evolution, fragmentation function, Bjorken scaling, structure function sum rules, R-ratio (e+e- to hadrons), jet cross-section (leading order), string tension, Cornell potential, Regge trajectory, pion decay constant |
| **Electroweak & Standard Model** | 25 | Fermi coupling constant, Weinberg angle (sin^2 theta_W), W boson mass, Z boson mass, W-Z mass relation, Higgs VEV, Higgs mass, Yukawa coupling, fermion mass from Higgs, CKM matrix parameterization, Wolfenstein parameterization, Jarlskog invariant, beta decay rate (V-A), muon decay rate, muon lifetime, pion decay rate, tau lifetime, neutrino oscillation probability (two-flavor/three-flavor), PMNS matrix, mass-squared difference, CP violation parameter, rho parameter, S/T/U parameters, proton decay rate (GUT estimate), anomalous magnetic moment g-2 (leading hadronic), GIM suppression factor |
| **Accelerator Physics** | 15 | Beam energy (fixed target vs collider), center-of-mass energy, luminosity (collider), luminosity (integrated), synchrotron radiation power, critical frequency (synchrotron), betatron oscillation, tune, chromaticity, beam emittance, beta function, beam-beam parameter, Touschek lifetime, RF bucket acceptance, transition gamma |
| **Detector Physics** | 15 | Bethe-Bloch energy loss (dE/dx), Landau distribution (most probable loss), radiation length, critical energy (electron), Moliere radius, Cherenkov angle, Cherenkov threshold, transition radiation photons, calorimeter energy resolution (stochastic/noise/constant), tracking resolution (multiple scattering), time-of-flight mass identification, dE/dx particle identification, electromagnetic shower depth, hadronic shower length, detector efficiency (acceptance × reconstruction) |

### Domain 6: Computational Physics (~150 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **ODE Solvers** | 18 | Euler method (forward/backward), midpoint method, Heun's method, Runge-Kutta 4th order, embedded RK (Dormand-Prince), adaptive step size, Verlet integration, velocity Verlet, leapfrog, Stormer-Verlet (symplectic), implicit Euler, Crank-Nicolson (trapezoidal), BDF methods (stiff ODEs), shooting method, boundary value problem (relaxation), Richardson extrapolation, Romberg integration, Gaussian quadrature (weights/nodes) |
| **PDE Solvers** | 18 | Finite difference (forward/backward/central), Laplacian (5-point/9-point stencil), CFL condition (advection/diffusion/wave), Lax-Friedrichs scheme, Lax-Wendroff scheme, upwind scheme, FTCS scheme, ADI method, spectral method (FFT Poisson), Gauss-Seidel iteration, successive over-relaxation (SOR), multigrid (V-cycle), Chebyshev spectral differentiation, method of lines, immersed boundary, level set method, split-step Fourier, absorbing boundary condition |
| **Monte Carlo Methods** | 20 | Monte Carlo integration (mean/variance), importance sampling, Metropolis acceptance probability, Metropolis-Hastings ratio, detailed balance, Markov chain autocorrelation, Wang-Landau update, Ising model energy, Ising magnetization, Ising critical temperature (2D exact), Wolff cluster probability, Swendsen-Wang algorithm, path integral Monte Carlo (action), variational Monte Carlo (energy), diffusion Monte Carlo (branching), quantum Monte Carlo (sign problem), random walk displacement, percolation threshold (site/bond), bootstrap error estimate, jackknife estimator |
| **Molecular Dynamics** | 20 | Lennard-Jones potential, Morse potential, Buckingham potential, Coulomb sum (Ewald — real/reciprocal/self), particle mesh Ewald, velocity Verlet (MD), Nose-Hoover thermostat, Berendsen thermostat/barostat, Andersen thermostat, Parrinello-Rahman barostat, radial distribution function g(r), mean square displacement, diffusion coefficient (Einstein), Green-Kubo (viscosity/thermal conductivity/diffusion), virial pressure, pair correlation function, static structure factor S(q), intermediate scattering function F(q,t), velocity autocorrelation, SHAKE/RATTLE constraint |
| **Density Functional Theory** | 18 | Kohn-Sham equation, Hohenberg-Kohn functional, Thomas-Fermi kinetic energy, exchange energy (Dirac), correlation energy (LDA — Ceperley-Alder/PZ/VWN), exchange-correlation (GGA — PBE), Hartree energy, self-consistent field convergence, plane wave cutoff energy, Monkhorst-Pack k-point grid, Hellmann-Feynman force, stress tensor, band structure from eigenvalues, density of states from eigenvalues, Fermi surface, total energy (DFT), Pulay force correction, DFT+U correction |
| **Finite Element Methods** | 15 | Weak form (Galerkin), shape functions (linear/quadratic/cubic), stiffness matrix (element), mass matrix (element), load vector, assembly (global matrices), boundary conditions (Dirichlet/Neumann/Robin), element error estimator (ZZ), mesh convergence (h-refinement/p-refinement), eigenvalue problem (vibration modes), Newmark time integration, generalized alpha method, isoparametric mapping, Jacobian determinant, numerical integration (Gauss points) |
| **Lattice & Field Methods** | 12 | Wilson gauge action, plaquette operator, Wilson loop, Polyakov loop, lattice spacing from string tension, continuum limit extrapolation, Wilson fermion action, staggered fermion action, domain wall fermion mass, heatbath update, overrelaxation, HMC (hybrid Monte Carlo) acceptance |
| **Optimization & Linear Algebra** | 12 | Conjugate gradient, GMRES, Lanczos eigenvalue, power method, singular value decomposition, QR decomposition, LU decomposition, Cholesky decomposition, condition number, iterative refinement, gradient descent (learning rate), L-BFGS |
| **Signal Processing** | 12 | Discrete Fourier transform, FFT (Cooley-Tukey), power spectral density, Wiener-Khinchin theorem, convolution theorem, Nyquist frequency, aliasing frequency, windowing functions (Hann/Hamming/Blackman), zero-padding interpolation, Welch method (PSD estimate), autocorrelation function, cross-correlation |

### Domain 7: Fluid Dynamics (~200 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Fundamentals** | 25 | Continuity equation, Navier-Stokes equation (incompressible), Euler equation (inviscid), Bernoulli equation (steady/unsteady), pressure coefficient, dynamic pressure, stagnation pressure, stagnation temperature, Mach number, Reynolds number, Strouhal number, Froude number, Weber number, Peclet number, Grashof number, Rayleigh number, Nusselt number, Prandtl number, Schmidt number, Sherwood number, Knudsen number, Stokes number, Dean number, Ekman number, Richardson number |
| **Viscous & Internal Flow** | 25 | Poiseuille flow (velocity profile/flow rate/pressure drop), Couette flow (velocity profile), Hagen-Poiseuille equation, Darcy-Weisbach equation, Moody friction factor (laminar/Colebrook), minor loss coefficient, hydraulic diameter, entrance length, Stokes drag, Oseen correction, drag coefficient (sphere — Stokes/Newton/empirical), terminal velocity, Blasius boundary layer thickness, boundary layer displacement thickness, momentum thickness, shape factor, skin friction coefficient (laminar/turbulent), von Karman momentum integral, Falkner-Skan similarity, Blasius friction factor, Manning equation, Chezy equation, pipe network (Hardy-Cross), water hammer pressure, cavitation number |
| **Compressible Flow** | 25 | Speed of sound (ideal gas), Mach number, isentropic flow relations (T/P/rho ratios), normal shock relations (pressure/temperature/density/Mach/entropy jump), oblique shock angle, Prandtl-Meyer expansion angle, Rayleigh flow (heat addition), Fanno flow (friction), choked flow condition, mass flow rate (compressible), area-velocity relation (quasi-1D), Laval nozzle (throat condition), Pitot tube (subsonic/supersonic), shock tube relations, Taylor-Sedov blast wave, Chapman-Jouguet detonation velocity, Rankine-Hugoniot relations, acoustic impedance (gas), sound attenuation (classical), Stokes-Kirchhoff attenuation, Lighthill acoustic analogy, jet noise scaling, sonic boom overpressure, drag divergence Mach number, Prandtl-Glauert correction |
| **Turbulence** | 25 | Reynolds decomposition, Reynolds stress tensor, turbulent kinetic energy (TKE), turbulent dissipation rate, Kolmogorov microscale (length/time/velocity), Kolmogorov energy spectrum (E(k) ~ k^-5/3), Taylor microscale, integral scale, turbulent viscosity (mixing length), Prandtl mixing length, Smagorinsky model, k-epsilon model (transport equations), k-omega model, log-law of the wall (velocity profile), friction velocity, wall units (y+, u+), buffer layer thickness, law of the wake (Coles), turbulent Prandtl number, eddy diffusivity, Richardson criterion (stratified turbulence), turbulent flame speed, Damkohler number, turbulent Schmidt number, LES filter width |
| **Potential & Vortex Flow** | 15 | Stream function, velocity potential, Laplace equation (potential flow), uniform flow, source/sink, doublet, point vortex (velocity field), vortex sheet, Rankine vortex, Lamb-Oseen vortex, Biot-Savart law (vortex filament), Helmholtz vortex theorems, Kelvin circulation theorem, Kutta-Joukowski theorem (lift), Blasius theorem |
| **Geophysical & Rotating Flows** | 15 | Coriolis acceleration, Rossby number, geostrophic balance, thermal wind, Ekman spiral (velocity profile), Ekman layer thickness, Ekman pumping velocity, Sverdrup balance, Rossby wave dispersion, shallow water equations, gravity wave dispersion (deep/shallow), capillary wave dispersion, group velocity (gravity waves), Stokes drift, internal wave dispersion (stratified) |
| **Multiphase & Interfacial** | 15 | Young-Laplace equation, capillary pressure, capillary length, capillary rise (Jurin's law), Marangoni stress, Rayleigh-Plateau instability (wavelength), droplet terminal velocity, Stokes rising bubble, sedimentation velocity (Stokes), hindered settling, fluidization velocity, Ergun equation (packed bed), Darcy's law (porous media), Brinkman equation, Kozeny-Carman permeability |
| **Heat & Mass Transfer** | 20 | Fourier conduction (1D/radial), thermal resistance (series/parallel), convection (Newton's cooling), Nusselt correlation (flat plate laminar/turbulent), Nusselt correlation (pipe laminar/turbulent), Nusselt (natural convection — vertical/horizontal plate), Churchill-Chu correlation, Dittus-Boelter correlation, fin efficiency (uniform/tapered), LMTD (heat exchanger), effectiveness-NTU, radiation view factor (parallel plates, perpendicular rectangles), radiosity, Stefan-Boltzmann net radiation, Fick's first law (mass), Fick's second law (mass), Sherwood correlation, Lewis number relation, wet bulb temperature, evaporation rate (Hertz-Knudsen) |
| **Aerodynamics** | 20 | Lift coefficient, drag coefficient, lift force, drag force, moment coefficient, aspect ratio, induced drag (Prandtl), Oswald efficiency factor, lift curve slope (thin airfoil), zero-lift angle, stall angle, drag polar, L/D ratio, thrust equation, specific impulse, Tsiolkovsky rocket equation, range equation (Breguet), endurance equation, wing loading, power required (flight) |
| **Non-Newtonian & Complex Fluids** | 10 | Power-law model (viscosity), Bingham plastic (yield stress), Carreau model, Herschel-Bulkley model, Oldroyd-B model (viscoelastic), Deborah number, Weissenberg number, first normal stress difference, extensional viscosity (Trouton ratio), thixotropic recovery time |

### Domain 8: Statistical Mechanics (~160 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Ensembles & Foundations** | 25 | Boltzmann entropy, Gibbs entropy, microcanonical partition function, canonical partition function, grand canonical partition function, Helmholtz free energy (from Z), Gibbs free energy, grand potential, average energy (canonical), energy fluctuations (canonical), particle number fluctuations (grand canonical), pressure (from partition function), equipartition theorem, Stirling approximation, multinomial coefficient, Boltzmann distribution, Gibbs factor, fugacity, chemical potential (ideal gas), Legendre transform relations, fluctuation-dissipation theorem, Jarzynski equality, Crooks fluctuation theorem, maximum entropy principle, information entropy (Shannon) |
| **Quantum Statistics** | 20 | Fermi-Dirac distribution, Bose-Einstein distribution, Fermi energy (T=0), chemical potential (Fermi gas, low T), electronic heat capacity (Sommerfeld), Pauli paramagnetic susceptibility, Landau diamagnetic susceptibility, white dwarf electron pressure, Bose-Einstein condensation temperature, BEC fraction, BEC heat capacity, phonon occupation (Planck), Debye model heat capacity (integral form), Einstein model heat capacity, photon gas energy density, photon gas pressure, Stefan-Boltzmann from partition function, Planck distribution, Casimir effect (force/energy), ideal quantum gas virial expansion |
| **Kinetic Theory** | 20 | Maxwell-Boltzmann speed distribution, most probable speed, mean speed, rms speed, Maxwell-Boltzmann energy distribution, molecular flux (effusion), effusion rate, mean free path, collision frequency, collision cross-section, viscosity (kinetic theory), thermal conductivity (kinetic theory), diffusion coefficient (kinetic theory), Boltzmann transport equation (relaxation time), Drude model from kinetic theory, Chapman-Enskog viscosity, Sutherland formula (viscosity), Knudsen diffusion, Burnett equations, Boltzmann H-theorem |
| **Phase Transitions & Critical Phenomena** | 25 | Ising model (1D exact partition function), Ising model (2D Onsager Tc), Ising critical exponents (mean field: alpha/beta/gamma/delta/nu/eta), mean field equation of state, Landau free energy (order parameter), Landau critical exponents, Ginzburg criterion, scaling relations (Rushbrooke/Widom/Fisher/Josephson), universality (correlation length exponent), renormalization group (beta function), block spin transformation, Kadanoff scaling, Wilson-Fisher fixed point (epsilon expansion), correlation function (power law at Tc), susceptibility divergence, specific heat divergence, order parameter (below Tc), nucleation rate (classical), critical droplet radius, spinodal decomposition (Cahn-Hilliard), Clausius-Clapeyron (first order), latent heat, Lee-Yang theorem, Mermin-Wagner theorem condition, Kosterlitz-Thouless transition temperature |
| **Classical Gases & Liquids** | 15 | Ideal gas equation of state, van der Waals equation, critical point (van der Waals), reduced equation of state (law of corresponding states), virial expansion (second/third coefficients), Lennard-Jones second virial, Boyle temperature, Joule-Thomson inversion, compressibility factor, pair distribution function g(r), Ornstein-Zernike equation, Percus-Yevick closure, hard sphere equation of state (Carnahan-Starling), structure factor S(k), isothermal compressibility (from S(0)) |
| **Polymers & Soft Matter (statistical)** | 12 | Random walk end-to-end distance, radius of gyration, Flory exponent, self-avoiding walk (SAR), Flory-Huggins mixing free energy, chi parameter, spinodal condition (polymer blend), polymer brush height (Alexander-de Gennes), reptation time, Rouse model (relaxation), tube diameter, entanglement molecular weight |
| **Non-equilibrium Statistical Mechanics** | 15 | Master equation, Fokker-Planck equation, Langevin equation, fluctuation-dissipation theorem, Kramers escape rate, Arrhenius rate, Onsager regression hypothesis, Green-Kubo relations (transport coefficients), linear response (Kubo formula), detailed balance, entropy production rate, Prigogine minimum entropy production, Boltzmann equation (collision integral), BGK approximation, Zubarev non-equilibrium statistical operator |
| **Stochastic Processes** | 12 | Brownian motion (MSD), diffusion equation (probability), Ornstein-Uhlenbeck process, first passage time (1D diffusion), survival probability, Kramers-Moyal expansion, Chapman-Kolmogorov equation, Wiener process, Ito calculus (stochastic integral), Stratonovich calculus, Levy flight (step distribution), anomalous diffusion (MSD ~ t^alpha) |

### Domain 9: Soft Matter Physics (~130 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Polymer Physics** | 25 | Freely jointed chain (end-to-end, Rg), freely rotating chain, worm-like chain (Kratky-Porod), persistence length, Kuhn length, Flory radius (good solvent), theta solvent, excluded volume parameter, Flory-Huggins free energy, chi parameter (Hildebrand), osmotic pressure (polymer solution — virial), Zimm model (hydrodynamic), Rouse model (viscoelastic), reptation model (De Gennes), tube model (Doi-Edwards), stress relaxation modulus, storage/loss modulus, zero-shear viscosity, intrinsic viscosity (Mark-Houwink), molecular weight distribution (Schulz-Zimm), polydispersity index, gel point (Flory-Stockmayer), rubber elasticity (affine/phantom), swelling ratio (Flory-Rehner), polyelectrolyte Manning condensation |
| **Colloids & Suspensions** | 20 | DLVO potential (van der Waals + electrostatic), Hamaker constant, van der Waals interaction (sphere-sphere/sphere-plate), electrostatic double layer (Debye-Huckel), zeta potential, electrophoretic mobility (Smoluchowski/Huckel), sedimentation coefficient, Stokes-Einstein diffusion, Peclet number (colloidal), critical coagulation concentration (Schulze-Hardy), Fuchs stability ratio, Smoluchowski coagulation rate, Ostwald ripening rate (LSW theory), depletion interaction (Asakura-Oosawa), hard sphere phase diagram (Carnahan-Starling), colloidal crystal spacing, optical trapping force, dynamic light scattering (autocorrelation), hydrodynamic radius, Kramers-Kronig (optical constants) |
| **Liquid Crystals** | 15 | Maier-Saupe order parameter, nematic-isotropic transition temperature, Frank elastic free energy (splay/twist/bend), Freedericksz transition threshold, cholesteric pitch, SmA layer spacing, anchoring energy, Leslie-Ericksen viscosity, Miesowicz viscosities, electro-optic response time, birefringence, Landau-de Gennes free energy, defect core energy, escape radius, surface anchoring extrapolation length |
| **Membranes & Vesicles** | 15 | Helfrich bending energy, bending modulus, Gaussian curvature modulus, spontaneous curvature, membrane tension, vesicle shape (reduced volume), budding transition, tubulation force, membrane fluctuation spectrum, persistence length (membrane), pore formation energy, electroporation threshold, osmotic pressure (vesicle), membrane viscosity (Saffman-Delbruck), lateral diffusion coefficient |
| **Surfactants & Self-Assembly** | 12 | Critical micelle concentration (CMC), micelle aggregation number, packing parameter (Israelachvili), HLB number, surface tension (Gibbs adsorption), Szyszkowski equation, Langmuir adsorption isotherm, BET isotherm, Gibbs elasticity, Marangoni number, film drainage rate (Reynolds), disjoining pressure |
| **Gels & Networks** | 10 | Gel fraction (Flory-Stockmayer), elastic modulus (rubber elasticity), swelling ratio, mesh size, sol-gel transition, percolation threshold, fractal dimension (gel network), creep compliance, stress relaxation, Maxwell model (viscoelastic) |
| **Wetting & Interfaces** | 10 | Young equation (contact angle), Young-Dupre work of adhesion, Wenzel equation (rough surface), Cassie-Baxter equation (heterogeneous), capillary rise (Jurin), spreading coefficient, Zisman critical surface tension, line tension, contact angle hysteresis, capillary bridge force |
| **Active Matter** | 10 | Self-propulsion velocity (Janus particle), run-and-tumble (MSD), active Brownian motion (MSD), active pressure, motility-induced phase separation (MIPS condition), Vicsek model (order parameter), Toner-Tu equations, active nematic defect velocity, swimmer pusher/puller flow field, active stress |
| **Granular Matter** | 8 | Coulomb friction (yield), angle of repose, Janssen effect (silo pressure), inertial number, Bagnold scaling, granular temperature, coefficient of restitution, segregation (Brazil nut) |

### Domain 10: General Relativity (~140 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Differential Geometry & Tensors** | 20 | Metric tensor (Minkowski/Schwarzschild/Kerr/FLRW), line element, proper time, proper distance, Christoffel symbols (from metric), geodesic equation, parallel transport, Riemann curvature tensor, Ricci tensor, Ricci scalar, Einstein tensor, Weyl tensor, Kretschmer scalar, covariant derivative, Lie derivative, Killing equation, Bianchi identity, Gauss-Codazzi equations, extrinsic curvature, ADM decomposition |
| **Einstein Field Equations** | 15 | Einstein field equations (with cosmological constant), stress-energy tensor (perfect fluid/dust/radiation/vacuum/EM), energy conditions (weak/strong/dominant/null), Tolman-Oppenheimer-Volkoff equation, Birkhoff's theorem, junction conditions (Israel), linearized Einstein equations, Newtonian limit, post-Newtonian expansion (1PN), parameterized post-Newtonian (PPN) parameters, Brans-Dicke field equation |
| **Schwarzschild Geometry** | 20 | Schwarzschild metric, Schwarzschild radius, gravitational redshift, gravitational time dilation, orbital equation (effective potential), ISCO radius, photon sphere radius, light deflection angle (weak/strong field), Shapiro time delay, orbital precession (perihelion), radial free fall (proper time), Eddington-Finkelstein coordinates, Kruskal-Szekeres coordinates, Penrose diagram, surface gravity, Hawking temperature, Bekenstein-Hawking entropy, Hawking radiation power, black hole evaporation time, Unruh temperature |
| **Kerr Geometry & Rotating BH** | 15 | Kerr metric, Boyer-Lindquist coordinates, ergosphere radius, Kerr ISCO (prograde/retrograde), Kerr photon orbit, frame dragging (Lense-Thirring), Penrose process energy extraction, Blandford-Znajek power, Kerr-Newman charge, angular momentum (Kerr), irreducible mass, Christodoulou mass formula, Penrose inequality, cosmic censorship (Thorne hoop), spin parameter bounds |
| **Gravitational Waves** | 20 | Gravitational wave strain (h+, hx), quadrupole formula (power), chirp mass, orbital decay rate (Peters formula), gravitational wave frequency (binary), GW luminosity, GW energy flux, inspiral waveform (leading order), merger frequency, ringdown frequency (QNM), ringdown damping time, LIGO strain sensitivity, SNR (matched filter), Fisher matrix (parameter estimation), GW memory effect, stochastic GW background (Omega_GW), pulsar timing array sensitivity, LISA sensitivity curve, gravitational wave energy density, number of GW cycles (inspiral) |
| **Gravitational Lensing** | 12 | Einstein radius, deflection angle (point mass), deflection angle (SIS), lens equation, magnification (point lens), magnification (SIS), time delay (lensing), Fermat potential, critical curve, caustic, microlensing light curve (Paczynski), weak lensing shear |
| **Experimental Tests** | 10 | Pound-Rebka shift, GPS relativistic correction, Gravity Probe B (geodetic/frame-dragging precession), binary pulsar orbital decay (Hulse-Taylor), equivalence principle (Eotvos parameter), Nordtvedt effect, gravitational wave detection (strain), Sagnac effect, de Sitter precession, perihelion precession (Mercury) |
| **Alternative & Extended Gravity** | 10 | f(R) gravity field equation, Brans-Dicke scalar, massive graviton (Yukawa), Kaluza-Klein extra dimension, Randall-Sundrum brane tension, Gauss-Bonnet correction, Chern-Simons gravity, dRGT massive gravity, scalar-tensor coupling, Vainshtein radius |
| **Numerical Relativity** | 10 | BSSN formulation (conformal factor), puncture initial data (Brill-Lindquist), Bowen-York momentum, apparent horizon finder, Hamiltonian constraint, momentum constraint, gauge conditions (1+log/Gamma-driver), waveform extraction (Weyl scalar Psi4), convergence order, Courant factor (GR) |

### Domain 11: Cosmology (~150 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Friedmann Models** | 20 | Friedmann equation (first/second), Hubble parameter H(z), Hubble time, Hubble radius, critical density, density parameters (Omega_m/Omega_r/Omega_Lambda/Omega_k), equation of state parameter w, deceleration parameter q, jerk parameter, scale factor evolution (matter/radiation/Lambda/curvature dominated), age of universe (flat Lambda-CDM), conformal time, comoving distance, proper distance, lookback time, particle horizon, event horizon, Hubble flow velocity, cosmological redshift, redshift-scale factor relation |
| **Distance Measures** | 12 | Comoving distance (integral), luminosity distance, angular diameter distance, distance modulus, comoving volume, transverse comoving distance (curved), proper motion distance, parallax distance, Etherington reciprocity, distance ladder (Cepheid/SNIa), Alcock-Paczynski test, BAO angular scale |
| **Big Bang Nucleosynthesis** | 12 | Neutron-proton ratio (freeze-out), neutron freeze-out temperature, helium-4 mass fraction (Yp), deuterium abundance, baryon-to-photon ratio, nucleosynthesis timescale, nuclear reaction rates (BBN), Gamow criterion, weak interaction rate, Saha equation (recombination), recombination temperature, decoupling redshift |
| **CMB Physics** | 18 | CMB temperature (z-dependence), CMB photon number density, CMB energy density, Sachs-Wolfe effect (SW), integrated Sachs-Wolfe (ISW), Silk damping scale, sound horizon, acoustic peak spacing, CMB angular power spectrum (Cl), CMB temperature anisotropy, polarization (E-mode/B-mode), Thompson scattering optical depth, reionization optical depth, visibility function, Sunyaev-Zeldovich effect (thermal/kinematic), CMB lensing potential, CMB spectral distortion (mu/y), Kompaneets equation |
| **Inflation** | 15 | Slow-roll parameters (epsilon/eta), number of e-folds, Hubble slow-roll, inflaton equation of motion, de Sitter expansion, scalar power spectrum, tensor power spectrum, spectral index (ns), tensor-to-scalar ratio (r), running of spectral index, Lyth bound, curvature perturbation, Mukhanov-Sasaki equation, reheating temperature, eternal inflation condition |
| **Structure Formation** | 18 | Jeans mass, Jeans length, Jeans wavenumber, growth factor (linear), growth rate, matter power spectrum P(k), transfer function, Harrison-Zeldovich spectrum, sigma_8, Press-Schechter mass function, halo mass function (Sheth-Tormen), NFW profile, concentration-mass relation, virial radius, virial mass, virial temperature, collapse overdensity (delta_c), spherical collapse model |
| **Dark Matter** | 12 | Relic abundance (freeze-out), WIMP cross-section (thermal relic), velocity-averaged cross-section, J-factor (annihilation), D-factor (decay), NFW density profile, isothermal sphere density, dark matter halo rotation curve, subhalo mass function, free-streaming length, warm DM mass bound, MOND acceleration scale (a0) |
| **Dark Energy** | 10 | Cosmological constant energy density, w(z) parameterization (CPL: w0, wa), dark energy equation of state, dark energy density evolution, quintessence (scalar field), phantom energy, coincidence problem (ratio), equation of state from distance, crossing statistics, Chevallier-Polarski-Linder parameterization |
| **Gravitational Waves (Cosmological)** | 8 | Primordial GW spectrum, tensor power spectrum, GW energy density (Omega_GW), GW from inflation (consistency relation), GW from phase transitions, cosmic string GW, NANOGrav spectrum, characteristic strain (cosmological) |
| **Observational Cosmology** | 10 | Hubble constant measurement (distance ladder), BAO measurement, SNIa standardizable candle, Fisher matrix (cosmological parameters), FoM (dark energy), Alcock-Paczynski parameter, angular power spectrum (galaxy), galaxy two-point correlation function, Limber approximation, photometric redshift error |

### Domain 12: Magnetohydrodynamics (~110 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Ideal MHD** | 20 | MHD induction equation, magnetic Reynolds number, Alfven velocity, Alfven wave dispersion, fast magnetosonic speed, slow magnetosonic speed, MHD Rankine-Hugoniot relations, magnetic pressure, magnetic tension, plasma beta, MHD force balance (J×B), frozen-in flux theorem, magnetic helicity, cross-helicity, Elsasser variables, Walén relation, Weber-Davis solar wind, Parker spiral angle, magnetic flux conservation, Cowling anti-dynamo theorem |
| **Resistive & Viscous MHD** | 15 | Resistive MHD induction equation, magnetic diffusivity, Lundquist number, Hartmann number, magnetic Prandtl number, Sweet-Parker reconnection rate, Petschek reconnection rate, tearing mode growth rate, resistive decay time, viscous MHD momentum equation, Braginskii viscosity, Braginskii transport coefficients, anomalous resistivity, magnetic island width, current sheet thickness |
| **MHD Waves** | 15 | Alfven wave (shear), fast magnetosonic wave, slow magnetosonic wave, magnetoacoustic wave (oblique), Alfven wave damping (resistive), Alfven wave damping (viscous), MHD wave energy flux, phase diagram (Friedrichs), group velocity diagram, whistler wave (MHD limit), ion cyclotron wave, firehose instability threshold, mirror instability threshold, ballooning instability, interchange instability |
| **MHD Instabilities** | 15 | Rayleigh-Taylor (MHD — magnetic stabilization), Kelvin-Helmholtz (MHD — magnetic suppression), kink instability (Kruskal-Shafranov), sausage instability threshold, Tayler instability, magneto-rotational instability (MRI) growth rate, MRI critical wavelength, Parker instability, Jeans instability (magnetized), tearing mode, resistive kink, ideal ballooning, interchange criterion, Suydam criterion, Mercier criterion |
| **Dynamo Theory** | 12 | Mean-field dynamo equation, alpha effect, omega effect, dynamo number, magnetic Reynolds number (critical), turbulent diffusivity (beta), alpha-omega dynamo dispersion, Cowling anti-dynamo theorem, Backus bound, flux rope, Babcock-Leighton mechanism, dynamo wave frequency |
| **Astrophysical MHD** | 15 | Magnetized accretion disk (MRI), jet Alfven Mach number, magnetic tower jet, pulsar magnetosphere (Goldreich-Julian density), pulsar spindown power, magnetar field strength, solar corona heating rate, solar wind Parker solution, coronal mass ejection speed, magnetic reconnection (solar flare energy), interstellar medium magnetic pressure, synchrotron emission (MHD), Faraday rotation measure, magnetized shock jump conditions, supernova remnant magnetic field amplification |
| **Computational MHD** | 10 | MHD Riemann solver (Roe/HLLD), divergence cleaning (Dedner), constrained transport, staggered mesh B-field, magnetic vector potential formulation, CFL condition (MHD — fast wave), AMR refinement criterion, ideal MHD eigensystem, Godunov flux, Powell source terms |
| **Laboratory & Fusion MHD** | 10 | Tokamak safety factor q, Troyon beta limit, Greenwald density limit, bootstrap current fraction, neoclassical tearing mode, resistive wall mode, vertical displacement event, plasma elongation, Shafranov shift, Grad-Shafranov equation |

### Domain 13: Photonics & Laser Physics (~130 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Laser Fundamentals** | 20 | Einstein rate equations (two-level/three-level/four-level), population inversion condition, small-signal gain, gain saturation, threshold gain, threshold pump power, slope efficiency, laser output power, round-trip gain, cavity lifetime (photon), relaxation oscillation frequency, spiking dynamics, Schawlow-Townes linewidth, laser coherence length, beam quality M², Rayleigh range, beam divergence (far field), beam waist, confocal parameter, brightness (radiance) |
| **Gaussian Beam Optics** | 15 | Gaussian beam intensity profile, Gaussian beam complex parameter (q), ABCD law (q-parameter), beam waist through lens, spot size at distance, Gouy phase, higher-order modes (Hermite-Gaussian/Laguerre-Gaussian), mode volume, beam overlap integral, coupling efficiency (fiber), mode field diameter, V-number (fiber), number of modes (step-index fiber), numerical aperture (fiber), fiber attenuation (dB/km) |
| **Nonlinear Optics** | 20 | Second harmonic generation (SHG) efficiency, phase matching condition (Type I/II), quasi-phase matching period, sum/difference frequency generation, optical parametric amplification gain, parametric oscillation threshold, Kerr effect (n2), self-phase modulation, cross-phase modulation, four-wave mixing, stimulated Raman gain, Raman shift, stimulated Brillouin gain, Brillouin shift, soliton (fundamental — pulse shape), soliton period, self-focusing critical power, optical bistability, chi(2) effective coefficient (d_eff), chi(3) susceptibility |
| **Fiber Optics** | 15 | Fiber dispersion (material/waveguide/total), group velocity dispersion (GVD), dispersion parameter D, dispersion slope S, zero-dispersion wavelength, fiber nonlinear coefficient (gamma), effective area, nonlinear length, soliton in fiber (NLSE), modulation instability gain, Raman gain spectrum, Brillouin gain (fiber), fiber amplifier gain (EDFA), noise figure (EDFA), ASE power |
| **Photonic Structures** | 12 | Photonic band gap, Bragg reflection wavelength, transfer matrix method (multilayer), Bloch mode, photonic crystal dispersion, quality factor (microcavity), Purcell factor (photonic crystal), slow light group index, coupled resonator optical waveguide, ring resonator FSR, ring resonator finesse, coupled mode theory (temporal) |
| **Ultrafast Optics** | 12 | Transform-limited pulse duration, time-bandwidth product, chirped pulse (GVD broadening), pulse compressor (grating pair), autocorrelation (pulse measurement), FROG retrieval, spectral phase, carrier-envelope offset, frequency comb spacing, octave-spanning condition, attosecond pulse (HHG cutoff), high-harmonic generation cutoff energy |
| **Optical Detectors & Sources** | 10 | Responsivity, quantum efficiency, detectivity (D*), noise equivalent power, bandwidth (RC-limited), transit-time-limited bandwidth, dark current, shot noise (optical), thermal noise (detector), signal-to-noise ratio (optical) |
| **Plasmonics & Metamaterials** | 10 | Surface plasmon polariton dispersion, SPP propagation length, localized SPP resonance (Mie), Drude model (metal permittivity), negative refractive index, perfect lens (Pendry), metamaterial effective permittivity/permeability, transformation optics (coordinate mapping), cloaking condition, epsilon-near-zero (ENZ) wavelength |
| **Quantum Photonics** | 10 | Single-photon source purity (g2(0)), entangled photon pair rate (SPDC), Hong-Ou-Mandel dip, Bell inequality (CHSH bound), quantum key distribution rate, photon detection efficiency, dark count rate, quantum memory efficiency, indistinguishability (HOM visibility), squeezing (dB) |

### Domain 14: Medical Physics (~100 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Radiation Dosimetry** | 20 | Absorbed dose, equivalent dose (radiation weighting), effective dose (tissue weighting), kerma, exposure, dose rate (point source), inverse square law (dose), attenuation (exponential), half-value layer, tenth-value layer, mass attenuation coefficient, mass energy-absorption coefficient, Bragg-Gray cavity theory, Spencer-Attix cavity theory, stopping power ratio, dose buildup factor, percentage depth dose, tissue-air ratio, tissue-phantom ratio, scatter-air ratio |
| **Radiation Transport** | 15 | Photon interactions (photoelectric/Compton/pair production cross-sections), Klein-Nishina (Compton), Compton edge energy, Compton wavelength shift, pair production threshold, characteristic X-ray energy (Moseley's law), Bremsstrahlung spectrum, Bethe-Bloch (charged particle), Bragg peak position, range (charged particle), straggling (Bohr), multiple Coulomb scattering (Highland), Moliere angle, restricted stopping power, linear energy transfer (LET) |
| **Radiotherapy Physics** | 15 | Monitor unit calculation, output factor, TMR/TPR, wedge factor, tray factor, inverse square correction, Mayneord F-factor, BED (biologically effective dose), EQD2, linear-quadratic model (cell survival), TCP (tumor control probability), NTCP (normal tissue complication), Lyman-Kutcher-Burman NTCP, DVH metrics (D95/V20/mean dose), conformity index |
| **Imaging Physics — CT** | 12 | CT number (Hounsfield units), Beer-Lambert law (X-ray), filtered back projection, Radon transform, Nyquist sampling (CT), slice sensitivity profile, CTDI, DLP, effective dose (CT), noise (CT — mA/kV dependence), spatial resolution (MTF), contrast-to-noise ratio |
| **Imaging Physics — MRI** | 15 | Larmor frequency, Bloch equations (T1/T2 relaxation), signal (spin echo/gradient echo), T1 recovery curve, T2/T2* decay curve, Ernst angle, diffusion-weighted signal (Stejskal-Tanner), ADC (apparent diffusion coefficient), b-value, chemical shift, bandwidth per pixel, SNR (MRI — voxel size/NEX/bandwidth), gradient strength and slew rate, k-space sampling, parallel imaging (g-factor) |
| **Imaging Physics — Nuclear Medicine** | 10 | Radioactive decay (activity), specific activity, uptake fraction, effective half-life, MIRD formalism (S-factor), SUV (standardized uptake value), coincidence detection (PET), random coincidence rate, scatter fraction, NECR (noise equivalent count rate) |
| **Radiation Protection** | 8 | Shielding (TVL/HVL), occupancy factor, use factor, workload, dose constraint, annual dose limit, ALARA optimization, contamination (surface activity) |
| **Ultrasound Physics** | 8 | Ultrasound velocity (tissue), acoustic impedance (tissue), reflection coefficient (tissue interface), attenuation (tissue — frequency dependence), spatial pulse length, axial resolution, lateral resolution, Doppler shift (blood flow) |

### Domain 15: Astrophysics (~180 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Stellar Structure** | 25 | Hydrostatic equilibrium, mass continuity, energy generation, energy transport (radiative/convective), Lane-Emden equation, polytropic solutions, Eddington luminosity, mass-luminosity relation, Stefan-Boltzmann (stellar), effective temperature, stellar radius, Kelvin-Helmholtz timescale, nuclear timescale, thermal timescale, dynamical timescale, pp-chain energy, CNO cycle rate, triple-alpha rate, Gamow peak (stellar), Rosseland mean opacity, Kramers opacity, electron scattering opacity, Hayashi track (effective T), Schonberg-Chandrasekhar limit, Chandrasekhar mass |
| **Stellar Evolution & Endpoints** | 20 | Main sequence lifetime, turnoff mass (cluster age), Salpeter IMF, Kroupa IMF, white dwarf mass-radius, white dwarf cooling luminosity, Tolman-Oppenheimer-Volkoff limit, neutron star mass-radius, pulsar period derivative, pulsar magnetic field, pulsar spindown luminosity, pulsar characteristic age, magnetar field, Roche lobe radius (Eggleton), mass transfer rate, accretion luminosity, Eddington accretion rate, Type Ia supernova luminosity, core-collapse energy, neutrino luminosity (supernova) |
| **Radiative Processes** | 20 | Blackbody specific intensity, Rayleigh-Jeans approximation, Wien approximation, Planck function, radiation pressure, synchrotron power (single electron), synchrotron spectrum (critical frequency), synchrotron self-absorption, inverse Compton power, inverse Compton spectrum, Comptonization parameter (y), Sunyaev-Zeldovich decrement, bremsstrahlung emissivity, bremsstrahlung cooling rate, cyclotron frequency/line, maser condition, opacity (bound-free/free-free), emission measure, photoionization cross-section, recombination coefficient |
| **Interstellar Medium** | 15 | Hydrogen column density, dust extinction (A_V), reddening (E(B-V)), extinction curve (R_V), 21-cm line (column density), molecular hydrogen formation rate, Jeans mass (ISM), Bonnor-Ebert mass, virial parameter, magnetic critical mass (Mouschovias), ambipolar diffusion timescale, HII region Stromgren radius, ionization equilibrium, cooling function, heating rate (photoelectric) |
| **Galactic Dynamics** | 20 | Rotation curve (solid body/flat/Keplerian), circular velocity, NFW rotation curve, isothermal sphere rotation curve, Hernquist model, Plummer model, Miyamoto-Nagai disk, Tully-Fisher relation, Faber-Jackson relation, fundamental plane, velocity dispersion, dynamical mass, virial mass (cluster), tidal radius, Roche lobe, dynamical friction (Chandrasekhar), two-body relaxation time, crossing time, Oort constants, epicyclic frequency |
| **High-Energy Astrophysics** | 15 | Accretion disk temperature profile (Shakura-Sunyaev), accretion disk luminosity, ISCO (accretion), jet Lorentz factor, jet power, GRB isotropic energy, afterglow flux (synchrotron), cosmic ray spectrum (power law), cosmic ray energy (GZK cutoff), neutrino energy (pion decay), pair production (photon-photon), Hillas criterion (max CR energy), X-ray binary period, Bondi accretion rate, Eddington ratio |
| **Planetary Science** | 20 | Kepler's laws, orbital elements (6), Tisserand parameter, Hill sphere radius, tidal force (planetary), tidal heating, Roche limit, ring particle collision frequency, planetary equilibrium temperature, greenhouse effect (simple), albedo (Bond/geometric), Rayleigh scattering (atmospheric), scale height, barometric formula, hydrostatic atmosphere, escape parameter (Jeans), Jeans escape flux, Chapman layer (ionosphere), magnetopause distance, bow shock standoff |
| **Solar Physics** | 12 | Solar luminosity, solar constant, sunspot number (Wolf), solar cycle period, solar wind velocity (Parker), solar wind density (r-dependence), coronal temperature, solar flare energy, CME kinetic energy, solar neutrino flux, pp-chain luminosity, CNO luminosity fraction |
| **Observational Techniques** | 15 | Magnitude system (apparent/absolute), distance modulus, bolometric correction, color index, spectral type-temperature relation, Pogson's law, surface brightness, angular resolution (diffraction), signal-to-noise ratio (photometry), limiting magnitude, exposure time, astrometric precision, radial velocity precision, transit depth (exoplanet), transit duration |

### Domain 16: Other Physics (~150 equations)

| Subdomain | Count | Representative equations |
|---|---|---|
| **Mathematical Physics — Special Functions** | 20 | Legendre polynomials (recursion/Rodrigues/orthogonality), associated Legendre functions, spherical harmonics (normalization), Bessel functions (recursion/integral), spherical Bessel functions, Hankel functions, Airy functions, Laguerre polynomials (hydrogen), Hermite polynomials (SHO), hypergeometric function (Gauss), confluent hypergeometric (Kummer), Gamma function (recursion/reflection), Beta function, Riemann zeta (even integers/functional equation), elliptic integrals (K/E), Jacobi elliptic functions, error function, Fresnel integrals, Dirac delta representations, Heaviside step function |
| **Mathematical Physics — Methods** | 15 | Green's function (Helmholtz/Laplace/heat/wave), Fourier series (coefficients), Fourier transform (convolution/Parseval), Laplace transform (common pairs), method of images, separation of variables (standard coordinates), Sturm-Liouville eigenvalues, completeness relation, tensor contraction (Levi-Civita), metric tensor (spherical/cylindrical/ellipsoidal), Christoffel symbols (diagonal metric), covariant derivative, exterior derivative, Stokes theorem, Gauss divergence theorem |
| **Group Theory in Physics** | 10 | SU(2) representations (dimensions), SU(3) representations, Lie algebra structure constants, Casimir operator, character orthogonality, Clebsch-Gordan (SU(2)), Young tableaux dimension, Schur's lemma, Peter-Weyl theorem, Wigner D-matrix |
| **Biophysics** | 25 | Nernst equation, Goldman-Hodgkin-Katz equation, Hodgkin-Huxley (Na/K/leak currents), cable equation, membrane time constant, membrane length constant, action potential velocity, Stokes-Einstein diffusion, sedimentation coefficient, Svedberg equation, Michaelis-Menten kinetics, Hill equation (cooperativity), Monod-Wyman-Changeux model, Lotka-Volterra equations, SIR model, SIS model, Fisher-KPP equation, DNA melting temperature, persistence length (DNA), worm-like chain (DNA extension), optical tweezer force, AFM force curve, capsid assembly (Caspar-Klug), protein folding free energy, Ramachandran angles |
| **Nonlinear Dynamics & Chaos** | 20 | Logistic map, Lyapunov exponent (1D map), Lyapunov spectrum, Feigenbaum constants (delta/alpha), Lorenz system, Rossler attractor, Henon map, Duffing oscillator, van der Pol oscillator, fractal dimension (box-counting), correlation dimension, Hausdorff dimension, Poincare section, bifurcation (saddle-node/pitchfork/Hopf/period-doubling), strange attractor, KAM theorem, Arnold tongue, Kuramoto model (synchronization), Chirikov standard map, tent map |
| **Complex Systems & Networks** | 12 | Degree distribution (Erdos-Renyi/Barabasi-Albert), clustering coefficient, shortest path length, small-world coefficient, scale-free exponent, percolation threshold (random graph), epidemic threshold (network), PageRank, community detection (modularity), Watts-Strogatz model, preferential attachment, network resilience |
| **Geophysics** | 15 | Seismic wave velocities (P/S), Snell's law (seismic), travel time curve, Gutenberg-Richter law, Omori law (aftershocks), seismic moment, moment magnitude, stress drop, fault slip, Bouguer gravity anomaly, free-air correction, isostasy (Airy/Pratt), geothermal gradient, heat flow equation (conductive), mantle convection Rayleigh number |
| **Acoustics (Advanced)** | 10 | Nonlinear acoustics (Burgers equation), parametric array, acoustic streaming, Bjerknes force, sonoluminescence (Rayleigh-Plesset), acoustic levitation, phononic crystal band gap, acoustic metamaterial, sound absorption (porous media — Biot), underwater acoustics (sonar equation) |
| **Continuum Mechanics** | 15 | Stress tensor, strain tensor, constitutive relations (isotropic), Cauchy momentum equation, Navier equations (elastostatic), Love wave velocity, Rayleigh wave velocity, Lamb wave dispersion, viscoelastic modulus (Maxwell/Kelvin-Voigt/standard linear solid), Boltzmann superposition, stress wave propagation, plate bending (Kirchhoff), beam deflection (Euler-Bernoulli), buckling load (Euler), vibration frequencies (beam/plate) |

---

### Equation Count Summary

| # | Domain | Equations |
|---|---|---|
| 1 | Condensed Matter Physics | ~220 |
| 2 | Quantum Physics | ~230 |
| 3 | Basic Physics | ~300 |
| 4 | Applied Physics | ~200 |
| 5 | High Energy & Particle Physics | ~180 |
| 6 | Computational Physics | ~150 |
| 7 | Fluid Dynamics | ~200 |
| 8 | Statistical Mechanics | ~160 |
| 9 | Soft Matter Physics | ~130 |
| 10 | General Relativity | ~140 |
| 11 | Cosmology | ~150 |
| 12 | Magnetohydrodynamics | ~110 |
| 13 | Photonics & Laser Physics | ~130 |
| 14 | Medical Physics | ~100 |
| 15 | Astrophysics | ~180 |
| 16 | Other Physics | ~150 |
| | **TOTAL** | **~2,730** |

**Deduplication note:** Some equations appear naturally in multiple domains (e.g., Planck radiation in Basic Physics and Astrophysics, Navier-Stokes in Fluid Dynamics and Computational Physics). During implementation, each equation is implemented ONCE with its PRIMARY domain. Cross-domain usage is captured via `y_as_x` references. Estimated unique functions after dedup: **~2,400–2,500**.

---

## 3. RAG Reference Books (10 per domain, 160 + cross-domain)

### Domain 1: Condensed Matter Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Introduction to Solid State Physics | Kittel | 8th ed, 2004 | 704 | The standard intro — covers all core subdomains, equation-dense |
| 2 | Solid State Physics | Ashcroft & Mermin | 1976 | 848 | Deeper theory than Kittel, excellent on transport and electronic structure |
| 3 | Condensed Matter Physics | Marder | 2nd ed, 2010 | 952 | Modern topics: mesoscopic, polymers, nanotechnology |
| 4 | Principles of Condensed Matter Physics | Chaikin & Lubensky | 1995 | 720 | Soft matter + broken symmetry — unique coverage |
| 5 | Introduction to Superconductivity | Tinkham | 2nd ed, 2004 | 454 | Definitive superconductivity reference, equation-rich |
| 6 | Quantum Theory of Magnetism | Nolting & Ramakanth | 2009 | 750 | Comprehensive magnetic models, spin waves, Kondo |
| 7 | Principles of the Theory of Solids | Ziman | 2nd ed, 1979 | 435 | Transport, Fermi surfaces, phonons — classic derivations |
| 8 | Electronic Structure | Martin | 2nd ed, 2020 | 804 | DFT, band theory, practical computation — bridges to comp phys |
| 9 | Introduction to Lattice Dynamics | Dove | 1993 | 280 | Phonons, neutron scattering, thermal properties |
| 10 | Band Theory and Electronic Properties of Solids | Singleton | 2001 | 248 | Focused band theory with worked examples |

### Domain 2: Quantum Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Modern Quantum Mechanics | Sakurai & Napolitano | 3rd ed, 2020 | 568 | Graduate standard — angular momentum, perturbation, scattering |
| 2 | Introduction to Quantum Mechanics | Griffiths & Schroeter | 3rd ed, 2018 | 508 | Best undergraduate text, clear derivations |
| 3 | Quantum Mechanics (Vols 1 & 2) | Cohen-Tannoudji, Diu, Laloe | 1977 | 1524 | Most comprehensive QM text, enormous equation density |
| 4 | Principles of Quantum Mechanics | Shankar | 2nd ed, 2012 | 676 | Path integrals, symmetries, excellent problem sets |
| 5 | Quantum Computation and Quantum Information | Nielsen & Chuang | 10th anniv, 2010 | 702 | Definitive quantum computing reference |
| 6 | Quantum Mechanics (Vol 3: Fermions, Bosons, Photons) | Cohen-Tannoudji, Diu, Laloe | 2019 | 848 | Second quantization, quantum optics, entanglement |
| 7 | Quantum Optics | Walls & Milburn | 2nd ed, 2008 | 450 | Coherent states, squeezing, cavity QED, quantum noise |
| 8 | Physics of Atoms and Molecules | Bransden & Joachain | 2nd ed, 2003 | 1128 | Atomic structure, spectroscopy, scattering — numerical methods |
| 9 | Atomic Physics | Foot | 2005 | 346 | Laser cooling, trapping, BEC, precision measurements |
| 10 | Quantum Mechanics: A Modern Development | Ballentine | 2nd ed, 2014 | 740 | Foundations, measurement, interpretation — rigorous |

### Domain 3: Basic Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Classical Mechanics | Goldstein, Poole, Safko | 3rd ed, 2001 | 680 | The canonical mechanics text — Lagrangian, Hamiltonian, chaos |
| 2 | Introduction to Electrodynamics | Griffiths | 4th ed, 2017 | 624 | Standard EM text, every equation clearly derived |
| 3 | Classical Electrodynamics | Jackson | 3rd ed, 1998 | 832 | Advanced EM — radiation, waveguides, multipoles |
| 4 | An Introduction to Thermal Physics | Schroeder | 2000 | 448 | Thermo + stat mech, accessible, numerical examples |
| 5 | Optics | Hecht | 5th ed, 2016 | 714 | Comprehensive optics — geometrical through Fourier |
| 6 | Principles of Optics | Born & Wolf | 7th ed, 1999 | 986 | The optics bible — rigorous wave theory |
| 7 | Fundamentals of Acoustics | Kinsler, Frey, Coppens, Sanders | 4th ed, 1999 | 560 | Standard acoustics — waves, radiation, rooms, underwater |
| 8 | Mechanics (Course of Theoretical Physics Vol 1) | Landau & Lifshitz | 3rd ed, 1976 | 170 | Lagrangian/Hamiltonian, elegance, conciseness |
| 9 | Classical Theory of Fields (Vol 2) | Landau & Lifshitz | 4th ed, 1975 | 428 | EM + special/general relativity, variational principles |
| 10 | Fundamentals of Statistical and Thermal Physics | Reif | 1965 | 651 | Kinetic theory, ensembles, transport — classic derivations |

### Domain 4: Applied Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Physics of Semiconductor Devices | Sze & Ng | 4th ed, 2021 | 944 | The semiconductor bible — 15,000+ citations |
| 2 | The Art of Electronics | Horowitz & Hill | 3rd ed, 2015 | 1224 | Comprehensive electronics — circuits through digital |
| 3 | Introduction to Plasma Physics and Controlled Fusion | Chen | 3rd ed, 2015 | 490 | Standard plasma text — single particle through MHD |
| 4 | Semiconductor Physics and Devices | Neamen | 4th ed, 2011 | 784 | Device physics with worked numerical examples |
| 5 | Microwave Engineering | Pozar | 4th ed, 2011 | 752 | Transmission lines, waveguides, antennas, S-parameters |
| 6 | Antenna Theory | Balanis | 4th ed, 2016 | 1104 | Comprehensive antenna physics — patterns, gain, arrays |
| 7 | Materials Science and Engineering | Callister & Rethwisch | 10th ed, 2018 | 992 | Mechanical, thermal, electrical, optical properties |
| 8 | Fundamentals of Plasma Physics | Bellan | 2006 | 528 | Waves, instabilities, reconnection — graduate level |
| 9 | The Physics of Solar Cells | Nelson | 2003 | 384 | PV device physics — detailed balance through thin film |
| 10 | Solid State Electronic Devices | Streetman & Banerjee | 7th ed, 2014 | 608 | BJTs, MOSFETs, optoelectronics — numerical problems |

### Domain 5: High Energy & Particle Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | An Introduction to Quantum Field Theory | Peskin & Schroeder | 1995 | 864 | The QFT textbook — Feynman diagrams through Standard Model |
| 2 | Introduction to Elementary Particles | Griffiths | 2nd ed, 2008 | 470 | Accessible particle physics — symmetries, Feynman rules |
| 3 | Review of Particle Physics | PDG | 2024 | 2000+ | All particle data, coupling constants, cross-sections — **FREE** |
| 4 | Introductory Nuclear Physics | Krane | 1987 | 845 | Nuclear structure, reactions, decay — equation-dense |
| 5 | Quarks and Leptons | Halzen & Martin | 1984 | 420 | QED, QCD, electroweak — practical calculations |
| 6 | Quantum Field Theory and the Standard Model | Schwartz | 2013 | 859 | Modern QFT — clear derivations, recent pedagogy |
| 7 | The Quantum Theory of Fields (Vol 1) | Weinberg | 1995 | 634 | Foundational QFT from symmetry principles |
| 8 | Modern Particle Physics | Thomson | 2013 | 576 | Up-to-date including Higgs, neutrino oscillations |
| 9 | Introduction to High Energy Physics | Perkins | 4th ed, 2000 | 426 | Experimental focus — cross-sections, detectors |
| 10 | Introductory Nuclear Physics | Wong | 2nd ed, 2004 | 590 | Nuclear structure + heavy-ion physics |

### Domain 6: Computational Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Computational Physics | Newman | 2012 | 560 | Python implementations — ODE, MC, FFT, optimization |
| 2 | Computational Physics | Thijssen | 2nd ed, 2007 | 638 | DFT, QMC, MD, lattice gauge — graduate level |
| 3 | Understanding Molecular Simulation | Frenkel & Smit | 3rd ed, 2023 | 660 | MD + MC algorithms, free energy, rare events |
| 4 | Numerical Recipes | Press, Teukolsky, Vetterling, Flannery | 3rd ed, 2007 | 1256 | The numerical methods bible — every algorithm |
| 5 | Computational Physics: Problem Solving with Python | Landau, Paez, Bordeianu | 3rd ed, 2015 | 644 | Undergraduate + Python, broad coverage |
| 6 | The Art of Molecular Dynamics Simulation | Rapaport | 2nd ed, 2004 | 564 | MD algorithms, applications, visualizations |
| 7 | Computer Simulation of Liquids | Allen & Tildesley | 2nd ed, 2017 | 640 | MD + MC for liquids, modern update |
| 8 | Electronic Structure: Basic Theory and Practical Methods | Martin | 2nd ed, 2020 | 804 | DFT theory + practical computation |
| 9 | A First Course in Computational Physics | DeVries & Hasbun | 2nd ed, 2010 | 445 | Introductory + numerical methods for physics |
| 10 | Monte Carlo Methods in Statistical Physics | Newman & Barkema | 1999 | 490 | Ising, percolation, cluster algorithms — focused MC |

### Domain 7: Fluid Dynamics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Fluid Mechanics | Kundu, Cohen, Dowling | 6th ed, 2015 | 928 | Comprehensive — inviscid through turbulence |
| 2 | An Introduction to Fluid Dynamics | Batchelor | 2000 | 635 | Rigorous classical treatment, canonical reference |
| 3 | Fundamentals of Aerodynamics | Anderson | 6th ed, 2016 | 1152 | Compressible flow, airfoils, CFD introduction |
| 4 | Viscous Fluid Flow | White | 3rd ed, 2005 | 640 | Boundary layers, turbulence, exact solutions |
| 5 | Turbulent Flows | Pope | 2000 | 802 | The turbulence reference — RANS, LES, DNS |
| 6 | Physical Fluid Dynamics | Tritton | 2nd ed, 1988 | 536 | Experimental focus, physical insight |
| 7 | Convective Heat Transfer | Bejan | 3rd ed, 2013 | 696 | Heat transfer + fluid mechanics integration |
| 8 | Geophysical Fluid Dynamics | Pedlosky | 2nd ed, 1987 | 710 | Rotating flows, waves, instabilities — geophysical |
| 9 | Computational Fluid Dynamics | Anderson | 1995 | 574 | CFD algorithms — finite difference/volume/element |
| 10 | Multiphase Flow and Fluidization | Gidaspow | 1994 | 467 | Granular, gas-solid, fluidized beds |

### Domain 8: Statistical Mechanics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Statistical Mechanics | Pathria & Beale | 4th ed, 2021 | 740 | The standard graduate text — ensembles through phase transitions |
| 2 | Statistical Physics (Vol 5) | Landau & Lifshitz | 3rd ed, 1980 | 544 | Elegant, concise, definitive — ideal gas through superfluidity |
| 3 | Statistical Mechanics: Theory and Molecular Simulation | Tuckerman | 2nd ed, 2023 | 848 | Modern — connects theory to MD/MC simulation |
| 4 | Statistical Mechanics: Entropy, Order Parameters, and Complexity | Sethna | 2nd ed, 2021 | 470 | Modern + exercises, information theory, complexity — **FREE** online |
| 5 | Introduction to Modern Statistical Mechanics | Chandler | 1987 | 288 | Concise, practical, chemical physics perspective |
| 6 | Lectures on Phase Transitions and the Renormalization Group | Goldenfeld | 1992 | 412 | RG, scaling, critical phenomena — definitive |
| 7 | Statistical Mechanics of Phase Transitions | Yeomans | 1992 | 162 | Concise coverage of Ising, Potts, percolation, RG |
| 8 | Equilibrium Statistical Physics | Plischke & Bergersen | 3rd ed, 2006 | 620 | Broad — classical gases through simulations |
| 9 | Thermodynamics and Statistical Mechanics | Greiner, Neise, Stocker | 1995 | 480 | Clear worked examples, numerical focus |
| 10 | Non-equilibrium Thermodynamics | de Groot & Mazur | 2nd ed, 1984 | 528 | Irreversible processes, Onsager, transport |

### Domain 9: Soft Matter Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Soft Condensed Matter | Jones | 2002 | 208 | Accessible intro — polymers, colloids, surfactants, liquid crystals |
| 2 | Polymer Physics | Rubinstein & Colby | 2003 | 454 | The polymer physics standard — chains, networks, dynamics |
| 3 | Colloidal Dispersions | Russel, Saville, Schowalter | 1989 | 525 | DLVO, sedimentation, rheology, electrophoresis |
| 4 | The Physics of Liquid Crystals | de Gennes & Prost | 2nd ed, 1993 | 616 | Definitive LC reference — nematics, smectics, defects |
| 5 | Structured Fluids | Witten | 2004 | 482 | Polymers, membranes, surfactants — statistical mechanics approach |
| 6 | Principles of Condensed Matter Physics | Chaikin & Lubensky | 1995 | 720 | Broken symmetry, soft modes — bridges to condensed matter |
| 7 | Intermolecular and Surface Forces | Israelachvili | 3rd ed, 2011 | 706 | Van der Waals, electrostatic, hydration — the forces bible |
| 8 | Complex Fluids: Modeling and Algorithms | Owens & Phillips | 2002 | 572 | Viscoelastic computation, constitutive models |
| 9 | Introduction to Soft Matter | Hamley | Rev ed, 2007 | 352 | Polymers, colloids, amphiphiles, liquid crystals |
| 10 | Active Matter | Marchetti et al (reviews) + Ramaswamy | Various | ~300 | Collection of key reviews on active matter physics |

### Domain 10: General Relativity

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Spacetime and Geometry | Carroll | 2003 | 528 | Modern GR — manifolds, curvature, black holes, cosmology |
| 2 | Gravitation | Misner, Thorne, Wheeler | 1973 | 1279 | The GR bible — comprehensive, equation-rich |
| 3 | General Relativity | Wald | 1984 | 506 | Mathematically rigorous, global methods |
| 4 | A First Course in General Relativity | Schutz | 3rd ed, 2022 | 416 | Best introductory GR text |
| 5 | Gravity: An Introduction to Einstein's General Relativity | Hartle | 2003 | 582 | Physics-first approach, numerical examples |
| 6 | The Classical Theory of Fields | Landau & Lifshitz (Vol 2) | 4th ed, 1975 | 428 | EM + GR in one elegant volume |
| 7 | Gravitational Waves (Vol 1: Theory and Experiments) | Maggiore | 2007 | 572 | GW theory, detection, sources |
| 8 | Gravitational Waves (Vol 2: Astrophysics and Cosmology) | Maggiore | 2018 | 820 | GW astrophysics, cosmological sources |
| 9 | Numerical Relativity | Baumgarte & Shapiro | 2010 | 698 | BSSN, initial data, black hole simulations |
| 10 | Problem Book in Relativity and Gravitation | Lightman et al | 1975 | 616 | 500+ solved problems — ideal for equation extraction |

### Domain 11: Cosmology

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Modern Cosmology | Dodelson & Schmidt | 2nd ed, 2020 | 532 | The modern standard — CMB, LSS, inflation |
| 2 | Cosmology | Weinberg | 2008 | 616 | Comprehensive and authoritative |
| 3 | Introduction to Cosmology | Ryden | 2nd ed, 2016 | 279 | Clear, equation-dense, accessible |
| 4 | Physical Foundations of Cosmology | Mukhanov | 2005 | 442 | Inflation, perturbation theory, CMB — rigorous |
| 5 | The Early Universe | Kolb & Turner | 1990 | 547 | BBN, baryogenesis, dark matter — still definitive |
| 6 | Cosmological Physics | Peacock | 1998 | 704 | Broad — from GR to LSS to observations |
| 7 | Principles of Physical Cosmology | Peebles | 1993 | 718 | Structure formation, CMB, observational foundations |
| 8 | Cosmology (Oxford Master Series) | Liddle | 2015 | 188 | Concise intro with numerical examples |
| 9 | Inflation and String Theory | Baumann & McAllister | 2015 | 394 | Modern inflation — slow-roll, non-Gaussianity |
| 10 | The Cosmic Microwave Background | Durrer | 2020 | 588 | Comprehensive CMB physics and analysis |

### Domain 12: Magnetohydrodynamics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Principles of Magnetohydrodynamics | Goedbloed & Poedts | 2004 | 628 | The standard MHD text — waves, instabilities, equilibria |
| 2 | An Introduction to Magnetohydrodynamics | Davidson | 2001 | 431 | Accessible intro, good on liquid metals and geophysics |
| 3 | Magnetohydrodynamic Turbulence | Biskamp | 2003 | 310 | MHD turbulence — cascades, intermittency, dynamo |
| 4 | Ideal MHD | Freidberg | 2014 | 546 | Fusion-focused — equilibrium, stability, tokamaks |
| 5 | Magnetohydrodynamics of Laboratory and Astrophysical Plasmas | Goedbloed, Keppens, Poedts | 2019 | 984 | Comprehensive update — computation + astrophysics |
| 6 | Solar Magnetohydrodynamics | Priest | 2014 | 582 | Solar MHD — corona, flares, wind, reconnection |
| 7 | Magnetic Reconnection | Priest & Forbes | 2000 | 612 | Reconnection physics — Sweet-Parker, Petschek, 3D |
| 8 | Plasma Physics for Astrophysics | Kulsrud | 2005 | 468 | Astro-MHD — ISM, jets, accretion, cosmic rays |
| 9 | MHD Instabilities | Bateman | 1978 | 270 | Systematic instability analysis |
| 10 | Electrodynamics of Continuous Media (Course of Theoretical Physics Vol 8) | Landau & Lifshitz | 2nd ed, 1984 | 460 | Legendary MHD chapters — perfectly conducting fluids, MHD waves, magnetic viscosity, dynamo theory, plus full EM in media. The Landau treatment. |
| 11 | Hydrodynamic and Hydromagnetic Stability | Chandrasekhar | 1961 (Dover reprint) | 654 | The Chandrasekhar masterwork — Rayleigh-Taylor, Kelvin-Helmholtz, Benard convection, rotating flows, magnetic stability. Rigorous, still unsurpassed. |

### Domain 13: Photonics & Laser Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Laser Physics | Milonni & Eberly | 2nd ed, 2010 | 860 | Comprehensive laser theory — rate equations through ultrafast |
| 2 | Photonics | Saleh & Teich | 3rd ed, 2019 | 1520 | The photonics bible — optics, fiber, nonlinear, quantum |
| 3 | Nonlinear Optics | Boyd | 4th ed, 2020 | 640 | SHG, Kerr, Raman, Brillouin, solitons — definitive |
| 4 | Principles of Lasers | Svelto | 5th ed, 2010 | 620 | Italian school — clear derivations, numerical examples |
| 5 | Fiber-Optic Communication Systems | Agrawal | 5th ed, 2021 | 600 | Fiber physics + communications — dispersion, nonlinearity |
| 6 | Nonlinear Fiber Optics | Agrawal | 6th ed, 2019 | 648 | NLSE, solitons, modulation instability, supercontinuum |
| 7 | Optical Electronics in Modern Communications | Yariv & Yeh | 6th ed, 2006 | 836 | Waveguides, modulators, detectors, amplifiers |
| 8 | Introduction to Fourier Optics | Goodman | 4th ed, 2017 | 564 | Fourier transforms, imaging, holography, coherence |
| 9 | Ultrafast Optics | Weiner | 2009 | 600 | Pulse propagation, measurement, shaping, applications |
| 10 | Photonic Crystals | Joannopoulos et al | 2nd ed, 2008 | 304 | Band theory for photons — gap engineering |

### Domain 14: Medical Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | The Physics of Radiation Therapy | Khan & Gibbons | 6th ed, 2019 | 624 | The clinical physics standard — dosimetry, treatment planning |
| 2 | Introduction to Radiological Physics and Radiation Dosimetry | Attix | 1986 | 607 | Dosimetry theory — cavity, kerma, exposure — still definitive |
| 3 | Radiation Physics for Medical Physicists | Podgorsak | 3rd ed, 2016 | 782 | Comprehensive — interactions, dosimetry, imaging, therapy |
| 4 | The Essential Physics of Medical Imaging | Bushberg et al | 4th ed, 2021 | 1032 | CT, MRI, nuclear medicine, ultrasound, X-ray |
| 5 | MRI: The Basics | Hashemi, Bradley, Lisanti | 4th ed, 2017 | 416 | MRI physics — Bloch equations, sequences, artifacts |
| 6 | Computed Tomography | Buzug | 2008 | 522 | CT physics — reconstruction, noise, dose, artifacts |
| 7 | Radiation Detection and Measurement | Knoll | 4th ed, 2010 | 860 | Detectors — gas, scintillation, semiconductor, statistics |
| 8 | Faiz Khan's Treatment Planning in Radiation Oncology | Khan & Gibbons | 4th ed, 2016 | 752 | Planning algorithms, dose calculation, IMRT |
| 9 | Physics in Nuclear Medicine | Cherry, Sorenson, Phelps | 4th ed, 2012 | 544 | PET, SPECT, gamma camera, radiopharmaceuticals |
| 10 | Handbook of Radiotherapy Physics | Mayles, Nahum, Rosenwald | 2nd ed, 2014 | 1432 | Encyclopedia-style — comprehensive reference |

### Domain 15: Astrophysics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | An Introduction to Modern Astrophysics | Carroll & Ostlie | 2nd ed, 2017 | 1400 | "Big Orange" — covers everything, equation-rich |
| 2 | Galactic Dynamics | Binney & Tremaine | 2nd ed, 2008 | 904 | Potential theory, orbits, dynamics — definitive |
| 3 | Radiative Processes in Astrophysics | Rybicki & Lightman | 1979 | 393 | Bremsstrahlung, synchrotron, Compton — essential |
| 4 | Black Holes, White Dwarfs, and Neutron Stars | Shapiro & Teukolsky | 1983 | 672 | Compact objects — structure, evolution, accretion |
| 5 | Stellar Structure and Evolution | Kippenhahn, Weigert, Weiss | 2nd ed, 2012 | 606 | Stellar interior physics — definitive |
| 6 | Astrophysics of Gaseous Nebulae and Active Galactic Nuclei | Osterbrock & Ferland | 2nd ed, 2006 | 480 | ISM physics — ionization, emission, AGN |
| 7 | High Energy Astrophysics | Longair | 3rd ed, 2011 | 880 | Cosmic rays, X-ray, gamma-ray, particle acceleration |
| 8 | Astrophysical Processes | Shapiro | (notes) | ~400 | Radiation, fluids, plasma in astrophysics |
| 9 | Theoretical Astrophysics Vol 1: Astrophysical Processes | Padmanabhan | 2000 | 586 | Radiative, collisional, plasma processes |
| 10 | Solar Physics | Aschwanden | 2005 | 842 | Solar atmosphere, flares, corona, heliosphere |

### Domain 16: Other Physics

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | Mathematical Methods for Physicists | Arfken, Weber, Harris | 7th ed, 2012 | 1220 | The math methods bible — every special function and technique |
| 2 | Nonlinear Dynamics and Chaos | Strogatz | 3rd ed, 2024 | 556 | Bifurcations, Lorenz, fractals, synchronization |
| 3 | Biological Physics | Nelson | Updated ed, 2013 | 672 | Energy, entropy, life — quantitative biophysics |
| 4 | Mathematical Methods in the Physical Sciences | Boas | 3rd ed, 2005 | 864 | Broad coverage — linear algebra through PDE |
| 5 | Physical Biology of the Cell | Phillips, Kondev, Theriot, Garcia | 2nd ed, 2012 | 1088 | Mechanics, diffusion, signaling — equation-rich biophysics |
| 6 | Chaos in Dynamical Systems | Ott | 2nd ed, 2002 | 492 | Rigorous chaos — attractors, fractals, control |
| 7 | Geodynamics | Turcotte & Schubert | 3rd ed, 2014 | 636 | Plate tectonics, mantle convection, heat flow |
| 8 | Random Walks in Biology | Berg | 1993 | 164 | Diffusion, chemotaxis, sedimentation — quantitative |
| 9 | Mathematics of Classical and Quantum Physics | Byron & Fuller | 1992 | 680 | Hilbert space, operators, group theory — for physicists |
| 10 | Classical and Computational Solid Mechanics | Fung & Tong | 2nd ed, 2017 | 952 | Continuum mechanics — elasticity, plasticity, fracture |

### Cross-Domain References (5 books)

| # | Title | Author(s) | Year | Pages | Why |
|---|---|---|---|---|---|
| 1 | The Cambridge Handbook of Physics Formulas | Woan | 4th ed, 2003 | 230 | 2,000+ formulas across all physics — ideal for formula extraction |
| 2 | Physics Formulary | Wevers | Free PDF, 2009 | 108 | Pure equations, no prose — **FREE**, perfect for automated mining |
| 3 | NIST Digital Library of Mathematical Functions | NIST | Online (live) | ~1000 | Special functions, tables — **FREE** at dlmf.nist.gov |
| 4 | Feynman Lectures on Physics (Vols 1-3) | Feynman, Leighton, Sands | 2011 | 1552 | Cross-cutting insight, physical reasoning — **FREE** online |
| 5 | CRC Handbook of Chemistry and Physics | Haynes (ed) | 102nd ed, 2021 | 2610 | Constants, properties, conversion — data reference |

### RAG Corpus Summary

| Metric | Finance | Physics |
|---|---|---|
| Total books | 16 | 165 (160 domain + 5 cross) |
| Total pages | ~8,000 | ~100,000+ |
| Domains | 1 (finance) | 16 |
| Free/open access | 0 | 5+ (Wevers, NIST, PDG, Feynman, Sethna) |

---

## 4. Execution Plan

### Phase 1: Create `physics_functions_*.py`

**What:** Single Python file, ~2,400–2,500 unique equations, exact finance format.

**How:**
1. Generate in 16 batches (one per domain)
2. Each function: domain/subdomain/function/y_as_x docstring + numpy/scipy implementation
3. Build y_as_x cross-reference graph across all domains
4. Dedup: each equation implemented once under its primary domain
5. Validate: every function must be callable with reasonable inputs and return a number

**Dependencies:** None (can start immediately)
**Libraries:** `numpy`, `scipy`, `sympy`, `scipy.constants`

### Phase 2: Acquire RAG PDFs

**What:** Obtain PDFs for all 165 books.

**How:**
1. Start with the 5 free sources (Wevers, NIST, PDG, Feynman, Sethna)
2. Acquire remaining from institutional/library access
3. Prioritize: 1-2 per domain first (most equation-dense), then fill out to 10

**Dependencies:** None (parallel with Phase 1)

### Phase 3: Run Existing Pipeline

**What:** Point `orchestrate_knowledge_graph.py` at physics inputs.

**Config changes:**
- `config_knowledge_graph.json`: update `sources.equation_file` path
- `config/enrichment_budget.toml`: adjust budget for ~3x larger corpus
- Pipeline produces: enrichment checkpoints, DKG, constraint graph, IR, analyzed graph

**Dependencies:** Phases 1 + 2

---

## 5. Key Physics-Specific Considerations

### Unit systems
Physics has SI, CGS, Gaussian, natural (hbar=c=1), Planck, atomic (a.u.), eV-based units. Default to SI; document unit system per function. Common confusion pairs: eV vs J, Gaussian vs SI for EM, barn vs m^2.

### Constants
Use `scipy.constants` for CODATA values. Define a shared constants header in the file. Key constants: c, h, hbar, k_B, G, e, m_e, m_p, epsilon_0, mu_0, N_A, sigma_SB, alpha (fine structure).

### Tensor/vector quantities
Implement scalar projections or component-wise versions. E.g., "Lorentz_force_magnitude" not the full vector cross product. Document which component or projection.

### Deeper dependency graphs
Physics has much deeper y_as_x chains than finance (e.g., metric → Christoffel → Riemann → Ricci → Einstein → field equations). The DKG graph will be denser.

### `physical_type` taxonomy
Replace finance's `economic_type` with physics-appropriate types. Full list in Section 1 above.

### `source_type` values
`measured`, `fundamental_constant`, `derived_from_theory`, `model_output`, `empirical_fit`, `tabulated`, `simulation_output`

---

## 6. Open Questions

1. **Separate or merged DKG?** Should physics have its own `physics_dkg_enriched.json` or merge into the existing one?
2. **Equation file split:** One massive file or one per domain? (Finance uses one file)
3. **Priority domain for pilot:** Which domain first? Recommendation: Basic Physics (most foundational)
4. **Book acquisition strategy:** University library access available?
5. **Budget for enrichment:** ~3x finance corpus → ~$30-150 LLM cost for enrichment passes