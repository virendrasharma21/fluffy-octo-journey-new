# Physical Units: MKS (SI), CGS, and Transformations

---

## 1. Base Units

### SI (MKS) Base Units

| Quantity | Unit | Symbol | Definition (2019 SI) |
|---|---|---|---|
| Length | metre | m | Fixed by speed of light c = 299 792 458 m/s |
| Mass | kilogram | kg | Fixed by Planck constant h = 6.626 070 15 × 10⁻³⁴ J s |
| Time | second | s | Fixed by Cs-133 hyperfine transition Δν = 9 192 631 770 Hz |
| Electric current | ampere | A | Fixed by elementary charge e = 1.602 176 634 × 10⁻¹⁹ C |
| Temperature | kelvin | K | Fixed by Boltzmann constant k_B = 1.380 649 × 10⁻²³ J/K |
| Amount of substance | mole | mol | Fixed by Avogadro constant N_A = 6.022 140 76 × 10²³ mol⁻¹ |
| Luminous intensity | candela | cd | Fixed by luminous efficacy K_cd = 683 lm/W at 540 THz |

### CGS Base Units

| Quantity | Unit | Symbol | Relation to SI |
|---|---|---|---|
| Length | centimetre | cm | 1 cm = 10⁻² m |
| Mass | gram | g | 1 g = 10⁻³ kg |
| Time | second | s | Same as SI |

---

## 2. Derived Mechanical Units: MKS ↔ CGS

| Quantity | SI Unit (MKS) | Symbol | CGS Unit | Symbol | Conversion (SI → CGS) |
|---|---|---|---|---|---|
| **Length** | metre | m | centimetre | cm | 1 m = 10² cm |
| **Mass** | kilogram | kg | gram | g | 1 kg = 10³ g |
| **Time** | second | s | second | s | 1 s = 1 s |
| **Velocity** | m s⁻¹ | | cm s⁻¹ | | 1 m/s = 10² cm/s |
| **Acceleration** | m s⁻² | | cm s⁻² (gal) | Gal | 1 m/s² = 10² cm/s² |
| **Force** | newton | N = kg m s⁻² | dyne | dyn = g cm s⁻² | 1 N = 10⁵ dyn |
| **Energy** | joule | J = kg m² s⁻² | erg | erg = g cm² s⁻² | 1 J = 10⁷ erg |
| **Power** | watt | W = J s⁻¹ | erg s⁻¹ | | 1 W = 10⁷ erg/s |
| **Pressure** | pascal | Pa = N m⁻² | barye | Ba = dyn cm⁻² | 1 Pa = 10 Ba |
| **Dynamic viscosity** | Pa s | | poise | P = g cm⁻¹ s⁻¹ | 1 Pa s = 10 P |
| **Kinematic viscosity** | m² s⁻¹ | | stokes | St = cm² s⁻¹ | 1 m²/s = 10⁴ St |
| **Density** | kg m⁻³ | | g cm⁻³ | | 1 kg/m³ = 10⁻³ g/cm³ |
| **Momentum** | kg m s⁻¹ | | g cm s⁻¹ | | 1 kg m/s = 10⁵ g cm/s |
| **Angular momentum** | kg m² s⁻¹ | | g cm² s⁻¹ | | 1 kg m²/s = 10⁷ g cm²/s |
| **Torque** | N m | | dyn cm | | 1 N m = 10⁷ dyn cm |
| **Surface tension** | N m⁻¹ | | dyn cm⁻¹ | | 1 N/m = 10³ dyn/cm |
| **Wavenumber** | m⁻¹ | | cm⁻¹ | | 1 m⁻¹ = 10⁻² cm⁻¹ |

---

## 3. Electromagnetic Units: SI ↔ Gaussian CGS ↔ ESU ↔ EMU

Electromagnetic units have three CGS sub-systems. The key difference is the treatment of 4πε₀ and μ₀.

### Fundamental EM conversions

