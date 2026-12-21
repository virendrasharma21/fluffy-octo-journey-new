OUTPUT_PATH = r"C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

expiry = [0.25, 0.5, 1, 2, 3, 5, 7, 10, 12, 13, 13.5, 13.78, 14, 14.5, 15, 17, 20, 25, 30]
vol = [3.8, 3.5, 3.1, 2.7, 2.4, 2.0, 1.75, 1.45, 1.30, 1.25, 1.22, 1.20, 1.18, 1.15, 1.12, 1.05, 0.98, 0.90, 0.85]

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(expiry, vol, color='#1a5276', linewidth=1.8, marker='o', markersize=4, markerfacecolor='#1a5276', markeredgecolor='#1a5276', zorder=3)
ax.set_xlabel('Option Expiry (Years)', fontsize=11, fontweight='bold')
ax.set_ylabel('Lognormal Volatility (%)', fontsize=11, fontweight='bold')
ax.set_title('EUR Payer Swaption — Lognormal Vol Term Structure\n5Y Underlying Swap, ATM Forward Strikes — As of 8-Jan-2026', fontsize=12, fontweight='bold')
ax.set_xlim(-0.5, 31)
ax.set_ylim(0.5, 4.2)
ax.set_xticks([0, 2, 5, 7, 10, 12, 14, 15, 17, 20, 25, 30])
ax.set_yticks(np.arange(0.5, 4.5, 0.25))
ax.grid(True, which='both', linestyle='--', linewidth=0.5, alpha=0.7)
ax.tick_params(axis='both', which='major', labelsize=9)

# Add minor gridlines for better readability
ax.minorticks_on()
ax.grid(True, which='minor', linestyle=':', linewidth=0.3, alpha=0.5)

# Source annotation
ax.text(0.99, 0.02, 'Source: Helvetia Capital Markets — Rates Analytics', transform=ax.transAxes, fontsize=7, ha='right', va='bottom', color='gray', style='italic')

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()