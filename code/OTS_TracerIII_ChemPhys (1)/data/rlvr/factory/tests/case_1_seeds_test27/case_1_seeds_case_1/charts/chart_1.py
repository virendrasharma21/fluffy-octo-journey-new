OUTPUT_PATH = r"/data/rlvr/factory/case_1_seeds_test27\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

expiries = [1, 2, 3, 5, 7, 10, 15, 20, 25, 30]

strikes = {
    'ATM (21.27%)': [3.10, 2.95, 2.80, 2.65, 2.55, 2.45, 2.38, 2.32, 2.28, 2.25],
    '18.00%': [2.75, 2.62, 2.48, 2.32, 2.22, 2.12, 2.04, 1.98, 1.94, 1.91],
    '15.00%': [2.45, 2.33, 2.20, 2.05, 1.96, 1.87, 1.80, 1.76, 1.73, 1.70],
    '13.52%': [2.32, 2.20, 2.08, 1.94, 1.86, 1.79, 1.75, 1.74, 1.72, 1.70],
    '10.00%': [2.10, 2.00, 1.90, 1.78, 1.72, 1.67, 1.64, 1.63, 1.62, 1.61]
}

colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
markers = ['o', 's', '^', 'D', 'v']

fig, ax = plt.subplots(figsize=(12, 7))

for i, (label, vols) in enumerate(strikes.items()):
    ax.plot(expiries, vols, color=colors[i], marker=markers[i], markersize=5,
            linewidth=1.5, label=f'Strike = {label}')

ax.set_xlabel('Option Expiry (Years)', fontsize=12)
ax.set_ylabel('Implied Volatility (%)', fontsize=12)
ax.set_title('CHF Swaption Implied Volatility Surface — COB 22-Dec-2023', fontsize=13, fontweight='bold')
ax.legend(loc='upper right', fontsize=9, framealpha=0.9)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_xticks(expiries)
ax.set_xlim(0, 31)
ax.set_ylim(1.4, 3.3)
ax.tick_params(axis='both', labelsize=10)

# Add minor gridlines for better readability
ax.yaxis.set_minor_locator(plt.MultipleLocator(0.05))
ax.grid(True, which='minor', alpha=0.15, linestyle=':')

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()
