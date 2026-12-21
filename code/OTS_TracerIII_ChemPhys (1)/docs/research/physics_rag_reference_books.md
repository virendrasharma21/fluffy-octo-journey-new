# Physics RAG Reference Books -- Authoritative Sources for Physics Knowledge Graph

> **Date:** 2026-06-01
>
> **Purpose:** Identify 30 authoritative reference books to serve as RAG source documents for a physics domain knowledge graph, mirroring the 16 financial textbook PDFs used in the finance pipeline (`s3://tracer-iii/data/rag_checkpoints/`).
>
> **Selection criteria:** (1) Comprehensive reference works with high equation density, (2) derivations and numerical examples, (3) widely cited in the field, (4) available as PDFs, (5) thorough domain coverage.

---

## Summary

| Category | Books | Total |
|----------|-------|-------|
| Domain 1: Condensed Matter Physics | 3 | 3 |
| Domain 2: Quantum Physics | 3 | 3 |
| Domain 3: Basic Physics (Classical) | 4 | 4 |
| Domain 4: Applied Physics | 3 | 3 |
| Domain 5: High Energy & Particle Physics | 3 | 3 |
| Domain 6: Computational Physics | 3 | 3 |
| Domain 7: Other Physics | 3 | 3 |
| Domain 8: Astrophysics | 4 | 4 |
| Cross-Domain References | 4 | 4 |
| **Total** | | **30** |

---

## Domain 1: Condensed Matter Physics

### 1.1 Kittel -- Introduction to Solid State Physics (8th Edition)

- **Full title:** Introduction to Solid State Physics, 8th Edition
- **Authors:** Charles Kittel
- **Publisher:** Wiley, 2005
- **ISBN:** 978-0-471-41526-8

**Why ideal for RAG:**
The definitive undergraduate/graduate solid state physics reference, in print for over 60 years. Extremely high equation density covering crystal structures, reciprocal lattice, phonons, thermal properties, free electron theory, energy bands, semiconductor physics, Fermi surfaces, superconductivity, diamagnetism, paramagnetism, ferromagnetism, and antiferromagnetism. All equations presented in both SI and CGS-Gaussian units. Numerical examples throughout.

**Subdomains covered:** Crystal structure, lattice dynamics, phonons, thermal properties, free electron model, band theory, semiconductors, Fermi surfaces, superconductivity (BCS theory), magnetism (dia/para/ferro/antiferro), dielectrics, optical properties.

### 1.2 Ashcroft & Mermin -- Solid State Physics

- **Full title:** Solid State Physics
- **Authors:** Neil W. Ashcroft, N. David Mermin
- **Publisher:** Cengage (Saunders College Publishing), 1976
- **ISBN:** 978-0-030-83993-1

**Why ideal for RAG:**
Described as "the indispensable work on electronic systems for experimental condensed matter physicists" (MRS Bulletin, 2011). More rigorous and detailed than Kittel, with extensive derivations. Over 15,000 citations. Covers Drude model, Sommerfeld model, crystal lattices, reciprocal space, electron bands, semiconductors, surface physics, phonon spectra, Fermi liquid theory, superconductivity, and magnetism. Each chapter has detailed appendices with key equations.

**Subdomains covered:** Free electron theory, Bloch theorem, band structure calculations, tight-binding, OPW/APW methods, Fermi surfaces, transport theory, phonons, electron-phonon interaction, semiconductors, superconductivity, magnetism.

### 1.3 Marder -- Condensed Matter Physics (2nd Edition)

- **Full title:** Condensed Matter Physics, 2nd Edition
- **Authors:** Michael P. Marder
- **Publisher:** Wiley, 2010
- **ISBN:** 978-0-470-61798-4

**Why ideal for RAG:**
Covers both traditional solid state and modern soft matter topics in a single volume. Includes band theory, transport theory, semiconductor physics, quantum Hall effect, quasicrystals, Berry phases, Luttinger liquids, liquid crystals, polymers, and fluid dynamics. Strong on numerical examples and modern applications. Good complement to Kittel and Ashcroft/Mermin by adding soft condensed matter coverage.

**Subdomains covered:** Band theory, transport, semiconductors, superconductivity, quantum Hall effect, quasicrystals, Berry phases, Luttinger liquids, polymers, liquid crystals, colloids, fluid dynamics in soft matter.

---

## Domain 2: Quantum Physics

### 2.1 Sakurai & Napolitano -- Modern Quantum Mechanics (3rd Edition)

- **Full title:** Modern Quantum Mechanics, 3rd Edition
- **Authors:** J. J. Sakurai, Jim Napolitano
- **Publisher:** Cambridge University Press, 2021
- **ISBN:** 978-1-108-47322-4

**Why ideal for RAG:**
The standard graduate quantum mechanics textbook worldwide. Dense with equations and rigorous derivations. Covers Dirac notation, angular momentum (Clebsch-Gordan coefficients, Wigner-Eckart theorem), symmetry operations, perturbation theory (time-dependent and time-independent), scattering theory, path integrals, Bell's inequality, and relativistic quantum mechanics. The 3rd edition adds neutrino oscillations, expanded path integral treatment, and quantum entanglement discussions.

**Subdomains covered:** QM foundations (Stern-Gerlach, postulates), angular momentum, symmetries, perturbation theory, variational methods, WKB, scattering theory, identical particles, Feynman path integrals, relativistic QM (Klein-Gordon, Dirac equations).

