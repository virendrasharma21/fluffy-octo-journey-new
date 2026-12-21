# Physics Purchase List vs. Innodata Book List — Coverage Check

**Date:** 2026-06-02  
**Question:** Of the ~161 physics textbooks flagged "to purchase" in `NEED_TO_PURCHASE.md`, which ones does Innodata **already have** in `Graduate & PHD Book List_2772.xlsx`?

**Sources compared**
- Purchase list: `tracer-iii/data/physics_books/NEED_TO_PURCHASE.md`
- Innodata catalog: `Downloads/Graduate & PHD Book List_2772.xlsx` (54,632 book rows across 15 sheets; matched against 39,682 unique ISBNs / 38,469 unique titles)

**Matching method (how a book was judged "have")**
1. **ISBN match** — purchase ISBN-13 (dashes stripped) equals a catalog ISBN. *Exact same edition.*
2. **Other-edition match** — a different ISBN in the catalog is unambiguously the **same work** (verified by hand).
3. **Title match** — normalized title is identical to a catalog title for a uniquely-named standard textbook.
4. **Possible** — catalog has a title that *contains* the purchase title but author/edition is ambiguous → **needs human verification**.
5. Catalog ISBNs are stored without dashes; many hits are Indian-reprint editions, so the *edition/ISBN you would buy may differ* from the copy on hand.

> ⚠️ Caveat: the catalog's `Author` column is blank for most rows, so title-based matches cannot always be author-confirmed. Treat ⚠️ rows as *verify before deciding*.

## Bottom line

| Verdict | Count |
|---|---|
| ✅ **Have — exact ISBN** | 4 |
| ✅ **Have — same work, other edition** | 2 |
| ✅ **Have — title match (standard text)** | 5 |
| ⚠️ **Possible — verify manually** | 4 |
| ❌ **Not in the catalog** | 141 |
| — Free / open-access / cross-ref (not purchasable) | 10 |
| **Purchasable titles checked** | **156** |

**So: of 156 purchasable physics titles, Innodata already has ~11 (+4 possible), and is missing ~141.**

## Per-domain detail

### Domain 1 — Condensed Matter Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Introduction to Solid State Physics | Kittel | 978-0471415268 | ❌ No |  |
| Solid State Physics | Ashcroft & Mermin | 978-0030839931 | ❌ No |  |
| Condensed Matter Physics | Marder | 978-0470617984 | ❌ No |  |
| Principles of Condensed Matter Physics | Chaikin & Lubensky | 978-0521432245 | ❌ No |  |
| Introduction to Superconductivity | Tinkham | 978-0486435039 | ❌ No |  |
| Quantum Theory of Magnetism | Nolting & Ramakanth | 978-3540854159 | ❌ No |  |
| Principles of the Theory of Solids | Ziman | 978-0521297332 | ❌ No |  |
| Electronic Structure | Martin | 978-1108429900 | ❌ No |  |
| Introduction to Lattice Dynamics | Dove | 978-0521392938 | ❌ No |  |
| Band Theory and Electronic Properties of Solids | Singleton | 978-0198506447 | ❌ No |  |

### Domain 2 — Quantum Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Modern Quantum Mechanics | Sakurai & Napolitano | 978-1108473224 | ❌ No |  |
| Introduction to Quantum Mechanics | Griffiths & Schroeter | 978-1107189638 | ❌ No |  |
| Quantum Mechanics (Vols 1 & 2) | Cohen-Tannoudji et al | 978-0471164333 | ❌ No |  |
| Principles of Quantum Mechanics | Shankar | 978-1461576754 | ❌ No |  |
| Quantum Computation and Quantum Information | Nielsen & Chuang | 978-1107002173 | ❌ No |  |
| Quantum Mechanics Vol 3 (Fermions, Bosons, Photons) | Cohen-Tannoudji et al | 978-3527345540 | ❌ No |  |
| Quantum Optics | Walls & Milburn | 978-3540285731 | ❌ No |  |
| Physics of Atoms and Molecules | Bransden & Joachain | 978-0582356924 | ❌ No |  |
| Atomic Physics | Foot | 978-0198506966 | ❌ No |  |
| Quantum Mechanics: A Modern Development | Ballentine | 978-9814578578 | ❌ No |  |

