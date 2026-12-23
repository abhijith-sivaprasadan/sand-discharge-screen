"""Gate 1: evaluate the pre-registered criteria in gates/GATE1_SPEC.md. Writes results/gate1.json and a figure."""
import sys, json
sys.path.insert(0, 'src')
import numpy as np
from dataclasses import replace
from sdscreen.martell import Bench, three_phases
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

MEAS = dict(charge=173.46, hold=151.09, discharge=189.98)
TOL = dict(charge=0.05, hold=0.05, discharge=0.10)
rng = np.random.default_rng(1)
U = lambda lo, hi: rng.uniform(lo, hi)
nom = three_phases(Bench())
draws = []
for _ in range(400):
    b = replace(Bench(), t_st=U(0, .003), k_ins=U(.03, .05), k_s=U(.15, .35), rho_s=U(1400, 1600),
                cp_s=U(750, 900), h_gap=U(5, 20), Nu=U(3.5, 6), h_out=U(3, 10))
    r = three_phases(b)
    draws.append([r['charge'], r['hold'], r['discharge'], r['E_air_kWh']])
D = np.array(draws)
res = {}
for i, k in enumerate(('charge', 'hold', 'discharge')):
    lo, hi = D[:, i].min(), D[:, i].max()
    res[k] = dict(measured=MEAS[k], nominal=round(float(nom[k]), 2), ens_min=round(float(lo), 2),
                  ens_max=round(float(hi), 2), in_band=bool(lo <= MEAS[k] <= hi),
                  nominal_rel_err=round(float((nom[k] - MEAS[k]) / MEAS[k]), 4),
                  nominal_within_tol=bool(abs(nom[k] - MEAS[k]) / MEAS[k] <= TOL[k]))
res['E_air_kWh_nominal'] = round(float(nom['E_air_kWh']), 3)
res['E_air_kWh_band'] = [round(float(D[:, 3].min()), 3), round(float(D[:, 3].max()), 3)]
res['paper_E_air_kWh_surface_flow_CFD'] = 0.27
res['closure'] = float(nom['closure'])
res['GATE1_A_all_in_band'] = all(res[k]['in_band'] for k in MEAS)
res['GATE1_B_nominal_within_tol'] = all(res[k]['nominal_within_tol'] for k in MEAS)
res['GATE1_PASS'] = bool(res['GATE1_A_all_in_band'] and res['GATE1_B_nominal_within_tol'])
json.dump(res, open('results/gate1.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
fig, ax = plt.subplots(figsize=(6, 3.6))
for j, k in enumerate(MEAS):
    ax.plot([j, j], [res[k]['ens_min'], res[k]['ens_max']], lw=8, color='#9db4c0', solid_capstyle='butt', label='model band' if j == 0 else None)
    ax.plot(j, res[k]['nominal'], 'o', color='#1f4e79', label='model nominal' if j == 0 else None)
    ax.plot(j, MEAS[k], 'x', color='#c0392b', ms=10, mew=2, label='measured (Martell Table 4)' if j == 0 else None)
ax.set_xticks(range(3)); ax.set_xticklabels(list(MEAS)); ax.set_ylabel('mean bed temperature [C]')
ax.set_title('Gate 1: end-of-phase mean bed temperature'); ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig('results/gate1.png', dpi=150)
