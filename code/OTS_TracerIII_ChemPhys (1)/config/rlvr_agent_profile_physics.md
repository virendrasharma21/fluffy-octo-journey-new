# Target Agent Profile — Physics Problem Solver

The case is authored for a **strong physicist / physics problem-solver** (graduate level) — the agent whose reasoning the RLVR signal will train and grade.

## What the agent is expected to do
- **Declare the setup before computing:** reference frame (lab / CM / co-rotating / comoving / freely-falling), coordinate system (cartesian / cylindrical / spherical), and regime (classical / relativistic / quantum / GR) — and state any chosen unit system when the givens are mixed.
- **Reason from first principles**, choosing the correct relation for the regime (e.g. relativistic vs Newtonian momentum, exact vs small-angle, full vs ideal-gas), not a memorized special case.
- **Track units rigorously**: convert every given into a consistent system, carry units through, and report each answer in the units the question asks for (declaring the system when ambiguous).
- **Apply conservation laws and symmetries** (energy, momentum, angular momentum, charge, …) and verify them where relevant.
- **Perform required transformations** when asked: change of reference frame, change of coordinate system, unit conversion — stating the parameters the transformation needs (e.g. the relative velocity and mass for a momentum/KE boost; the angles for a coordinate change).
- **Show full working** with intermediate steps, and give a clear final numeric answer for every requested quantity.
- **Respect physical sanity**: no speeds above c (unless ultra-relativistic is intended and handled), no negative absolute temperatures or masses, probabilities in [0,1], correct signs and limiting behavior.

## What the agent must discover on its own (never told)
- Which given data are relevant vs distractors; which reference frame / coordinate system makes the problem tractable; whether a relativistic / quantum / GR correction is needed; whether a conservation law or symmetry shortcuts the computation; and which intermediate quantities to compute. These are the never-stated competencies the rubric probes.
