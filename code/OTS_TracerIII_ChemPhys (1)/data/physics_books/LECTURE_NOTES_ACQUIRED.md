# Free Lecture Notes — RAG Corpus (acquired 2026-06-02)

Per the acquisition policy: try to obtain the book; if it is paid, leave it on the purchase
list (`NEED_TO_PURCHASE.md`) and instead acquire a **genuinely free / open-access lecture-note
set** for that field for the RAG corpus. No copyrighted textbooks, no shadow libraries (LibGen /
Sci-Hub / Z-Library) were used. Every file below was byte-verified as a real PDF (`%PDF` header,
> 50 KB) and downloaded from a trusted open source (DAMTP/David Tong, MIT OpenCourseWare, arXiv,
IAEA, ETH Zürich, Warwick, Utrecht, Ljubljana, Cambridge SRCF course archive).

All 16 domains now have at least one free lecture-note set in `data/physics_books/`.

| # | Domain | Title | Author / Source | File |
|---|--------|-------|-----------------|------|
| 1 | Condensed Matter | Solid State Physics | D. Tong (DAMTP Cambridge) | `Notes_CondensedMatter_Tong.pdf` |
| 2 | Quantum Physics | Topics in Quantum Mechanics | D. Tong (DAMTP) | `Notes_QuantumMechanics_Tong.pdf` |
| 3 | Basic Physics | Classical Dynamics | D. Tong (DAMTP) | `Notes_ClassicalDynamics_Tong.pdf` |
| 3 | Basic Physics | Electromagnetism | D. Tong (DAMTP) | `Notes_EM_Tong.pdf` |
| 4 | Applied Physics | Intro to Plasma Physics I (ch. 5, EM waves in plasmas) | MIT OCW 22.611J | `Notes_Plasma_MIT_OCW_22611J_chap5.pdf` |
| 5 | High Energy & Particle | Quantum Field Theory | D. Tong (DAMTP) | `Notes_QFT_Tong.pdf` |
| 5 | High Energy & Particle | Gauge Theory | D. Tong (DAMTP) | `Notes_GaugeTheory_Tong.pdf` |
| 6 | Computational Physics | Introduction to Computational Physics | H. J. Herrmann (ETH Zürich) | `Notes_ComputationalPhysics_Herrmann_ETHZ.pdf` |
| 7 | Fluid Dynamics | Fluid Mechanics | D. Tong (DAMTP) | `Notes_Fluids_Tong.pdf` |
| 8 | Statistical Mechanics | Statistical Physics | D. Tong (DAMTP) | `Notes_StatMech_Tong.pdf` |
| 8 | Statistical Mechanics | Kinetic Theory | D. Tong (DAMTP) | `Notes_KineticTheory_Tong.pdf` |
| 9 | Soft Matter | Hydrodynamics of Soft Active Matter (RMP 85, 1143) | Marchetti et al. (arXiv:1207.2929) | `Notes_SoftMatter_Marchetti_ActiveMatter.pdf` |
| 9 | Soft Matter | Theoretical Physics of Soft Condensed Matter (Part III) | M. E. Cates (Cambridge) | `Notes_SoftMatter_Cates_Cambridge.pdf` |
| 9 | Soft Matter | Physics of Soft Matter | P. Ziherl (Ljubljana / IJS) | `Notes_SoftMatter_Ziherl.pdf` |
| 10 | General Relativity | General Relativity | D. Tong (DAMTP) | `Notes_GR_Tong.pdf` |
| 10 | General Relativity | Lecture Notes on General Relativity | S. Carroll (arXiv:gr-qc/9712019) | `Notes_GR_Carroll.pdf` |
| 11 | Cosmology | Cosmology | D. Tong (DAMTP) | `Notes_Cosmology_Tong.pdf` |
| 11 | Cosmology | Cosmology | D. Baumann | `Notes_Cosmology_Baumann.pdf` |
| 12 | Magnetohydrodynamics | Introduction to MHD | V. Nakariakov (Warwick CFSA) | `Notes_MHD_Nakariakov_IntroToMHD.pdf` |
| 13 | Photonics & Laser | Fundamentals of Photonics: Quantum Electronics | F. Kärtner, MIT OCW 6.974 | `Notes_Photonics_MIT_OCW_QuantumElectronics.pdf` |
| 13 | Photonics & Laser | Laser dynamics | MIT OCW 6.974 | `Notes_LaserPhysics_MIT_OCW_Laser.pdf` |
| 14 | Medical Physics | Diagnostic Radiology Physics: A Handbook | IAEA (Dance et al.) | `Notes_MedicalPhysics_IAEA_DiagnosticRadiology.pdf` |
| 14 | Medical Physics | Radiation Oncology Physics: A Handbook | IAEA (Podgorsak) | `Notes_MedicalPhysics_IAEA_RadiationOncology.pdf` |
| 15 | Astrophysics | Stellar Structure and Evolution | O. R. Pols (Utrecht) | `Notes_Astrophysics_Pols_StellarStructure.pdf` |
| 16 | Other / Math Methods | Vector Calculus | D. Tong (DAMTP) | `Notes_MathMethods_Tong_VectorCalculus.pdf` |

**Plus the 4 free references already present:** `Wevers_Physics_Formulary.pdf`,
`Wevers_Mathematics_Formulary.pdf`, `Sethna_Statistical_Mechanics_2e.pdf`,
`PDG_Review_of_Particle_Physics_2024.pdf`.

**Total free RAG corpus: 29 PDFs.**

## Substitutions & not-found (provenance)

- **Applied Physics / Plasma & MHD:** Richard Fitzpatrick's UT-Austin plasma/fluids courses are
  **HTML-only** (the published versions are paid CRC/IOP books), so the free anchors used instead
  are MIT OCW 22.611J (plasma) and the Warwick/Nakariakov handout (MHD).
- **Fluid Dynamics:** Fitzpatrick's *Theoretical Fluid Mechanics* is now an IOP e-book; substituted
  Tong's free *Fluid Mechanics* notes.
- **NIST DLMF:** **no free PDF exists** — the chapter pages are HTML only and per-chapter PDF URLs
  return HTTP 404 (the PDF edition is the commercial CUP *NIST Handbook of Mathematical Functions*).
  Special-function coverage in the corpus comes from the **Wevers Mathematics Formulary** and
  **Tong Vector Calculus** instead. DLMF remains usable as a free web reference at dlmf.nist.gov.
- **Feynman Lectures:** free to read but HTML-only (no official PDF) — not downloadable.