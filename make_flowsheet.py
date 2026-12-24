"""Flow sheet of the Gate 11 worked case, numbers taken from results/gate11.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

ROOT = Path(__file__).resolve().parent
r = next(x for x in json.loads((ROOT / "results" / "gate11.json").read_text())["added_after_first_run"] if x["case"] == ["8 radial", 5.0, 1.0, 3.0])
a, b = r["trace"][0], r["trace"][-1]
INK, MUTED, HOT, COOL, WATER = "#191919", "#666666", "#f47230", "#666666", "#257de0"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "text.color": INK})
fig, ax = plt.subplots(figsize=(11, 6.2), facecolor="white")
ax.set_xlim(0, 110); ax.set_ylim(0, 62); ax.axis("off")


def box(x, y, w, h, text):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1", fc="white", ec=INK, lw=1.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center")


def line(pts, col, arrow=True):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=col, lw=2.2, solid_joinstyle="round", zorder=1)
    if arrow:
        ax.annotate("", pts[-1], pts[-2], arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, shrinkA=0, shrinkB=0), zorder=2)


def tag(x, y, t):
    ax.add_patch(Circle((x, y), 2.5, fc="white", ec=MUTED, lw=1, zorder=4))
    ax.text(x, y, t, ha="center", va="center", fontsize=7, zorder=5)


box(5, 26, 22, 24, f"Sand store\n\n{r['sand_m3']:.1f} m³, 600 °C\n{r['L_m']:.0f} m finned pipe\n{r['passes']:.0f} passes of 3 m")
box(68, 26, 20, 24, "Steam generator\n\nevaporator\n+ economiser")
box(43, 12, 12, 8, "Fan")
line([(27, 46), (68, 46)], HOT)
line([(68, 30), (62, 30), (62, 16), (55, 16)], COOL)
line([(43, 16), (16, 16), (16, 26)], COOL)
line([(38, 16), (38, 46)], COOL)
ax.plot(38, 46, "D", ms=9, color="white", mec=INK, zorder=3)
ax.text(39.5, 36, "bypass", color=MUTED)
line([(78, 50), (78, 57), (103, 57)], WATER)
line([(103, 30), (88, 30)], WATER)
ax.text(90, 58.2, "Steam, 5 bar, 152 °C", ha="left")
ax.text(90, 53.6, "45.6 kg/h", ha="left")
ax.text(90, 31.2, "Feedwater 90 °C", ha="left")
for x, y, t in ((31.5, 46, "TT\n101"), (52, 46, "TT\n102"), (62, 23, "TT\n103"), (27, 16, "FT\n101"), (49, 24, "PDT\n101"), (97, 26, "FT\n301"),
                (71, 54, "PSV\n201"), (84, 53, "PT\n201"), (92, 42, "LT\n201"), (104.5, 50, "FT\n201")):
    tag(x, y, t)
ax.plot([49, 49], [20, 21.5], color=MUTED, lw=1); ax.plot([97, 97], [28.5, 30], color=MUTED, lw=1)
ax.plot([73.5, 78], [54, 54], color=MUTED, lw=1); ax.plot([78, 81.5], [53, 53], color=MUTED, lw=1); ax.plot([104.5, 104.5, 102], [52.5, 57, 57], color=MUTED, lw=1); ax.plot([88, 89.5], [42, 42], color=MUTED, lw=1)
rows = [("", "Start", "After 8 h"), ("Air leaving the sand", f"{a['T_store_out']:.0f} °C", f"{b['T_store_out']:.0f} °C"),
        ("Air to steam generator", "350 °C", f"{b['T_store_out']:.0f} °C"), ("Air at the fan", f"{a['T_return']:.0f} °C", f"{b['T_return']:.0f} °C"),
        ("Air flow through the sand", f"{a['m_store']:.3f} kg/s", f"{b['m_store']:.3f} kg/s"), ("Fan electricity", f"{a['fan_W'] / 1e3:.2f} kW", f"{b['fan_W'] / 1e3:.1f} kW")]
for i, row in enumerate(rows):
    y = 9.2 - 1.75 * i
    for x, t, ha in zip((5, 47, 62), row, ("left", "right", "right")):
        ax.text(x, y, t, ha=ha, va="center", fontsize=9, color=MUTED if i == 0 else INK)
ax.text(68, 9.2, "Air loop at atmospheric pressure. Steam heat 30 kW.", fontsize=9, va="center")
ax.text(68, 5.7, "Simulation of a generic circuit, not any\ncompany's design. Screening only.", fontsize=9, va="center", color=MUTED)
fig.savefig(ROOT / "docs" / "flowsheet.png", dpi=150, facecolor="white", bbox_inches="tight")
print(a, b)
