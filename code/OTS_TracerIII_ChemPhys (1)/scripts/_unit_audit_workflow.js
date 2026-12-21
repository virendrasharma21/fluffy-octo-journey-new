export const meta = {
  name: 'physics-unit-audit',
  description: 'Verify forced @enforce_units (params + return arity/units) for 3128 physics functions',
  phases: [
    { title: 'Find', detail: 'dual independent finders per batch: dimensional + semantic lenses' },
    { title: 'Verify', detail: 'adversarial confirm/refute of merged findings per batch' },
  ],
}

// ---------------------------------------------------------------------------
// Shared reference embedded in every agent prompt.
// ---------------------------------------------------------------------------
const UNITREF = `
UNIT STRING SEMANTICS (this codebase's convert_units parser — interpret decorator
unit strings EXACTLY as this parser does; an EXACT atom match beats prefix decomposition):
- Base dims tracked: m, kg, s, A, K, mol, rad, sr(=rad^2). 'dimensionless'/'1'/'' = pure number.
- EXACT atoms that OVERRIDE prefix reading:
    'm'=metre, 'g'=gram(1e-3 kg), 's'=second, 'A'=ampere, 'K'=kelvin, 'mol', 'rad', 'sr'.
    'c'=SPEED OF LIGHT (m/s)  -> so 'MeV/c^2' is a MASS.
    'e'=ELEMENTARY CHARGE (C = s*A).
    'T'=TESLA (kg/(s^2 A)).   'G'=GAUSS (1e-4 T), NOT giga.
    'M'=MOLAR (mol/L = 1e3 mol/m^3), NOT mega.   'min'=MINUTE (s), NOT milli-inch.
    'pc'=parsec.   'hr'=hour.   'day','yr','century'.   'L'=litre(1e-3 m^3).
    'eV'=electron-volt(energy), 'erg'(1e-7 J), 'cal', 'kWh', 'Hartree' -> all ENERGY (m^2 kg s^-2).
    'angstrom'=1e-10 m, 'Bohr'=Bohr radius(length), 'AU','ly','Rsun','Rearth' = LENGTHS.
    'u'/'amu'=atomic mass unit(kg), 'Msun','Mearth','Mjup' = MASSES.
    'Hz'=s^-1 (NO rad).  'Bq'=s^-1.  'rpm'=rad/s.  'deg','arcmin','arcsec','mas'=rad.
    'Oe'=oersted, 'Mx'=maxwell, 'Jy'=jansky(kg s^-2), 'St'=stokes(m^2/s), 'poise'=0.1 Pa s.
    'Pa','bar'(1e5),'atm','Torr'/'mmHg','barye'(0.1) = PRESSURE (m^-1 kg s^-2).
    'N','J','W','V','F','ohm'/'Ohm','S','Wb','H','C','Gy','Sv','barn'(1e-28 m^2),'mb'.
- Prefixes (only when no exact atom): Y Z E P T G M k h da d c m u µ n p f a z y. 'u'/'µ'=micro.
- 'cm','km','nm','keV','MeV','GeV','Mpc','ms','mM','GHz','kHz' = prefix+atom (decompose normally).
- Compound syntax: '*', '/', '^int', '^-int', '^0.5', '^(1/2)', 'sqrt(...)', parentheses, spaces.
    'm^-1' == '1/m'. 'kg*m^2/s^2' == 'J'. 'W/(m^2 K^4)' etc. These equivalent spellings are NOT bugs.
- IMPORTANT dimension distinctions THIS system enforces:
    * 'rad/s' (angular freq, dim has rad=1) is DIFFERENT from 'Hz' (dim rad=0). They do NOT inter-convert.
      Angular frequency omega -> 'rad/s'; ordinary frequency f -> 'Hz'. Mixing them is a REAL bug.
    * 'deg' and 'rad' share a dimension but differ by pi/180. np.sin/np.cos/np.tan/np.exp(1j*x) and
      all trig in the body assume RADIANS. A param fed straight into trig MUST be 'rad', never 'deg'.
    * Energy<->temperature: convert_units bridges eV<->K via k_B. So a TEMPERATURE may legitimately be
      declared in K (if body uses k_B*T) OR in energy units (if body uses it already as an energy kT).
      Decide by CODE-TRUE usage (see below), not by the name alone.
`

