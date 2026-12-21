# -*- coding: utf-8 -*-
"""Generalized recording-bias identity for Paper B (robust version).
Universal (any outcome distribution):  E[Y | recorded] = mu + E[(Y-mu) w(Y)] / E[w(Y)]
  -> bias_g = E[(Y-mu) w] / E[w]          (exact for normal, skewed, any w)
Normal Stein form (paper eq. 1):        bias = sigma^2 E[w'] / E[w]
  -> equals bias_g only when Y is normal with variance sigma^2
Binary outcome: exact enumeration, bias = p(1-p)[w(1)-w(0)] / [(1-p)w(0)+p w(1)]
Question: does the paper's core claim survive generalization?
  (i) gap alone -> no bias;  (ii) sign(bias) = sign(within-group recording gradient)
"""
import numpy as np
from scipy import stats, optimize
rng = np.random.default_rng(20261221)
trap = np.trapezoid if hasattr(np, "trapezoid") else np.trapz

def lam(a, b, y):
    return 1.0 / (1.0 + np.exp(-(a + b * (y - 3300.0) / 100.0)))

def solve_a(f, y, b, miss):
    return optimize.brentq(lambda a: trap(f * (1 - lam(a, b, y)), y) - (1 - miss),
                           -60.0, 60.0, xtol=1e-11)

def run(dist, mu, sd, b, miss, n_mc=300000):
    y = np.linspace(mu - 10 * sd, mu + 10 * sd, 30001)
    f = dist.pdf(y)
    a = solve_a(f, y, b, miss)
    w = 1.0 - lam(a, b, y)
    wp = -(b / 100.0) * lam(a, b, y) * (1 - lam(a, b, y))
    E_w = trap(f * w, y)
    bias_general = trap((y - mu) * f * w, y) / E_w        # exact, any distribution
    bias_normal = sd ** 2 * trap(f * wp, y) / E_w         # paper's normal form
    Ys = dist.rvs(size=n_mc, random_state=rng)
    ws = 1.0 - lam(a, b, Ys)
    keep = rng.random(n_mc) < ws
    bias_mc = Ys[keep].mean() - mu
    return bias_general, bias_normal, bias_mc, E_w

mu, sd, miss = 2500.0, 600.0, 3011 / 7810
g_scale = sd / 5.0
cases = [
    ("Normal",              stats.norm(loc=mu, scale=sd)),
    ("Gamma shape25 s=0.40", stats.gamma(a=25.0, scale=sd / 5.0, loc=mu - 25.0 * sd / 5.0)),
    ("Gamma shape9  s=0.67", stats.gamma(a=9.0,  scale=sd / 3.0, loc=mu - 9.0 * sd / 3.0)),
    ("Gamma shape4  s=1.00", stats.gamma(a=4.0,  scale=sd / 2.0, loc=mu - 4.0 * sd / 2.0)),
]

print("=" * 100)
print("PART 1 - BIAS UNDER SKEWED CONTINUOUS OUTCOMES (unexposed group, miss=%.1f%%)" % (miss * 100))
print("=" * 100)
for b in [0.0, 0.10, 0.20, 0.35]:
    print("\n--- within-group gradient b = %.2f per 100 g ---" % b)
    print("  %-24s %6s %11s %11s %11s %10s" %
          ("distribution", "skew", "bias_general", "bias_normal", "bias_MC", "normal err"))
    for name, dist in cases:
        sk = stats.skew(dist.rvs(size=30000, random_state=rng))
        bg, bn, bm, ew = run(dist, mu, sd, b, miss)
        err = bn - bg
        print("  %-24s %6.2f %11.2f %11.2f %11.2f %10.2f" % (name, sk, bg, bn, bm, err))
    print("  bias_general = E[(Y-mu)w]/E[w] (exact); bias_normal = sigma^2 E[w']/E[w] (paper eq.1)")

print("\n" + "=" * 100)
print("PART 2 - GAP ALONE -> NO BIAS, UNDER SKEW")
print("=" * 100)
for miss_test in [0.20, 0.40]:
    print("\n  recording gap fixed, within-group gradient b=0:")
    for name, dist in cases:
        bg, bn, bm, ew = run(dist, mu, sd, 0.0, miss_test)
        print("    %-24s miss=%.0f%% bias_general=%+.4f g  bias_MC=%+.2f g" % (name, miss_test * 100, bg, bm))
    print("    -> at ANY gap, if recording is independent of outcome within group, bias is ~0")

print("\n" + "=" * 100)
print("PART 3 - BINARY OUTCOME (exact closed form)")
print("=" * 100)
def binary(p, w0, w1):
    E_w = (1 - p) * w0 + p * w1
    return p * (1 - p) * (w1 - w0) / E_w, E_w
for p in [0.20, 0.50]:
    print("\n  p = %.2f" % p)
    for label, w0, w1 in [
        ("gap 20pp, NO outcome dep (w0=w1=.60)", 0.60, 0.60),
        ("gap 20pp, w0=.50 w1=.70", 0.50, 0.70),
        ("gap 0pp  (w0=w1=.60)", 0.60, 0.60),
        ("gap 2pp,  w0=.59 w1=.61", 0.59, 0.61),
        ("gap 2pp,  NO outcome dep (w0=w1=.60)", 0.60, 0.60),
    ]:
        bias, ew = binary(p, w0, w1)
        print("    %-42s recorded=%.3f  bias=%+.2f pp" % (label, ew, bias * 100))
print("\n  direction rule:")
for w0, w1 in [(0.50, 0.70), (0.70, 0.50), (0.60, 0.60)]:
    bias, _ = binary(0.20, w0, w1)
    print("    w(1)-w(0)=%+.2f -> bias=%+.2f pp (sign=%+.0f)" % (w1 - w0, bias * 100, np.sign(bias)))
print("=" * 100)