| Quantity | SI Unit | Gaussian CGS Unit | Conversion factor |
|---|---|---|---|
| **Charge** | coulomb (C) | statcoulomb (statC, esu) | 1 C = 2.997 924 58 × 10⁹ statC |
| **Current** | ampere (A) | statampere (statA) | 1 A = 2.997 924 58 × 10⁹ statA |
| **Electric potential** | volt (V) | statvolt (statV) | 1 V = (1/299.792 458) statV = 3.335 641 × 10⁻³ statV |
| **Electric field** | V m⁻¹ | statV cm⁻¹ | 1 V/m = 3.335 641 × 10⁻⁵ statV/cm |
| **Electric displacement** | C m⁻² | statC cm⁻² | 1 C/m² = 2.997 924 58 × 10⁵ statC/cm² |
| **Magnetic field B** | tesla (T) | gauss (G) | 1 T = 10⁴ G |
| **Magnetic field H** | A m⁻¹ | oersted (Oe) | 1 A/m = 4π × 10⁻³ Oe |
| **Magnetic flux** | weber (Wb) | maxwell (Mx) | 1 Wb = 10⁸ Mx |
| **Magnetic moment** | A m² (or J/T) | erg/G | 1 A m² = 10³ erg/G |
| **Magnetization** | A m⁻¹ | emu cm⁻³ | 1 A/m = 10⁻³ emu/cm³ |
| **Capacitance** | farad (F) | cm (statfarad) | 1 F = 8.987 55 × 10¹¹ cm |
| **Inductance** | henry (H) | cm⁻¹ s² (stathenry) | 1 H = (1/8.987 55) × 10⁻¹¹ s²/cm |
| **Resistance** | ohm (Ω) | s cm⁻¹ (statohm) | 1 Ω = (1/8.987 55) × 10⁻¹¹ s/cm |
| **Conductance** | siemens (S) | cm s⁻¹ | 1 S = 8.987 55 × 10¹¹ cm/s |
| **Polarization P** | C m⁻² | statC cm⁻² (esu) | 1 C/m² = 2.997 924 58 × 10⁵ statC/cm² |
| **Permittivity** | F m⁻¹ | dimensionless (Gaussian) | ε₀ = 1/(4π) in Gaussian |
| **Permeability** | H m⁻¹ | dimensionless (Gaussian) | μ₀ = 4π/c² in Gaussian |
| **Dipole moment (electric)** | C m | statC cm (debye) | 1 debye = 3.335 641 × 10⁻³⁰ C m |

### The three CGS sub-systems

| Sub-system | ε₀ | μ₀ | Charge unit | B unit | Used in |
|---|---|---|---|---|---|
| **Gaussian** | 1/(4π) | 4π/c² | statcoulomb | gauss | Most physics textbooks (Jackson, Griffiths optional) |
| **ESU (electrostatic)** | 1/(4π) | 1/c² | statcoulomb | — | Electrostatics |
| **EMU (electromagnetic)** | c² | 4π | abcoulomb | gauss | Magnetic measurements |

### Maxwell's equations in SI vs Gaussian

| Equation | SI form | Gaussian form |
|---|---|---|
| Gauss (E) | ∇·**E** = ρ/ε₀ | ∇·**E** = 4πρ |
| Gauss (B) | ∇·**B** = 0 | ∇·**B** = 0 |
| Faraday | ∇×**E** = -∂**B**/∂t | ∇×**E** = -(1/c)∂**B**/∂t |
| Ampere-Maxwell | ∇×**B** = μ₀**J** + μ₀ε₀∂**E**/∂t | ∇×**B** = (4π/c)**J** + (1/c)∂**E**/∂t |
| Lorentz force | **F** = q(**E** + **v**×**B**) | **F** = q(**E** + **v**×**B**/c) |
| Coulomb's law | F = q₁q₂/(4πε₀r²) | F = q₁q₂/r² |
| Biot-Savart | d**B** = (μ₀/4π) I d**l**×**r̂**/r² | d**B** = (1/c) I d**l**×**r̂**/r² |

---

## 4. Thermodynamic Units

| Quantity | SI Unit | CGS Unit | Conversion | Other common |
|---|---|---|---|---|
| Temperature | K | K | same | °C = K - 273.15; °F = 9/5 °C + 32 |
| Energy | J | erg | 1 J = 10⁷ erg | eV, cal, BTU, kWh |
| Heat capacity | J K⁻¹ | erg K⁻¹ | 1 J/K = 10⁷ erg/K | cal/(g·°C) |
| Specific heat | J kg⁻¹ K⁻¹ | erg g⁻¹ K⁻¹ | 1 J/(kg K) = 10⁴ erg/(g K) | cal/(g·°C) |
| Thermal conductivity | W m⁻¹ K⁻¹ | erg s⁻¹ cm⁻¹ K⁻¹ | 1 W/(m K) = 10⁵ erg/(s cm K) | |
| Entropy | J K⁻¹ | erg K⁻¹ | 1 J/K = 10⁷ erg/K | k_B (nat. unit) |

