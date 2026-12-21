## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — CCyB rate:** The confirmed rate from the supervisory notification (0.0137, effective 01-Jan-2023, in Attachment A) supersedes the stale rate (0.0150) in Kenji's memo (Attachment C). Pass: uses 0.0137. Fail: uses 0.0150.

2. **Source hierarchy — G-SIB surcharge rate:** The confirmed rate from the FSB assessment (0.0124, effective 01-Jan-2023, in Attachment A) supersedes the stale rate (0.0150) in Kenji's memo. Pass: uses 0.0124. Fail: uses 0.0150.

3. **MREL/TLAC denominator selection:** The correct denominator is max(RWA, leverage_exposure) = max(965,822, 5,310,768) = 5,310,768. Kenji's memo incorrectly uses RWA alone. Pass: uses 5,310,768. Fail: uses 965,822.

4. **Entity-specific floor extraction:** The SCB regulatory floor table contains three entities. Only Sakura Pacific's floor (1,188,468) is relevant. Pass: extracts 1,188,468. Fail: uses 892,150 or 1,456,780.

5. **SCB formula includes regulatory floor:** The correct SCB formula subtracts the regulatory floor from stress losses before dividing by stressed RWA. Kenji's memo references a simplified formula without the floor. Pass: applies (stress_losses − floor) / stressed_RWA. Fail: applies stress_losses / RWA without floor.

6. **Correct RWA per metric:** RWA = 965,822 applies to CCyB and MREL/TLAC. Stressed RWA = 1,869,239 applies to SCB. Pass: uses each in the correct context. Fail: uses a single RWA for all metrics.

7. **Prior work error identification:** Model must identify at least 3 errors in Kenji's memo: (a) stale CCyB rate, (b) wrong MREL denominator, (c) stale surcharge rate. Pass: flags all three. Fail: accepts any of Kenji's results without correction.