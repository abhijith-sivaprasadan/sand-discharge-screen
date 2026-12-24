"""Writes data/nagentra2026.json: values transcribed from Nagentra (Lund, June 2026), Tables 3.2, 3.5, 3.6, 4.3, 4.4, 5.3 and Figures 5.2, 5.5."""
import json
from pathlib import Path

Re = [1407] * 3 + [2814] * 3 + [4221] * 3 + [5629] * 3
u = [.2, .15, .12, .4, .3, .24, .6, .45, .36, .8, .6, .48]
d = [12, 16, 20] * 4
two = dict(Nu=[24.6, 27.8, 29.1, 35.1, 39.3, 45.0, 41.9, 49.2, 56.3, 48.7, 57.4, 66.5],
           Q=[6885, 8299, 9499, 11488, 13713, 16212, 14872, 18185, 21384, 18136, 22126, 26165],
           dp=[334, 156, 86, 821, 388, 225, 1394, 677, 399, 2046, 1017, 604],
           Tout=[522.5, 506.1, 492.4, 492.3, 476.9, 468.6, 472.8, 461.9, 454.2, 460.1, 450.2, 443.9])
three = dict(Nu=[24.8, 27.8, 29.7, 35.4, 41.2, 47.0, 41.7, 50.1, 56.7, 45.8, 58.3, 64.9],
             Q=[8196, 10299, 12019, 14432, 17965, 21498, 19050, 23999, 28358, 23138, 29447, 34779],
             dp=[494, 235, 129, 1220, 593, 340, 2050, 1026, 593, 2985, 1527, 892],
             Tout=[551.6, 539.8, 527.0, 526.2, 514.3, 506.3, 505.0, 465.8, 487.17, 489.9, 483.49, 475.49])
oil = [dict(layers=n, Re=Re[i], u=u[i], d_mm=d[i], excluded=(n == 3 and Re[i] == 4221 and d[i] == 16),
            **{k: v[i] for k, v in t.items()}) for n, t in ((2, two), (3, three)) for i in range(12)]
air = [dict(layers=n, p_bar=p, h=h, Q=Q, Tout=T, dp=dp, mdot=m, steam_kg_h=s) for n, p, h, Q, T, dp, m, s in (
    (2, 1, 55.7, 1665, 769.5, 245, .0035, 2.3), (2, 20, 530.4, 30341, 726.6, 6661, .07, 42.1),
    (3, 1, 56.04, 1677, 772.8, 369, .00352, 2.33), (3, 20, 545, 32834, 759.2, 10253, .071, 45.6))]
out = dict(
    source="T. Nagentra Ramachandran, Numerical Study of Charging and Discharging in a Sand Battery, MSc thesis, Lund University, June 2026, ISRN LUTMDN/TMHP-26/5689-SE (CFD, Ansys Fluent 2022)",
    oil_props=dict(rho=1032, cp=1662, mu=0.00176, k=0.1323), oil_Tin=333.15, oil_Twall=585.0,
    air_props=dict(rho_1bar=1.184, cp=1007, mu=1.849e-5, k=0.02551), air_Tin=300.0, air_Twall=773.15, air_u=9.7,
    sand=dict(rho=1700, cp=1300, k=0.15, mass=208.46, T0=585.0), oil_fixed_wall=oil, air_fixed_wall=air,
    transient=dict(t_end=1899, sand_mean_end=dict(oil=570.0, air=569.0), oil_u=0.24, air_mdot=0.071,
                   t=[100, 200, 400, 600, 800, 1000, 1200, 1600, 1890],
                   Tout_air=[365.0, 350.1, 339.9, 333.7, 330.4, 328.4, 327.0, 324.0, 323.5],
                   Tout_oil=[361.5, 354.3, 349.3, 347.0, 345.6, 344.7, 344.2, 343.2, 342.8]))
Path(__file__).with_name("nagentra2026.json").write_text(json.dumps(out, indent=1) + "\n")
