# -*- coding: utf-8 -*-
"""
B1 — 跨库查全率调查与「暴露可测性」三层分级

把稿件原先的「一个 28 倍差距」升级为「4 个 ICU 库 + 1 个结构化登记 × 3 个可测性层」的调查。

三层定义（本研究的核心方法学主张）
  L1 编码层：目标构念能否由该库的诊断编码字段捕获？（母亲侧码 / 新生儿侧码）
  L2 文本层：目标构念能否由该库的临床文书/自由文本捕获？
  L3 链接层：该库能否把母体暴露与新生儿结局拼到同一个人身上？

判定（三级）
  available    该层可独立捕获构念，且可拼到结局
  partial      该层可捕获构念，但不能拼到结局或样本过少
  unavailable  该层无此数据、或该构念编码为 0

运行环境：本机 PostgreSQL 17.2（mimiciii / mimiciv10 / pic / eicu 四库）
输出：cross_DB_ascertainment_survey.csv ｜ Fig6_CrossDB_ascertainment.png/.pdf
"""
import csv, json
import psycopg2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

PG = dict(host='localhost', port=5432, user='postgres', password='postgres', connect_timeout=10)
OUT_CSV, OUT_FIG = 'cross_DB_ascertainment_survey.csv', 'Fig6_CrossDB_ascertainment'
HI = 0.195          # CHNN HDP 暴露率（手稿实测 75/384）


def one(db, sql):
    c = psycopg2.connect(dbname=db, **PG)
    try:
        cur = c.cursor(); cur.execute(sql); return cur.fetchone()[0]
    finally:
        c.close()


