"""Summary figure for docs/REPORT.md, drawn from results/gate10, 11, 14, 16 and 17."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
INK, MUTED, GRID, BLUE = "#191919", "#666666", "#e7e7e7", "#257de0"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
                     "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK})
g10, g11, g14, g16, g17 = (json.loads((ROOT / "results" / f"gate{n}.json").read_text()) for n in (10, 11, 14, 16, 17))
fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.8), facecolor="white", gridspec_kw=dict(width_ratios=[1, 1.35]))
for ax in (a, b):
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)

fits = [("Nothing changed", g14["plain_gate9_values"]["rms"])] + [(n, g14["plain_fits"][k]["rms"]) for n, k in (
    ("Heat loss", "loss"), ("Heat capacity", "rho_c"), ("Sand conductivity", "k"), ("Sensor sheath", "sheath"), ("Resistance at the pipe", "Rc"))]
a.barh([n for n, _ in fits], [v for _, v in fits], height=0.55, color=[BLUE if n == "Resistance at the pipe" else "#b9c3cf" for n, _ in fits])
for i, (_, v) in enumerate(fits):
    a.text(v + 0.07, i, f"{v:.3f}" if 3 < v < 3.05 else f"{v:.1f}", va="center")
a.axvline(3.0, color=MUTED, lw=1.2, ls=(0, (5, 3)))
a.text(3.05, 5.48, "ruled out beyond 3 K", color=MUTED, fontsize=9)
a.invert_yaxis(); a.set_xlim(0, 5.2); a.set_ylim(5.75, -0.5)
a.set_xlabel("Misfit to the measured plain-pipe curves [K]")
a.set_title("One cause at a time: only a resistance\nnext to the pipe fits", loc="left", fontsize=11.5, fontweight="bold")

L0 = 98.742


def bracket(case):
    """Longest tested pipe that misses 8 h every day, and shortest that gives it [m]."""
    rows = sorted((r["factor"], r["last"]["hours"]) for r in g17["added_lengths"][case] + (g17["cases"]["base" if "hot air" in case else "pipe, 650 C, 8 h"] if "worked" in case else []))
    short = [f for f, h in rows if h < 7.999]
    return L0 * max(short), L0 * min(f for f, h in rows if h >= 7.999)


once = [r["atmospheric"]["L_m"] for r in g16["deep"]]
loops = g11["added_after_first_run"]
bars = [("Ideal, no air loop", (g10["levers_600C_8h"]["fins 8 radial"]["m_per_kW"] * g16["steam_kW"],) * 2),
        ("10 bar air loop, once", (loops[1]["L_m"],) * 2), ("Atmospheric loop, once", (loops[3]["L_m"],) * 2),
        ("Same, over 24 sand and contact cases", (min(once), max(once))),
        ("Every day, heated pipe", bracket("heated pipe, worked sand")), ("Every day, hot air", bracket("hot air, worked sand")),
        ("Every day, hot air, poor sand and contact", bracket("hot air, poor sand and contact"))]
for i, (n, (lo, hi)) in enumerate(bars):
    b.plot([lo, hi], [i, i], "-", color=BLUE, lw=7 if hi > lo else 0, solid_capstyle="round")
    if hi == lo:
        b.plot(lo, i, "o", ms=9, color=BLUE)
    b.text(hi + 2.5, i, f"{lo:.0f} m" if hi == lo else f"{lo:.0f}-{hi:.0f} m", va="center")
b.set_yticks(range(len(bars)), [n for n, _ in bars]); b.invert_yaxis(); b.set_xlim(70, 170)
b.set_xlabel("Finned pipe for 45.6 kg/h of 5 bar steam over 8 h [m]")
b.set_title("The more realistic the duty, the longer the pipe", loc="left", fontsize=11.5, fontweight="bold")
fig.text(0.008, 0.012, "Simulation. Left: fits to curves read from Energies 2024, 17, 5402 (Gate 14). Right: Gates 10, 11, 16 and 17; for 'every day' the need lies between the two tested lengths shown. "
         "The fin model is not confirmed by measurements.", color=MUTED, fontsize=8)
fig.tight_layout(rect=(0, 0.04, 1, 1), w_pad=2.5)
fig.savefig(ROOT / "docs" / "findings.png", dpi=150, facecolor="white")
for n, v in bars:
    print(n, v)
