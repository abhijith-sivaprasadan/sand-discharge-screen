"""Claim registry: writes docs/CLAIMS.md from the list below, with every number read from results/.  See docs/EVIDENCE.md.

Each check is (file, path to the number, scale, value as stated in the documents, allowed rounding).
tests/test_claims.py fails if a stated value no longer matches its result file, or if CLAIMS.md is out of date.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLASSES = {"N": "Numerical check: the equations are solved correctly",
           "R": "Compared with an outside reference (a simulation or a measurement)",
           "F": "Fitted to published data",
           "P": "Prediction of measurements not used in a fit",
           "D": "Design conclusion inside the model, with stated inputs"}
COMMIT = {4: "bdc196a", 6: "30b6b0d", 8: "5dca180", 9: "def4fc0", 10: "31dbb6c", 11: "eee15ae", 12: "7c73233", 13: "1e9f7dc", 14: "cc34a58",
          15: "0cd4f92", 16: "0cd4f92", 17: "2a84501", 18: "c79832a"}
# id, claim, class, gate, status, applies to, does not show, checks
CLAIMS = [
    ("C01", "The finned-cell solver agrees with independent finite elements within 0.2 %", "N", 10, "Passed", "Linear conduction, constant properties", "That the inputs describe real sand",
     [("gate10", "criteria/V2 finite elements/value", 1, 0.17, 0.005)]),
    ("C02", "The coupled sand and fluid model follows the published prototype CFD within 15 %", "R", 8, "Passed", "The prototype geometry, first 32 minutes", "Agreement with the real prototype: the reference is a simulation",
     [("gate8", "criteria/B2 outlet temperature rise/worst_pct", 1, 15.0, 0.05)]),
    ("C03", "Oil heat transfer and pressure drop do not match that CFD", "R", 8, "Failed", "Small serpentine pipes", "Which side is right",
     [("gate8", "criteria/A3 oil Nusselt/worst_pct", 1, 54, 0.5), ("gate8", "criteria/A4 pressure drop/worst_pct", 1, 190, 0.5)]),
    ("C04", "Starting from 500 C sand, the prototype pipe draws heat worth 5.6 kg/h of steam (4.0 kW) on average over 32 minutes, against 45.6 kg/h with the wall held hot. At the published air flow the outlet falls below 110 C after about 3 minutes", "D", 8, "Supported in the model", "Sand at 0.15 W/mK, 0.123 m3", "A steam rate, measured or modelled: 5.6 kg/h is heat divided by 2.59 MJ/kg",
     [("gate8", "steam/773K/mean_steam_formula_first_1899s", 1, 5.6, 0.05), ("gate8", "steam/773K/mean_steam_formula_first_1899s", 2590 / 3600, 4.0, 0.05),
      ("gate8", "steam/773K/outlet_below_383K_after_s", 1 / 60, 3.1, 0.05)]),
    ("C05", "With borrowed sand properties the model predicts a measured store", "P", 9, "Failed", "15 to 70 C, water pipe, copper fins", "Why it failed (see C06, C07)",
     [("gate9", "predicted/plain/discharge_h", 1, 6.8, 0.05), ("gate9", "measured/plain/discharge_h", 1, 17.6, 0.05), ("gate14", "end_conditions/plain/all_below_25_h", 1, 9.6, 0.05)]),
    ("C06", "An extra resistance next to the pipe explains the plain-pipe curves; conductivity, heat capacity or heat loss alone do not", "F", 14, "Supported for the plain pipe only", "One experiment, 15 to 70 C", "What the resistance is: contact, loose sand or a misplaced sensor",
     [("gate14", "plain_fits/Rc/rms", 1, 1.6, 0.05), ("gate14", "plain_fits/k/rms", 1, 3.6, 0.05), ("gate14", "plain_fits/rho_c/rms", 1, 3.6, 0.05), ("gate14", "plain_fits/loss/rms", 1, 4.3, 0.05)]),
    ("C07", "Published temperature curves alone cannot give the conductivity: 0.18 to 0.48 W/mK all fit", "F", 14, "Supported", "This experiment and this model", "The conductivity of any sand",
     [("gate14", "profiles/k/low", 1, 0.18, 0.005), ("gate14", "profiles/k/high", 1, 0.48, 0.005)]),
    ("C08", "The plain-pipe fit predicts the held-out finned stores", "P", 14, "Failed", "20 annular and 8 radial fins", "What is missing from the fin model",
     [("gate14", "criteria/P2 held out 20 annular/value", 1, 8.3, 0.05), ("gate14", "criteria/P2 held out 8 radial/value", 1, 6.6, 0.05)]),
    ("C09", "Temperature is the strongest lever: 312 to 1000 C cuts the pipe per kilowatt about 7 times", "D", 10, "Supported; survives Gate 16", "Pipe surface kept above 200 C for 8 h", "That a 1000 C store is practical",
     [("gate10", "levers_600C_8h/start 312 C/m_per_kW", 1, 14.9, 0.05), ("gate10", "levers_600C_8h/start 1000 C/m_per_kW", 1, 2.1, 0.05), ("gate16", "span/none", 1, 2.1, 0.05)]),
    ("C10", "Eight radial fins cut the pipe by about 30 % and raise the usable heat delivered from 58 to 82 %", "D", 10, "Supported in the model; fin model unconfirmed (C05, C08)", "600 C, 0.30 W/mK, 150 mm spacing", "The size of the benefit in a real store",
     [("gate10", "levers_600C_8h/base/m_per_kW", 1, 4.2, 0.05), ("gate10", "levers_600C_8h/fins 8 radial/m_per_kW", 1, 2.8, 0.05), ("gate10", "levers_600C_8h/base/share", 100, 58, 0.5), ("gate10", "levers_600C_8h/fins 8 radial/share", 100, 82, 0.5)]),
    ("C11", "An atmospheric air loop can raise 45.6 kg/h of 5 bar steam for 8 h with about 99 m of finned pipe, once", "D", 11, "Supported in the model; survives Gate 16", "Uniform 600 C start, 0.30 W/mK, 3 m passes", "A prediction of a unit",
     [("gate11", "added_after_first_run/3/L_m", 1, 98.7, 0.05), ("gate11", "added_after_first_run/3/fan_share_mean", 100, 2.4, 0.05), ("gate11", "added_after_first_run/1/L_m", 1, 90, 0.5), ("gate16", "criteria/R2 atmospheric loop/value", 24, 24, 0)]),
    ("C12", "Fan and bypass control holds 5 bar steam through 60 to 130 % demand until the fan reaches its limit", "D", 12, "Supported in simulation; survives Gate 16", "First 7 h of the worked case", "Behaviour of real hardware",
     [("gate12", "criteria/D1 pressure 0-6 h/value/0", 1, 4.91, 0.005), ("gate12", "criteria/D1 pressure 0-6 h/value/1", 1, 5.06, 0.005), ("gate16", "criteria/R4 controller, pipe sized for its sand/value", 24, 24, 0)]),
    ("C13", "Temperature-dependent sand properties move discharge and charge times by only 3 to 5 %", "N", 13, "Exploratory", "Plain pipe, one property curve", "Other property curves; anything measured",
     [("gate13", "discharge/hours_nonlinear/50 %", 1, 4.17, 0.005), ("gate13", "discharge/hours_constant/50 %", 1, 4.34, 0.005)]),
    ("C14", "The planned bench rig could give conductivity within 3.4 % and separate it from the contact", "N", 15, "Supported in simulation", "Joint fit of rod and sand sensors", "Any property: nothing has been measured",
     [("gate15", "criteria/D1 conductivity/value", 1, 3.4, 0.05), ("gate15", "criteria/D4 planned slope method/value", 1, 12, 0.5), ("gate15", "criteria/D5 hottest rod/value", 1, 80, 0.5)]),
    ("C15", "5 % spare pipe is enough margin", "D", 16, "Not supported: 11 of 24 cases", "Unmeasured sand, one discharge", "The odds of failure: the range is not a probability",
     [("gate16", "criteria/R3 five percent more pipe/value", 24, 11, 0.001)]),
    ("C16", "The worked case gives 8 h of steam every day", "D", 17, "Not supported: 7.0 h", "400 mm insulation, hot-air charging at 650 C", "How a real store is charged",
     [("gate17", "criteria/D1 steam hours every day/value", 1, 7.0, 0.05)]),
    ("C17", "The discharge air loop can also charge the store", "D", 17, "Not supported: 608 C at the fan", "Fan in the return leg, up to twice the design flow", "That charging is impossible: heating at the pipe avoids it",
     [("gate17", "criteria/D2 air at the charging fan/value", 1, 608, 0.5), ("gate17", "criteria/D4 steam per electricity/value", 1, 0.64, 0.005)]),
    ("C18", "The bench prediction test would notice a wrong model: every doubled contact and every 30 % error in conductivity in 60 rehearsals", "N", 18, "Supported in simulation; also rejects 12 % of good rigs", "Made-up data with assumed errors", "Any prediction of a real rig: nothing has been measured",
     [("gate18", "confirmation/criteria/E2 finds conductivity +30 %/value", 1, 100, 0.5), ("gate18", "confirmation/criteria/E3 finds a doubled contact/value", 1, 100, 0.5),
      ("gate18", "confirmation/found_pct/none", 1, 12, 0.5)]),
]


def number(file, path):
    x = json.loads((ROOT / "results" / f"{file}.json").read_text())
    for key in path.split("/"):
        x = x[int(key)] if isinstance(x, list) else x[key]
    return x


def page():
    out = ["# Claim registry", "",
           "Written by `make_claims.py`; do not edit by hand. Every number is compared with its result file by `tests/test_claims.py`.", "",
           "**No claim here is a validated prediction of a real store.** The two tests against measurements (C05, C08) failed.", "",
           "| Class | Meaning |", "|---|---|"] + [f"| {k} | {v} |" for k, v in CLASSES.items()] + [""]
    out += ["| ID | Claim | Class | Status | Holds for | Does not show |", "|---|---|---|---|---|---|"]
    out += [f"| {i} | {c} | {k} | {s} | {a} | {n} |" for i, c, k, g, s, a, n, _ in CLAIMS]
    out += ["", "## Where each number comes from", "", "| ID | Gate | Recorded in | Numbers checked |", "|---|---|---|---|"]
    for i, c, k, g, s, a, n, checks in CLAIMS:
        nums = "<br>".join(f"{v:g}: `{f}.json` {p}" for f, p, _, v, _ in checks)
        out.append(f"| {i} | [spec](../gates/GATE{g}_SPEC.md), [result](GATE{g}_RESULT.md) | `{COMMIT[g]}` | {nums} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (ROOT / "docs" / "CLAIMS.md").write_text(page(), encoding="utf-8", newline="\n")
    for i, *_, checks in CLAIMS:
        for f, p, scale, v, tol in checks:
            x = number(f, p) * scale
            print(i, "ok " if abs(x - v) <= tol + 1e-9 else "BAD", v, x)