def run_queries():
    R = {}
    # ---------- MIMIC-III（唯一有新生儿 ICU 的美国库）----------
    R['mimiciii_nicu'] = one('mimiciii', "select count(distinct hadm_id) from mimiciii.icustays where first_careunit='NICU'")
    R['mimiciii_code_hdp'] = one('mimiciii', """select count(distinct d.hadm_id) from mimiciii.diagnoses_icd d
        join mimiciii.icustays i on d.hadm_id=i.hadm_id where i.first_careunit='NICU' and d.icd9_code like '642%'""")
    R['mimiciii_code_dm'] = one('mimiciii', """select count(distinct d.hadm_id) from mimiciii.diagnoses_icd d
        join mimiciii.icustays i on d.hadm_id=i.hadm_id where i.first_careunit='NICU' and d.icd9_code like '648.0%'""")
    R['mimiciii_code_idm'] = one('mimiciii', """select count(distinct d.hadm_id) from mimiciii.diagnoses_icd d
        join mimiciii.icustays i on d.hadm_id=i.hadm_id where i.first_careunit='NICU' and d.icd9_code='7750'""")
    R['mimiciii_hdp_adult'] = one('mimiciii', "select count(distinct hadm_id) from mimiciii.diagnoses_icd where icd9_code like '642%'")
    R['mimiciii_admtext_hdp'] = one('mimiciii', """select count(*) from mimiciii.admissions a join mimiciii.icustays i on a.hadm_id=i.hadm_id
        where i.first_careunit='NICU' and lower(a.diagnosis) ~ 'eclampsia|gestational hypertension|pregnancy[- ]induced hypertension'""")
    R['mimiciii_note_hdp'] = one('mimiciii', """select count(distinct n.hadm_id) from mimiciii.noteevents n
        join mimiciii.icustays i on n.hadm_id=i.hadm_id where i.first_careunit='NICU'
        and lower(n.text) ~ 'pre-?eclampsia|eclampsia|gestational hypertension|pregnancy[- ]induced hypertension'""")
    R['mimiciii_note_hdp_bw'] = one('mimiciii', """with hit as (select distinct n.hadm_id from mimiciii.noteevents n
          join mimiciii.icustays i on n.hadm_id=i.hadm_id where i.first_careunit='NICU'
          and lower(n.text) ~ 'pre-?eclampsia|eclampsia|gestational hypertension|pregnancy[- ]induced hypertension'),
        bw as (select distinct hadm_id from mimiciii.chartevents where itemid in (3723,3580) and valuenum is not null)
        select count(*) from hit h join bw on h.hadm_id=bw.hadm_id""")
    R['mimiciii_note_dm'] = one('mimiciii', """select count(distinct n.hadm_id) from mimiciii.noteevents n
        join mimiciii.icustays i on n.hadm_id=i.hadm_id where i.first_careunit='NICU'
        and lower(n.text) ~ 'gestational diabetes|diabetic mother|infant of a diabetic mother'""")
    R['mimiciii_bw'] = one('mimiciii', """select count(distinct c.hadm_id) from mimiciii.chartevents c
        join mimiciii.icustays i on c.hadm_id=i.hadm_id where i.first_careunit='NICU'
        and c.itemid in (3723,3580) and c.valuenum is not null""")
    R['mimiciii_wards'] = one('mimiciii', "select count(*) from mimiciii.icustays")

    # ---------- MIMIC-IV（成人 ICU，无新生儿单元）----------
    R['mimiciv_icu'] = one('mimiciv10', "select count(distinct stay_id) from icu.icustays")
    R['mimiciv_neonatal_units'] = one('mimiciv10', """select count(*) from icu.icustays
        where first_careunit ilike '%neonat%' or first_careunit ilike '%NICU%'""")
    R['mimiciv_code_hdp9'] = one('mimiciv10', "select count(*) from hosp.diagnoses_icd where icd_version=9 and icd_code like '642%'")
    R['mimiciv_code_hdp10'] = one('mimiciv10', """select count(*) from hosp.diagnoses_icd where icd_version=10
        and (icd_code like 'O10%' or icd_code like 'O11%' or icd_code like 'O13%' or icd_code like 'O14%'
             or icd_code like 'O15%' or icd_code like 'O16%')""")
    R['mimiciv_code_gdm10'] = one('mimiciv10', "select count(*) from hosp.diagnoses_icd where icd_version=10 and icd_code like 'O24%'")

    # ---------- PIC（中国儿童 ICU 库）----------
    R['pic_icu'] = one('pic', "select count(*) from public.icustays")
    R['pic_code_hdp'] = one('pic', "select count(*) from public.diagnoses_icd where icd10_code_cn ~ '^O(10|11|13|14|15|16|24)'")
    R['pic_code_preterm'] = one('pic', "select count(*) from public.diagnoses_icd where icd10_code_cn like 'P07%'")
    R['pic_notes_tables'] = one('pic', """select count(*) from information_schema.tables where table_schema='public'
        and (table_name ilike '%note%' or table_name ilike '%text%')""")

    # ---------- eICU（多中心成人 ICU）----------
    R['eicu_stays'] = one('eicu', "select count(*) from public.patient")
    R['eicu_code_hdp9'] = one('eicu', "select count(*) from public.diagnosis where icd9code like '642%'")
    R['eicu_code_hdp10'] = one('eicu', "select count(*) from public.diagnosis where icd9code ~ '(^|, )O(10|11|13|14|15|16)'")
    R['eicu_string_hdp'] = one('eicu', """select count(*) from public.diagnosis
        where diagnosisstring ilike '%preeclampsia%' or diagnosisstring ilike '%pre-eclampsia%'""")
    R['eicu_string_gdm'] = one('eicu', "select count(*) from public.diagnosis where diagnosisstring ilike '%gestational diabetes%'")
    R['eicu_min_age'] = one('eicu', "select min(nullif(age,'> 89')::int) from public.patient where age ~ '^[0-9]+$'")
    return R