### Domain 3 — Basic Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Classical Mechanics | Goldstein, Poole, Safko | 978-0201657029 | ❌ No |  |
| Introduction to Electrodynamics | Griffiths | 978-1108420419 | ❌ No |  |
| Classical Electrodynamics | Jackson | 978-0471309321 | ❌ No |  |
| An Introduction to Thermal Physics | Schroeder | 978-0201380279 | ❌ No |  |
| Optics | Hecht | 978-0133977226 | ⚠️ Likely — verify | title match in **Book List** (`9788126144938`) — generic title |
| Principles of Optics | Born & Wolf | 978-0521642224 | ❌ No |  |
| Fundamentals of Acoustics | Kinsler et al | 978-0471847892 | ⚠️ Possible — verify | `9789355903181` — catalog "Fundamentals of Acoustics: Vol 1–4" set (no author) — Kinsler is single-volume |
| Mechanics (L&L Vol 1) | Landau & Lifshitz | 978-0750628969 | ❌ No |  |
| Classical Theory of Fields (L&L Vol 2) | Landau & Lifshitz | 978-0750627689 | ❌ No |  |
| Fundamentals of Statistical and Thermal Physics | Reif | 978-1577666127 | ❌ No |  |

### Domain 4 — Applied Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Physics of Semiconductor Devices | Sze & Ng | 978-1119611004 | ⚠️ Possible — verify | `9789380422169` — catalog "PHYSICS OF SEMICONDUCTOR DEVICES 2ND EDITION" (no author) — plausibly a Sze 2nd-ed reprint |
| The Art of Electronics | Horowitz & Hill | 978-0521809269 | ❌ No |  |
| Intro to Plasma Physics and Controlled Fusion | Chen | 978-3319223087 | ❌ No |  |
| Semiconductor Physics and Devices | Neamen | 978-0073529585 | ❌ No |  |
| Microwave Engineering | Pozar | 978-0470631553 | ✅ Yes — title | title match in **Engineering Book Additional** (`9789388178723`) |
| Antenna Theory | Balanis | 978-1118642061 | ⚠️ Possible — verify | `9789354248474` — catalog "Antenna Theory and Applications, 4ed (Indian Adaptation)" — title differs from Balanis "Analysis and Design" |
| Materials Science and Engineering | Callister & Rethwisch | 978-1119405498 | ✅ Yes — title | title match in **Engineering Book Additional** (`9789389583083`) |
| Fundamentals of Plasma Physics | Bellan | 978-0521528009 | ❌ No |  |
| The Physics of Solar Cells | Nelson | 978-1860943492 | ❌ No |  |
| Solid State Electronic Devices | Streetman & Banerjee | 978-0133356038 | ✅ Yes — title | title match in **Book List** (`9788120330207`) |

### Domain 5 — High Energy & Particle Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| An Introduction to Quantum Field Theory | Peskin & Schroeder | 978-0201503975 | ❌ No |  |
| Introduction to Elementary Particles | Griffiths | 978-3527406012 | ❌ No |  |
| Introductory Nuclear Physics | Krane | 978-0471805533 | ❌ No |  |
| Quarks and Leptons | Halzen & Martin | 978-0471887416 | ❌ No |  |
| Quantum Field Theory and the Standard Model | Schwartz | 978-1107034730 | ❌ No |  |
| The Quantum Theory of Fields Vol 1 | Weinberg | 978-0521670531 | ❌ No |  |
| Modern Particle Physics | Thomson | 978-1107034266 | ❌ No |  |
| Introduction to High Energy Physics | Perkins | 978-0521621960 | ❌ No |  |
| Introductory Nuclear Physics | Wong | 978-3527617906 | ❌ No |  |
| _(PDG Review — FREE, downloaded)_ | PDG | — | — (free / cross-ref) | see note below |

### Domain 6 — Computational Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Computational Physics (Python) | Newman | 978-1480145511 | ❌ No |  |
| Computational Physics | Thijssen | 978-0521833462 | ❌ No |  |
| Understanding Molecular Simulation | Frenkel & Smit | 978-0323901079 | ❌ No |  |
| Numerical Recipes | Press et al | 978-0521880688 | ❌ No |  |
| Computational Physics: Problem Solving with Python | Landau et al | 978-3527413157 | ❌ No |  |
| The Art of Molecular Dynamics Simulation | Rapaport | 978-0521825689 | ❌ No |  |
| Computer Simulation of Liquids | Allen & Tildesley | 978-0198803195 | ❌ No |  |
| _(Electronic Structure — Martin — see Domain 1)_ | Martin | 978-1108429900 | — (free / cross-ref) | see note below |
| A First Course in Computational Physics | DeVries & Hasbun | 978-0763773144 | ❌ No |  |
| Monte Carlo Methods in Statistical Physics | Newman & Barkema | 978-0198517979 | ❌ No |  |

