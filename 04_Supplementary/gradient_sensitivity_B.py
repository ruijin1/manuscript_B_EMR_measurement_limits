# -*- coding: utf-8 -*-
"""Sensitivity of the complete-case inflation to the exposed-group recording gradient.

The parent simulation fixes b_idm = 0 (recording in the exposed group carries no
outcome dependence). That is an assumption. Here both groups are allowed a
gradient, and the inflation at the observed recording gap is computed on a grid,
so the reader can see how much the conclusion depends on the assumption.
"""
import numpy as np
import csv

N_TOTAL, N_IDM = 7992, 182
MISS_IDM, MISS_NON = 33 / 182, 3011 / 7810
DELTA_P = (MISS_NON - MISS_IDM) * 100.0
TRUE_EFFECT = 480.1
SD, MU = 600.0, 2500.0
R = 400


def solve_a(Z, b, target, iters=40):
    lo, hi = np.full(Z.shape[0], -40.0), np.full(Z.shape[0], 40.0)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        val = (1.0 / (1.0 + np.exp(-(mid[:, None] + b * Z)))).mean(1) - target
        below = val < 0
        lo = np.where(below, mid, lo)
        hi = np.where(below, hi, mid)
    return 0.5 * (lo + hi)


def rec_mean(Y, Z, a, b):
    P = 1.0 / (1.0 + np.exp(-(a[:, None] + b * Z)))
    W = 1.0 - P
    return (Y * W).sum(1) / W.sum(1)


def infl(b_non, b_idm, seed=21):
    rng = np.random.default_rng(seed)
    n_non = N_TOTAL - N_IDM
    Yn = rng.normal(MU, SD, size=(R, n_non))
    Yi = rng.normal(MU + TRUE_EFFECT, SD, size=(R, N_IDM))
    zn, zi = (Yn - 3300.0) / 100.0, (Yi - 3300.0) / 100.0
    a_n = solve_a(zn, b_non, MISS_NON)
    a_i = solve_a(zi, b_idm, MISS_IDM)
    cc = rec_mean(Yi, zi, a_i, b_idm) - rec_mean(Yn, zn, a_n, b_non)
    return (cc - TRUE_EFFECT) / cc * 100.0


rows = []
for b_idm in [0.0, -0.15, -0.30, 0.15]:
    v = infl(0.20, b_idm)
    rows.append([b_idm, float(np.median(v)), float(np.percentile(v, 2.5)),
                 float(np.percentile(v, 97.5)), float((v > 0).mean() * 100)])

out = "gradient_sensitivity.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["delta_p_pp", "b_exposed", "median_inflation_pct", "lo95", "hi95", "pct_replicates_positive"])
    for r in rows:
        w.writerow([round(DELTA_P, 2)] + [round(x, 2) for x in r])

print(f"observed gap {DELTA_P:.2f} pp; true effect {TRUE_EFFECT} g; b_non fixed at 0.20")
for r in rows:
    print(f"  b_idm = {r[0]:+.2f}  median {r[1]:6.2f}%  (95% sim {r[2]:6.2f} to {r[3]:6.2f})  "
          f"{r[4]:.0f}% of replicates positive")
print("saved", out)
