# -*- coding: utf-8 -*-
"""
B2 — 完全病例（complete-case）估计的膨胀：Δp → 膨胀率 模拟曲线（v3，向量化）

机制（差异记录 / differential documentation，与手稿叙事一致）
· Y ~ N(mu_x, SD)；真值效应 delta_true 固定（锚点 = 多重插补估计 +480.1 g）；
· P(缺失 | group, Y) = logistic(a_g + b_g·z)，z = (Y − 3300)/100；
· 非暴露组 b_non > 0：体重越大越不易被记录（近足月/健康婴儿记录更少）；
· 暴露组 b_idm = 0：记录与体重无关，且总体记录更完整；
· 每组截距 a_g 数值求解，使该组平均缺失率等于目标值。

锚点（MIMIC-III v1.4 实测）：7,992 条 NICU；IDM 182；缺失 IDM 18.3% / 非 IDM 39.1%
（Δp = 20.8 pp）；完全病例 +702.1 g；插补 +480.1 g → 相对膨胀 31.6%。
"""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

N_TOTAL, N_IDM = 7992, 182
MISS_IDM, MISS_NON = 33/182, 3011/7810
DELTA_P_OBS = (MISS_NON - MISS_IDM) * 100.0
TRUE_EFFECT, CC_EFFECT = 480.1, 702.1
INFL_OBS = (CC_EFFECT - TRUE_EFFECT) / CC_EFFECT * 100.0
SD_BW, MU_NON = 600.0, 2500.0
OUT_TAB, OUT_FIG = 'CC_bias_curve_table.csv', 'Fig5_CC_bias_curve'


def _solve_a_vec(Z, b, target, iters=30):
    """按行求 a，使 mean(logistic(a + b·z)) = target。logistic 均值关于 a 单调递增：
    val<0 说明根在 mid 之上 → lo=mid。"""
    R = Z.shape[0]
    lo = np.full(R, -40.0); hi = np.full(R, 40.0)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        val = (1.0 / (1.0 + np.exp(-(mid[:, None] + b * Z)))).mean(1) - target
        below = val < 0
        lo = np.where(below, mid, lo); hi = np.where(below, hi, mid)
    return 0.5 * (lo + hi)


def _rec_mean(Y, Z, a, b):
    """给定 Y 抽样，按记录概率加权的**条件期望**记录均值（不抽伯努利，消除蒙特卡洛噪声）。"""
    P = 1.0 / (1.0 + np.exp(-(a[:, None] + b * Z)))   # 缺失概率
    W = 1.0 - P                                        # 记录概率
    return (Y * W).sum(1) / W.sum(1)


def sim_many(R, delta_p_pp, b_non, seed=7):
    rng = np.random.default_rng(seed)
    n_non = N_TOTAL - N_IDM
    Yn = rng.normal(MU_NON, SD_BW, size=(R, n_non))
    Yi = rng.normal(MU_NON + TRUE_EFFECT, SD_BW, size=(R, N_IDM))
    zn, zi = (Yn - 3300.0) / 100.0, (Yi - 3300.0) / 100.0
    m_non = float(np.clip(MISS_IDM + delta_p_pp / 100.0, .02, .95))
    a_n = _solve_a_vec(zn, b_non, m_non)
    a_i = _solve_a_vec(zi, 0.0, MISS_IDM)
    mn = _rec_mean(Yn, zn, a_n, b_non)
    mi = _rec_mean(Yi, zi, a_i, 0.0)
    cc = mi - mn
    infl = (cc - TRUE_EFFECT) / cc * 100.0
    return infl[np.isfinite(infl)]


def calibrate_b(target=INFL_OBS, dp=DELTA_P_OBS):
    best, err = None, 1e9
    for b in np.arange(0.10, 3.01, 0.10):
        v = sim_many(120, dp, b, seed=11)
        if len(v) < 20:
            continue
        m = np.median(v)
        if abs(m - target) < err:
            best, err = b, abs(m - target)
    if best is None:
        raise RuntimeError('标定失败：粗网格未找到有限解')
    for b in np.arange(max(0.05, best - .1), best + .101, .02):
        v = sim_many(200, dp, b, seed=11)
        if len(v) < 20:
            continue
        m = np.median(v)
        if abs(m - target) < err:
            best, err = b, abs(m - target)
    return round(float(best), 3), float(err)