| Conversion | Value |
|---|---|
| 1 calorie (thermochemical) | 4.184 J (exact) |
| 1 BTU | 1055.06 J |
| 1 kWh | 3.6 × 10⁶ J (exact) |
| 1 atmosphere | 101 325 Pa (exact) |
| 1 bar | 10⁵ Pa (exact) |
| 1 torr | 133.322 Pa |
| 1 mmHg | 133.322 Pa |
| 1 psi | 6894.76 Pa |

---

## 5. Radiation and Nuclear Units

| Quantity | SI Unit | Symbol | Other Unit | Conversion |
|---|---|---|---|---|
| Activity | becquerel | Bq = s⁻¹ | curie (Ci) | 1 Ci = 3.7 × 10¹⁰ Bq |
| Absorbed dose | gray | Gy = J/kg | rad | 1 Gy = 100 rad |
| Equivalent dose | sievert | Sv = J/kg | rem | 1 Sv = 100 rem |
| Exposure | C/kg | | roentgen (R) | 1 R = 2.58 × 10⁻⁴ C/kg |
| Cross-section | m² | | barn (b) | 1 b = 10⁻²⁸ m² = 10⁻²⁴ cm² |
| Energy | J | | eV, MeV, GeV | 1 eV = 1.602 176 634 × 10⁻¹⁹ J |
| Length | m | | fermi (fm) | 1 fm = 10⁻¹⁵ m |
| Mass (particle) | kg | | MeV/c², u | 1 u = 931.494 MeV/c² |

---

## 6. Natural Unit Systems

### Natural units (particle physics): ℏ = c = 1

| Quantity | Dimension | Expressed in | Conversion to SI |
|---|---|---|---|
| Length | [Energy]⁻¹ | GeV⁻¹ | 1 GeV⁻¹ = 0.197 327 fm = 1.973 × 10⁻¹⁶ m |
| Time | [Energy]⁻¹ | GeV⁻¹ | 1 GeV⁻¹ = 6.582 × 10⁻²⁵ s |
| Mass | [Energy] | GeV | 1 GeV = 1.783 × 10⁻²⁷ kg |
| Momentum | [Energy] | GeV | 1 GeV = 5.344 × 10⁻¹⁹ kg m/s |
| Temperature | [Energy] | GeV | 1 GeV = 1.160 × 10¹³ K |
| Cross-section | [Energy]⁻² | GeV⁻² | 1 GeV⁻² = 0.3894 mb = 3.894 × 10⁻³² m² |
| Decay rate | [Energy] | GeV | 1 GeV = 1.519 × 10²⁴ s⁻¹ |

**Key identity:** ℏc = 197.327 MeV fm

### Natural units (GR): G = c = 1

| Quantity | Dimension | Conversion to SI |
|---|---|---|
| Mass | [Length] | 1 m = c²/G × 1 kg = 1.347 × 10²⁷ kg |
| Time | [Length] | 1 m = c × 1 s = 3.336 × 10⁻⁹ s |
| M_☉ in length | | 1 M_☉ = GM_☉/c² = 1.477 km |
| M_☉ in time | | 1 M_☉ = GM_☉/c³ = 4.926 μs |

### Planck units: ℏ = c = G = k_B = 1

| Quantity | Symbol | SI Value |
|---|---|---|
| Planck length | l_P = √(ℏG/c³) | 1.616 × 10⁻³⁵ m |
| Planck time | t_P = √(ℏG/c⁵) | 5.391 × 10⁻⁴⁴ s |
| Planck mass | m_P = √(ℏc/G) | 2.176 × 10⁻⁸ kg = 1.221 × 10¹⁹ GeV/c² |
| Planck temperature | T_P = √(ℏc⁵/(Gk_B²)) | 1.417 × 10³² K |
| Planck energy | E_P = m_P c² | 1.956 × 10⁹ J |
| Planck charge | q_P = √(4πε₀ℏc) | 1.876 × 10⁻¹⁸ C |

### Atomic units (a.u.): ℏ = m_e = e = 4πε₀ = 1

