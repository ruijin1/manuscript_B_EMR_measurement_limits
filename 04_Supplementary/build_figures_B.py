"""Figures for Paper B (measurement-limits paper).

Artwork specification: minimum text 8.4 pt, figure width 17 cm or less,
600 dpi, PDF (vector) alongside PNG. Regenerate with FIGB set to the output
directory; the data files the script reads sit in this same folder.
"""
import os
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

OUT = os.environ["FIGB"]
TAB = os.environ.get("CCTAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "Supplementary_simulation_grid_B.csv"))
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.40,
    "axes.linewidth": 0.8, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.spines.top": False, "axes.spines.right": False,
})
NAVY = "#1f4e79"; ORANGE = "#b06c1e"; GREY = "#6b7280"; DGREY = "#20262e"; TEAL = "#2f7d7d"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=600, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def fig1():
    fig = plt.figure(figsize=(6.10, 4.77))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

    def band(y, h, colour, light, tag, head, q, r, m):
        ax.add_patch(FancyBboxPatch((2, y), 96, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                    fc=light, ec=colour, lw=1.0))
        ax.add_patch(plt.Rectangle((2.6, y + 1.2), 1.1, h - 2.4, color=colour, lw=0))
        ax.text(6.0, y + h - 3.4, tag, fontsize=8.40, color=colour, weight="bold")
        ax.text(6.0, y + h - 7.8, head, fontsize=8.60, color=DGREY, weight="bold")
        for i, (k, v) in enumerate([("Queried", q), ("Returned", r), ("Interpretation", m)]):
            yy = y + h - 12.4 - i * 4.2
            ax.text(6.0, yy, k, fontsize=8.40, color=colour, weight="bold")
            ax.text(22.5, yy, v, fontsize=8.40, color="#3f4650")

    band(68, 29, NAVY, "#eef3fa", "LAYER 1  -  DIAGNOSIS CODE",
         "Is the construct present in the coded diagnosis fields?",
         "ICD-9 642.x on the neonatal record; administrative admission text",
         "0 of 7,992 NICU admissions; 44 occurrences in the whole database, none neonatal",
         "The exposure is invisible to the code layer, not rare in the population")

    band(36, 29, ORANGE, "#fbf6ee", "LAYER 2  -  CLINICAL TEXT",
         "Is the construct present in the narrative record?",
         "Regular-expression search for maternal hypertensive terms across all note text",
         "542 of 7,992 admissions (6.8%); 506 of these also have a birth weight",
         "The construct is recoverable, but only through a layer that has no denominator")

    band(4, 29, TEAL, "#eef7f7", "LAYER 3  -  MOTHER-INFANT LINKAGE",
         "Can exposure and outcome be attached to the same pregnancy?",
         "A structured maternal diagnosis on a record linked to the infant",
         "No linkage exists in this database; 0 admissions reachable this way",
         "No linkage, so the text layer cannot be validated")

    ax.text(50, 1.0, "The same construct, three layers: 0% by code, 6.8% by text, unobtainable by linkage; "
                     "19.5% in a structured registry", fontsize=8.40, ha="center", color="#3f4650")
    save(fig, "Fig1_Measurement_layers")


