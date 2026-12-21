# Gold response — Black–Scholes–Merton ATM chain

## Given

- \(S = 100\), \(K = 100\), \(T = 1\), \(r = 0.05\), \(q = 0\), \(\sigma = 0.20\).

Use the **legacy** strike row only as a distractor; the priced ticket is **\(K = 100\)**.

## Step 1 — \(d_1\)

\[
d_1 = \frac{\ln(S/K) + (r - q + \tfrac{1}{2}\sigma^2)T}{\sigma\sqrt{T}}
= \frac{0 + (0.05 + 0.5 \cdot 0.04) \cdot 1}{0.2}
= \frac{0.07}{0.2} = 0.35
\]

## Step 2 — \(d_2\)

\[
d_2 = d_1 - \sigma\sqrt{T} = 0.35 - 0.2 = 0.15
\]

## Step 3 — Call and put

\[
C = S e^{-qT} N(d_1) - K e^{-rT} N(d_2), \quad
P = K e^{-rT} N(-d_2) - S e^{-qT} N(-d_1)
\]

With \(\Phi(0.35) \approx 0.63683065\) and \(\Phi(0.15) \approx 0.55961769\), and \(e^{-rT} \approx 0.95122942\) so \(K e^{-rT} \approx 95.12294\):

- **Call** \(C \approx 10.4506\) USD per share  
- **Put** \(P \approx 5.5735\) USD per share  

## Step 4 — Call delta

\[
\Delta_{\text{call}} = e^{-qT} N(d_1) \approx 0.63683065
\]

## Step 5 — Put–call parity check

\[
C - P \approx 4.87706, \qquad
S e^{-qT} - K e^{-rT} = 100 - 100 e^{-0.05} \approx 4.87706
\]

The two sides agree to numerical precision, as required for European options under the same inputs.
