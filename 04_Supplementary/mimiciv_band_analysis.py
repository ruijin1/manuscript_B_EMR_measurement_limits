# -*- coding: utf-8 -*-
"""Second database, second recording mechanism: MIMIC-IV birth-weight DRG bands.

Purpose
-------
Paper B's bias result comes from charted, continuous birth weight in MIMIC-III
(ICD-9 era). MIMIC-IV covers the same hospital a decade later, in the ICD-10
era, and records birth weight as an administrative DRG band rather than as a
charted value. That makes it a test of two things at once:

  (i)  is differential recording a property of one charting system, or does it
       also appear on an administrative field in a different coding era?
  (ii) does the bias follow, as Equation (1) predicts, only when the outcome
       carries a within-group gradient -- a coarse band should carry almost none.

Outputs are the numbers quoted in the Results and in Supplementary Table S11.

Requires the local MIMIC-IV v1.0 PostgreSQL database (dbname 'mimiciv10').
"""
import numpy as np
import pandas as pd
import psycopg2
import statsmodels.api as sm
from statsmodels.genmod.families import Binomial

PG = dict(host="localhost", port=5432, user="postgres", password="postgres", connect_timeout=10)

SQL = """
with nicu as (select hadm_id, min(intime) as intime from work.nicu_adm
              where in_nicu group by 1),
idm as (select distinct hadm_id from work.neo_ddx
        where icd_code in ('7750','P700','P701')),
pre as (select hadm_id, max(case when icd_code like 'P07%' or icd_code='7650' then 1 else 0 end) as pre
        from work.neo_ddx group by 1),
band as (select hadm_id,
   max(case when upper(description) similar to '%(>2499)%'    then 1 else 0 end) as b1,
   max(case when upper(description) similar to '%(2000-2499)%' then 1 else 0 end) as b2,
   max(case when upper(description) similar to '%(1500-1999)%' then 1 else 0 end) as b3,
   max(case when upper(description) similar to '%(1250-1499)%' then 1 else 0 end) as b4,
   max(case when upper(description) similar to '%(1000-1249)%' then 1 else 0 end) as b5,
   max(case when upper(description) similar to '%(750-999)%'   then 1 else 0 end) as b6,
   max(case when upper(description) similar to '%(500-749)%'   then 1 else 0 end) as b7,
   max(case when upper(description) similar to '%(< 500)%'     then 1 else 0 end) as b8
   from work.neo_drg group by 1)
select n.hadm_id, (case when i.hadm_id is null then 0 else 1 end) as idm,
       coalesce(p.pre,0) as pre, extract(year from n.intime) as yr,
       b.b1, b.b2, b.b3, b.b4, b.b5, b.b6, b.b7, b.b8
from nicu n
left join idm i on i.hadm_id = n.hadm_id
left join pre p on p.hadm_id = n.hadm_id
left join band b on b.hadm_id = n.hadm_id
"""

BCOLS = ["b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8"]


def load():
    con = psycopg2.connect(dbname="mimiciv10", **PG)
    try:
        d = pd.read_sql(SQL, con)
    finally:
        con.close()
    d[BCOLS] = d[BCOLS].fillna(0).astype(int)
    d["yr"] = d["yr"].astype(float)
    has = d[BCOLS].sum(axis=1) > 0
    d["band"] = np.where(has, d[BCOLS].values.argmax(axis=1) + 1, np.nan)
    d["has"] = has.astype(int)
    return d


