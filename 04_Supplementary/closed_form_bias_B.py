# -*- coding: utf-8 -*-
"""Analytic complete-case bias over the grid, for Paper B (Table S8 and Fig 2 overlay).

Bias for group g:      E[Y | recorded] - mu_g = sigma^2 * E[w_g'(Y)] / E[w_g(Y)]
with w_g(Y) = 1 - Lambda(a_g + b_g z),  z = (Y - 3300)/100,  w_g' = -(b_g/100) Lambda(1-Lambda).
Contrast bias = bias_exposed - bias_unexposed.
"""
import csv
import numpy as np
from scipy import integrate, optimize, stats

SD, MU = 600.0, 2500.0
TRUE_EFFECT = 480.1
MISS_EXPOSED = 33 / 182
MISS_UNEXPOSED = 3011 / 7810
GRID = np.round(np.arange(0, 35.01, 2.5), 1)
BS = [0.0, 0.10, 0.20, 0.35]


def lam(a, b, y):
    return 1.0 / (1.0 + np.exp(-(a + b * (y - 3300.0) / 100.0)))


def mean_recorded(a, b, mu):
    return integrate.quad(lambda y: stats.norm.pdf(y, mu, SD) * (1.0 - lam(a, b, y)),
                          mu - 6 * SD, mu + 6 * SD, limit=300)[0]


def mean_dw(a, b, mu):
    return integrate.quad(
        lambda y: stats.norm.pdf(y, mu, SD) * (-(b / 100.0) * lam(a, b, y) * (1.0 - lam(a, b, y))),
        mu - 6 * SD, mu + 6 * SD, limit=300)[0]


def solve_a(mu, b, miss):
    f = lambda a: mean_recorded(a, b, mu) - (1.0 - miss)
    return optimize.brentq(f, -40.0, 40.0, xtol=1e-10)


def group_bias(mu, b, miss):
    a = solve_a(mu, b, miss)
    return SD ** 2 * mean_dw(a, b, mu) / mean_recorded(a, b, mu)


rows = []
for b in BS:
    bias_exp = group_bias(MU + TRUE_EFFECT, 0.0, MISS_EXPOSED)
    for dp in GRID:
        miss_un = MISS_EXPOSED + dp / 100.0
        if miss_un >= 0.98:
            continue
        bias_un = group_bias(MU, b, miss_un)
        cc = TRUE_EFFECT + bias_exp - bias_un
        infl = (cc - TRUE_EFFECT) / cc * 100.0
        rows.append([float(dp), b, round(float(bias_un), 2), round(float(cc), 1), round(float(infl), 2)])

with open("analytic_bias_grid.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["delta_p_pp", "b_per_100g", "bias_unexposed_g", "complete_case_effect_g", "analytic_inflation_pct"])
    w.writerows(rows)

print("saved analytic_bias_grid.csv, rows:", len(rows))
for b in BS:
    sub = [r for r in rows if r[1] == b]
    pts = {r[0]: r[4] for r in sub}
    print(f"  b={b:.2f}  dp=0 -> {pts.get(0.0):6.2f}%   dp=20 -> {pts.get(20.0):6.2f}%   dp=35 -> {pts.get(35.0):6.2f}%")