def main():
    b, err = calibrate_b()
    print(f'[calibrate] b_non = {b:.3f}   |median − 31.6%| = {err:.2f} pp')

    grid = np.round(np.arange(0, 35.1, 2.5), 1)
    # 家族扫描：b_non = 0（记录只与分组有关、与结局无关）→ 理论应无偏；
    #            b_non > 0（组内按结局选择记录，且两组强度不同）
    family = [0.0] + sorted({0.10, b, 0.35})
    tab = pd.DataFrame({'delta_p_pp': grid})
    tags = {}
    for bb in family:
        med, lo, hi = [], [], []
        for dp in grid:
            v = sim_many(300, float(dp), bb, seed=int(1000 + dp * 10))
            med.append(float(np.median(v)))
            lo.append(float(np.percentile(v, 2.5)))
            hi.append(float(np.percentile(v, 97.5)))
        tag = 'b0' if bb == 0 else ('bfit' if bb == b else ('b010' if abs(bb - 0.10) < 1e-9 else 'b035'))
        tags[bb] = tag
        tab[f'infl_{tag}'] = med
        tab[f'lo_{tag}'] = lo
        tab[f'hi_{tag}'] = hi
    tab.to_csv(OUT_TAB, index=False, encoding='utf-8-sig')
    print(tab[['delta_p_pp', 'infl_b0', 'infl_bfit']].round(2).to_string(index=False))

    obs = float(np.median(sim_many(800, DELTA_P_OBS, b, seed=3)))
    print(f'[obs] Δp = {DELTA_P_OBS:.1f} pp → 模拟 {obs:.1f}%（实测 31.6%）')
    print(f'[validation] b_non = 0 时曲线中位幅度 = {tab.infl_b0.abs().median():.2f}% '
          f'（理论应为 0：仅"组间缺失率差异"本身不产生偏倚）')
    valid = tab[tab.infl_bfit >= 25].delta_p_pp
    if len(valid):
        print(f'[rule] 在标定梯度 b≈{b:.2f}/100 g 下，膨胀 ≥25% 需 Δp ≈ {valid.iloc[0]:.1f} pp')

    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9,
                         'axes.linewidth': .8, 'pdf.fonttype': 42, 'ps.fonttype': 42})
    fig, ax = plt.subplots(figsize=(6.7, 4.4), dpi=300)
    ax.axhline(0, color='#cccccc', lw=.8)
    ax.plot(tab.delta_p_pp, tab.infl_b0, color='#80868b', lw=1.5, ls=':',
            label='No outcome-dependent recording ($b$ = 0): Δp alone causes no bias')
    for bb, c, lab in [(0.10, '#7ba7d7', 'Recording gradient $b$ = 0.10 per 100 g'),
                       (b, '#0b57d0', f'$b$ = {b:.2f} per 100 g (calibrated to MIMIC-III)'),
                       (0.35, '#3f2b96', 'Recording gradient $b$ = 0.35 per 100 g')]:
        t2 = tags[bb]
        ax.plot(tab.delta_p_pp, tab[f'infl_{t2}'], color=c, lw=1.8, label=lab)
        if t2 == 'bfit':
            ax.fill_between(tab.delta_p_pp, tab['lo_bfit'], tab['hi_bfit'],
                            color=c, alpha=.18, lw=0, label='95% simulation interval')
    ax.axhline(25, color='#8a8a8a', ls='--', lw=1.0)
    ax.text(.45, 26.0, '25% inflation', color='#5f6368', fontsize=8)
    ax.plot([DELTA_P_OBS], [INFL_OBS], marker='*', ms=14, color='#c62828', zorder=6,
            label=f'MIMIC-III observed (Δp = {DELTA_P_OBS:.1f} pp; 31.6%)')
    ax.set_xlabel('Difference in birth-weight recording completeness between groups, Δp (percentage points)')
    ax.set_ylabel('Relative inflation of the\ncomplete-case estimate (%)')
    ax.set_xlim(0, 35)
    ax.set_ylim(min(-5, float(tab['lo_bfit'].min())), max(60, float(tab['hi_bfit'].max()) * 1.02))
    ax.legend(frameon=False, fontsize=7.4, loc='upper left', handlelength=1.6)
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT_FIG + '.png', dpi=300); fig.savefig(OUT_FIG + '.pdf')
    print(f'[fig] {OUT_FIG}.png / .pdf')


if __name__ == '__main__':
    main()
