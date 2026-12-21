OUTPUT_PATH = r"/data/rlvr/factory/case_1_seeds_test28\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors

expiries = [1, 2, 3, 5, 7, 10, 15, 20, 25, 26, 27, 30]
tenors = [2, 3, 5, 7, 10, 15, 20]

vol_matrix = np.array([
    [4.82, 4.65, 4.31, 4.10, 3.88, 3.62, 3.45],
    [4.55, 4.40, 4.12, 3.92, 3.71, 3.48, 3.32],
    [4.30, 4.18, 3.95, 3.78, 3.58, 3.35, 3.20],
    [3.98, 3.85, 3.62, 3.45, 3.28, 3.08, 2.95],
    [3.72, 3.60, 3.40, 3.25, 3.10, 2.92, 2.80],
    [3.48, 3.38, 3.20, 3.05, 2.90, 2.75, 2.65],
    [3.18, 3.08, 2.92, 2.80, 2.68, 2.55, 2.48],
    [3.02, 2.92, 2.78, 2.68, 2.58, 2.48, 2.40],
    [2.88, 2.80, 2.68, 2.60, 2.52, 2.42, 2.35],
    [2.85, 2.78, 2.66, 2.58, 2.56, 2.40, 2.33],
    [2.82, 2.75, 2.64, 2.56, 2.48, 2.38, 2.32],
    [2.75, 2.68, 2.58, 2.50, 2.42, 2.34, 2.28]
])

fig, ax = plt.subplots(figsize=(10, 8))

cmap = plt.cm.YlOrRd_r
norm = mcolors.Normalize(vmin=2.2, vmax=5.0)

im = ax.imshow(vol_matrix, cmap=cmap, norm=norm, aspect='auto', interpolation='nearest')

ax.set_xticks(range(len(tenors)))
ax.set_xticklabels([str(t) + 'Y' for t in tenors], fontsize=10)
ax.set_yticks(range(len(expiries)))
ax.set_yticklabels([str(e) + 'Y' for e in expiries], fontsize=10)

ax.set_xlabel('Underlying Swap Tenor', fontsize=12, fontweight='bold')
ax.set_ylabel('Option Expiry', fontsize=12, fontweight='bold')
ax.set_title('SEK Swaption Implied Volatility Surface (%)\n28-Apr-2023 | Source: SEB/Nordea Composite', fontsize=13, fontweight='bold')

cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cbar.set_label('Implied Volatility (%)', fontsize=11)
cbar.ax.tick_params(labelsize=10)

ax.grid(False)
for spine in ax.spines.values():
    spine.set_visible(True)
    spine.set_color('#333333')
    spine.set_linewidth(0.8)

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()