### Domain 7 — Fluid Dynamics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Fluid Mechanics | Kundu, Cohen, Dowling | 978-0124059351 | ✅ Yes — ISBN | `9780124059351` in **Engineering Book Additional** ("Fluid Mechanics:  6ed") |
| An Introduction to Fluid Dynamics | Batchelor | 978-0521663960 | ❌ No |  |
| Fundamentals of Aerodynamics | Anderson | 978-1259129919 | ❌ No |  |
| Viscous Fluid Flow | White | 978-0072402315 | ❌ No |  |
| Turbulent Flows | Pope | 978-0521598866 | ✅ Yes — title | title match in **Book List** (`9780521177849`, author "POPE STEPHEN B.") |
| Physical Fluid Dynamics | Tritton | 978-0198544937 | ❌ No |  |
| Convective Heat Transfer | Bejan | 978-0470900376 | ❌ No |  |
| Geophysical Fluid Dynamics | Pedlosky | 978-0387963877 | ❌ No |  |
| Computational Fluid Dynamics | Anderson | 978-0070016859 | ❌ No |  |
| Multiphase Flow and Fluidization | Gidaspow | 978-0122824708 | ❌ No |  |

### Domain 8 — Statistical Mechanics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Statistical Mechanics | Pathria & Beale | 978-0081026922 | ❌ No |  |
| Statistical Physics (L&L Vol 5) | Landau & Lifshitz | 978-0750633727 | ❌ No |  |
| Statistical Mechanics: Theory and Molecular Simulation | Tuckerman | 978-0198825562 | ❌ No |  |
| Introduction to Modern Statistical Mechanics | Chandler | 978-0195042771 | ❌ No |  |
| Lectures on Phase Transitions and the RG | Goldenfeld | 978-0201554090 | ❌ No |  |
| Statistical Mechanics of Phase Transitions | Yeomans | 978-0198517306 | ❌ No |  |
| Equilibrium Statistical Physics | Plischke & Bergersen | 978-9812561558 | ❌ No |  |
| Thermodynamics and Statistical Mechanics | Greiner et al | 978-0387942995 | ❌ No |  |
| Non-equilibrium Thermodynamics | de Groot & Mazur | 978-0486647418 | ❌ No |  |
| _(Sethna — FREE, downloaded)_ | Sethna | — | — (free / cross-ref) | see note below |

### Domain 9 — Soft Matter Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Soft Condensed Matter | Jones | 978-0198505891 | ❌ No |  |
| Polymer Physics | Rubinstein & Colby | 978-0198520597 | ❌ No |  |
| Colloidal Dispersions | Russel, Saville, Schowalter | 978-0521426008 | ❌ No |  |
| The Physics of Liquid Crystals | de Gennes & Prost | 978-0198517856 | ❌ No |  |
| Structured Fluids | Witten | 978-0198526889 | ❌ No |  |
| Intermolecular and Surface Forces | Israelachvili | 978-0123919274 | ❌ No |  |
| Complex Fluids: Modeling and Algorithms | Owens & Phillips | 978-0387952727 | ❌ No |  |
| Introduction to Soft Matter | Hamley | 978-0470516102 | ❌ No |  |
| _(Active Matter — review collection, open access via arXiv)_ | Marchetti et al | — | — (free / cross-ref) | see note below |
| _(Principles of Condensed Matter — Chaikin & Lubensky — see Domain 1)_ | — | 978-0521432245 | — (free / cross-ref) | see note below |

### Domain 10 — General Relativity

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Spacetime and Geometry | Carroll | 978-0805387322 | ❌ No |  |
| Gravitation | Misner, Thorne, Wheeler | 978-0691177793 | ❌ No |  |
| General Relativity | Wald | 978-0226870335 | ❌ No |  |
| A First Course in General Relativity | Schutz | 978-1108841764 | ❌ No |  |
| Gravity: Intro to Einstein's GR | Hartle | 978-0805386622 | ❌ No |  |
| Gravitational Waves Vol 1 | Maggiore | 978-0198570745 | ❌ No |  |
| Gravitational Waves Vol 2 | Maggiore | 978-0198570899 | ❌ No |  |
| Numerical Relativity | Baumgarte & Shapiro | 978-0521514071 | ❌ No |  |
| Problem Book in Relativity and Gravitation | Lightman et al | 978-0691177786 | ❌ No |  |
| _(Classical Theory of Fields — L&L Vol 2 — see Domain 3)_ | — | 978-0750627689 | — (free / cross-ref) | see note below |