def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(6.60, 2.85),
                             gridspec_kw={"width_ratios": [1.0, 1.05]})
    ax = axes[0]
    rows = [("Complete case\n(unadjusted)", 702.1, 541.3, 862.8, "#b8433c"),
            ("Adjusted\n(GA, sex, year)", 491.0, 371.8, 610.1, GREY),
            ("Multiple imputation\n(M = 20)", 480.1, 324.3, 636.0, NAVY),
            ("Inverse probability\nweighting", 500.0, 338.2, 661.8, NAVY)]
    y = np.arange(len(rows))[::-1]
    for yi, (lab, e, l, h, c) in zip(y, rows):
        ax.plot([l, h], [yi, yi], color=c, lw=1.6)
        ax.plot(e, yi, "o", ms=6.5, color=c)
        ax.text(e, yi + 0.24, f"{e:.1f}", ha="center", fontsize=8.40, color=c)
    ax.axvline(480.1, color=NAVY, ls=":", lw=1.0)
    ax.annotate("", xy=(702.1, 3.42), xytext=(480.1, 3.42),
                arrowprops=dict(arrowstyle="<->", color="#b8433c", lw=1.0))
    ax.text(591, 3.58, "+222 g (31.6%)", ha="center", fontsize=8.40, color="#b8433c")
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=8.40)
    ax.set_xlabel("Effect on birth weight (g)", fontsize=8.40)
    ax.set_xlim(250, 930); ax.set_ylim(-0.6, 3.85)
    ax.set_xticks([300, 400, 500, 600, 700, 800, 900])
    ax.tick_params(labelsize=8.40, pad=3)

    ax = axes[1]
    with open(TAB, newline="", encoding="utf-8-sig") as f:
        tab = list(csv.DictReader(f))
    g = lambda k: np.array([float(r[k]) for r in tab])
    dp = g("delta_p_pp")
    ax.axhline(0, color="#c9ced6", lw=0.8)
    ax.plot(dp, g("infl_b0"), color="#80868b", lw=1.4, ls=":",
            label="no outcome-dependent recording")
    ax.fill_between(dp, g("lo_bfit"), g("hi_bfit"), color=NAVY, alpha=0.15, lw=0)
    ax.plot(dp, g("infl_bfit"), color=NAVY, lw=1.6, label="calibrated gradient")
    ax.plot(dp, g("infl_b010"), color="#7ba7d7", lw=1.1, ls="--")
    ax.plot(dp, g("infl_b035"), color="#3f2b96", lw=1.1, ls="-.")
    ax.axhline(25, color="#8a8a8a", ls="--", lw=0.9)
    ax.text(0.6, 26.2, "25% inflation", fontsize=8.40, color=GREY)
    ax.plot([20.4], [31.6], marker="*", ms=13, color="#b8433c", zorder=6,
            label="MIMIC-III observed")
    with open(os.environ.get("ANATAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "Supplementary_table_S8_analytic_bias.csv")), newline="",
              encoding="utf-8-sig") as f:
        ana = list(csv.DictReader(f))
    first = True
    for bb in (0.0, 0.10, 0.20, 0.35):
        pts = sorted([(float(r["delta_p_pp"]), float(r["analytic_inflation_pct"]))
                      for r in ana if abs(float(r["b_per_100g"]) - bb) < 1e-9])
        if not pts:
            continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#20262e", lw=0.9, ls=(0, (5, 3)),
                zorder=7, label="closed-form approximation" if first else None)
        first = False
    ax.set_xlabel("Recording gap between groups (pp)", fontsize=8.40)
    ax.set_ylabel("Complete-case inflation (%)", fontsize=8.40)
    ax.set_xlim(0, 35); ax.set_ylim(-5, 55)
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.legend(frameon=False, fontsize=8.40, loc="upper left", handlelength=1.5)
    ax.tick_params(labelsize=8.40)
    fig.tight_layout()
    save(fig, "Fig2_Complete_case_inflation")


def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(6.60, 2.76))

    ax = axes[0]
    labs = ["all NICU", "preterm", "BW < 1,500 g", "CHNN"]
    vals = [0.176, 0.40, 0.69, 19.53]
    cols = [GREY, GREY, GREY, NAVY]
    x = np.arange(len(labs))
    ax.bar(x, vals, color=cols, width=0.62)
    for xi, v in zip(x, vals):
        ax.text(xi, v + 0.55, f"{v:.2f}%", ha="center", fontsize=8.40, color=DGREY)
    ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=8.40)
    ax.set_yscale("symlog", linthresh=1)
    ax.set_yticks([0, 0.2, 0.5, 1, 2, 5, 10, 20])
    ax.set_yticklabels(["0", "0.2", "0.5", "1", "2", "5", "10", "20"], fontsize=8.40)
    ax.set_ylabel("Documented maternal hypertension (%)", fontsize=8.40)
    ax.set_ylim(0, 40)
    ax.annotate("", xy=(2.75, 19.5), xytext=(2.75, 0.69),
                arrowprops=dict(arrowstyle="<->", color="#b8433c", lw=1.0))
    ax.text(2.55, 4.0, "28-fold", rotation=90, ha="right", va="center",
            fontsize=8.40, color="#b8433c")
    ax.set_title("MIMIC-III, code layer only", fontsize=8.40, color=DGREY, pad=6)

    ax = axes[1]
    labs = ["L1 code", "L2 clinical\ntext", "L3 linkage", "CHNN\nstructured"]
    vals = [0.0, 6.78, 0.0, 19.53]
    cols = [GREY, ORANGE, GREY, NAVY]
    x = np.arange(len(labs))
    ax.bar(x, vals, color=cols, width=0.62)
    for xi, v in zip(x, vals):
        lab = "0%" if v == 0 else f"{v:.1f}%"
        ax.text(xi, v + 0.5, lab, ha="center", fontsize=8.40, color=DGREY)
    ax.text(2.0, 6.0, "no route", ha="center", va="center", fontsize=8.40, color=GREY, rotation=90)
    ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=8.40)
    ax.set_ylabel("Documented maternal hypertension (%)", fontsize=8.40)
    ax.set_ylim(0, 24)
    ax.annotate("", xy=(3.0, 19.5), xytext=(3.0, 6.78),
                arrowprops=dict(arrowstyle="<->", color="#b8433c", lw=1.0))
    ax.text(2.85, 12.0, "2.9-fold", rotation=90, ha="right", va="center",
            fontsize=8.40, color="#b8433c")
    ax.set_title("Layer by layer, one database", fontsize=8.40, color=DGREY, pad=6)
    ax.tick_params(labelsize=8.40)
    fig.tight_layout()
    save(fig, "Fig3_Ascertainment_by_layer")


