"""Headline figure for the README, drawn from the Gate 8 model and results/gate10.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import run_gate8 as g8

ROOT = Path(__file__).resolve().parent
INK, MUTED, GRID, SURFACE = "#191919", "#666666", "#e7e7e7", "#ffffff"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
                     "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6), facecolor=SURFACE)
for ax in (a, b):
    ax.set_facecolor(SURFACE)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)

r = g8.case("air", T0=773.15, t_end=8 * 3600.0, dt=2.0)
steam = r["Q"] / g8.STEAM_J_PER_KG * 3600
m = r["t"] >= 30
a.semilogx(r["t"][m] / 60, steam[m], color=BLUE, lw=2)
a.axhline(45.6, color=MUTED, lw=1.5, ls=(0, (5, 3)))
a.text(0.52, 47, "Published pipe capacity, wall held at 500 °C: 45.6 kg/h", color=INK, va="bottom")
for t, dx in ((1, 1.12), (30, 1.0), (480, 1.0)):
    y = float(np.interp(t * 60, r["t"], steam))
    a.plot(t, y, "o", ms=8, color=BLUE, mec=SURFACE, mew=2)
    a.text(t * dx, y + 1.6, f"{y:.1f}", ha="left" if t == 1 else "center", color=INK)
a.text(3.6, 9.2, "What the sand supplies,\nstarting at 500 °C", color=INK, va="bottom")
below = r["t"][np.searchsorted(-r["Tout"], -383.0)] / 60
a.axvline(below, ymax=0.62, color=ORANGE, lw=1.5)
a.text(below * 1.08, 33, "After 3 min the outlet air is below\n110 °C: too cool to make steam", color=INK, va="top")
a.set_xticks([1, 10, 60, 480], ["1 min", "10 min", "1 h", "8 h"])
a.minorticks_off()
a.set_xlim(0.5, 600); a.set_ylim(0, 54)
a.set_ylabel("Heat delivered, as equivalent steam [kg/h]")
a.set_title("The sand, not the pipe, sets the heat rate", loc="left", fontsize=11.5, fontweight="bold")

d = json.loads((ROOT / "results" / "gate10.json").read_text())["design_map"]
for fins, col, lab in (("none", BLUE, "Plain pipe"), ("8 radial", ORANGE, "8 radial fins")):
    x = [y for y in d if y["fins"] == fins and y["k"] == 0.30 and y["T0_C"] == 600 and y["hours"] == 8]
    b.plot([y["m_per_kW"] for y in x], [100 * y["share"] for y in x], "-o", color=col, lw=2, ms=8, mec=SURFACE, mew=2, label=lab)
    for y in x:
        if y["R_mm"] in (40.0, 75.0, 110.0):
            b.annotate(f"{2 * y['R_mm']:.0f} mm", (y["m_per_kW"], 100 * y["share"]), color=INK, textcoords="offset points",
                       xytext=(8, -12) if fins == "none" else (-10, 6), ha="left" if fins == "none" else "right")
b.text(7.3, 73, "Plain pipe", color=INK); b.text(4.35, 86, "8 radial fins", color=INK)
b.legend(frameon=False, loc="lower right", labelcolor=INK)
b.set_xlim(0, 11.5); b.set_ylim(0, 105)
b.set_xlabel("Pipe needed [m per steady kW]    better: left and up")
b.set_ylabel("Usable heat delivered in 8 h [%]")
b.set_title("Spacing is a trade; fins improve both", loc="left", fontsize=11.5, fontweight="bold")
fig.text(0.008, 0.012, "Simulation, not measurement. Left: published prototype geometry and sand (0.15 W/mK), Gate 8. Right: 600 °C start, 0.30 W/mK, labels give pipe spacing, Gate 10; "
         "fin model not confirmed (Gate 9).", color=MUTED, fontsize=8)
fig.tight_layout(rect=(0, 0.04, 1, 1), w_pad=3)
fig.savefig(ROOT / "docs" / "headline.png", dpi=160, facecolor=SURFACE)