### Domain 11 — Cosmology

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Modern Cosmology | Dodelson & Schmidt | 978-0128159484 | ❌ No |  |
| Cosmology | Weinberg | 978-0198526827 | ❌ No |  |
| Introduction to Cosmology | Ryden | 978-1107154834 | ❌ No |  |
| Physical Foundations of Cosmology | Mukhanov | 978-0521563987 | ❌ No |  |
| The Early Universe | Kolb & Turner | 978-0201626742 | ❌ No |  |
| Cosmological Physics | Peacock | 978-0521422703 | ❌ No |  |
| Principles of Physical Cosmology | Peebles | 978-0691019338 | ❌ No |  |
| Cosmology (Oxford Master Series) | Liddle | 978-0198748823 | ❌ No |  |
| Inflation and String Theory | Baumann & McAllister | 978-1107089693 | ❌ No |  |
| The Cosmic Microwave Background | Durrer | 978-1107135222 | ❌ No |  |

### Domain 12 — Magnetohydrodynamics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Principles of Magnetohydrodynamics | Goedbloed & Poedts | 978-0521626071 | ❌ No |  |
| An Introduction to Magnetohydrodynamics | Davidson | 978-0521794879 | ❌ No |  |
| Magnetohydrodynamic Turbulence | Biskamp | 978-0521810111 | ❌ No |  |
| Ideal MHD | Freidberg | 978-1107006256 | ❌ No |  |
| MHD of Laboratory and Astrophysical Plasmas | Goedbloed et al | 978-1107123922 | ❌ No |  |
| Solar Magnetohydrodynamics | Priest | 978-0521854719 | ❌ No |  |
| Magnetic Reconnection | Priest & Forbes | 978-0521481793 | ❌ No |  |
| Plasma Physics for Astrophysics | Kulsrud | 978-0691120737 | ❌ No |  |
| Hydrodynamic and Hydromagnetic Stability | Chandrasekhar | 978-0486640716 | ❌ No |  |
| Electrodynamics of Continuous Media (L&L Vol 8) | Landau & Lifshitz | 978-0750626347 | ❌ No |  |
| Magnetohydrodynamics: Historical Evolution and Trends | Molokov et al | 978-1402048326 | ❌ No |  |

### Domain 13 — Photonics & Laser Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Laser Physics | Milonni & Eberly | 978-0470387719 | ❌ No |  |
| Photonics | Saleh & Teich | 978-1119506874 | ❌ No |  |
| Nonlinear Optics | Boyd | 978-0128110027 | ✅ Yes — ISBN | `9780128110027` in **Engineering Book Additional** ("Nonlinear Optics:  4ed") |
| Principles of Lasers | Svelto | 978-1441913012 | ❌ No |  |
| Fiber-Optic Communication Systems | Agrawal | 978-1119737360 | ✅ Yes — other ed. | `9780471175407` — Agrawal — Wiley 3rd-ed reprint (older edition of same work) |
| Nonlinear Fiber Optics | Agrawal | 978-0128170427 | ✅ Yes — ISBN | `9780128170427` in **Engineering Book Additional** ("Nonlinear Fiber Optics:  6ed") |
| Optical Electronics in Modern Communications | Yariv & Yeh | 978-0195179460 | ✅ Yes — ISBN | `9780195179460` in **Engineering Book Additional** ("Photonics: Optical Electronics in Modern Communications") |
| Introduction to Fourier Optics | Goodman | 978-1319119164 | ❌ No |  |
| Ultrafast Optics | Weiner | 978-0471415398 | ❌ No |  |
| Photonic Crystals | Joannopoulos et al | 978-0691124568 | ❌ No |  |

### Domain 14 — Medical Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| The Physics of Radiation Therapy | Khan & Gibbons | 978-1496397522 | ❌ No |  |
| Intro to Radiological Physics and Radiation Dosimetry | Attix | 978-0471011460 | ❌ No |  |
| Radiation Physics for Medical Physicists | Podgorsak | 978-3319253800 | ❌ No |  |
| The Essential Physics of Medical Imaging | Bushberg et al | 978-1975103064 | ❌ No |  |
| MRI: The Basics | Hashemi et al | 978-1496384058 | ❌ No |  |
| Computed Tomography | Buzug | 978-3540394075 | ❌ No |  |
| Radiation Detection and Measurement | Knoll | 978-0470131480 | ❌ No |  |
| Treatment Planning in Radiation Oncology | Khan & Gibbons | 978-1469889979 | ✅ Yes — title | title match in **Detail1** (`9780683046076`) |
| Physics in Nuclear Medicine | Cherry et al | 978-1416051985 | ❌ No |  |
| Handbook of Radiotherapy Physics | Mayles et al | 978-1420012002 | ❌ No |  |

