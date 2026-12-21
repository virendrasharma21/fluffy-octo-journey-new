# LaTeX Formatting Standards

> Verbatim extraction of the source .docx. For consistent LaTeX formatting across all domains,
> these guidelines must be strictly followed. For formatting consistency, use only Gemini (latest
> version) multiple times to ensure consistent results.

## 1. General Rules
- Enclose all mathematical equations, expressions, and variables in proper math mode delimiters.
  Enclose variable names in math mode using dollar signs (e.g., "$n$" rather than "n").
- Inline math mode: Use '$...$' for formulas within a sentence.
- Display math mode: Use '$$...$$' for standalone equations centered on the page.
- Place punctuation outside math delimiters '$...$' unless it is part of the formula.
  Example: '$E = mc^2$,' not '$E = mc^2,$'.
- Maintain whitespace before and after the equal sign: Example: '$x = y$', not '$x=y$'.
- Use '-' for subtraction; do not use the em dash ('—').
- Default multiplication symbol: Use only '$\times$' for multiplication. Use '$\cdot$' or '$*$'
  only when interchangeable usage is not valid (e.g., $\cdot$ for dot product).
- All units must be written using '$\mathrm{...}$' (e.g., '$3\,\mathrm{cm}$').
- SI prefixes must be written as separate symbols outside \mathrm.
  Correct: $30\,\mu\mathrm{m}$ ; Avoid: $30\,\mathrm{\mu m}$.
- If text appears within math, use '$\text{...}$'. Example:
  $F = ma \text{, where } F \text{ is force, } m \text{ is mass, and } a \text{ is acceleration.}$

## 2. Fractions and Operations
- Display style: '$\frac{\text{numerator}}{\text{denominator}}$'.
- Inline or forced display size: use '$\tfrac{...}{...}$' or '$\dfrac{...}{...}$'.
- Do not write fractions using slash like '$a/b$'. Examples:
  Display: $$\frac{x + y}{z}$$ ; Inline: $\tfrac{x + y}{z}$.

## 3. Vectors, Number Systems, and Special Lettering
- Vectors: $$\mathbf{r} = \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix}$$
- Number systems: $\mathbb{N}$, $\mathbb{R}$
- Calligraphic letters: $\mathcal{F}$

## 4. Trigonometric and Hyperbolic Functions
- Use standard trigonometric commands only: '$\sin, \cos, \tan, \cot, \sec, \csc$'.
- Inverse: '$\arcsin, \arccos, \arctan$'.
- Hyperbolic: '$\sinh, \cosh, \tanh, \coth$'.

## 5. Calculus Notations
- Derivative: $\frac{\mathrm{d}y}{\mathrm{d}x}$
- Second derivative: $\frac{\mathrm{d}^2y}{\mathrm{d}x^2}$
- Partial derivative: $\frac{\partial y}{\partial x}$
- Integral: $\int f(x)\,\mathrm{d}x$  (include a thin space '\,' before $\mathrm{d}x$).
- Use negative powers for compound units. Example: '$9.8\,\mathrm{m\,s^{-2}}$' (not '$\mathrm{m/s^2}$').

## 6. LaTeX Conventions
- Insert line breaks using the '\\' operator.
- Each solution must have numbered steps formatted as: "Step 1: Understand the sum:".
- The final answer must be in inline format. Example: '$205$' or '$\frac{\pi\ln 2}{\sqrt{2}}$'.

## 7. Alignment and Numbering
- For multi-line, numbered math, use 'align':
  \begin{align}
  a + b &= 1 \tag{1} \\
  c + d &= 2 \tag{2}
  \end{align}
- For multi-line derivations without numbers, use 'align*'.
- Do not enclose environments like 'align' within '$...$' or '$$...$$' (already in math mode).
- Custom numbering can be added with '$\tag{}$'.

## 8. Subscripts, Superscripts, and Brackets
- Subscript: '$E_{\mathrm{avg}}$'
- Superscript: '$E^{\mathrm{eff}}$'
- Use scalable brackets for tall expressions. Example: $\left(\frac{a}{b}\right)$

## 9. Logarithmic and Exponential Functions
- Use standard commands: '$\ln(\cdots)$', '$\exp(\cdots)$', '$\log(\cdots)$'. Example:
  $$N = N_0 \exp\!\left(-\frac{t}{\ln \tau}\right)$$

## 10. Useful Spacing Command
- Thin space: '\,' (use for units, differentials, integrals, etc.).

## 11. Chemistry Formatting Standards
- Always use the mhchem package: \usepackage{mhchem}. Write chemical species/reactions with '\ce{...}'.
  Examples: '\ce{H2O2}', '\ce{e_{aq}^-}', '\ce{OH^.}'. Units follow the same SI negative-power rules.
  Reactions: $\ce{2H2 + O2 -> 2H2O}$ ; $\ce{C6H11OH ->[H+][\Delta] C6H10 + H2O}$.

## 12. Titled case
- Key knowledge points should use title case and include only topic names, rather than complete
  sentences.
