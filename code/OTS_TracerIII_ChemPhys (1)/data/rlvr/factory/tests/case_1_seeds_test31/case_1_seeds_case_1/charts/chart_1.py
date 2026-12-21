OUTPUT_PATH = r"/data/rlvr/factory/case_1_seeds_test32\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors

expiry_labels = ['6M', '1Y', '2Y', '3Y', '3.5Y', '5Y', '7Y', '10Y']
tenor_labels = ['2Y', '3Y', '5Y', '7Y', '10Y']

vol_matrix = np.array([
    [5.12, 4.89, 4.45, 4.21, 3.98],
    [4.78, 4.56, 4.12, 3.90, 3.71],
    [4.41, 4.18, 3.78, 3.58, 3.42],
    [4.10, 3.89, 3.51, 3.34, 3.19],
    [3.98, 3.78, 3.29, 3.18, 3.05],
    [3.72, 3.54, 3.21, 3.08, 2.95],
    [3.51, 3.35, 3.06, 2.94, 2.82],
    [3.32, 3.18, 2.91, 2.80, 2.70]
])

fig, ax = plt.subplots(figsize=(10, 7))

cmap = plt.cm.YlOrRd_r
norm = mcolors.Normalize(vmin=2.5, vmax=5.5)

im = ax.imshow(vol_matrix, cmap=cmap, norm=norm, aspect='auto')

ax.set_xticks(np.arange(len(tenor_labels)))
ax.set_yticks(np.arange(len(expiry_labels)))
ax.set_xticklabels(tenor_labels, fontsize=11, fontweight='bold')
ax.set_yticklabels(expiry_labels, fontsize=11, fontweight='bold')

ax.set_xlabel('Underlying Swap Tenor', fontsize=13, fontweight='bold', labelpad=10)
ax.set_ylabel('Option Expiry', fontsize=13, fontweight='bold', labelpad=10)
ax.set_title('Swaption Implied Volatility Surface (Lognormal, %)\nICAP — COB 18-Sep-2025', fontsize=14, fontweight='bold', pad=15)

cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cbar.set_label('Lognormal Implied Vol (%)', fontsize=11, fontweight='bold')
cbar.ax.tick_params(labelsize=10)

ax.set_xticks(np.arange(len(tenor_labels)+1)-.5, minor=True)
ax.set_yticks(np.arange(len(expiry_labels)+1)-.5, minor=True)
ax.grid(which='minor', color='white', linestyle='-', linewidth=2)
ax.tick_params(which='minor', bottom=False, left=False)

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()