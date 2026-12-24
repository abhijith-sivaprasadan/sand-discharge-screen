"""Gate 12 figure: demand, pressure and fan power through the 8 h of changing demand."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
r = json.loads((ROOT / "results" / "gate12.json").read_text())
b = {k: np.array(v) for k, v in zip(r["traces"]["B"]["columns"], zip(*r["traces"]["B"]["rows"]))}
INK, MUTED, GRID, BLUE = "#191919", "#666666", "#e7e7e7", "#257de0"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
fig, axs = plt.subplots(3, 1, figsize=(9, 7), sharex=True, facecolor="white", gridspec_kw=dict(height_ratios=[1, 1.4, 1], hspace=0.38))
for ax, y, title in zip(axs, (b["steam_kg_h"], b["P_bar"], b["fan_W"] / 1e3),
                        ("Steam demand [kg/h]", "Steam pressure [bar absolute]", "Fan electricity [kW]")):
    ax.plot(b["h"], y, color=BLUE, lw=2)
    ax.set_title(title, loc="left", fontsize=10, color=INK)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
axs[0].set_ylim(0, 65)
axs[1].set_ylim(3.7, 5.6)
for y, t in ((5.4, "Relief setting 5.4"), (4.5, "Customer minimum 4.5")):
    axs[1].axhline(y, color=MUTED, lw=1.2, ls=(0, (5, 3)))
    axs[1].text(0.05, y + 0.04, t, color=INK, fontsize=9)
lost = r["summary"]["B"]["lost_h"]
axs[1].annotate(f"Band lost at {lost:.1f} h:\nfan at its power limit", (lost, 4.5), xytext=(5.3, 3.85), color=INK, fontsize=9,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
axs[2].axhline(3.0, color=MUTED, lw=1.2, ls=(0, (5, 3))); axs[2].text(0.05, 3.08, "Fan limit 3.0", fontsize=9)
axs[2].set_ylim(0, 3.7); axs[2].set_xlim(0, 8); axs[2].set_xlabel("Hours of discharge")
fig.text(0.125, 0.015, "Simulation only. Atmospheric air loop, 99 m of finned pipe, store starting at 600 °C, Gate 12.", color=MUTED, fontsize=8.5)
fig.savefig(ROOT / "docs" / "control.png", dpi=150, facecolor="white", bbox_inches="tight")