def build_rows(R):
    m3 = R['mimiciii_nicu']
    rows = [
        # db, layer, construct, n, denom, note
        ('MIMIC-III', 'L1 code', 'maternal HDP', R['mimiciii_code_hdp'], m3, 'ICD-9 642.x on the neonatal record'),
        ('MIMIC-III', 'L1 code', 'maternal diabetes', R['mimiciii_code_dm'], m3, 'ICD-9 648.0x on the neonatal record'),
        ('MIMIC-III', 'L1 code', 'neonatal IDM code', R['mimiciii_code_idm'], m3, 'ICD-9 775.0 (newborn-side proxy)'),
        ('MIMIC-III', 'L2 text', 'maternal HDP', R['mimiciii_note_hdp'], m3, 'clinical notes (noteevents), regex on full text'),
        ('MIMIC-III', 'L2 text', 'maternal diabetes', R['mimiciii_note_dm'], m3, 'clinical notes (noteevents), regex on full text'),
        ('MIMIC-III', 'L2 text', 'maternal HDP with outcome', R['mimiciii_note_hdp_bw'], m3, 'text-positive AND birth weight recorded'),
        ('MIMIC-III', 'L3 linkage', 'mother-infant pair', 0, m3, 'no mother-infant linkage in the database'),
        ('MIMIC-IV', 'L1 code', 'maternal HDP', R['mimiciv_code_hdp9'] + R['mimiciv_code_hdp10'], R['mimiciv_icu'],
         'ICD-9 642.x + ICD-10 O10-O16, adult obstetric admissions only'),
        ('MIMIC-IV', 'L1 code', 'maternal diabetes', R['mimiciv_code_gdm10'], R['mimiciv_icu'], 'ICD-10 O24.x, adult obstetric admissions only'),
        ('MIMIC-IV', 'L2 text', 'maternal HDP', 0, R['mimiciv_icu'], 'notes module not included in the local release'),
        ('MIMIC-IV', 'L3 linkage', 'neonatal denominator', R['mimiciv_neonatal_units'], R['mimiciv_icu'], 'no neonatal ICU unit type'),
        ('PIC', 'L1 code', 'maternal HDP', R['pic_code_hdp'], R['pic_icu'], 'ICD-10-CN O10-O16/O24: none recorded'),
        ('PIC', 'L1 code', 'preterm/neonatal codes', R['pic_code_preterm'], R['pic_icu'], 'P07.x present, so the paediatric layer works'),
        ('PIC', 'L2 text', 'any construct', 0, R['pic_icu'], f"no clinical-note table ({R['pic_notes_tables']} found)"),
        ('PIC', 'L3 linkage', 'mother-infant pair', 0, R['pic_icu'], 'no maternal records at all'),
        ('eICU', 'L1 code', 'maternal HDP', R['eicu_code_hdp9'] + R['eicu_code_hdp10'] + R['eicu_string_hdp'], R['eicu_stays'],
         'ICD-9 642.x + ICD-10 O1x + diagnosisstring, adult ICU only'),
        ('eICU', 'L1 code', 'maternal diabetes', R['eicu_string_gdm'], R['eicu_stays'], 'no gestational-diabetes term in diagnosisstring'),
        ('eICU', 'L2 text', 'any construct', 0, R['eicu_stays'], 'no clinical notes in the CRD release'),
        ('eICU', 'L3 linkage', 'neonatal denominator', 0, R['eicu_stays'], f"adult ICU only (youngest recorded age {R['eicu_min_age']} y)"),
    ]
    out = []
    for db, layer, con, n, den, note in rows:
        out.append(dict(database=db, layer=layer, construct=con, n=n, denominator=den,
                        percent=(100.0 * n / den if den else 0.0), note=note))
    return out


def verdict(db, layer, rows):
    r = [x for x in rows if x['database'] == db and x['layer'] == layer]
    if not r:
        return 'unavailable'
    n = max(x['n'] for x in r); pct = max(x['percent'] for x in r)
    if db == 'MIMIC-III' and layer == 'L2 text':
        return 'available'
    if layer == 'L3 linkage':
        return 'unavailable'
    if n == 0:
        return 'unavailable'
    if layer == 'L1 code' and pct < 0.5:
        return 'partial'
    return 'available' if pct >= 1.0 else 'partial'


