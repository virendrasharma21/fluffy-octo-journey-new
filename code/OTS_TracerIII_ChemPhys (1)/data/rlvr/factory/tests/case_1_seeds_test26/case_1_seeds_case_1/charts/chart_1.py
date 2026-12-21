OUTPUT_PATH = r"/data/rlvr/factory/case_1_seeds_test26\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

expiry = [0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.28, 4.5, 5.0, 5.5, 6.0, 7.0, 8.0, 10.0]
vol = [6.82, 6.45, 5.91, 5.62, 5.35, 5.12, 4.95, 4.81, 4.68, 4.59, 4.53, 4.42, 4.35, 4.28, 4.18, 4.10, 3.98]

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(expiry, vol, color='#1a5276', linewidth=1.8, marker='o', markersize=4, markerfacecolor='#1a5276', markeredgecolor='#1a5276')
ax.set_xlabel('Option Expiry (Years)', fontsize=11, fontweight='bold')
ax.set_ylabel('Implied Volatility (%)', fontsize=11, fontweight='bold')
ax.set_title('ZAR Swaption Implied Volatility — 5Y Underlying\nSource: ICAP Broker Composite | As of 17-Oct-2025', fontsize=12, fontweight='bold')
ax.set_xlim(0, 10.5)
ax.set_ylim(3.5, 7.5)
ax.set_xticks([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
ax.set_yticks(np.arange(3.5, 7.6, 0.5))
ax.grid(True, linestyle='--', alpha=0.6)
ax.tick_params(axis='both', labelsize=10)

# Add minor gridlines for better readability
ax.minorticks_on()
ax.grid(which='minor', linestyle=':', alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()