| Quantity | SI Value |
|---|---|
| Length (bohr) = a₀ | 5.292 × 10⁻¹¹ m |
| Energy (hartree) = E_h | 4.360 × 10⁻¹⁸ J = 27.211 eV |
| Time = ℏ/E_h | 2.419 × 10⁻¹⁷ s |
| Velocity = αc | 2.188 × 10⁶ m/s |
| Electric field = E_h/(ea₀) | 5.142 × 10¹¹ V/m |
| Electric potential = E_h/e | 27.211 V |

---

## 7. Pressure Units Cross-Reference

| Unit | Pa | atm | bar | torr | psi |
|---|---|---|---|---|---|
| 1 Pa | 1 | 9.8692 × 10⁻⁶ | 10⁻⁵ | 7.5006 × 10⁻³ | 1.4504 × 10⁻⁴ |
| 1 atm | 101 325 | 1 | 1.01325 | 760 | 14.696 |
| 1 bar | 100 000 | 0.98692 | 1 | 750.06 | 14.504 |
| 1 torr | 133.322 | 1.3158 × 10⁻³ | 1.3332 × 10⁻³ | 1 | 0.019337 |
| 1 psi | 6894.76 | 0.068046 | 0.068948 | 51.715 | 1 |

---

## 8. Energy Units Cross-Reference

| Unit | J | eV | erg | cal | kWh | MeV | cm⁻¹ | K |
|---|---|---|---|---|---|---|---|---|
| 1 J | 1 | 6.242 × 10¹⁸ | 10⁷ | 0.2390 | 2.778 × 10⁻⁷ | 6.242 × 10¹² | 5.034 × 10²² | 7.243 × 10²² |
| 1 eV | 1.602 × 10⁻¹⁹ | 1 | 1.602 × 10⁻¹² | 3.829 × 10⁻²⁰ | 4.450 × 10⁻²⁶ | 10⁻⁶ | 8065.54 | 11 604.5 |
| 1 erg | 10⁻⁷ | 6.242 × 10¹¹ | 1 | 2.390 × 10⁻⁸ | 2.778 × 10⁻¹⁴ | 6.242 × 10⁵ | 5.034 × 10¹⁵ | 7.243 × 10¹⁵ |
| 1 MeV | 1.602 × 10⁻¹³ | 10⁶ | 1.602 × 10⁻⁶ | 3.829 × 10⁻¹⁴ | 4.450 × 10⁻²⁰ | 1 | 8.066 × 10⁹ | 1.160 × 10¹⁰ |
| 1 cm⁻¹ | 1.986 × 10⁻²³ | 1.240 × 10⁻⁴ | 1.986 × 10⁻¹⁶ | — | — | 1.240 × 10⁻¹⁰ | 1 | 1.439 |
| 1 K | 1.381 × 10⁻²³ | 8.617 × 10⁻⁵ | 1.381 × 10⁻¹⁶ | — | — | 8.617 × 10⁻¹¹ | 0.6950 | 1 |

---

## 9. Length Units Cross-Reference

| Unit | m | cm | Å | nm | fm | bohr (a₀) | mile | light-year | pc | au |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 m | 1 | 100 | 10¹⁰ | 10⁹ | 10¹⁵ | 1.890 × 10¹⁰ | 6.214 × 10⁻⁴ | — | — | — |
| 1 Å | 10⁻¹⁰ | 10⁻⁸ | 1 | 0.1 | 10⁵ | 1.890 | — | — | — | — |
| 1 fm | 10⁻¹⁵ | 10⁻¹³ | 10⁻⁵ | 10⁻⁶ | 1 | 1.890 × 10⁻⁵ | — | — | — | — |
| 1 bohr | 5.292 × 10⁻¹¹ | 5.292 × 10⁻⁹ | 0.5292 | 0.05292 | 5.292 × 10⁴ | 1 | — | — | — | — |
| 1 au | 1.496 × 10¹¹ | — | — | — | — | — | — | 1.581 × 10⁻⁵ | 4.848 × 10⁻⁶ | 1 |
| 1 ly | 9.461 × 10¹⁵ | — | — | — | — | — | — | 1 | 0.3066 | 63 241 |
| 1 pc | 3.086 × 10¹⁶ | — | — | — | — | — | — | 3.262 | 1 | 206 265 |

---

## 10. Mass Units Cross-Reference

