/* 1-D two-phase packed-bed solver (gas + solid), finite volume, backward Euler.
 *
 *   gas   : C_g dTg/dt + G c_g dTg/dz = Hv (Ts - Tg)
 *   solid : C_s dTs/dt = d/dz(k_eff dTs/dz) + Hv (Tg - Ts) - Lv (Ts - Tamb)
 *
 * First-order upwind for the gas, adiabatic solid ends, properties lagged one step.
 * Block-tridiagonal (2x2 blocks) Thomas algorithm.  Written to match
 * bed1d.py::simulate_py line by line; tests compare the two.
 *
 * Parameter vector p[]:
 *  0 N  1 H[m]  2 D[m]  3 eps  4 dp[m]  5 rho_p  6 cp_mult  7 k_eff  8 h_mult
 *  9 U_w  10 t_w[m]  11 dt[s]  12 Tamb[K]  13 T0[K]  14 const_flag
 *  15 cpg_const  16 cps_const  17 h_fixed  18 rho_g_const  19 kg_const  20 mu_const
 * cf[18]: polynomial coefficients (cp 0..5, k 0..5, mu 0..5) in x=(T-Tmid)/Tscale
 * tg[2]: Tmid, Tscale
 */
#include <math.h>
#include <stdlib.h>

#define RHO_ST 7850.0
#define C_ST 500.0
#define R_AIR 287.058
#define P_ATM 101325.0

static double poly5(const double *c, double x) {
    double r = c[5];
    for (int i = 4; i >= 0; --i) r = r * x + c[i];
    return r;
}

static double cp_alumina(double T) { /* J/kgK, linear interpolation, end slopes extrapolated */
    const double T0 = 298.0, T1 = 500.0, T2 = 800.0, c0 = 775.0, c1 = 940.0, c2 = 1090.0;
    if (T <= T1) return c0 + (c1 - c0) * (T - T0) / (T1 - T0);
    return c1 + (c2 - c1) * (T - T1) / (T2 - T1);
}

/* returns 0 on success.  Tin[nsteps], G[nsteps] are values at the END of each step.
 * out has layout [nsteps][nprobe][2]: (Tg, Ts) at probe cells after each step.
 * diag[0..3]: enthalpy in, out (gas, J/m2 of cross-section), stored change (J/m2), loss (J/m2) */