### 2.2 Griffiths & Schroeder -- Introduction to Quantum Mechanics (3rd Edition)

- **Full title:** Introduction to Quantum Mechanics, 3rd Edition
- **Authors:** David J. Griffiths, Darrell F. Schroeter
- **Publisher:** Cambridge University Press, 2018
- **ISBN:** 978-1-107-18963-8

**Why ideal for RAG:**
The most widely used undergraduate QM textbook. Exceptional clarity of derivations. Contains approximately 90 worked examples and over 600 problems. Covers wave functions, time-independent Schrodinger equation (infinite well, harmonic oscillator, hydrogen atom), formalism (Hilbert space, observables), 3D problems, identical particles, perturbation theory, variational principle, WKB, scattering, and relativistic QM (Klein-Gordon, Dirac).

**Subdomains covered:** Wave mechanics, Schrodinger equation, harmonic oscillator, hydrogen atom, angular momentum, spin, addition of angular momenta, perturbation theory, WKB, scattering, identical particles, solids (band theory basics), Bell's theorem.

### 2.3 Nielsen & Chuang -- Quantum Computation and Quantum Information (10th Anniversary Edition)

- **Full title:** Quantum Computation and Quantum Information: 10th Anniversary Edition
- **Authors:** Michael A. Nielsen, Isaac L. Chuang
- **Publisher:** Cambridge University Press, 2010
- **ISBN:** 978-1-107-00217-3

**Why ideal for RAG:**
One of the most cited books in physics. The definitive reference for quantum information theory. Covers quantum circuits, quantum Fourier transform, Shor's algorithm, Grover search, quantum error correction, quantum noise/decoherence, entropy measures (von Neumann entropy, quantum relative entropy), quantum channel capacity, quantum cryptography. Self-contained introduction to required linear algebra and quantum mechanics.

**Subdomains covered:** Quantum circuits, quantum algorithms (Shor, Grover, Deutsch-Jozsa), quantum error correction (Steane, Shor codes, stabilizer formalism), quantum noise, density matrices, quantum teleportation, quantum cryptography, quantum entropy and information theory.

---

## Domain 3: Basic Physics (Classical Mechanics, E&M, Thermo, Optics)

### 3.1 Goldstein, Poole & Safko -- Classical Mechanics (3rd Edition)

- **Full title:** Classical Mechanics, 3rd Edition
- **Authors:** Herbert Goldstein, Charles P. Poole, John L. Safko
- **Publisher:** Addison-Wesley, 2002
- **ISBN:** 978-0-201-65702-9

**Why ideal for RAG:**
The standard graduate classical mechanics textbook for over 50 years. Extremely equation-dense with full derivations. Covers Lagrangian and Hamiltonian mechanics, variational principles, central force problem, rigid body dynamics (Euler equations, Euler angles), oscillations, canonical transformations, Hamilton-Jacobi theory, classical chaos, continuous systems, and the transition to quantum mechanics. Numerical examples throughout.

**Subdomains covered:** Lagrangian mechanics, Hamiltonian mechanics, variational calculus, central force problems, Kepler problem, rigid body dynamics, coupled oscillations, canonical transformations, Hamilton-Jacobi theory, action-angle variables, classical perturbation theory, nonlinear dynamics, continuous systems and fields.

### 3.2 Griffiths -- Introduction to Electrodynamics (4th Edition)

- **Full title:** Introduction to Electrodynamics, 4th Edition
- **Authors:** David J. Griffiths
- **Publisher:** Cambridge University Press, 2017
- **ISBN:** 978-1-108-42041-9

**Why ideal for RAG:**
The most widely used E&M textbook at the advanced undergraduate level. Exceptional derivation quality covering all of classical electrodynamics. Covers vector calculus, electrostatics, Laplace/Poisson equations, boundary value problems, multipole expansions, electrostatics in matter, magnetostatics, Faraday's law, Maxwell's equations, electromagnetic waves (propagation, reflection, transmission, dispersion, waveguides), radiation (dipole, Lienard-Wiechert potentials), and special relativity.

**Subdomains covered:** Electrostatics, Gauss's law, Laplace equation, boundary value problems, dielectrics, magnetostatics, Biot-Savart law, Ampere's law, magnetic materials, Faraday's law, Maxwell's equations, Poynting theorem, EM waves, waveguides, radiation, special relativity, electrodynamics formulation.

### 3.3 Schroeder -- An Introduction to Thermal Physics

- **Full title:** An Introduction to Thermal Physics
- **Authors:** Daniel V. Schroeder
- **Publisher:** Oxford University Press, 2021 (reissue); original Addison-Wesley, 2000
- **ISBN:** 978-0-192-89555-4

**Why ideal for RAG:**
Comprehensive coverage of thermodynamics and statistical mechanics in a single volume. Covers energy, entropy, temperature, thermodynamic potentials, engines and refrigerators, free energy, chemical thermodynamics (phase transitions, chemical equilibrium), Boltzmann statistics, quantum statistics (Fermi-Dirac, Bose-Einstein), blackbody radiation, Debye model, Bose-Einstein condensation, and systems of interacting particles (Ising model). All key equations derived from first principles with numerical examples.

