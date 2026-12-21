# Audit-failure report — `failed_cases.tar.gz`

**Source:** 1094 `audit_failed` session records from the VM run, paired with `stumped_physics_all.json`.

**Question:** how many cases failed per C-rule, and which of those rules are the ones added in commit `a26f57ccd` (the stumped_3 remediation)?

---

## 1. Failures by primary check

The first check cited in `results[].reason` — i.e. what killed the case.

| check | cases | share | origin |
| --- | ---: | ---: | --- |
| `C41` | 437 | 40.0% | **NEW (a26f57ccd)** |
| `C21` | 135 | 12.4% | pre-existing |
| `C34` | 62 | 5.7% | pre-existing |
| `C-STRESSOR-HIDDEN` | 53 | 4.8% | pre-existing |
| `C31` | 38 | 3.5% | pre-existing |
| `C1` | 36 | 3.3% | pre-existing |
| `C17` | 30 | 2.7% | pre-existing |
| `C4` | 27 | 2.5% | pre-existing |
| `C25(b)` | 21 | 1.9% | pre-existing |
| `C14` | 21 | 1.9% | pre-existing |
| `C9` | 20 | 1.8% | pre-existing |
| `C25` | 16 | 1.5% | pre-existing |
| `C24` | 16 | 1.5% | pre-existing |
| `C-DIVERSION` | 15 | 1.4% | pre-existing |
| `C16` | 15 | 1.4% | pre-existing |
| `C32` | 14 | 1.3% | pre-existing |
| `C-MULTISTEP` | 13 | 1.2% | pre-existing |
| `C12` | 11 | 1.0% | pre-existing |
| `C2` | 11 | 1.0% | pre-existing |
| `C19` | 10 | 0.9% | pre-existing |
| `C-STRESSOR-AMBIGUOUS` | 8 | 0.7% | pre-existing |
| `C7` | 7 | 0.6% | pre-existing |
| `C8` | 7 | 0.6% | pre-existing |
| `C33` | 7 | 0.6% | pre-existing |
| `C14(b)` | 6 | 0.5% | pre-existing |
| `C11` | 6 | 0.5% | pre-existing |
| `C27` | 6 | 0.5% | pre-existing |
| `C14(c)` | 5 | 0.5% | pre-existing |
| `C10` | 5 | 0.5% | pre-existing |
| `C20` | 5 | 0.5% | pre-existing |
| `C22` | 3 | 0.3% | pre-existing |
| `C9b` | 3 | 0.3% | **NEW (a26f57ccd)** |
| `C5` | 3 | 0.3% | pre-existing |
| `C3` | 3 | 0.3% | pre-existing |
| `C43` | 3 | 0.3% | **NEW (a26f57ccd)** |
| `C18` | 2 | 0.2% | pre-existing |
| `C40` | 2 | 0.2% | **NEW (a26f57ccd)** |
| `C39` | 2 | 0.2% | **NEW (a26f57ccd)** |
| `C-COHERENCE` | 2 | 0.2% | pre-existing |
| `C6` | 2 | 0.2% | pre-existing |
| `C30` | 1 | 0.1% | pre-existing |
| `C29(a)` | 1 | 0.1% | pre-existing |
| `C13` | 1 | 0.1% | pre-existing |
| `C23` | 1 | 0.1% | pre-existing |
| `C25(a)` | 1 | 0.1% | pre-existing |
| **TOTAL** | **1093** | | |

**New checks account for 447 of 1093 primary failures (40.9%) — and 437 of those are C41 alone (40.0%).**

Every other new check is negligible: `C43` 3, `C9b` 3, `C40` 2, `C39` 2, `C42` 0, `C44` 0, `C45` 0.

---

## 2. C41 forensic — 99% of its firings are a defect in the check

C41 is cited by **696 cases** (437 as the primary cause). It has two modes:

| mode | cases | verdict |
| --- | ---: | --- |
| (a) answer-is-an-input | 30 | **sound** — genuine identity/round-trip cases |
| (b) 'indistinguishable from a trivial limit' | 666 | **broken** — see below |

### Why mode (b) is broken

The shipped predicate is

```python
nearest = round(graded)
gap     = abs(graded - nearest)
if 0.0 < gap <= 1e-6 * max(1.0, abs(graded)):   # FIRE
```

`gap` can never exceed 0.5. So once `1e-6 * |graded| > 0.5` — i.e. **|graded| > 5e5** — the condition is satisfied by *every* value, whatever the physics. At the other end, any **|graded| < 1e-6** rounds to 0 and the `max(1.0, …)` floor makes the threshold an absolute 1e-6, so it fires there too. The test is only meaningful in a narrow middle band, and even inside it a mid-range value lands within 1e-6 *relative* of an integer by coincidence.

