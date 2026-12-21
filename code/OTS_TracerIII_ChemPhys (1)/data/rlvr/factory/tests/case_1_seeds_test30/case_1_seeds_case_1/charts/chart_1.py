OUTPUT_PATH = r"/data/rlvr/factory/case_1_seeds_test30\case_1_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors

expiries = [1, 2, 3, 5, 7, 10, 14, 15, 20]
tenors = [5, 7, 10, 15, 20, 30]

vol_matrix = np.array([
    [3.82, 3.45, 2.98, 2.61, 2.42, 2.28],
    [3.55, 3.21, 2.78, 2.44, 2.27, 2.14],
    [3.31, 2.99, 2.60, 2.29, 2.13, 2.01],
    [2.89, 2.62, 2.31, 2.05, 1.91, 1.80],
    [2.61, 2.38, 2.11, 1.87, 1.74, 1.64],
    [2.35, 2.15, 1.92, 1.71, 1.60, 1.51],
    [2.14, 1.96, 1.76, 1.56, 1.46, 1.38],
    [2.09, 1.92, 1.72, 1.53, 1.43, 1.35],
    [1.91, 1.76, 1.58, 1.41, 1.32, 1.25]
])

fig, ax = plt.subplots(figsize=(10, 7))

cmap = plt.cm.YlOrRd_r
norm = mcolors.Normalize(vmin=1.0, vmax=4.0)

im = ax.imshow(vol_matrix, cmap=cmap, norm=norm, aspect='auto', interpolation='nearest')

ax.set_xticks(range(len(tenors)))
ax.set_xticklabels([str(t) + 'Y' for t in tenors], fontsize=11)
ax.set_yticks(range(len(expiries)))
ax.set_yticklabels([str(e) + 'Y' for e in expiries], fontsize=11)

ax.set_xlabel('Underlying Swap Tenor', fontsize=12, fontweight='bold')
ax.set_ylabel('Option Expiry', fontsize=12, fontweight='bold')
ax.set_title('MXN Swaption Implied Volatility Surface\nICap / Banorte — COB 27-Dec-2021\n(Lognormal Black Vol, %)', fontsize=13, fontweight='bold')

cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cbar.set_label('Implied Volatility (%)', fontsize=11)
cbar.ax.tick_params(labelsize=10)

# Add gridlines
for i in range(len(expiries) + 1):
    ax.axhline(i - 0.5, color='white', linewidth=0.5)
for j in range(len(tenors) + 1):
    ax.axvline(j - 0.5, color='white', linewidth=0.5)

ax.tick_params(top=False, bottom=True, left=True, right=False)

plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()