const CONV = `
THE DECORATOR DECLARES THE *CODE-TRUE* UNIT: the unit the FUNCTION BODY assumes for that argument
(and for _return, the unit of the value the body returns). The units={...} call-time feature only
converts a caller's value INTO this code-true unit before the body runs; it never changes what the
body assumes. So your job is: propagate the declared input units through the body's arithmetic and
check (a) each input unit is what the body actually needs, and (b) the resulting dimension equals
the declared _return unit.

CONVENTIONS (do NOT report these as bugs):
- Undeclared parameters (a signature param with NO entry in input_units) are INTENTIONAL (~490 of
  them, reserved for an external scenario script). Do NOT flag a param as "missing a unit".
- _return=None (or a None slot inside a tuple) is the correct marker for a NON-dimensional output:
  a boolean flag, a string label, an integer count/index, or a returned callable/array-of-mixed.
  None vs 'dimensionless' for such an output is NOT a bug. Only flag if that slot truly carries a
  real physical dimension (e.g. it returns metres but is marked None) or vice versa.
- A function returning a VECTOR/ARRAY (e.g. np.array([Fx,Fy,Fz])) with a single string _return
  (e.g. 'N') is CORRECT — the string is the per-component unit. Do NOT demand a tuple for arrays.
- Equivalent unit spellings ('J' vs 'kg*m^2/s^2', 'm^-1' vs '1/m', 'Ohm' vs 'ohm') are NOT bugs.
- 'dimensionless' for pure numbers (Miller indices, quantum numbers n/l, ratios, counts, exponents,
  refractive index, reflectivity, efficiency, optical depth, Reynolds/Mach/etc.) is CORRECT.
- A CALLABLE argument (used as f(...) in the body, often defaulting to a function) is declared with
  the unit of the callable's OUTPUT (enforce_units converts a callable's output). Judge accordingly.
- An ARRAY/SEQUENCE argument is declared with the per-element unit (e.g. k_grid='m^-1'). Fine.

WHAT TO REPORT (real bugs only, each backed by an explicit dimensional argument):
- param_unit: declared input unit has the WRONG DIMENSION for how the body uses it, OR is the wrong
  member of a same-dimension pair the code distinguishes (Hz vs rad/s; deg vs rad; K vs energy when
  code-true says otherwise; cm^-1 vs m^-1 when code/doc disagree).
- return_unit: declared _return dimension/unit is inconsistent with the dimension the body computes.
- return_arity: _return shape mismatches the actual return(s): a str declared but the body returns a
  python tuple or dict (or vice versa); a tuple of length N declared but the body returns a tuple of
  length M (M != N).
- return_dict_keys: _return is a dict whose KEY SET differs from the dict the body actually returns
  (order does not matter; the set of keys must match).
- (optional, severity nit) undeclared_note: only if an UNDECLARED param has a single unambiguous SI
  unit that the body forces (e.g. used directly in np.sin so must be 'rad') AND noting it is clearly
  helpful. Default to NOT emitting these; the user reserved undeclared params on purpose.

SEVERITY:
- critical = wrong DIMENSION (would make ground truth numerically wrong or raise at call time), or a
  return arity/dict-key mismatch (downstream stamping breaks).
- major = same dimension but wrong factor the code distinguishes (deg vs rad, Hz vs rad/s, cm^-1 vs
  m^-1, kPa vs Pa where code-true differs) — numerically wrong by a fixed factor.
- minor = a unit that is dimensionally right and numerically harmless but mismatches the docstring's
  explicit stated unit (decorator is the odd one out) in a way worth aligning.
- nit = stylistic / None-vs-dimensionless edge / undeclared_note.

CONFIDENCE: high = you completed a full dimensional propagation and it is unambiguous; medium = a
physics-judgement call; low = needs a human/web check. Be CONSERVATIVE — when the declared unit is
defensible, do NOT flag it.
`