**Subdomains covered:** Thermodynamics (laws, potentials, Maxwell relations, phase transitions), statistical mechanics (Boltzmann, Fermi-Dirac, Bose-Einstein distributions), kinetic theory, heat engines, free energy, chemical equilibrium, quantum gases, Debye solids, Ising model, mean field theory.

### 3.4 Hecht -- Optics (5th Edition)

- **Full title:** Optics, 5th Edition
- **Authors:** Eugene Hecht
- **Publisher:** Pearson, 2017
- **ISBN:** 978-0-133-97722-6

**Why ideal for RAG:**
The standard optics reference textbook. Covers geometric optics (reflection, refraction, lenses, mirrors, ray tracing), wave optics (interference, diffraction -- Fraunhofer and Fresnel, coherence), polarization, Fourier optics, electromagnetic theory of light, lasers, and modern optics. Extensive numerical examples with real optical system parameters. Hundreds of diagrams and equations.

**Subdomains covered:** Geometric optics, wave optics, electromagnetic theory of light, interference (Young's, thin films, Michelson, Fabry-Perot), diffraction (Fraunhofer, Fresnel, gratings), polarization (Jones/Mueller matrices, birefringence), coherence theory, Fourier optics, fiber optics, lasers, holography.

---

## Domain 4: Applied Physics

### 4.1 Sze, Li & Ng -- Physics of Semiconductor Devices (4th Edition)

- **Full title:** Physics of Semiconductor Devices, 4th Edition
- **Authors:** Simon M. Sze, Yiming Li, Kwok K. Ng
- **Publisher:** Wiley, 2021
- **ISBN:** 978-1-119-42911-1

**Why ideal for RAG:**
The most cited book in semiconductor physics (over 15,000 citations across editions). Contains approximately 1,000 references, 650+ technical illustrations, and 24+ tables of material parameters. Covers fundamental semiconductor physics (band structure, carrier transport, p-n junctions), bipolar transistors, MOSFETs, LEDs, solar cells, photodetectors, and emerging nanodevices. Equations for all device physics with extensive numerical parameter tables.

**Subdomains covered:** Semiconductor fundamentals (energy bands, carrier concentration, transport), p-n junctions, bipolar transistors, MOS capacitors, MOSFETs, heterojunction devices, LEDs, laser diodes, photodetectors, solar cells, tunnel devices, IMPATT diodes, transferred-electron devices.

### 4.2 Horowitz & Hill -- The Art of Electronics (3rd Edition)

- **Full title:** The Art of Electronics, 3rd Edition
- **Authors:** Paul Horowitz, Winfield Hill
- **Publisher:** Cambridge University Press, 2015
- **ISBN:** 978-0-521-80926-9

**Why ideal for RAG:**
The gold-standard electronics reference. Contains 80+ component tables (listing 1,650 active components), 90 oscilloscope screenshots of working circuits, and dozens of graphs of measured device data. Covers DC circuits, transistors (BJT, FET), operational amplifiers, active filters, oscillators, voltage regulators, digital electronics, microprocessors, ADC/DAC, RF design, low-noise techniques, and precision circuits. Practical equations and design formulas throughout.

**Subdomains covered:** DC/AC circuits, transistor biasing, amplifier design, operational amplifiers, active filters, oscillators, power supplies, voltage regulation, digital logic, microcontrollers, data converters, RF design, low-noise design, precision measurement circuits.

### 4.3 Chen -- Introduction to Plasma Physics and Controlled Fusion (3rd Edition)

- **Full title:** Introduction to Plasma Physics and Controlled Fusion, 3rd Edition
- **Authors:** Francis F. Chen
- **Publisher:** Springer, 2016
- **ISBN:** 978-3-319-22308-7

**Why ideal for RAG:**
The pioneering undergraduate plasma physics textbook (first edition 1973). Covers single-particle motions (guiding center drifts, adiabatic invariants, magnetic mirrors), plasma fluid equations (MHD, two-fluid model), wave motions (electromagnetic and electrostatic waves in plasmas, Alfven waves), diffusion and resistivity, Landau damping, plasma instabilities, nonlinear phenomena, and controlled fusion. All algebraic steps are shown explicitly.

**Subdomains covered:** Single-particle motions, guiding center theory, plasma fluid equations, MHD equilibrium and stability, plasma waves (Alfven, ion acoustic, electron plasma), Landau damping, Debye shielding, diffusion, resistivity, plasma diagnostics, magnetic confinement fusion (tokamaks, stellarators), inertial confinement fusion.

---

## Domain 5: High Energy & Particle Physics

### 5.1 Peskin & Schroeder -- An Introduction to Quantum Field Theory

- **Full title:** An Introduction to Quantum Field Theory
- **Authors:** Michael E. Peskin, Daniel V. Schroeder
- **Publisher:** CRC Press (originally Addison-Wesley), 1995/2019 reissue
- **ISBN:** 978-0-367-32056-0

**Why ideal for RAG:**
The standard graduate QFT textbook, cited by Nima Arkani-Hamed as one of the two classics in the field. Extremely equation-dense with worked calculations. Part I: Quantum electrodynamics (Feynman diagrams, cross sections, decay rates, loop corrections). Part II: Renormalization group, Wilsonian approach. Part III: Non-Abelian gauge theories, Standard Model, spontaneous symmetry breaking, anomalies. Detailed worked examples for every cross-section and decay rate calculation.

**Subdomains covered:** Canonical quantization, Feynman diagrams, QED (tree-level and loop), renormalization (dimensional regularization, MS-bar scheme), running couplings, spontaneous symmetry breaking, Higgs mechanism, non-Abelian gauge theories, QCD (asymptotic freedom, confinement), electroweak theory, anomalies, Standard Model phenomenology.

### 5.2 Griffiths -- Introduction to Elementary Particles (2nd Edition, Revised)

- **Full title:** Introduction to Elementary Particles, 2nd Edition, Revised
- **Authors:** David Griffiths
- **Publisher:** Wiley-VCH, 2008
- **ISBN:** 978-3-527-40601-2

**Why ideal for RAG:**
The standard advanced undergraduate particle physics textbook. Covers relativistic kinematics, Feynman calculus for QED/QCD/weak interactions, symmetries (Noether's theorem, isospin, SU(3) flavor, color), gauge theories, electroweak unification, Higgs mechanism, neutrino oscillations, and CP violation. Clear derivations of Feynman rules and cross-section formulas. More accessible entry point than Peskin & Schroeder.

**Subdomains covered:** Relativistic kinematics, Dirac equation, QED Feynman rules, QCD (color, gluons, asymptotic freedom), weak interactions (V-A theory, W and Z bosons), electroweak unification, Higgs mechanism, neutrino physics, quark model, hadron spectroscopy, CP violation, GUTs overview.

### 5.3 Particle Data Group -- Review of Particle Physics (2024/2025)

- **Full title:** Review of Particle Physics
- **Authors:** S. Navas et al. (Particle Data Group)
- **Publisher:** Physical Review D 110, 030001 (2024) + 2025 update
- **Access:** Free at https://pdg.lbl.gov/

**Why ideal for RAG:**
The most comprehensive compendium of particle physics data and review articles in existence, updated biennially. Contains Summary Tables of all known particle properties (masses, widths, lifetimes, branching fractions, cross sections), 97 review articles covering theoretical and experimental topics, and extensive formulae. Reviews cover Higgs physics, supersymmetry, neutrino mixing, dark matter, cosmology, QCD, electroweak physics, and statistical methods. The Particle Physics Booklet extracts essential tables, figures, and equations. Freely available as PDF.

**Subdomains covered:** All particle properties (leptons, quarks, mesons, baryons, gauge bosons, Higgs), QCD, electroweak theory, neutrino physics, dark matter, dark energy, cosmological parameters, CP violation, CKM matrix, PMNS matrix, cross sections, branching ratios, fundamental constants, statistical methods for HEP.

---

## Domain 6: Computational Physics

### 6.1 Newman -- Computational Physics (with Python)

- **Full title:** Computational Physics
- **Authors:** Mark Newman
- **Publisher:** CreateSpace, 2012 (University of Michigan)
- **ISBN:** 978-1-480-14551-1

**Why ideal for RAG:**
Complete introduction to computational physics with all examples in Python. Covers numerical integration (trapezoidal, Simpson, Gaussian quadrature, Monte Carlo), linear algebra (LU decomposition, eigenvalue problems, SVD), ODEs (Euler, Runge-Kutta, Verlet, adaptive methods), PDEs (finite difference, relaxation, spectral methods), Fourier analysis (DFT, FFT), Monte Carlo methods (importance sampling, Metropolis, simulated annealing), and optimization. Over 250 end-of-chapter problems with physics applications.

**Subdomains covered:** Numerical integration, root finding, linear algebra, ODE solvers, PDE solvers (Laplace, diffusion, wave equation), FFT, random processes, Monte Carlo simulation (Ising model, percolation), optimization, molecular dynamics basics.

### 6.2 Thijssen -- Computational Physics (2nd Edition)

- **Full title:** Computational Physics, 2nd Edition
- **Authors:** Jos Thijssen
- **Publisher:** Cambridge University Press, 2007
- **ISBN:** 978-0-521-83346-2

**Why ideal for RAG:**
Advanced computational physics covering methods not found in Newman. Includes density functional theory (DFT), quantum Monte Carlo (variational and diffusion), molecular dynamics (Verlet, constraints, Nose-Hoover thermostat), classical Monte Carlo (Metropolis, Wang-Landau), finite element methods, lattice gauge theory, the transfer matrix method, and the Car-Parrinello method. Combines mathematical rigor with practical implementation guidance.

**Subdomains covered:** DFT (Kohn-Sham equations, LDA, GGA), quantum Monte Carlo (VMC, DMC), Hartree-Fock, molecular dynamics, classical Monte Carlo, finite element methods, lattice Boltzmann, lattice gauge theory, stochastic methods, transfer matrix, electronic structure calculations.

### 6.3 Frenkel & Smit -- Understanding Molecular Simulation (3rd Edition)

- **Full title:** Understanding Molecular Simulation: From Algorithms to Applications, 3rd Edition
- **Authors:** Daan Frenkel, Berend Smit
- **Publisher:** Academic Press (Elsevier), 2023
- **ISBN:** 978-0-323-90292-2

**Why ideal for RAG:**
The standard reference for molecular simulation methods. Covers statistical mechanics foundations, Monte Carlo methods (Metropolis, Gibbs ensemble, expanded ensemble, Wang-Landau), molecular dynamics (integration algorithms, constraints, thermostats, barostats), free energy calculations (thermodynamic integration, perturbation theory, umbrella sampling), rare events (transition path sampling), coarse-grained methods, and advanced sampling. Bridges theory and practical implementation.

**Subdomains covered:** Statistical mechanics foundations, MC methods (NVT, NPT, grand canonical, Gibbs ensemble), MD algorithms (Verlet, leapfrog, SHAKE), Ewald summation, free energy methods, rare event sampling, biased sampling, coarse graining, dissipative particle dynamics, lattice Boltzmann.

---

## Domain 7: Other Physics (Mathematical Physics, Biophysics, Nonlinear Dynamics)

### 7.1 Arfken, Weber & Harris -- Mathematical Methods for Physicists (7th Edition)

- **Full title:** Mathematical Methods for Physicists: A Comprehensive Guide, 7th Edition
- **Authors:** George B. Arfken, Hans J. Weber, Frank E. Harris
- **Publisher:** Academic Press (Elsevier), 2013
- **ISBN:** 978-0-123-84654-9

**Why ideal for RAG:**
The definitive mathematical methods reference for physicists, continuously in print since 1966. Covers vector analysis, tensors, matrices, complex analysis, Green's functions, Sturm-Liouville theory, Bessel functions, Legendre functions, spherical harmonics, special functions (hypergeometric, confluent hypergeometric, Laguerre, Hermite), Fourier analysis, integral transforms, ODEs, PDEs, variational calculus, group theory, and probability. Over 1,400 pages of equations with physics applications.

**Subdomains covered:** Linear algebra, tensor analysis, complex variable theory, residue calculus, differential equations (ODE, PDE), special functions (Bessel, Legendre, Laguerre, Hermite, hypergeometric), Green's functions, integral equations, Fourier and Laplace transforms, variational methods, group theory (Lie groups, representations), probability and statistics.

### 7.2 Strogatz -- Nonlinear Dynamics and Chaos (3rd Edition)

- **Full title:** Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering, 3rd Edition
- **Authors:** Steven H. Strogatz
- **Publisher:** CRC Press, 2024
- **ISBN:** 978-0-367-02605-5

**Why ideal for RAG:**
The standard textbook on nonlinear dynamics, systematically developing the theory from first-order ODEs to chaos. Covers bifurcations (saddle-node, transcritical, pitchfork, Hopf), phase plane analysis, limit cycles (Poincare-Bendixson theorem, Lienard systems), Lorenz equations, chaos (Lyapunov exponents, strange attractors), iterated maps (logistic map, period doubling), renormalization, fractals (box-counting dimension, Hausdorff dimension), and the Kuramoto model (3rd edition). Applications span mechanical vibrations, lasers, superconducting circuits, biological rhythms, and chemical oscillators.

**Subdomains covered:** Fixed points, stability analysis, bifurcation theory, phase portraits, limit cycles, Poincare maps, chaos (Lorenz, Rossler), Lyapunov exponents, fractal geometry, iterated maps, period doubling, universality, strange attractors, coupled oscillators, synchronization (Kuramoto model).

### 7.3 Nelson -- Biological Physics: Energy, Information, Life (Student Edition)

- **Full title:** Biological Physics: Energy, Information, Life (Student Edition)
- **Authors:** Philip Nelson
- **Publisher:** Physics is Beautiful, 2020 (Student Edition); original W.H. Freeman, 2004
- **ISBN:** 978-0-578-68702-5

**Why ideal for RAG:**
Bridges physics and biology with quantitative rigor. Covers random walks and diffusion (Fick's laws, Langevin equation, Fokker-Planck equation), statistical mechanics in biology (free energy landscapes, chemical potential), molecular motors (Brownian ratchets, kinesin, myosin), self-assembly (micelles, membranes, DNA), electrostatics in solution (Debye-Huckel theory, Poisson-Boltzmann equation), nerve impulses (Hodgkin-Huxley model, cable equation), and information in biology (Shannon entropy, genetic code). Physics equations applied to biological systems with numerical examples.

**Subdomains covered:** Diffusion and random walks, Brownian motion, Langevin dynamics, entropic forces, molecular motors, polymer physics (freely jointed chain, worm-like chain), membrane biophysics, electrostatics in solution, nerve impulse propagation, chemical kinetics (Michaelis-Menten), information theory in biology.

---

## Domain 8: Astrophysics

### 8.1 Carroll & Ostlie -- An Introduction to Modern Astrophysics (2nd Edition)

- **Full title:** An Introduction to Modern Astrophysics, 2nd Edition
- **Authors:** Bradley W. Carroll, Dale A. Ostlie
- **Publisher:** Cambridge University Press, 2017
- **ISBN:** 978-1-108-42216-1

**Why ideal for RAG:**
Known as "Big Orange" or "BOB" (Big Orange Book), this is the most comprehensive single-volume astrophysics textbook. Over 1,400 pages covering every major area of astrophysics. Includes detailed equations for celestial mechanics, stellar structure (hydrostatic equilibrium, virial theorem, energy transport, opacity), stellar atmospheres (radiative transfer, Saha equation, Boltzmann excitation), nuclear reactions (pp chain, CNO cycle, triple-alpha), stellar evolution, binary stars, compact objects (white dwarfs, neutron stars, black holes), galactic structure, cosmology (Friedmann equations, Robertson-Walker metric), and large-scale structure. Numerical examples and worked problems throughout.

**Subdomains covered:** Celestial mechanics, stellar interiors, stellar atmospheres, nuclear astrophysics, stellar evolution, HR diagram, white dwarfs, neutron stars, black holes, ISM, Milky Way structure, galaxies, active galactic nuclei, cosmology (Big Bang, CMB, dark matter, dark energy), large-scale structure.

### 8.2 Carroll -- Spacetime and Geometry: An Introduction to General Relativity

- **Full title:** Spacetime and Geometry: An Introduction to General Relativity
- **Authors:** Sean M. Carroll
- **Publisher:** Cambridge University Press, 2019
- **ISBN:** 978-1-108-48896-9

**Why ideal for RAG:**
The leading modern GR textbook. Covers special relativity, manifolds, curvature (Riemann tensor, Ricci tensor, Einstein equations), gravitational radiation (linearized theory, gravitational wave energy, LIGO), Schwarzschild solution (orbits, light bending, perihelion precession), black holes (Kerr, Penrose diagrams, Hawking radiation), cosmology (Friedmann equations, inflation, perturbation theory). Clear derivations with emphasis on both mathematical structure and physical intuition.

**Subdomains covered:** Special relativity, differential geometry (manifolds, connections, curvature), Einstein field equations, Schwarzschild geometry, Kerr black holes, gravitational waves, linearized gravity, cosmology (FRW models, inflation, perturbation theory, CMB anisotropies), Penrose diagrams, causal structure.

### 8.3 Binney & Tremaine -- Galactic Dynamics (2nd Edition)

- **Full title:** Galactic Dynamics, 2nd Edition
- **Authors:** James Binney, Scott Tremaine
- **Publisher:** Princeton University Press, 2008
- **ISBN:** 978-0-691-13027-9

**Why ideal for RAG:**
Known as "the Bible of galactic dynamics," this is one of the most cited references in astrophysics. Covers potential theory (multipole expansions, Poisson's equation for self-gravitating systems), orbit theory (epicyclic motion, resonances, Lindblad resonances), equilibrium stellar systems (Jeans equations, Boltzmann equation, distribution functions), stability analysis (Jeans instability, Toomre criterion), disk dynamics (spiral structure, bars), kinetic theory (relaxation time, Fokker-Planck equation, dynamical friction), and galaxy mergers/tidal interactions.

**Subdomains covered:** Gravitational potential theory, stellar orbits, collisionless Boltzmann equation, Jeans equations, distribution functions (King, Hernquist, NFW profiles), disk dynamics, spiral structure theory, bar instabilities, kinetic theory, dynamical friction, galaxy mergers, tidal stripping, dark matter halos, N-body methods.

### 8.4 Ryden -- Introduction to Cosmology (2nd Edition)

- **Full title:** Introduction to Cosmology, 2nd Edition
- **Authors:** Barbara Ryden
- **Publisher:** Cambridge University Press, 2017
- **ISBN:** 978-1-107-15483-4

**Why ideal for RAG:**
Focused, equation-dense cosmology textbook that complements the broader Carroll & Ostlie. Covers Friedmann equations, Robertson-Walker metric, distance measures (luminosity distance, angular diameter distance, comoving distance), dark matter evidence, dark energy (cosmological constant, equation of state), Big Bang nucleosynthesis (light element abundances), CMB physics (recombination, Silk damping, acoustic oscillations), inflation (slow-roll conditions, spectral index, tensor-to-scalar ratio), structure formation (Jeans mass, Press-Schechter formalism), and observational cosmology.

**Subdomains covered:** Friedmann-Lemaitre models, cosmological parameters, distance-redshift relations, dark matter, dark energy, BBN, CMB anisotropies, inflation, perturbation theory, structure formation, baryon acoustic oscillations, gravitational lensing (cosmological), observational constraints.

---

## Cross-Domain References

### C.1 Woan -- The Cambridge Handbook of Physics Formulas

- **Full title:** The Cambridge Handbook of Physics Formulas
- **Authors:** Graham Woan
- **Publisher:** Cambridge University Press, 2003
- **ISBN:** 978-0-521-57507-2

**Why ideal for RAG:**
Quick-reference containing over 2,000 formulas covering mathematics, dynamics and mechanics, quantum physics, thermodynamics, solid state physics, electromagnetism, optics, and astrophysics. Unique tabular format identifies all variables. Ideal as a cross-domain formula lookup that complements the deeper domain-specific textbooks. Compact (240 pages) but extremely equation-dense.

**Subdomains covered:** All 8 domains at formula level: units/constants, mathematics, dynamics, quantum physics, thermodynamics, solid state, electromagnetism, optics, astrophysics.

### C.2 Wevers -- The Physics Formulary

- **Full title:** Physics Formulary
- **Authors:** J.C.A. Wevers
- **Publisher:** Self-published (free PDF), regularly updated
- **Access:** https://johanw.home.xs4all.nl/physics.pdf (free, 108 pages)

**Why ideal for RAG:**
A 108-page LaTeX document containing equations across all of physics at the advanced undergraduate/postgraduate level. Freely available and distributable. Covers mechanics, electricity and magnetism, relativity, quantum mechanics, thermodynamics, atomic physics, nuclear physics, plasma physics, solid state physics, and astrophysics. Its conciseness makes it excellent for equation extraction -- essentially a pure formula reference with minimal prose.

**Subdomains covered:** Mechanics, E&M, relativity (special and general), quantum mechanics, thermodynamics, statistical physics, solid state, nuclear physics, plasma physics, astrophysics, mathematical methods.

### C.3 NIST Digital Library of Mathematical Functions (DLMF)

- **Full title:** NIST Handbook of Mathematical Functions
- **Authors:** Frank W. J. Olver, Daniel W. Lozier, Ronald F. Boisvert, Charles W. Clark (editors)
- **Publisher:** Cambridge University Press, 2010 (print); NIST (online, continuously updated)
- **ISBN:** 978-0-521-19225-5
- **Access:** https://dlmf.nist.gov/ (free online)

**Why ideal for RAG:**
The modern successor to Abramowitz & Stegun (1964), the most cited mathematical reference in physics history. 36 chapters covering all special functions used in physics: Airy, Bessel, Legendre, hypergeometric, confluent hypergeometric, parabolic cylinder, Mathieu, Lame, elliptic integrals, theta functions, Coulomb functions, 3j/6j/9j symbols, and more. Each function entry includes definitions, differential equations, recurrence relations, integral representations, asymptotic expansions, zeros, and numerical tables. Essential for any physics knowledge graph that references special functions.

**Subdomains covered:** All special functions (Bessel, Legendre, spherical harmonics, hypergeometric, Laguerre, Hermite, Airy, Mathieu, Lame, elliptic, theta), orthogonal polynomials, gamma/beta functions, error functions, exponential integrals, combinatorial analysis, asymptotic methods, numerical methods for special functions.

### C.4 Landau & Lifshitz -- Course of Theoretical Physics (10 volumes)

- **Full title:** Course of Theoretical Physics (10 volumes)
- **Authors:** L. D. Landau, E. M. Lifshitz (+ later co-authors: Berestetskii, Pitaevskii, Kosevich)
- **Publisher:** Butterworth-Heinemann (Pergamon Press), various years (1960-1981, multiple revised editions)

**Why ideal for RAG:**
The legendary 10-volume series covering all of theoretical physics with unparalleled mathematical rigor and elegance. Won the Lenin Prize in 1962. Each volume is self-contained with complete derivations.

| Vol | Title | Primary coverage |
|-----|-------|-----------------|
| 1 | Mechanics | Lagrangian/Hamiltonian mechanics, canonical transformations |
| 2 | Classical Theory of Fields | Special relativity, general relativity, EM fields |
| 3 | Quantum Mechanics (Non-Relativistic) | Full QM formalism, scattering, identical particles |
| 4 | Relativistic Quantum Theory | QED, radiative corrections |
| 5 | Statistical Physics (Part 1) | Thermodynamics, statistical mechanics, phase transitions |
| 6 | Fluid Mechanics | Hydrodynamics, viscous flow, turbulence, compressible flow |
| 7 | Theory of Elasticity | Stress/strain, elastic waves, rods, plates, shells |
| 8 | Electrodynamics of Continuous Media | EM in matter, superconductivity, magnetohydrodynamics |
| 9 | Statistical Physics (Part 2) | Superfluidity, superconductivity, Green's functions |
| 10 | Physical Kinetics | Transport, plasma, kinetic theory |

**Subdomains covered:** Every subdomain across all 8 physics domains. The most comprehensive single source in physics, though distributed across 10 volumes. Priority for RAG: Volumes 1, 2, 3, 5, and 8 are the most equation-dense and widely referenced.

---

## Acquisition Priority and RAG Pipeline Notes

### Tier 1 -- Highest priority (acquire first, 12 books)

These books provide maximum coverage per dollar and are the backbone of the physics RAG:

| # | Book | Domain | Pages (approx) | Equation density |
|---|------|--------|-----------------|------------------|
| 1 | Cambridge Handbook of Physics Formulas (Woan) | Cross-domain | 240 | Extremely high |
| 2 | Wevers Physics Formulary | Cross-domain | 108 | Extremely high (free) |
| 3 | NIST DLMF | Cross-domain (math) | 900+ | Extremely high (free online) |
| 4 | Griffiths -- Intro to Electrodynamics | Basic | 600 | High |
| 5 | Griffiths -- Intro to QM | Quantum | 500 | High |
| 6 | Sakurai -- Modern QM | Quantum | 570 | Very high |
| 7 | Goldstein -- Classical Mechanics | Basic | 680 | Very high |
| 8 | Kittel -- Intro to Solid State | Condensed | 680 | High |
| 9 | Peskin & Schroeder -- QFT | HEP | 860 | Very high |
| 10 | Carroll & Ostlie -- Modern Astrophysics | Astro | 1400 | High |
| 11 | Newman -- Computational Physics | Comp | 550 | High |
| 12 | Arfken -- Math Methods | Other/Cross | 1200 | Very high |

### Tier 2 -- High priority (acquire second, 10 books)

| # | Book | Domain |
|---|------|--------|
| 13 | Ashcroft & Mermin -- Solid State | Condensed |
| 14 | Schroeder -- Thermal Physics | Basic |
| 15 | Sze -- Physics of Semiconductor Devices | Applied |
| 16 | Griffiths -- Intro to Elementary Particles | HEP |
| 17 | PDG Review of Particle Physics | HEP (free) |
| 18 | Carroll -- Spacetime and Geometry | Astro |
| 19 | Thijssen -- Computational Physics | Comp |
| 20 | Strogatz -- Nonlinear Dynamics and Chaos | Other |
| 21 | Nelson -- Biological Physics | Other |
| 22 | Chen -- Intro to Plasma Physics | Applied |

### Tier 3 -- Complete coverage (acquire third, 8 books)

| # | Book | Domain |
|---|------|--------|
| 23 | Marder -- Condensed Matter Physics | Condensed |
| 24 | Nielsen & Chuang -- Quantum Computation | Quantum |
| 25 | Hecht -- Optics | Basic |
| 26 | Horowitz & Hill -- Art of Electronics | Applied |
| 27 | Frenkel & Smit -- Molecular Simulation | Comp |
| 28 | Binney & Tremaine -- Galactic Dynamics | Astro |
| 29 | Ryden -- Intro to Cosmology | Astro |
| 30 | Landau & Lifshitz (Vols 1,2,3,5,8) | Cross-domain |

### Estimated total RAG corpus size

Assuming ~300-500 words/page and similar chunking to the finance pipeline:

| Metric | Finance (current) | Physics (target) |
|--------|-------------------|------------------|
| Number of source books | 16 | 30 |
| Estimated total pages | ~8,000 | ~18,000-22,000 |
| Estimated raw size (PDF) | 1.81 GB | ~4-5 GB |
| Estimated chunks (256-token child) | ~200K | ~450-550K |
| Estimated embedding cost (Qwen3-8B) | ~$5-10 | ~$12-25 |

### PDF availability assessment

| Availability | Books |
|--------------|-------|
| **Freely available online (legal)** | Wevers Formulary, NIST DLMF, PDG Review, Landau-Lifshitz (Internet Archive) |
| **Widely available as PDF** | Griffiths (E&M, QM, Particles), Sakurai, Goldstein, Kittel, Ashcroft/Mermin, Peskin/Schroeder, Arfken, Carroll/Ostlie, Newman, Thijssen, Strogatz, Sze, Chen |
| **Publisher PDF (purchase)** | Hecht, Horowitz/Hill, Marder, Nielsen/Chuang, Frenkel/Smit, Ryden, Carroll (GR), Schroeder (Thermal) |

### Comparison with finance RAG sources

The finance pipeline uses 16 books including CFA curriculum volumes, dictionaries (Dictionary of Banking and Finance), encyclopedias (Encyclopedia of Financial Models by Fabozzi), specialized monographs (Hull on derivatives, Fabozzi on fixed income), and Python coding books. The physics equivalent follows the same pattern:

| Finance pattern | Physics equivalent |
|----------------|-------------------|
| CFA Curriculum (broad survey) | Woan/Wevers formularies (broad equation survey) |
| Dictionary of Banking and Finance | NIST DLMF (mathematical function definitions) |
| Encyclopedia of Financial Models (Fabozzi) | Landau & Lifshitz (encyclopedic theory coverage) |
| Hull -- Options, Futures (specialized monograph) | Peskin & Schroeder, Sze (specialized domain monographs) |
| Python for Finance coding books | Newman, Thijssen (computational physics + code) |
| Interest rate models (Brigo & Mercurio style) | Sakurai, Goldstein (deep theoretical method books) |

---

## Domain Coverage Matrix

Each cell indicates which books cover that subdomain (by book number from the master list above).

| Subdomain | Primary | Secondary |
|-----------|---------|-----------|
| Crystal structure & bonding | 1.1, 1.2 | 1.3 |
| Band theory & semiconductors | 1.1, 1.2, 4.1 | 1.3 |
| Superconductivity | 1.1, 1.2 | 1.3, C.4v9 |
| Magnetism | 1.1, 1.2 | 1.3 |
| Phonons & thermal properties | 1.1, 1.2 | 3.3 |
| QM foundations | 2.1, 2.2 | C.4v3 |
| Atomic/molecular QM | 2.1, 2.2 | 7.1 |
| Quantum information | 2.3 | -- |
| Classical mechanics | 3.1 | C.1, C.2, C.4v1 |
| Electrodynamics | 3.2 | C.4v2, C.4v8 |
| Thermodynamics & stat mech | 3.3 | C.4v5 |
| Optics | 3.4 | 3.2 |
| Semiconductor devices | 4.1 | 1.1 |
| Electronics & circuits | 4.2 | -- |
| Plasma physics | 4.3 | C.4v10 |
| QFT & Standard Model | 5.1 | 5.2 |
| Nuclear physics | 5.3 | 5.2 |
| Particle data & properties | 5.3 | 5.2 |
| Numerical methods (ODE/PDE) | 6.1 | 6.2 |
| Monte Carlo & MD | 6.2, 6.3 | 6.1 |
| DFT & electronic structure | 6.2 | -- |
| Mathematical methods | 7.1 | C.3 |
| Nonlinear dynamics & chaos | 7.2 | -- |
| Biophysics | 7.3 | -- |
| Stellar physics | 8.1 | -- |
| General relativity | 8.2 | C.4v2 |
| Galactic dynamics | 8.3 | 8.1 |
| Cosmology | 8.4 | 8.1, 8.2 |
| Special functions | C.3 | 7.1 |
| Cross-domain formulas | C.1, C.2 | C.4 |