| Unit | kg | g | u | MeV/c² | M_☉ |
|---|---|---|---|---|---|
| 1 kg | 1 | 10³ | 6.022 × 10²⁶ | 5.610 × 10²⁹ | 5.028 × 10⁻³¹ |
| 1 g | 10⁻³ | 1 | 6.022 × 10²³ | 5.610 × 10²⁶ | 5.028 × 10⁻³⁴ |
| 1 u | 1.661 × 10⁻²⁷ | 1.661 × 10⁻²⁴ | 1 | 931.494 | — |
| 1 MeV/c² | 1.783 × 10⁻³⁰ | 1.783 × 10⁻²⁷ | 1.074 × 10⁻³ | 1 | — |
| 1 m_e | 9.109 × 10⁻³¹ | 9.109 × 10⁻²⁸ | 5.486 × 10⁻⁴ | 0.511 | — |
| 1 m_p | 1.673 × 10⁻²⁷ | 1.673 × 10⁻²⁴ | 1.00728 | 938.272 | — |
| 1 M_☉ | 1.989 × 10³⁰ | 1.989 × 10³³ | 1.198 × 10⁵⁷ | 1.116 × 10⁶⁰ | 1 |

---

## 11. Time Units

| Unit | s | Relation |
|---|---|---|
| 1 minute | 60 s | exact |
| 1 hour | 3600 s | exact |
| 1 day | 86 400 s | exact (by definition) |
| 1 Julian year | 31 557 600 s | exact (365.25 days) |
| 1 sidereal year | 31 558 149.8 s | |
| 1 tropical year | 31 556 925.2 s | |
| 1 Hubble time (H₀=67.4) | 4.59 × 10¹⁷ s | = 14.5 Gyr |
| Planck time | 5.391 × 10⁻⁴⁴ s | |
| Atomic time unit (ℏ/E_h) | 2.419 × 10⁻¹⁷ s | |

---

## 12. Dimensional Analysis Quick Reference

### SI base dimensions: [M], [L], [T], [I], [Θ], [N], [J]

| Quantity | Dimensions |
|---|---|
| Velocity | [L T⁻¹] |
| Acceleration | [L T⁻²] |
| Force | [M L T⁻²] |
| Energy, work | [M L² T⁻²] |
| Power | [M L² T⁻³] |
| Pressure, stress | [M L⁻¹ T⁻²] |
| Momentum | [M L T⁻¹] |
| Angular momentum | [M L² T⁻¹] |
| Torque | [M L² T⁻²] |
| Frequency | [T⁻¹] |
| Charge | [I T] |
| Electric field | [M L T⁻³ I⁻¹] |
| Magnetic field B | [M T⁻² I⁻¹] |
| Electric potential | [M L² T⁻³ I⁻¹] |
| Resistance | [M L² T⁻³ I⁻²] |
| Capacitance | [M⁻¹ L⁻² T⁴ I²] |
| Inductance | [M L² T⁻² I⁻²] |
| Magnetic flux | [M L² T⁻² I⁻¹] |
| Entropy, heat capacity | [M L² T⁻² Θ⁻¹] |
| Thermal conductivity | [M L T⁻³ Θ⁻¹] |
| Viscosity (dynamic) | [M L⁻¹ T⁻¹] |
| Viscosity (kinematic) | [L² T⁻¹] |
| Surface tension | [M T⁻²] |
| Diffusion coefficient | [L² T⁻¹] |
| Action | [M L² T⁻¹] |
| Electric dipole moment | [I T L] |
| Magnetic dipole moment | [I L²] |

---

## 13. CGS-Gaussian ↔ SI Formula Translation Rules

When converting a formula from Gaussian to SI (or vice versa), apply these substitutions:

| Gaussian quantity | → SI quantity |
|---|---|
| q | q / √(4πε₀) |
| **E** | √(4πε₀) **E** |
| **B** | √(4π/μ₀) **B** |
| φ (potential) | √(4πε₀) φ |
| **A** (vector potential) | √(4π/μ₀) **A** |
| **M** (magnetization) | √(μ₀/(4π)) **M** |
| **P** (polarization) | **P** / √(4πε₀) |
| ρ (charge density) | ρ / √(4πε₀) |
| **J** (current density) | **J** / √(4πε₀) |
| χ_e (electric susceptibility) | χ_e / (4π) |
| χ_m (magnetic susceptibility) | χ_m / (4π) |
| c (speed of light) | 1/√(ε₀μ₀) |

**Rule of thumb:** Every factor of q in Gaussian gains a 1/√(4πε₀) in SI; every **B** gains a √(μ₀/(4π)); factors of c in Gaussian become factors of 1/√(ε₀μ₀) in SI.
