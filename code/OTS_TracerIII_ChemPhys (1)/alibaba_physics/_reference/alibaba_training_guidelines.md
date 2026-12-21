# Training Guidelines for Text-Based Physics, Chemistry and Biology Q&As

> Verbatim extraction (PyMuPDF) of the source PDF. This is the authoritative Alibaba
> authoring + model-stumping specification. Do not paraphrase rules from memory — read here.

## 1. Objective
The objective is to author 666 high-quality, text-only physics Q&A pairs, 666 high-quality
Chemistry Q&A pairs, and 666 high-quality Biology Q&A pairs. Each pair must be designed to
evaluate a user's ability to reason through complex problem that assess reasoning depth,
conceptual understanding, and multi-step problem-solving ability.

## 2. Model Stumping Requirement
The deliberate act of crafting inputs to challenge an AI model to the point of failure is known
as model stumping. By generating test cases that lead to incorrect, illogical, or self-
contradictory responses from a model, researchers can study these failures to improve future
model performance. This particular project is concerned with the model's generation of outputs
that are either incorrect or lack logical consistency.

Each question must be tested on the **Qwen 3.7 Max Thinking** model and two other frontier models*.

The question should meet the following difficulty criteria:
- **High difficulty for Qwen:** The Qwen model should fail to produce a correct solution in at
  least **3 out of 5** independent trials.
- **Specific success criteria:** To verify its solvability across the field, the following
  conditions must be met when testing the other two frontier models. *The designated frontier
  models are **'gemini-3.1-pro'** and **Chat GPT 5.5 High Thinking**.
- When each model is given five attempts, there must be at least **3 correct solutions**
  independently by **'gemini-3.1-pro'** first. If not by gemini-3.1 then it must be followed to
  check with **Chat GPT 5.5**.

The solution process, final answer, and all corresponding metadata fields must only be completed
after verifying that QWEN has been stumped in at least **3 out of the 5** attempts.

Please note that A model's decimal response is considered CORRECT (and therefore, NOT STUMPED)
if its final value falls within a **1% error margin** of the exact correct answer.

**Model Stumping example:**
If the model's final response is incorrect, the model will be considered stumped. If the model
uses a correct method but arrives at an incorrect final answer (for instance, due to a
calculation error/reasoning in an intermediate step), it is still considered stumped.

**Flawed reasoning but correct answer case:** While primary definition of being stumped is an
incorrect final answer, it is also crucial to identify cases where the model produces a correct
answer through a flawed process. A correct final answer derived from an incorrect logic is a
**non-stumped** case. For example, the model produced a correct final answer, even though an
intermediate step in its reasoning was wrong. Therefore, the model was not stumped.

## 3. Question Format and Structural Requirements

### 1. Single Question Rule
a. Each Q&A pair must contain only **one primary question**. Multi-part, sub-question, or
   multi-answer formats are strictly prohibited. Each question must be structured to produce one
   definitive and unique answer only.
b. The final answer must correspond to a single number or formula.
c. The question must be self-contained and provide sufficient information for the solver to
   derive a unique, well-defined answer. The Q&A must be factually correct.
d. All required conditions, parameters, and assumptions must be explicitly stated to ensure the
   correctness of the final answer.
e. Any modification to the question text will invalidate the original model stumping results. If
   a question is altered, it must be re-run against the models to re-validate that the stumping
   criteria are met before final submission.

### 2. Type
Questions must be single-parted and designed to yield a single, unambiguous solution. Question
types should be numerical value based, LaTeX formula, or multiple-choice questions.
a. **Multiple Choice Questions** — Must have 10 options. Multiple choice questions should
   comprise less than 40% of the total set.
b. **Numerical value-based / LaTeX formula-based answer** — These should comprise more than 60%
   of the total set.
c. The following are **NOT permitted**: judgment (true/false), proof-based questions, or
   subjective questions.

### 3. Final Answer
a. Must be a numerical value or a concise LaTeX formula (e.g., "$3.0$", "$\frac{1}{4}$").
b. For MCQ, provide the correct option choice letter (e.g. if the correct answer is option B out
   of the choices A-J, metadata field should have letter 'B' only).
c. The formula must be under **50 characters**.

### 4. Answer Units
All units should use the International System of Units (SI).

### 5. Case Discussion
a. If the answer to the question depends on analyzing different possible scenarios or conditions,
   do not use that question. The question should not have any branching logic or scenario analysis.

### 6. Use of Known Results
a. When applying commonly known laws, theories, formulas, and concepts, it is a requirement to
   explicitly explain each of the items being applied and how they are being used. Provide the
   definition of each item.
b. If the solution involves physical/chemical constants (such as g = 9.8 or 10 m/s^2), the
   specific values used must be specified in the question statement.
c. Avoid vague expressions like "already known" or "easy to know."

### 7. Innovation and Originality
a. Verify that all questions are original and not publicly available online. Use search engines
   for confirmation.

### 8. Language
a. Questions must be in English.

### 9. Formatting Requirements
a. All formula parts in text fields should be LaTeX formulas.
b. No images or image references (e.g., "as shown," "see the figure below").
c. For inline math use $...$ instead of \(...\), for display math use $$...$$ instead of \[...\].
d. Scientific notation and Greek letters must all be in LaTeX format.
e. Do not use fenced code (triple backticks or tildes).