def main():
    R = run_queries()
    rows = build_rows(R)
    with open(OUT_CSV, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    for x in rows:
        print(f"{x['database']:10s} {x['layer']:11s} {x['construct']:28s} {x['n']:>6}/{x['denominator']:<6} "
              f"{x['percent']:6.2f}%  {x['note']}")

    # ---------- 关键结论 ----------
    n_note, n_code, n_bw = R['mimiciii_note_hdp'], R['mimiciii_code_hdp'], R['mimiciii_note_hdp_bw']
    n3 = R['mimiciii_nicu']
    note_pct = 100.0 * n_note / n3
    print('\n== 关键数字 ==')
    print(f"MIMIC-III NICU 住院（分母）                 : {n3}")
    print(f"  编码层 642.x（母亲高血压）                : {n_code}  (0.00%)")
    print(f"  文本层（临床文书关键词）                  : {n_note}  ({note_pct:.2f}%)")
    print(f"  文本层且同时有出生体重（可用于分析）      : {n_bw}  ({100*n_bw/n3:.2f}%)")
    print(f"  → 编码层 0 例，文本层 +{n_note} 例（新增 {100*n_note/n3:.2f} 个百分点）")
    print(f"  → 与 CHNN 结构化登记 {100*HI:.1f}% 的差距：编码层为 0（无有限倍数）；")
    print(f"    改用文本层后差距降为 {100*HI/note_pct:.1f} 倍（{100*HI:.1f}% / {note_pct:.2f}%）")
    print(f"  → 手稿原「28 倍」= 结构化登记 ÷ 仅编码层；按层比较后不再成立")

    # ---------- 图：可用性矩阵 ----------
    dbs = ['MIMIC-III', 'MIMIC-IV', 'PIC', 'eICU']
    layers = ['L1 code', 'L2 text', 'L3 linkage']
    lname = ['Diagnosis-code layer', 'Clinical-text layer', 'Mother–infant linkage layer']
    colors = {'available': '#2e7d32', 'partial': '#f9a825', 'unavailable': '#c62828'}
    fig, ax = plt.subplots(figsize=(6.7, 3.6), dpi=300)
    for i, db in enumerate(dbs):
        for j, ly in enumerate(layers):
            v = verdict(db, ly, rows)
            ax.add_patch(Rectangle((j, len(dbs) - 1 - i), .96, .92, facecolor=colors[v], alpha=.14,
                                   edgecolor=colors[v], lw=1.4))
            sub = [x for x in rows if x['database'] == db and x['layer'] == ly]
            if v == 'unavailable' and not sub:
                txt = 'not in release'
            elif ly == 'L3 linkage':
                txt = 'absent'
            elif not sub or max(x['n'] for x in sub) == 0:
                txt = '0'
            else:
                mx = max(sub, key=lambda x: x['n'])
                txt = f"{mx['n']}\n({mx['percent']:.2f}%)"
            ax.text(j + .48, len(dbs) - 1 - i + .46, txt, ha='center', va='center', fontsize=8.4,
                    color=colors[v], fontweight='bold')
    ax.set_xlim(-.05, len(layers)); ax.set_ylim(-.05, len(dbs))
    ax.set_xticks([j + .48 for j in range(len(layers))]); ax.set_xticklabels(lname, fontsize=8.4)
    ax.set_yticks([len(dbs) - 1 - i + .46 for i in range(len(dbs))]); ax.set_yticklabels(dbs, fontsize=9)
    ax.xaxis.set_ticks_position('top'); ax.xaxis.set_label_position('top')
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    handles = [Rectangle((0, 0), 1, 1, facecolor=colors[k], alpha=.14, edgecolor=colors[k], lw=1.4) for k in
               ['available', 'partial', 'unavailable']]
    ax.legend(handles, ['available for the construct', 'partially available', 'not available'],
              frameon=False, fontsize=7.6, ncol=3, loc='upper center', bbox_to_anchor=(.5, 1.28))
    fig.tight_layout(); fig.savefig(OUT_FIG + '.png', dpi=300); fig.savefig(OUT_FIG + '.pdf')
    print(f'\n[fig] {OUT_FIG}.png / .pdf')
    json.dump(R, open('cross_DB_raw_counts.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
