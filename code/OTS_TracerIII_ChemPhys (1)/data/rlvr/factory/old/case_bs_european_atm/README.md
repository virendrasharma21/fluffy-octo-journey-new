# RLVR case: `bs_european_atm`

Black-Scholes-Merton chain aligned to DKG equations:

- `eq:black-scholes-merton-d1`
- `eq:black-scholes-merton-d2`
- `eq:black-scholes-call`
- `eq:black-scholes-put`
- `eq:delta-call`

## Evaluate

```bash
cd data/rlvr/factory/case_bs_european_atm/
python eval_harness.py --response response.txt --verbose
```

Ground truth uses `scipy.stats.norm.cdf` and the same formulas as
`data/File/financial_functions_03-04-2026_1 (4).py`.
