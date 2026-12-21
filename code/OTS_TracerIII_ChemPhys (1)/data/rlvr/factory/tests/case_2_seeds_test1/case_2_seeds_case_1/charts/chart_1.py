OUTPUT_PATH = r"/data/rlvr/factory/case_2_seeds_test1\case_2_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

maturities = ['1M', '3M', '6M', '1Y', '2Y', '3Y', '5Y', '7Y', '10Y', '20Y', '30Y']
yields = [0.0498, 0.0505, 0.0512, 0.0518, 0.0489, 0.0472, 0.0451, 0.0438, 0.0425, 0.0445, 0.0458]

fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(range(len(maturities)), yields, 'b-o', markersize=5, linewidth=1.5, color='#1a5276')
ax.set_xticks(range(len(maturities)))
ax.set_xticklabels(maturities, fontsize=9)
ax.set_xlabel('Maturity', fontsize=11)
ax.set_ylabel('Yield (decimal)', fontsize=11)
ax.set_title('Sovereign Yield Curve — COB 11 July 2024', fontsize=13, fontweight='bold')
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_ylim(0.038, 0.058)
ax.yaxis.set_major_locator(plt.MultipleLocator(0.002))
ax.yaxis.set_minor_locator(plt.MultipleLocator(0.001))
ax.tick_params(axis='y', labelsize=9)

# Add subtle gridlines for reading precision
ax.grid(True, which='minor', alpha=0.15, linestyle=':')
ax.grid(True, which='major', alpha=0.3, linestyle='--')

fig.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()