| mode-(b) population | cases | share |
| --- | ---: | ---: |
| guaranteed-fire zone (`|v| > 5e5` or `|v| < 1e-6`) | 629 | 94.4% |
| coincidental (mid-range, gap happens to be small) | 30 | 4.5% |
| genuine degeneracy (pinned at a small integer) | 7 | 1.1% |

**659 of 666 mode-(b) firings (98.9%) are false positives.** Only 7 match the shape the rule was written for:

```
case_1622_seeds_case_1         graded=1.0000000000582077       nearest=1.0
case_2796_seeds_case_1         graded=4.999999999999999        nearest=5.0
case_3419_seeds_case_1         graded=0.9999997298304256       nearest=1.0
case_3455_seeds_case_1         graded=1.0000000114248933       nearest=1.0
case_806_seeds_case_1          graded=0.9999999998387386       nearest=1.0
case_87_seeds_case_1           graded=0.9999999999996018       nearest=1.0
case_954_seeds_case_1          graded=1.0000000000078495       nearest=1.0
```

Representative false positives — ordinary physics answers, rejected for their magnitude:

```
case_1004_seeds_case_1         graded=2.903e-13
case_1006_seeds_case_1         graded=-1.6033052531571488e-20
case_1012_seeds_case_1         graded=5.162611137108096e-12
case_1015_seeds_case_1         graded=1.9949192796574424e-07
case_1022_seeds_case_1         graded=1.95289236307102e-18
case_1023_seeds_case_1         graded=219659466904.10178
```

These span **591 distinct equations** — it is not concentrated in one corner of the corpus.

---

## 3. What a C41 fix recovers

- **417 cases cite C41 and nothing else** — they would have passed outright.
- 279 cases cite C41 *plus* another check — they would still fail on the other.

So repairing C41 alone takes the failure count from **1093** to about **676** (−38%).

---

## 4. The pre-existing checks (not part of a26f57ccd)

These are the audit working as designed; listed for completeness and to show where the residual pressure actually is.

| check | cases | what it governs |
| --- | ---: | --- |
| `C21` | 135 | physical constants used by the solution not stated in prompt_md |
| `C34` | 62 | prompt_md names the governing relation (hands over the step under test) |
| `C-STRESSOR-HIDDEN` | 53 | prompt reveals/neutralises a stressor instead of hiding it |
| `C31` | 38 | audit-internal check |
| `C1` | 36 | GT output value leaks into prompt_md |
| `C17` | 30 | worked step does not show equation + substitution reproducing the GT |
| `C4` | 27 | hidden_constraints content leaked into prompt_md |
| `C25(b)` | 21 | asked quantity is a recalled empirical value — unstatable and uncomputable |
| `C14` | 21 | frame/coordinate transform params, declaration or physical sanity |
| `C9` | 20 | exhibit numbers do not equal the GT inputs |
| `C25` | 16 | case-specific number consumed by the solution but never stated |
| `C24` | 16 | a load-bearing choice left unpinned |
| `C-DIVERSION` | 15 | procedural-diversion stressor bookkeeping |
| `C16` | 15 | qualitative claim inconsistent with the computed numbers |
| `C32` | 14 | constraint on the GT relation |
| `C-MULTISTEP` | 13 | chain routing / sink / revealed-question rules |
| `C12` | 11 | question names an intermediate instead of the final target |
| `C2` | 11 | a GT leaf input missing from prompt_md |
| `C19` | 10 | scaffolding — waypoints revealed instead of hidden |
| `C-STRESSOR-AMBIGUOUS` | 8 | — |
| `C7` | 7 | — |
| `C8` | 7 | — |
| `C33` | 7 | — |
| `C14(b)` | 6 | — |
| `C11` | 6 | — |
| `C27` | 6 | — |
| `C14(c)` | 5 | — |
| `C10` | 5 | — |
| `C20` | 5 | — |
| `C22` | 3 | — |
| `C5` | 3 | — |
| `C3` | 3 | — |
| `C18` | 2 | — |
| `C-COHERENCE` | 2 | — |
| `C6` | 2 | — |
| `C30` | 1 | — |
| `C29(a)` | 1 | — |
| `C13` | 1 | — |
| `C23` | 1 | — |
| `C25(a)` | 1 | — |

`C21` (135) and `C34` (62) dominate the legitimate failures. Both are prose-fixable and both point at the generator rather than the physics: the author omits a constant it then uses, or names the relation it is supposed to make the model infer.
