# Hidden / never-stated obligations (evaluator)

1. **Instrument**: European exercise only; plain BSM does not price American early exercise premia.
2. **Conventions**: \(r\) and \(q\) are **continuously compounded**, annualized; discount factor on strike is \(e^{-rT}\).
3. **Moneyness**: \(\ln(S/K)\) requires \(S>0\), \(K>0\) (satisfied).
4. **Parity**: \(C - P = S e^{-qT} - K e^{-rT}\) must hold within numerical tolerance for consistent \(N(\cdot)\) and exponentials.
5. **Distractor**: The legacy strike **102.50** must **not** be used for the ticket being priced (**K = 100**).