int bed1d_run(const double *p, const double *cf, const double *tg, int nsteps,
              const double *Tin, const double *G, int nprobe, const int *probe,
              double *out, double *diag, double *Tg_final, double *Ts_final) {
    const int N = (int)p[0];
    const double H = p[1], D = p[2], eps = p[3], dp = p[4], rho_p = p[5];
    const double cpm = p[6], keff = p[7], hm = p[8], Uw = p[9], tw = p[10];
    const double dt = p[11], Tamb = p[12], T0 = p[13];
    const int cflag = (int)p[14];
    const int order = (int)p[21];
    const double dz = H / N, as = 6.0 * (1.0 - eps) / dp;
    const double Lv = Uw * 4.0 / D;
    const double Cst = RHO_ST * C_ST * 4.0 * tw / D; /* steel wall lumped, J/m3K of bed */
    double *Tg = malloc(sizeof(double) * N), *Ts = malloc(sizeof(double) * N);
    double *Bb = malloc(sizeof(double) * 4 * N), *Rr = malloc(sizeof(double) * 2 * N);
    double *Gm = malloc(sizeof(double) * 4 * N); /* modified C blocks */
    double *Hh = malloc(sizeof(double) * 2 * N);
    double *Tgp = malloc(sizeof(double) * N), *Tsp = malloc(sizeof(double) * N); /* previous step (BDF2) */
    double *Tgx = malloc(sizeof(double) * N);                                   /* extrapolated gas state */
    if (!Tg || !Ts || !Bb || !Rr || !Gm || !Hh || !Tgp || !Tsp || !Tgx) return 1;
    for (int i = 0; i < N; ++i) { Tg[i] = T0; Ts[i] = T0; Tgp[i] = T0; Tsp[i] = T0; }
    double Ein = 0, Eout = 0, Estore0 = 0, Eloss = 0;
    /* stored energy is tracked incrementally (an absolute reference is meaningless with variable cp) */
    for (int n = 0; n < nsteps; ++n) {
        const double Tn = Tin[n], g = G[n];
        double Estep_store = 0.0;
        const int bdf2 = (order >= 2 && n >= 1);
        const double a1 = bdf2 ? 1.5 : 1.0;
        if (order == 2) for (int i = 0; i < N; ++i) Tgx[i] = bdf2 ? 2.0 * Tg[i] - Tgp[i] : Tg[i];
        /* assemble */
        for (int i = 0; i < N; ++i) {
            double Tf = 0.5 * (Tg[i] + Ts[i]);
            double cpg, kg, mu, rhog, cps;
            if (cflag) { cpg = p[15]; kg = p[19]; mu = p[20]; rhog = p[18]; cps = p[16]; }
            else {
                double xg = (Tg[i] - tg[0]) / tg[1], xf = (Tf - tg[0]) / tg[1];
                cpg = poly5(cf, xg);
                kg = poly5(cf + 6, xf);
                mu = poly5(cf + 12, xf);
                rhog = P_ATM / (R_AIR * Tg[i]);
                cps = cp_alumina(Ts[i]) * cpm;
            }
            double Hv;
            if (p[17] > 0.0) Hv = p[17];
            else {
                double Re = g * dp / mu, Pr = cpg * mu / kg;
                double Nu = 2.0 + 1.1 * cbrt(Pr) * pow(Re, 0.6);
                Hv = hm * Nu * kg / dp * as;
            }
            double Cg = eps * rhog * cpg;
            double Cs = (1.0 - eps) * rho_p * cps + Cst;
            double a_up = g * cpg / dz;      /* advection coefficient */
            double kd = keff / (dz * dz);
            Hh[2 * i] = Cg; Hh[2 * i + 1] = Cs; /* remember capacities for energy accounting */
            /* block B (row-major 2x2) */
            Bb[4 * i + 0] = a1 * Cg / dt + a_up + Hv;
            Bb[4 * i + 1] = -Hv;
            Bb[4 * i + 2] = -Hv;
            double nb = (i == 0 || i == N - 1) ? 1.0 : 2.0;
            Bb[4 * i + 3] = a1 * Cs / dt + nb * kd + Hv + Lv;
            if (bdf2) {
                Rr[2 * i + 0] = Cg / dt * (2.0 * Tg[i] - 0.5 * Tgp[i]) + ((i == 0) ? a_up * Tn : 0.0);
                Rr[2 * i + 1] = Cs / dt * (2.0 * Ts[i] - 0.5 * Tsp[i]) + Lv * Tamb;
            } else {
                Rr[2 * i + 0] = Cg / dt * Tg[i] + ((i == 0) ? a_up * Tn : 0.0);
                Rr[2 * i + 1] = Cs / dt * Ts[i] + Lv * Tamb;
            }
            if (order == 2) { /* Fromm deferred correction on faces i+1/2 and i-1/2, interior faces only */
                double dR = (i >= 1 && i <= N - 2) ? 0.25 * (Tgx[i + 1] - Tgx[i - 1]) : 0.0;
                double dL = (i >= 2) ? 0.25 * (Tgx[i] - Tgx[i - 2]) : 0.0;
                Rr[2 * i + 0] -= a_up * (dR - dL);
            }
            /* store a_up and kd for lower/upper blocks via Gm (reused): */
            Gm[4 * i + 0] = a_up; Gm[4 * i + 1] = kd; Gm[4 * i + 2] = 0; Gm[4 * i + 3] = 0;
        }
        if (order == 3) {
            /* Gate 3b: implicit linear-upwind gas + BDF2, banded LU (kl=4, ku=2), no pivoting */
            const int n2 = 2 * N;
            double *ab = calloc((size_t)n2 * 7, sizeof(double));
            double *rh = malloc(sizeof(double) * n2);
            if (!ab || !rh) return 1;
#define AB(r, c) ab[(size_t)(r) * 7 + ((c) - (r) + 4)]
            for (int i = 0; i < N; ++i) {
                double a = Gm[4 * i + 0], kd = Gm[4 * i + 1], Hv = -Bb[4 * i + 1];
                double dg = Bb[4 * i + 0] + ((i >= 1) ? 0.5 * a : 0.0);
                AB(2 * i, 2 * i) = dg;
                AB(2 * i, 2 * i + 1) = -Hv;
                if (i == 1) AB(2 * i, 2 * i - 2) = -1.5 * a;
                if (i >= 2) { AB(2 * i, 2 * i - 2) = -2.0 * a; AB(2 * i, 2 * i - 4) = 0.5 * a; }
                AB(2 * i + 1, 2 * i + 1) = Bb[4 * i + 3];
                AB(2 * i + 1, 2 * i) = -Hv;
                if (i > 0) AB(2 * i + 1, 2 * i - 1) = -kd;
                if (i < N - 1) AB(2 * i + 1, 2 * i + 3) = -kd;
                rh[2 * i] = Rr[2 * i]; rh[2 * i + 1] = Rr[2 * i + 1];
            }
            for (int k = 0; k < n2; ++k) {
                double piv = AB(k, k);
                for (int r = k + 1; r <= k + 4 && r < n2; ++r) {
                    double f = AB(r, k) / piv;
                    if (f == 0.0) continue;
                    for (int c = k; c <= k + 2 && c < n2; ++c) AB(r, c) -= f * AB(k, c);
                    rh[r] -= f * rh[k];
                }
            }
            for (int r = n2 - 1; r >= 0; --r) {
                double v = rh[r];
                for (int c = r + 1; c <= r + 2 && c < n2; ++c) v -= AB(r, c) * rh[c];
                rh[r] = v / AB(r, r);
            }
#undef AB
            for (int i = 0; i < N; ++i) {
                double xg = rh[2 * i], xs = rh[2 * i + 1];
                Tgp[i] = Tg[i]; Tsp[i] = Ts[i];
                Estep_store += Hh[2 * i] * (xg - Tg[i]) * dz + Hh[2 * i + 1] * (xs - Ts[i]) * dz;
                Eloss += Lv * (xs - Tamb) * dz * dt;
                Tg[i] = xg; Ts[i] = xs;
            }
            free(ab); free(rh);
        } else {
        /* forward elimination. Lower block A_i = diag(-a_up_i, -kd), upper C_i = diag(0,-kd) */
        /* work arrays: modified B (in place) and modified rhs */
        for (int i = 1; i < N; ++i) {
            /* factor = A_i * inv(B_{i-1}) */
            double b00 = Bb[4 * (i - 1) + 0], b01 = Bb[4 * (i - 1) + 1];
            double b10 = Bb[4 * (i - 1) + 2], b11 = Bb[4 * (i - 1) + 3];
            double det = b00 * b11 - b01 * b10;
            double i00 = b11 / det, i01 = -b01 / det, i10 = -b10 / det, i11 = b00 / det;
            double a0 = -Gm[4 * i + 0], a1 = -Gm[4 * i + 1]; /* A_i diag */
            double f00 = a0 * i00, f01 = a0 * i01, f10 = a1 * i10, f11 = a1 * i11;
            /* B_i -= f * C_{i-1}, C_{i-1} = diag(0, -kd_{i-1}) */
            double ckd = -Gm[4 * (i - 1) + 1];
            /* C_{i-1} = diag(0, ckd): only the second column of B_i changes */
            Bb[4 * i + 1] -= f01 * ckd;
            Bb[4 * i + 3] -= f11 * ckd;
            Rr[2 * i + 0] -= f00 * Rr[2 * (i - 1) + 0] + f01 * Rr[2 * (i - 1) + 1];
            Rr[2 * i + 1] -= f10 * Rr[2 * (i - 1) + 0] + f11 * Rr[2 * (i - 1) + 1];
        }
        /* back substitution */
        for (int i = N - 1; i >= 0; --i) {
            double r0 = Rr[2 * i + 0], r1 = Rr[2 * i + 1];
            if (i < N - 1) { /* subtract C_i x_{i+1}, C_i = diag(0,-kd_i) */
                r1 -= (-Gm[4 * i + 1]) * Ts[i + 1];
            }
            double b00 = Bb[4 * i + 0], b01 = Bb[4 * i + 1], b10 = Bb[4 * i + 2], b11 = Bb[4 * i + 3];
            double det = b00 * b11 - b01 * b10;
            double xg = (b11 * r0 - b01 * r1) / det;
            double xs = (-b10 * r0 + b00 * r1) / det;
            /* energy accounting uses old values still in Tg/Ts of cell i: */
            Tgp[i] = Tg[i]; Tsp[i] = Ts[i];
            Estep_store += Hh[2 * i] * (xg - Tg[i]) * dz + Hh[2 * i + 1] * (xs - Ts[i]) * dz;
            Eloss += Lv * (xs - Tamb) * dz * dt;
            Tg[i] = xg; Ts[i] = xs;
        }
        }
        /* enthalpy flows through the gas (use cp at inlet / outlet temperature) */
        double cin, cout;
        if (cflag) { cin = cout = p[15]; }
        else {
            cin = poly5(cf, (Tn - tg[0]) / tg[1]);
            cout = poly5(cf, (Tg[N - 1] - tg[0]) / tg[1]);
        }
        Ein += g * cin * (Tn - T0) * dt;
        Eout += g * cout * (Tg[N - 1] - T0) * dt;
        Estore0 += Estep_store;
        for (int k = 0; k < nprobe; ++k) {
            out[(size_t)n * nprobe * 2 + 2 * k + 0] = Tg[probe[k]];
            out[(size_t)n * nprobe * 2 + 2 * k + 1] = Ts[probe[k]];
        }
    }
    diag[0] = Ein; diag[1] = Eout; diag[2] = Estore0; diag[3] = Eloss;
    for (int i = 0; i < N; ++i) { Tg_final[i] = Tg[i]; Ts_final[i] = Ts[i]; }
    free(Tg); free(Ts); free(Bb); free(Rr); free(Gm); free(Hh); free(Tgp); free(Tsp); free(Tgx);
    return 0;
}
