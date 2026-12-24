"""Build drawing of the bench rig, to scale."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

INK, MUTED, SAND, HOT, BLUE = "#191919", "#666666", "#f3ead9", "#f47230", "#257de0"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 9.5, "text.color": INK})
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 6.6), facecolor="white", gridspec_kw=dict(width_ratios=[1.75, 1]))
for ax in (a, b):
    ax.set_aspect("equal"); ax.axis("off")
a.add_patch(Rectangle((-62.5, 0), 125, 300, fc=SAND, ec="none"))
for x in (-64.5, 62.5):
    a.add_patch(Rectangle((x, 0), 2, 300, fc=MUTED, ec="none"))
for y in (-30, 300):
    a.add_patch(Rectangle((-64.5, y), 129, 30, fc="white", ec=MUTED, hatch="///", lw=1))
a.add_patch(Rectangle((-3, -8), 6, 358, fc=HOT, ec="none"))
for y in (90, 210):
    a.plot([-61, 61], [y, y], color=INK, lw=2)
for r in (12, 25, 45):
    a.plot([r, r], [90, 345], color=BLUE, lw=1.3)
    a.plot(r, 150, "o", ms=6, color=BLUE)
a.plot(3, 150, "o", ms=6, color=BLUE)
a.plot([-61, 61], [150, 150], color=MUTED, lw=0.8, ls=(0, (5, 4)))
notes = [(150, "Thermocouple tips, all at mid-height:\non the rod, and 12, 25 and 45 mm from the axis"), (210, "Spacer (upper and lower): thin plastic\nwith drilled holes; hold the wires upright"),
         (262, "Heated rod: 6 mm steel tube, 4 W\nover the 300 mm sand height"), (318, "Foam, 30 mm, both ends"), (60, "Dry sand, about 5.9 kg"), (20, "Ventilation duct, 125 mm\ninside, 300 mm of sand")]
ends = {150: 45, 210: 61, 262: 3, 318: 64, 60: 40, 20: 64}
for y, t in notes:
    a.plot([ends[y], 84], [y, y], color=MUTED, lw=0.8)
    a.text(87, y, t, va="center")
a.text(-62, 357, "Section through the axis", fontweight="bold")
a.set_xlim(-72, 235); a.set_ylim(-38, 372)
b.add_patch(Circle((0, 0), 64.5, fc=MUTED)); b.add_patch(Circle((0, 0), 62.5, fc=SAND)); b.add_patch(Circle((0, 0), 3, fc=HOT))
import math
for r, deg in ((12, 90), (25, 210), (45, 330)):
    x, y = r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))
    b.plot([0, x], [0, y], color=MUTED, lw=0.8); b.plot(x, y, "o", ms=6, color=BLUE)
    b.text(x, y - 9, f"{r} mm", ha="center") if r > 12 else b.text(x + 4, y + 2, f"{r} mm")
b.text(-62, 74, "Seen from above, at mid-height", fontweight="bold")
b.text(-62, -88, "Spread the wires 120° apart so they\ndo not disturb each other.\nDrawn to scale; dimensions in mm.", va="center", color=MUTED)
b.set_xlim(-70, 70); b.set_ylim(-105, 85)
fig.savefig(Path(__file__).resolve().parent / "docs" / "bench_rig.png", dpi=150, facecolor="white", bbox_inches="tight")
