OUTPUT_PATH = r"/data/rlvr/factory/case_1_seeds_test32\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

# Data
x = [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 12.5, 12.8, 13.0, 13.5, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0]
y_atm = [1.92, 1.88, 1.82, 1.78, 1.74, 1.71, 1.68, 1.66, 1.65, 1.64, 1.63, 1.62, 1.60, 1.58, 1.57, 1.56, 1.55, 1.54]
y_25d_otm = [2.05, 2.01, 1.96, 1.92, 1.88, 1.84, 1.81, 1.79, 1.78, 1.77, 1.76, 1.75, 1.73, 1.71, 1.70, 1.69, 1.68, 1.67]
y_25d_itm = [1.80, 1.76, 1.71, 1.67, 1.63, 1.60, 1.57, 1.55, 1.54, 1.53, 1.52, 1.51, 1.49, 1.47, 1.46, 1.45, 1.44, 1.43]

fig, ax = plt.subplots(figsize=(10, 5.5))

ax.plot(x, y_atm, 'k-o', markersize=4, linewidth=1.5, label='ATM')
ax.plot(x, y_25d_otm, 'b--s', markersize=3.5, linewidth=1.2, label='25Δ OTM')
ax.plot(x, y_25d_itm, 'r-.^', markersize=3.5, linewidth=1.2, label='25Δ ITM')

ax.set_xlabel('Option Expiry (Years)', fontsize=11)
ax.set_ylabel('Implied Volatility (%)', fontsize=11)
ax.set_title('AUD Swaption Implied Volatility — 10Y+ Expiry Bucket\nBroker Composite (ICAP / Tullett Prebon) — 28-Nov-2025', fontsize=12)
ax.legend(loc='upper right', fontsize=9)
ax.grid(True, alpha=0.35)
ax.set_xlim(5.5, 20.5)
ax.set_ylim(1.30, 2.20)
ax.set_xticks([6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20])
ax.set_yticks(np.arange(1.30, 2.25, 0.10))

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()