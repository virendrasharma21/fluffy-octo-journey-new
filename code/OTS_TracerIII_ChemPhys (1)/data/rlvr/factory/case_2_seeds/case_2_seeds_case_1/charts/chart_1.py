OUTPUT_PATH = r"C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_2_seeds\case_2_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

maturities = ['1M', '3M', '6M', '1Y', '2Y', '3Y', '5Y', '7Y', '10Y', '15Y', '20Y', '30Y']
yields = [15.2, 16.1, 17.3, 18.57, 19.8, 20.5, 21.2, 21.8, 22.3, 22.9, 23.2, 23.5]

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(range(len(maturities)), yields, 'o-', color='#1a5276', linewidth=1.8, markersize=5, markerfacecolor='#2980b9', markeredgecolor='#1a5276', markeredgewidth=1.2)
ax.set_xticks(range(len(maturities)))
ax.set_xticklabels(maturities, fontsize=9)
ax.set_xlabel('Maturity', fontsize=11, fontweight='bold')
ax.set_ylabel('Yield (% p.a.)', fontsize=11, fontweight='bold')
ax.set_title('Singapore Government Securities — Zero-Coupon Yield Curve\nas of 29-Dec-2023', fontsize=12, fontweight='bold')
ax.set_ylim(14.0, 25.0)
ax.yaxis.set_major_locator(plt.MultipleLocator(1.0))
ax.yaxis.set_minor_locator(plt.MultipleLocator(0.5))
ax.grid(True, which='major', linestyle='-', alpha=0.4)
ax.grid(True, which='minor', linestyle=':', alpha=0.2)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.text(0.99, 0.01, 'Source: Monetary Authority of Singapore', ha='right', va='bottom', fontsize=7, color='gray')
plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()