def main():
    d = load()
    print("NICU admissions %d | exposed %d | band recorded %d (%.1f%%)"
          % (len(d), d.idm.sum(), d.has.sum(), 100 * d.has.mean()))

    t = d.groupby("idm")["has"].agg(["sum", "count"])
    p0 = t.loc[0, "sum"] / t.loc[0, "count"]
    p1 = t.loc[1, "sum"] / t.loc[1, "count"]
    print("recorded  unexposed %d/%d (%.1f%%)   exposed %d/%d (%.1f%%)   gap %+.1f pp"
          % (t.loc[0, "sum"], t.loc[0, "count"], 100 * p0,
             t.loc[1, "sum"], t.loc[1, "count"], 100 * p1, 100 * (p1 - p0)))

    s = d[d.has == 1].copy()
    s["low"] = (s.band >= 3).astype(int)   # below 2000 g
    q = s.groupby("idm")["low"].agg(["sum", "count"])
    print("below 2000 g  unexposed %d/%d (%.1f%%)  exposed %d/%d (%.1f%%)"
          % (q.loc[0, "sum"], q.loc[0, "count"], 100 * q.loc[0, "sum"] / q.loc[0, "count"],
             q.loc[1, "sum"], q.loc[1, "count"], 100 * q.loc[1, "sum"] / q.loc[1, "count"]))

    # complete case
    X = sm.add_constant(s[["idm", "pre", "yr"]].astype(float))
    m_cc = sm.Logit(s.low, X).fit(disp=0)
    c = m_cc.conf_int().loc["idm"]
    or_cc, lo_cc, hi_cc = np.exp(m_cc.params["idm"]), np.exp(c[0]), np.exp(c[1])
    print("\ncomplete case   OR(<2000 g) %.3f (%.3f-%.3f)  n=%d" % (or_cc, lo_cc, hi_cc, len(s)))

    # IPW for being a complete case
    Xw = sm.add_constant(d[["idm", "pre", "yr"]].astype(float))
    m_w = sm.Logit(d.has.astype(float), Xw).fit(disp=0)
    d["ps"] = m_w.predict(Xw)
    s["w"] = 1.0 / d.loc[s.index, "ps"]
    m_ipw = sm.GLM(s.low, sm.add_constant(s[["idm", "pre", "yr"]].astype(float)),
                   family=Binomial(), freq_weights=s.w).fit()
    c2 = m_ipw.conf_int().loc["idm"]
    or_ipw, lo_ipw, hi_ipw = np.exp(m_ipw.params["idm"]), np.exp(c2[0]), np.exp(c2[1])
    print("weighted        OR(<2000 g) %.3f (%.3f-%.3f)" % (or_ipw, lo_ipw, hi_ipw))
    print("|log OR| complete case %.3f vs weighted %.3f  -> complete case farther from 1: %s"
          % (abs(m_cc.params["idm"]), abs(m_ipw.params["idm"]),
             "yes" if abs(m_cc.params["idm"]) > abs(m_ipw.params["idm"]) else "no"))

    # proportional odds across all six bands, as a sensitivity
    try:
        from statsmodels.miscmodels.ordinal_model import OrderedModel
        o = s[s.band.notna()].copy()
        mm = OrderedModel(o.band.astype(int), o[["idm", "pre", "yr"]].astype(float), distr="logit").fit(method="bfgs", disp=0)
        po_or = np.exp(mm.params["idm"])
        print("proportional odds  OR per band step %.3f" % po_or)
    except Exception as e:
        po_or = float("nan")
        print("proportional odds failed:", e)

    print("\nband distribution (1 = >2499 g ... 8 = <500 g), column %:")
    print((pd.crosstab(s.band, s.idm, normalize="columns") * 100).round(1).to_string())

    out = pd.DataFrame({
        "band": [1, 2, 3, 4, 5, 6, 7, 8],
        "label": [">2499 g", "2000-2499 g", "1500-1999 g", "1250-1499 g", "1000-1249 g",
                  "750-999 g", "500-749 g", "<500 g"],
    })
    for k in (0, 1):
        counts = (s[s.idm == k].band.value_counts().reindex([1, 2, 3, 4, 5, 6, 7, 8]).fillna(0).astype(int))
        out["n_idm%d" % k] = counts.values
        out["pct_idm%d" % k] = (100 * counts / counts.sum()).round(1).values
    out.to_csv("mimiciv_band_B.csv", index=False, encoding="utf-8-sig")
    print("\nwritten mimiciv_band_B.csv")


if __name__ == "__main__":
    main()