const FIND_SCHEMA = {
  type: 'object', additionalProperties: false, required: ['findings'],
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object', additionalProperties: false,
        required: ['function', 'issue_type', 'target', 'declared', 'proposed', 'severity', 'confidence', 'reasoning'],
        properties: {
          function: { type: 'string' },
          lineno: { type: 'integer' },
          issue_type: { type: 'string', enum: ['param_unit', 'return_unit', 'return_arity', 'return_dict_keys', 'undeclared_note', 'other'] },
          target: { type: 'string', description: 'param name, or "_return", or "_return[i]", or "_return[key]"' },
          declared: { type: 'string', description: 'the CURRENT declared unit/shape, verbatim' },
          proposed: { type: 'string', description: 'the corrected unit/shape' },
          severity: { type: 'string', enum: ['critical', 'major', 'minor', 'nit'] },
          confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
          reasoning: { type: 'string', description: 'explicit dimensional/physics argument + code evidence' },
          code_evidence: { type: 'string' },
        },
      },
    },
  },
}

const VERIFY_SCHEMA = {
  type: 'object', additionalProperties: false, required: ['verified'],
  properties: {
    verified: {
      type: 'array',
      items: {
        type: 'object', additionalProperties: false,
        required: ['function', 'issue_type', 'target', 'declared', 'verdict', 'final_proposed', 'severity', 'verifier_reasoning'],
        properties: {
          function: { type: 'string' },
          lineno: { type: 'integer' },
          issue_type: { type: 'string' },
          target: { type: 'string' },
          declared: { type: 'string' },
          verdict: { type: 'string', enum: ['confirmed', 'rejected', 'uncertain'] },
          final_proposed: { type: 'string', description: 'the unit/shape to apply if confirmed' },
          severity: { type: 'string', enum: ['critical', 'major', 'minor', 'nit'] },
          verifier_reasoning: { type: 'string' },
        },
      },
    },
  },
}

function pad3(i) { return String(i).padStart(3, '0') }

function finderPrompt(path, lens) {
  const lensText = lens === 'dimensional'
    ? `YOUR LENS = MECHANICAL DIMENSIONAL PROPAGATION. For EACH function: take the declared
input_units, substitute them into the body's arithmetic (code_body) symbolically, reduce to base
dims, and check the result equals the declared _return dimension. Check every declared param's
dimension against how the body consumes it. Check return ARITY (str/tuple/dict) and dict KEYS and
tuple LENGTH against the 'returns' field (the body's actual return statements). Flag any mismatch.`
    : `YOUR LENS = PHYSICS SEMANTICS. For EACH function: read doc_function, doc_params, doc_return,
doc_units_hint and the formula. Ask: is each declared unit the physically correct one for what the
quantity IS? Catch the subtle ones — angular vs ordinary frequency (rad/s vs Hz), degrees vs radians
in trig, temperature-as-K vs temperature-as-energy (decide by code-true usage), wavenumber cm^-1 vs
m^-1, MeV/c^2 masses, cross-sections (barn vs m^2), per-steradian intensities (sr), and whether the
_return unit matches the named output quantity. Also confirm the decorator agrees with the docstring's
own stated units; if they disagree, the decorator is usually the bug.`

  return `You are a PhD physicist doing the FINAL units audit of an RLVR physics ground-truth library.
Read the batch file with the Read tool (absolute path below). It is JSON: {batch_index, records:[...]}.
Each record has: name, signature, params, defaults, input_units (the FORCED units to verify),
return_unit (+ return_unit_kind), undeclared_params, returns (the body's actual return statements,
classified), code_body (computation, docstring stripped), doc_function, doc_params, doc_return,
doc_units_hint, lineno.

BATCH FILE: ${path}

${lensText}

${UNITREF}
${CONV}

Work through EVERY record in the batch. Emit a finding ONLY for a real, defensible problem; an empty
findings list is the correct answer for a clean batch. For 'declared' put the current value verbatim
(e.g. "theta='deg'" or "_return='Hz'" or "_return=('J',)"); for 'proposed' put the fix
(e.g. "theta='rad'"). Always include the function name and its lineno. Return ONLY the schema object.`
}