### Domain 15 — Astrophysics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| An Introduction to Modern Astrophysics | Carroll & Ostlie | 978-1108422161 | ❌ No |  |
| Galactic Dynamics | Binney & Tremaine | 978-0691130262 | ❌ No |  |
| Radiative Processes in Astrophysics | Rybicki & Lightman | 978-0471827597 | ❌ No |  |
| Black Holes, White Dwarfs, and Neutron Stars | Shapiro & Teukolsky | 978-0471873167 | ❌ No |  |
| Stellar Structure and Evolution | Kippenhahn et al | 978-3642302558 | ❌ No |  |
| Astrophysics of Gaseous Nebulae and AGN | Osterbrock & Ferland | 978-1891389344 | ❌ No |  |
| High Energy Astrophysics | Longair | 978-0521756181 | ❌ No |  |
| Theoretical Astrophysics Vol 1 | Padmanabhan | 978-0521562409 | ❌ No |  |
| Solar Physics | Aschwanden | 978-3540230199 | ❌ No |  |
| _(Astrophysical Processes — Shapiro lecture notes, free online)_ | Shapiro | — | — (free / cross-ref) | see note below |

### Domain 16 — Other Physics

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Mathematical Methods for Physicists | Arfken, Weber, Harris | 978-0123846549 | ❌ No |  |
| Nonlinear Dynamics and Chaos | Strogatz | 978-0367026509 | ❌ No |  |
| Biological Physics | Nelson | 978-0716798972 | ❌ No |  |
| Mathematical Methods in the Physical Sciences | Boas | 978-0471198260 | ❌ No |  |
| Physical Biology of the Cell | Phillips et al | 978-0815344506 | ❌ No |  |
| Chaos in Dynamical Systems | Ott | 978-0521010849 | ❌ No |  |
| Geodynamics | Turcotte & Schubert | 978-0521186230 | ❌ No |  |
| Random Walks in Biology | Berg | 978-0691000640 | ❌ No |  |
| Mathematics of Classical and Quantum Physics | Byron & Fuller | 978-0486671642 | ❌ No |  |
| Classical and Computational Solid Mechanics | Fung & Tong | 978-9814713658 | ❌ No |  |

### Cross-Domain References

| Title | Author | Purchase ISBN | In Innodata xlsx? | Catalog evidence |
|---|---|---|---|---|
| Cambridge Handbook of Physics Formulas | Woan | 978-0521575072 | ❌ No |  |
| CRC Handbook of Chemistry and Physics | Haynes (ed) | 978-0367712600 | ✅ Yes — other ed. | `9780849304804` — CRC Handbook 80th ed (older edition of same work) |
| _(Wevers Formulary — FREE, downloaded)_ | Wevers | — | — (free / cross-ref) | see note below |
| _(NIST DLMF — FREE, web)_ | NIST | — | — (free / cross-ref) | see note below |
| _(Feynman Lectures — FREE, web)_ | Feynman et al | 978-0465023820 | — (free / cross-ref) | see note below |

## ⚠️ Possible matches — verify these by hand

- **Optics** (Hecht, want `978-0133977226`) → title match in **Book List** (`9788126144938`) — generic title
- **Fundamentals of Acoustics** (Kinsler et al, want `978-0471847892`) → `9789355903181` — catalog "Fundamentals of Acoustics: Vol 1–4" set (no author) — Kinsler is single-volume
- **Physics of Semiconductor Devices** (Sze & Ng, want `978-1119611004`) → `9789380422169` — catalog "PHYSICS OF SEMICONDUCTOR DEVICES 2ND EDITION" (no author) — plausibly a Sze 2nd-ed reprint
- **Antenna Theory** (Balanis, want `978-1118642061`) → `9789354248474` — catalog "Antenna Theory and Applications, 4ed (Indian Adaptation)" — title differs from Balanis "Analysis and Design"

## Note on the 'free / cross-reference' rows

These rows in the purchase list are **not** copyrighted books to buy — they are free/open-access downloads or pointers to a title already listed in another domain, so they are excluded from the have/missing tally:

- _(PDG Review — FREE, downloaded)_
- _(Electronic Structure — Martin — see Domain 1)_
- _(Sethna — FREE, downloaded)_
- _(Active Matter — review collection, open access via arXiv)_
- _(Principles of Condensed Matter — Chaikin & Lubensky — see Domain 1)_
- _(Classical Theory of Fields — L&L Vol 2 — see Domain 3)_
- _(Astrophysical Processes — Shapiro lecture notes, free online)_
- _(Wevers Formulary — FREE, downloaded)_
- _(NIST DLMF — FREE, web)_
- _(Feynman Lectures — FREE, web)_
