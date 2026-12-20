# -*- coding: utf-8 -*-
"""Second one-off measurement in the same database: head circumference (Paper B, Table S9).

Motivation: if the recording gap drove the bias, two measurements recorded by the
same staff for the same infants should be biased in proportion to their gaps.
Birth weight has a 20.4-point gap and a 31.6% inflation; head circumference has a
smaller gap, and the closed form predicts a smaller inflation because the
within-group recording gradient differs between measurements.

Requires the local MIMIC-III PostgreSQL database (dbname 'mimiciii').
"""
import numpy as np
import pandas as pd
import psycopg2
import statsmodels.formula.api as smf

PG = dict(host="localhost", port=5432, user="postgres", password="postgres", connect_timeout=10)

SQL = """
with nicu as (select hadm_id, min(intime) as intime from mimiciii.icustays
              where first_careunit='NICU' group by hadm_id),
idm as (select distinct hadm_id from mimiciii.diagnoses_icd where icd9_code='7750'),
ga as (select hadm_id,
              max(case when icd9_code like '7652%' then 1 else 0 end) as pre,
              max(case when icd9_code like '7650%' then 1 else 0 end) as elbw,
              max(case when icd9_code like '7651%' then 1 else 0 end) as othpre
       from mimiciii.diagnoses_icd group by hadm_id),
hc as (select hadm_id, min(valuenum) as hc from mimiciii.chartevents
       where itemid=3451 and valuenum between 15 and 60 group by hadm_id)
select n.hadm_id, (case when i.hadm_id is null then 0 else 1 end) as idm,
       hc.hc, ga.pre, ga.elbw, ga.othpre, extract(year from n.intime) as yr
from nicu n
left join idm i on i.hadm_id = n.hadm_id
left join ga on ga.hadm_id = n.hadm_id
left join hc on hc.hadm_id = n.hadm_id
"""


def load():
    c = psycopg2.connect(dbname="mimiciii", **PG)
    try:
        cur = c.cursor()
        cur.execute(SQL)
        d = pd.DataFrame(cur.fetchall(), columns=[x[0] for x in cur.description])
    finally:
        c.close()
    for k in ("pre", "elbw", "othpre"):
        d[k] = d[k].fillna(0).astype(int)
    d["gab"] = np.select([d.pre == 1, (d.elbw == 1) | (d.othpre == 1)], [0, 1], default=2)
    d["yr"] = d["yr"].astype(float)
    return d.reset_index(drop=True)


def estimates(dd):
    dd = dd.reset_index(drop=True).copy()
    dd["complete"] = dd.hc.notna().astype(int)
    cc = dd[dd.complete == 1].copy()
    m_cc = smf.ols("hc ~ idm + C(gab) + yr", data=cc).fit()
    lg = smf.logit("complete ~ idm + C(gab) + yr", data=dd).fit(disp=0)
    cc["w"] = 1.0 / lg.predict(dd)[cc.index]
    m_ipw = smf.wls("hc ~ idm + C(gab) + yr", data=cc, weights=cc["w"]).fit()
    return m_cc, m_ipw, cc


d = load()
mc, mi, cc = estimates(d)
rate = d.groupby("idm")["hc"].apply(lambda s: s.notna().mean() * 100)
estimates_out = {
    "N": len(d), "n_exposed": int(d.idm.sum()), "n_with_measurement": int(d.hc.notna().sum()),
    "recorded_exposed_pct": rate[1], "recorded_unexposed_pct": rate[0],
    "gap_pp": rate[1] - rate[0],
    "cc": mc.params["idm"], "cc_se": mc.bse["idm"],
    "ipw": mi.params["idm"], "ipw_se": mi.bse["idm"],
    "excess_cm": mc.params["idm"] - mi.params["idm"],
    "inflation_pct": (mc.params["idm"] - mi.params["idm"]) / mc.params["idm"] * 100,
}

rng = np.random.default_rng(11)
diffs, pcts = [], []
for _ in range(250):
    s = d.iloc[rng.integers(0, len(d), len(d))]
    try:
        a, b, _ = estimates(s)
    except Exception:
        continue
    x, y = float(a.params["idm"]), float(b.params["idm"])
    if np.isfinite(x) and np.isfinite(y) and x != 0:
        diffs.append(x - y)
        pcts.append((x - y) / x * 100)
diffs, pcts = np.array(diffs), np.array(pcts)

print(f"NICU admissions {estimates_out['N']}; exposed {estimates_out['n_exposed']}; "
      f"measurement recorded {estimates_out['n_with_measurement']}")
print(f"recorded: exposed {estimates_out['recorded_exposed_pct']:.1f}% vs "
      f"unexposed {estimates_out['recorded_unexposed_pct']:.1f}%  (gap {estimates_out['gap_pp']:.1f} pp)")
print(f"complete case {estimates_out['cc']:+.3f} cm (SE {estimates_out['cc_se']:.3f})")
print(f"IPW           {estimates_out['ipw']:+.3f} cm (SE {estimates_out['ipw_se']:.3f})")
print(f"excess        {estimates_out['excess_cm']:+.3f} cm  = {estimates_out['inflation_pct']:+.1f}% of the complete-case estimate")
print(f"bootstrap: median inflation {np.median(pcts):+.1f}% (95% {np.percentile(pcts, 2.5):+.1f} to "
      f"{np.percentile(pcts, 97.5):+.1f}%); proportion of replicates positive {(diffs > 0).mean():.2f}")

rows = [["Birth weight (grams)", 600.0, 20.4, 31.6, "", "primary outcome"],
        ["Head circumference (cm)", round(float(d.hc.std()), 1), round(estimates_out["gap_pp"], 1),
         round(estimates_out["inflation_pct"], 1),
         f"{np.percentile(pcts, 2.5):.1f} to {np.percentile(pcts, 97.5):.1f}", "second one-off measurement"]]
pd.DataFrame(rows, columns=["Outcome", "Within-group SD", "Recording gap (pp)",
                            "Inflation (%)", "Bootstrap 95% CI", "Role"])
