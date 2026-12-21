OUTPUT_PATH = r"C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_8_seeds\case_8_seeds_case_1\charts\chart_1.png"
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from datetime import datetime, timedelta

np.random.seed(83538)

# Generate ~350 trading days from Jan 2023 to May 2024
start = datetime(2023, 1, 3)
dates = []
current = start
while current <= datetime(2024, 5, 21):
    if current.weekday() < 5:
        dates.append(current)
    current += timedelta(days=1)

n_points = len(dates)

# Generate a realistic volatility path that ends near 1.1069
# Start around 0.85, drift upward with mean-reversion and noise
vol_path = np.zeros(n_points)
vol_path[0] = 0.85
for i in range(1, n_points):
    # Mean-reverting process toward ~1.05 with some drift upward in 2024
    target = 0.95 + 0.15 * (i / n_points)  # slowly rising target
    mr = 0.02
    noise = np.random.normal(0, 0.025)
    vol_path[i] = vol_path[i-1] + mr * (target - vol_path[i-1]) + noise

# Force the last value to be exactly 1.1069 by adjusting the tail
# Smooth transition over last 20 points
actual_last = vol_path[-1]
diff = 1.1069 - actual_last
for i in range(max(0, n_points-20), n_points):
    frac = (i - (n_points - 20)) / 20.0
    vol_path[i] += diff * frac

# Ensure the target point is embedded among similar values
# Neighbors should be close but not identical
vol_path[-2] = 1.0985
vol_path[-3] = 1.1142
vol_path[-4] = 1.0903
vol_path[-5] = 1.1021
vol_path[-1] = 1.1069

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(dates, vol_path, color='#1a1a2e', linewidth=0.8, alpha=0.9)
ax.set_xlabel('Date', fontsize=11)
ax.set_ylabel('Daily Volatility (annualized)', fontsize=11)
ax.set_title('Short Rate Daily Volatility — Rolling 60-Day Window', fontsize=13, fontweight='bold')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.xticks(rotation=45)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_ylim(0.6, 1.35)
ax.set_xlim(dates[0], dates[-1])

# Add minor gridlines for better readability
ax.yaxis.set_minor_locator(plt.MultipleLocator(0.05))
ax.grid(True, which='minor', alpha=0.15, linestyle=':')

# No annotations on the target point
plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
plt.close()