def figS1():
    fig = plt.figure(figsize=(6.60, 4.60))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

    def bx(x, y, w, h, t, fc="#f7f8fa", ec="#9aa3ad", fs=7.0):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.4",
                                    fc=fc, ec=ec, lw=0.9))
        lines = t.split("\n")
        for i, ln in enumerate(lines):
            ax.text(x + w / 2, y + h - 3.6 - i * 3.1, ln, ha="center", va="center",
                    fontsize=fs if i else fs + 0.3, weight="bold" if i == 0 else "normal",
                    color=DGREY)

    from matplotlib.patches import FancyArrowPatch
    def ar(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                     mutation_scale=8, color=DGREY, lw=0.9))

    bx(4, 88, 44, 9, "MIMIC-III v1.4\n7,992 NICU admissions")
    bx(52, 88, 44, 9, "CHNN site 072\n384 infants (structured reference)")
    bx(4, 72, 44, 11, "182 infants of diabetic mothers\n181 distinct admissions")
    bx(4, 57, 44, 9, "149 with a recorded birth weight\n33 without (18.1%)")
    bx(52, 72, 44, 11, "7,810 other neonates\n4,799 with a weight (61.4%)")
    bx(52, 57, 44, 9, "3,011 without a weight (38.6%)\nrecording gap = 20.4 pp")
    bx(4, 38, 44, 12, "Complete-case analysis\nn = 4,948 (149 exposed)\n+702.1 g (541.3 to 862.8)", fs=6.7)
    bx(52, 38, 44, 12, "Multiple imputation (M = 20)\nand IPW on all 7,992\n+480.1 g / +500.0 g", fs=6.7)
    bx(4, 18, 92, 13,
       "Same database, three measurement layers for maternal hypertension\n"
       "L1 code 0/7,992   |   L2 clinical text 542/7,992 (6.8%)   |   L3 linkage: no route\n"
       "Structured registry reference 75/384 (19.5%)", fs=6.7, fc="#eef3fa", ec=NAVY)
    bx(4, 4, 92, 10,
       "Illustrative consequence: the hypertension pathway cannot be tested here\n"
       "ICD-9 760.0 identifies 14 infants; adjusted -281.8 g (95% CI -738.5 to +174.8)", fs=6.7,
       fc="#fdf1f0", ec="#b8433c")
    ar(26, 88, 26, 83.5); ar(26, 72, 26, 66.5); ar(74, 72, 74, 66.5)
    ar(26, 57, 26, 50.5); ar(74, 57, 74, 50.5)
    ar(48, 44, 51.5, 44)
    save(fig, "FigS1_Study_flow")


def figS2():
    with open(TAB, newline="", encoding="utf-8-sig") as f:
        tab = list(csv.DictReader(f))
    g = lambda k: np.array([float(r[k]) for r in tab])
    dp = g("delta_p_pp")
    fig, ax = plt.subplots(figsize=(6.60, 4.24))
    ax.axhline(0, color="#c9ced6", lw=0.8)
    ax.plot(dp, g("infl_b0"), color="#80868b", lw=1.4, ls=":",
            label="b = 0 (recording independent of outcome)")
    ax.plot(dp, g("infl_b010"), color="#7ba7d7", lw=1.2, ls="--", label="b = 0.10 per 100 g")
    ax.fill_between(dp, g("lo_bfit"), g("hi_bfit"), color=NAVY, alpha=0.15, lw=0)
    ax.plot(dp, g("infl_bfit"), color=NAVY, lw=1.8, label="b = 0.20 per 100 g (calibrated)")
    ax.plot(dp, g("infl_b035"), color="#3f2b96", lw=1.2, ls="-.", label="b = 0.35 per 100 g")
    ax.plot([20.4], [31.6], marker="*", ms=13, color="#b8433c", zorder=6,
            label="MIMIC-III observed (Delta p = 20.4 pp)")
    ax.set_xlabel("Difference in recording completeness, Delta p (percentage points)", fontsize=8.40)
    ax.set_ylabel("Complete-case inflation (%)", fontsize=8.40)
    ax.set_xlim(0, 35); ax.set_ylim(-6, 52)
    ax.legend(frameon=False, fontsize=8.40, loc="upper left")
    ax.tick_params(labelsize=8.40)
    save(fig, "FigS2_Simulation_grid")


fig1(); fig2(); fig3(); figS1(); figS2()
