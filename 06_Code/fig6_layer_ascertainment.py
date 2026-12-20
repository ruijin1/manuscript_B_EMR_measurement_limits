# -*- coding: utf-8 -*-
"""
Figure 6（改版）：查全率失败是「测量层」属性，而不是「数据库」属性。
只用本稿真正可用的两个来源：MIMIC-III（L1 编码层 / L2 文本层 / L3 母婴链接层）
与 CHNN 结构化登记（参照）。

原始四库调查（含 MIMIC-IV / PIC / eICU）的完整结果保留在
`cross_DB_ascertainment_survey.csv` 与运行日志中，本脚本只产出投稿用的子集。

输出：AdditionalTable_S9_Layer_ascertainment.csv
      Fig6_Layer_ascertainment.png / .pdf
"""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

SRC = "cross_DB_ascertainment_survey.csv"
OUT_CSV = "AdditionalTable_S9_Layer_ascertainment.csv"
OUT_FIG = "Fig6_Layer_ascertainment"

# CHNN 参照（结构化母体变量 + 母婴链接；与手稿 §3.3 的 75/384 同源）
CHNN_N, CHNN_DEN = 75, 384

src = pd.read_csv(SRC)
m3 = src[src.database == "MIMIC-III"].copy()
m3["note"] = m3["note"].astype(str)
sub = m3[["database", "layer", "construct", "n", "denominator", "percent", "note"]].copy()
sub = pd.concat([sub, pd.DataFrame([dict(
    database="CHNN", layer="L1-L3 structured", construct="maternal HDP",
    n=CHNN_N, denominator=CHNN_DEN, percent=100.0 * CHNN_N / CHNN_DEN,
    note="structured maternal variable on linked mother-infant records (reference)")])],
    ignore_index=True)
sub.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

# ---------------- 画图：MIMIC-III 三层 + CHNN 参照 ----------------
GREEN, AMBER, RED, GREY = "#2e7d32", "#f9a825", "#c62828", "#5f6368"
DEN = 7992
BARS = [
    ("MIMIC-III · L1 diagnosis code\n(maternal HDP on the neonatal record)", 0.0, 0, RED, "absent"),
    ("MIMIC-III · L1 diagnosis code\n(newborn-side proxy, ICD-9 775.0)", 100 * 181 / DEN, 181, GREY, ""),
    ("MIMIC-III · L2 clinical text\n(maternal HDP in notes)", 100 * 542 / DEN, 542, GREEN, ""),
    ("MIMIC-III · L2 text + outcome\n(text-positive and birth weight recorded)", 100 * 506 / DEN, 506, GREEN, ""),
    ("MIMIC-III · L3 mother–infant linkage\n(structured maternal diagnosis)", 0.0, 0, RED, "no linkage"),
    ("CHNN registry · structured maternal variable\n(reference)", 100 * CHNN_N / CHNN_DEN, CHNN_N, "#0b57d0", ""),
]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.2,
                     "axes.linewidth": .8, "pdf.fonttype": 42, "ps.fonttype": 42})
fig, ax = plt.subplots(figsize=(6.9, 3.7), dpi=300)
y = np.arange(len(BARS))[::-1]
for yi, (lab, pct, n, c, tag) in zip(y, BARS):
    ax.barh(yi, max(pct, 0.12), color=c, alpha=.85, height=.62)
    if tag:
        ax.text(max(pct, 0.12) + 0.35, yi, tag, va="center", fontsize=7.8, color=c, style="italic")
    else:
        den = DEN if lab.startswith("MIMIC-III") else CHNN_DEN
        ax.text(max(pct, 0.12) + 0.35, yi, f"{pct:.2f}%  ({n}/{den:,})", va="center",
                fontsize=7.9, color=c, weight="bold")
ax.set_yticks(y); ax.set_yticklabels([b[0] for b in BARS], fontsize=7.5)
ax.set_xlim(0, 24.5)
ax.set_xticks([0, 5, 10, 15, 20])
ax.set_xlabel("Documented maternal hypertensive disorder (%)", fontsize=8.4)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.axhline(0.5, color="#d0d5da", lw=.9)
ax.text(19.6, 0.5, "structured\nreference", fontsize=7.0, color="#0b57d0", ha="center", va="bottom")
ax.set_title("Figure 6 · The same construct, measured layer by layer in one database",
             fontsize=9, loc="left", weight="bold", pad=8)
fig.tight_layout()
fig.savefig(OUT_FIG + ".png", dpi=300, bbox_inches="tight", pad_inches=0.04)
fig.savefig(OUT_FIG + ".pdf", bbox_inches="tight", pad_inches=0.04)

print(f"[csv] {OUT_CSV}  ({len(sub)} 行，仅 MIMIC-III + CHNN)")
print(f"[fig] {OUT_FIG}.png / .pdf")
print("\n=== 投稿用子集 ===")
print(sub[["database", "layer", "construct", "n", "denominator", "percent"]].round(2).to_string(index=False))
print(f"\n编码层 0/7,992 (0.00%)  →  文本层 542/7,992 (6.78%)  →  含结局 506/7,992 (6.33%)")
print(f"CHNN 结构化参照 {100*CHNN_N/CHNN_DEN:.1f}% ；登记/最佳电子测量 = {100*CHNN_N/CHNN_DEN/(100*542/7992):.1f} 倍")
print("（四库原始调查结果仍保留在 cross_DB_ascertainment_survey.csv，不进投稿件）")
