OUTPUT_PATH = r"/data/rlvr/factory/case_1_seeds_test29\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

expiry = [1, 2, 3, 5, 7, 10, 12, 15, 18, 20, 25, 30]
vol = [3.15, 3.28, 3.42, 3.61, 3.78, 4.02, 4.18, 4.32, 4.45, 4.52, 4.61, 4.68]

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(expiry, vol, color='#1a3a5c', linewidth=1.8, marker='o', markersize=5, markerfacecolor='#1a3a5c', markeredgecolor='white', markeredgewidth=0.8)

# Grid
ax.set_xlim(0, 32)
ax.set_ylim(2.8, 5.0)
ax.set_xticks([1, 2, 3, 5, 7, 10, 12, 15, 18, 20, 25, 30])
ax.set_xticklabels(['1Y', '2Y', '3Y', '5Y', '7Y', '10Y', '12Y', '15Y', '18Y', '20Y', '25Y', '30Y'], fontsize=8)
ax.set_yticks(np.arange(2.8, 5.1, 0.2))
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.1f}%'))
ax.grid(True, alpha=0.35, linewidth=0.5)

ax.set_xlabel('Option Expiry (Years)', fontsize=10)
ax.set_ylabel('ATM Implied Volatility (%)', fontsize=10)
ax.set_title('JPY Swaption ATM Implied Volatility Surface\nas of COB 20-Jan-2025', fontsize=11, fontweight='bold')

# Source annotation
ax.annotate('Source: Bloomberg VCUB / Nippon Re Brasil Rates Desk', xy=(0.99, 0.02), xycoords='axes fraction', ha='right', va='bottom', fontsize=7, color='gray')

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()