function verifyPrompt(path, findings) {
  return `You are a SKEPTICAL PhD physicist. Independently adjudicate proposed units-audit findings
for one batch. Read the batch file (Read tool) for ground truth, then for EACH finding decide
confirmed / rejected / uncertain. Try HARD to REFUTE each one: is the declared unit actually
defensible as the code-true unit? Remember the conventions: undeclared params are intentional;
None vs 'dimensionless' for non-dimensional outputs is fine; array returns use a single string unit;
equivalent unit spellings are fine; energy<->temperature is bridged (decide by code-true usage).
Only 'confirmed' findings will be applied as edits to ground-truth data, so reject anything not
clearly a real error. If confirmed, set final_proposed to the exact unit/shape to apply (correct the
finder if its proposal was imperfect). Carry through function, lineno, issue_type, target, declared,
severity.

BATCH FILE: ${path}

${UNITREF}
${CONV}

PROPOSED FINDINGS (JSON):
${JSON.stringify(findings, null, 1)}

Return ONLY the schema object with the 'verified' array.`
}

function dedupe(findings) {
  const seen = new Map()
  for (const f of findings) {
    if (!f || !f.function) continue
    const key = f.function + '|' + (f.target || '') + '|' + (f.issue_type || '')
    if (!seen.has(key)) seen.set(key, f)
    else {
      // keep the higher-severity / merge reasoning
      const rank = { critical: 3, major: 2, minor: 1, nit: 0 }
      const prev = seen.get(key)
      if ((rank[f.severity] || 0) > (rank[prev.severity] || 0)) seen.set(key, f)
    }
  }
  return [...seen.values()]
}

// ---------------------------------------------------------------------------
const batchDir = (args && args.batchDir) || 'C:/Users/ISR831/Documents/git/tracer-iii/data/File/_unit_audit_batches'
const nBatches = (args && args.nBatches) || 224
const items = Array.from({ length: nBatches }, (_, i) => ({ index: i, path: `${batchDir}/batch_${pad3(i)}.json` }))

log(`Auditing ${nBatches} batches (dual-finder + adversarial verify)`)

const results = await pipeline(
  items,
  // STAGE 1: dual independent finders -> merged, deduped findings
  async (item) => {
    const pair = await parallel([
      () => agent(finderPrompt(item.path, 'dimensional'), { schema: FIND_SCHEMA, phase: 'Find', label: `find-dim:${pad3(item.index)}` }),
      () => agent(finderPrompt(item.path, 'semantic'), { schema: FIND_SCHEMA, phase: 'Find', label: `find-sem:${pad3(item.index)}` }),
    ])
    const merged = dedupe([
      ...((pair[0] && pair[0].findings) || []),
      ...((pair[1] && pair[1].findings) || []),
    ])
    return { item, findings: merged }
  },
  // STAGE 2: adversarial verify (skip the agent when there is nothing to check)
  async (prev) => {
    if (!prev || !prev.findings || prev.findings.length === 0) {
      return { item: prev ? prev.item : null, findings: [], verified: [] }
    }
    const v = await agent(verifyPrompt(prev.item.path, prev.findings),
      { schema: VERIFY_SCHEMA, phase: 'Verify', label: `verify:${pad3(prev.item.index)}` })
    return { item: prev.item, findings: prev.findings, verified: (v && v.verified) || [] }
  },
)

const clean = results.filter(Boolean)
const allVerified = clean.flatMap(r => r.verified || [])
const confirmed = allVerified.filter(v => v.verdict === 'confirmed')
const uncertain = allVerified.filter(v => v.verdict === 'uncertain')
const rejected = allVerified.filter(v => v.verdict === 'rejected')
const rawFindingCount = clean.reduce((n, r) => n + (r.findings ? r.findings.length : 0), 0)

log(`raw findings=${rawFindingCount}  confirmed=${confirmed.length}  uncertain=${uncertain.length}  rejected=${rejected.length}`)

return {
  stats: {
    batches: nBatches,
    raw_findings: rawFindingCount,
    confirmed: confirmed.length,
    uncertain: uncertain.length,
    rejected: rejected.length,
  },
  confirmed,
  uncertain,
}
