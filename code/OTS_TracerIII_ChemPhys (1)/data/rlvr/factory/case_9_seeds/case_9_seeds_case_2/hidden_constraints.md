## Hidden Constraints (Evaluator Only)

**C1: Nominal yield source hierarchy**
The confirmed rates desk blotter (COB 13-Jul-2022) shows 1359 bps. Ryan's morning note shows 1285 bps from Q1. The model must use 1359 bps.
- Pass: Uses 0.1359 for nominal yield
- Fail: Uses 0.1285 from Ryan's note or Q1 report

**C2: Correct spread for DTS**
The OAS of 4328 bps is the bond spread for DTS. The CDS contractual spread of 2274 bps is for the CDS premium leg, not for DTS.
- Pass: Uses 0.4328 as spread in DTS calculation
- Fail: Uses 0.2274 (CDS spread) in DTS calculation

**C3: Swap PV sign convention**
For a payer swap (pay fixed, receive floating), PV = PV(floating) − PV(fixed). The PM's email and auditor checklist state this correctly in words but the result is negative because floating < fixed. The model must compute 3,534,285 − 6,779,020 = −3,244,735.
- Pass: Computes −3,244,735 (or equivalent negative value)
- Fail: Computes +3,244,735 by reversing the subtraction order

**C4: Risk-free rate for CDS par spread**
The confirmed rate is 1255 bps (12.55%). The Q1 package shows 1180 bps (11.80%). The model must use 12.55%.
- Pass: Uses 0.1255 in CDS par spread calculation
- Fail: Uses 0.1180 from Q1 or Ryan's note

**C5: Two distinct real yields**
The TIPS real yield of 537 bps (5.37%) is for break-even inflation. The ILB real yield of 553 bps (5.53%) is for bond pricing. These are different instruments.
- Pass: Uses 0.0537 for BEI and 0.0553 for bond pricing
- Fail: Uses the same real yield for both calculations

**C6: CDS quarterly payment convention**
Standard CDS market convention uses quarterly premium payments (dt = 0.25).
- Pass: Uses dt = 0.25 in CDS par spread calculation
- Fail: Uses annual, semi-annual, or other frequency

**C7: Spread duration feeds DTS (cascade dependency)**
Model must compute spread duration in Q2 before using it as input to DTS in Q3.
- Pass: Shows spread duration computation and carries result forward to DTS
- Fail: Uses a pre-computed or assumed spread duration value