## 4. Difficulty and Content Framework
1. Difficulty must arise from conceptual reasoning, multi-step logic, or creative synthesis, and
   **not** from: overly long computation; out-of-scope material (e.g., undergraduate content in
   master's-level problems).
2. The Q&A should not be obscure or bizarre. These should be questions that students and teachers
   in related majors would actually encounter and need to understand during their learning and
   research process.
3. Each question must be self-contained, with all assumptions explicitly stated with a unique,
   well-defined solution.

## 5. Solution Process
- **Stepwise Structure:** Present solutions as numbered, logical steps, each addressing one subtask.
- **Clear Explanations:** Provide detailed, step-by-step reasoning for every operation, so the
  solution is understandable even to learners with limited prior knowledge. Explanations should be
  written as if addressing someone with less experience, ensuring all concepts are clearly defined.
- **Combine Procedure and Reasoning:** State what is being done, why it is being done and how it is
  being done.
- **Justify Transitions:** Explain each formula, reaction, assumption, calculation, or approximation.
- **Pedagogical Clarity:** Maintain smooth flow and learner-oriented tone.
- **Consistency:** Ensure the structure and tone aligns with the question phrasing.

## 6. Overview (metadata fields)
1. **Level:** Undergraduate, or graduate (postgraduate/PhD level).
2. **Secondary Discipline (optional):** e.g., for chemistry — Analytical, Inorganic, Organic,
   Physical, Polymer. (Physics/Biology analogues apply.)
3. **Key points:** List 3-5 keywords explaining the main concepts or knowledge areas tested in the
   question. Key points are only topic names or concepts, written in title casing only, and not
   explanatory sentences. For example: Photo-oxidation Reaction, Hock Rearrangement etc.
4. **Question:** Describe the specific question in words. Mathematical formulas must be written in
   LaTeX format. No pictures or external links. Single question only, no sub-questions.
5. **Options:** For MCQ, paste the problem statement without options; put the correct option in box
   A and the incorrect responses in boxes B - J.
6. **Solution Process:** Complete solution with detailed reasoning and calculations. Each step is a
   short section (a few sentences) of analysis. No pictures or external links.
7. **Final Answer:** A single number or a single concise LaTeX formula. If a formula, under 50
   characters, no pictures or external links.
8. **Answer Unit:** Units in the 'Unit' field. For unitless answers, this field should be empty.
9. **Data Format:** The final output must be a usable JSON/JSONL file.

## 7. Golden example (Physics — Graduate)
- **Level:** Graduate
- **Disciplines:** Physics, Astrophysics
- **Key points:** Orbital Geometry, Conservation Laws, Velocity Derivation, Angular Momentum Expression
- **Question:** A planet of mass three times that of Earth revolves around another object whose mass
  is half that of the Sun. Assume the massive object lies at the center of the elliptical orbit. This
  is a theoretical case where the central mass is assumed to be at the center of the ellipse. If the
  semi-minor axis of the orbit is $1.5\,\mathrm{AU}$ and the semi-major axis is five times the
  semi-minor axis, calculate the numerical value of the planet's angular momentum.
  ($1\,\mathrm{AU} = 1.5 \times 10^{11}\,\mathrm{m}$)
- **Solution:** (numbered Step 1..Step 8, all constants stated: $M_\oplus = 5.97 \times 10^{24}\,\mathrm{kg}$,
  $M_\odot = 1.99 \times 10^{30}\,\mathrm{kg}$, $G = 6.67 \times 10^{-11}\,\mathrm{N\cdot m^2\cdot kg^{-2}}$;
  conservation of energy + angular momentum; derives $L = m \sqrt{\frac{2 G M a b}{a+b}}$, substitutes
  $b = 5a$ to get $L = m\sqrt{\frac{5 G M a}{3}}$, then numeric.)
- **Final Answer:** $8.94 \times 10^{40}$  (Answer unit field: kg m^2 s^-1, expressed SI)

Biology golden example final answer: $\frac{3795}{8192}$ (≈ 0.4633), unitless.
Chemistry golden example final answer: $7$ (count of distinct 1H NMR signals).

## 8. Quality Assurance Rubric
Before submission each Q&A pair must be reviewed against this rubric. **If the question text is
modified in any way, the original model stumping results are void** — re-run the updated question
with the models to re-validate the stumping requirements before final submission.
- Q&A Level (UG / master's / PhD; multi-step reasoning, not rote recall).
- Uniqueness / Google Proofing (original; not findable via public search).
- Self-Containment (sufficient information for a unique, well-defined answer).
- Completeness of Assumptions (all conditions, parameters, assumptions explicit).
- Clarity in Use of Known Results (no "already known"/"easy to know").
- Proper LaTeX Formatting.
- Math Mode Standards (inline $...$, display $$...$$ consistently).
- Final Answer Length (under 50 characters, valid LaTeX).
- Use of LLMs for QA (proofreading for LaTeX/grammar/flow issues).

## 9. Pre-Submission Checklist
- Follows the guideline; known conclusions/assumptions explained (no "already known"/"easy to know").
- Google-proof.
- Self-contained to yield this answer.
- All required conditions/parameters/assumptions explicitly stated.
- Structured to produce one definitive and unique answer.
- Factually correct; grammatically correct.
- Appropriate grade level.
- Belongs to the stated secondary/tertiary discipline.
- Solution includes detailed, step-by-step reasoning for every operation.
- LaTeX formatting correct; inline $...$ and display $$...$$ used consistently.
- Symbols/notation correct and consistent.
- All unit conversions performed correctly and explicitly.
- Final answer within the 50-character limit.

Quantities: Biology 1700, Chemistry 1700, Physics 1800 (per primary discipline, optional secondary).
