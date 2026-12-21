OUTPUT_PATH = r"C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_10_seeds\case_10_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np

quarters = ['Q3 2023', 'Q4 2023', 'Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024', 'Q1 2025', 'Q2 2025']
rwa_values = [5842000, 5978000, 6015000, 6123000, 6198000, 6267000, 6312000, 6454869]

fig, ax = plt.subplots(figsize=(10, 5.5))

colors = ['#4472C4'] * len(quarters)
colors[-1] = '#2F5597'

bars = ax.bar(quarters, rwa_values, color=colors, edgecolor='#2F5597', linewidth=0.8, width=0.65)

ax.set_xlabel('Quarter', fontsize=11, fontweight='bold')
ax.set_ylabel('Risk-Weighted Assets ($000s)', fontsize=11, fontweight='bold')
ax.set_title('Ridgeline Bancshares Inc. — Quarterly Risk-Weighted Assets', fontsize=13, fontweight='bold', pad=12)

ax.set_ylim(5500000, 6700000)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))

ax.grid(axis='y', linestyle='--', alpha=0.5, linewidth=0.7)
ax.set_axisbelow(True)

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

plt.xticks(rotation=30, ha='right', fontsize=9.5)
plt.yticks(fontsize=9.5)

fig.text(0.99, 0.01, 'Source: Ridgeline Bancshares — Regulatory Filings', ha='right', va='bottom', fontsize=7.5, color='gray', style='italic')

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()
