# -*- coding: utf-8 -*-
"""Paired bootstrap for the complete-case inflation in birth weight (Paper B).

Why this is needed
------------------
The head-circumference comparison already carries a bootstrap interval; the birth
weight result does not. The complete-case and weighted estimates come from the
same admissions, so their difference cannot be given an interval by combining the
two standard errors -- the estimates are strongly correlated. A paired bootstrap
over admissions is the appropriate device, and it is the same device already used
for head circumference, which puts the two outcomes on one footing.

Data definition
---------------
Identical to the parent pipeline (sap_run_mimic_layer.py): NICU admissions by
first_careunit, birth weight = min(chartevents itemid 3723, 0.3-7.0 kg) x 1000 at
subject level, exposure = ICD-9 775.0, gestational-age band from ICD-9 765.x,
weights from a logit for being a complete case.

Requires the local MIMIC-III PostgreSQL database (dbname 'mimiciii').
"""
import numpy as np
import pandas as pd
import psycopg2
import statsmodels.api as sm

PG = dict(host="localhost", port=5432, user="postgres", connect_timeout=10)
S = "mimiciii."

SQL = """
WITH icu AS (SELECT subject_id, hadm_id, MIN(intime) AS intime FROM {S}icustays
             WHERE first_careunit='NICU' GROUP BY 1,2),
     icd AS (SELECT d.subject_id,
               MAX(CASE WHEN d.icd9_code IN ('76521','76522','76523','76524') THEN 1 ELSE 0 END) AS lt28,
               MAX(CASE WHEN d.icd9_code IN ('76525','76526') THEN 1 ELSE 0 END) AS w28_32,
               MAX(CASE WHEN d.icd9_code IN ('76527','76528') THEN 1 ELSE 0 END) AS w33_36,
               MAX(CASE WHEN d.icd9_code LIKE '7650%' THEN 1 ELSE 0 END) AS imm,
               MAX(CASE WHEN d.icd9_code LIKE '765%' THEN 1 ELSE 0 END) AS any_pre
             FROM {S}diagnoses_icd d WHERE d.subject_id IN (SELECT subject_id FROM icu) GROUP BY 1),
     bw AS (SELECT subject_id, MIN(valuenum)*1000 AS bw_g FROM {S}chartevents
            WHERE itemid=3723 AND valuenum BETWEEN 0.3 AND 7.0 GROUP BY subject_id),
     dx AS (SELECT subject_id,
               MAX(CASE WHEN icd9_code='7750' THEN 1 ELSE 0 END) AS idm,
               MAX(CASE WHEN icd9_code='7756' THEN 1 ELSE 0 END) AS hypo,
               MAX(CASE WHEN icd9_code='769'  THEN 1 ELSE 0 END) AS rds,
               MAX(CASE WHEN icd9_code LIKE '7721%' THEN 1 ELSE 0 END) AS ivh,
               MAX(CASE WHEN icd9_code LIKE '7775%' THEN 1 ELSE 0 END) AS nec,
               MAX(CASE WHEN icd9_code LIKE '7707%' THEN 1 ELSE 0 END) AS bpd
             FROM {S}diagnoses_icd WHERE subject_id IN (SELECT subject_id FROM icu) GROUP BY 1),
     pt AS (SELECT subject_id, gender FROM {S}patients)
SELECT i.subject_id, i.hadm_id, EXTRACT(YEAR FROM i.intime) AS yr,
       COALESCE(dx.idm,0) AS idm, b.bw_g, pt.gender,
       COALESCE(dx.hypo,0) AS hypo, COALESCE(dx.rds,0) AS rds,
       COALESCE(dx.ivh,0) AS ivh, COALESCE(dx.nec,0) AS nec, COALESCE(dx.bpd,0) AS bpd,
       CASE WHEN COALESCE(s.lt28,0)=1 OR COALESCE(s.imm,0)=1 THEN 'lt28'
            WHEN COALESCE(s.w28_32,0)=1 THEN 'w28_32'
            WHEN COALESCE(s.w33_36,0)=1 THEN 'w33_36'
            WHEN COALESCE(s.any_pre,0)=1 THEN 'pre_other'
            ELSE 'term' END AS band
FROM icu i LEFT JOIN bw b ON b.subject_id=i.subject_id
           LEFT JOIN icd s ON s.subject_id=i.subject_id
           LEFT JOIN dx ON dx.subject_id=i.subject_id
           LEFT JOIN pt ON pt.subject_id=i.subject_id
""".format(S=S)

WCOLS = ["idm", "male", "yr", "band_ord", "rds", "bpd"]


def connect():
    last = None
    for pw in ("postgres", "1234"):
        try:
            return psycopg2.connect(password=pw, dbname="mimiciii", **PG)
        except Exception as e:
            last = e
    raise RuntimeError(str(last))


def load():
    con = connect()
    try:
        d = pd.read_sql(SQL, con)
    finally:
        con.close()
    d["male"] = (d["gender"] == "M").astype(float)
    d["band_ord"] = d["band"].map({"lt28": 1, "w28_32": 2, "w33_36": 3,
                                   "pre_other": 4, "term": 5}).fillna(4).astype(float)
    d["yr"] = d["yr"].astype(float)
    d["idm"] = d["idm"].astype(int)
    return d


def estimates(dd):
    """Complete-case unadjusted contrast and the IPW contrast, on one sample."""
    dd = dd.reset_index(drop=True)
    om = dd.bw_g.notna()
    cc = dd[om]
    a = cc.loc[cc.idm == 1, "bw_g"]
    b = cc.loc[cc.idm == 0, "bw_g"]
    if len(a) < 50 or len(b) < 200:
        return np.nan, np.nan
    contrast_cc = float(a.mean() - b.mean())

    X = sm.add_constant(dd[WCOLS].astype(float))
    try:
        mw = sm.Logit(om.astype(float), X).fit(disp=0)
    except Exception:
        return np.nan, np.nan
    ps = mw.predict(X).values
    if ps.min() <= 0:
        return np.nan, np.nan
    w = np.where(om.values, 1.0 / ps, 0.0)
    wr = w[om.values]
    bwv = cc["bw_g"].values
    isx = (cc["idm"].values == 1)
    if isx.sum() < 50 or (~isx).sum() < 200:
        return np.nan, np.nan
    w1, w0 = wr[isx], wr[~isx]
    m1 = np.average(bwv[isx], weights=w1)
    m0 = np.average(bwv[~isx], weights=w0)
    return contrast_cc, float(m1 - m0)


def main():
    d = load()
    print("rows %d | exposed %d | birth weight recorded %d (%.1f%%)"
          % (len(d), d.idm.sum(), d.bw_g.notna().sum(), 100 * d.bw_g.notna().mean()), flush=True)
    print("exposed %d/%d (%.1f%%) | others %d/%d (%.1f%%) | gap %.1f pp"
          % (d[d.idm == 1].bw_g.notna().sum(), (d.idm == 1).sum(),
             100 * d[d.idm == 1].bw_g.notna().mean(),
             d[d.idm == 0].bw_g.notna().sum(), (d.idm == 0).sum(),
             100 * d[d.idm == 0].bw_g.notna().mean(),
             100 * (d[d.idm == 1].bw_g.notna().mean() - d[d.idm == 0].bw_g.notna().mean())), flush=True)

    cc0, ipw0 = estimates(d)
    print("\npoint  CC %+.1f g | IPW %+.1f g | excess %+.1f g | inflation %.2f%%"
          % (cc0, ipw0, cc0 - ipw0, (cc0 - ipw0) / cc0 * 100), flush=True)

    rng = np.random.default_rng(20261207)
    n, target = len(d), 2000
    ccs, ipws = [], []
    attempts = 0
    while len(ccs) < target and attempts < target * 3:
        attempts += 1
        s = d.iloc[rng.integers(0, n, n)]
        try:
            a, b = estimates(s)
        except Exception:
            continue
        if not (np.isfinite(a) and np.isfinite(b)) or a <= 0:
            continue
        ccs.append(a); ipws.append(b)
        if len(ccs) % 250 == 0:
            print("  rep", len(ccs), flush=True)

    ccs = np.array(ccs); ipws = np.array(ipws)
    ex = ccs - ipws
    pct = ex / ccs * 100
    lo, hi = np.percentile(pct, [2.5, 97.5])
    print("\nbootstrap %d replicates" % len(pct))
    print("  CC        median %+8.1f g  95%% %+8.1f to %+8.1f" % (np.median(ccs), *np.percentile(ccs, [2.5, 97.5])))
    print("  IPW       median %+8.1f g  95%% %+8.1f to %+8.1f" % (np.median(ipws), *np.percentile(ipws, [2.5, 97.5])))
    print("  excess    median %+8.1f g  95%% %+8.1f to %+8.1f" % (np.median(ex), *np.percentile(ex, [2.5, 97.5])))
    print("  inflation median %+8.2f %% 95%% %+8.2f to %+8.2f" % (np.median(pct), lo, hi))
    print("  P(excess>0) = %.3f | P(inflation>15%%) = %.3f" % ((ex > 0).mean(), (pct > 15).mean()))

    out = pd.DataFrame({"replicate": np.arange(1, len(pct) + 1),
                        "cc_unadjusted_g": np.round(ccs, 2),
                        "ipw_g": np.round(ipws, 2),
                        "excess_g": np.round(ex, 2),
                        "inflation_pct": np.round(pct, 3)})
    out.to_csv("bw_bootstrap_B.csv", index=False, encoding="utf-8-sig")
    print("\nwritten bw_bootstrap_B.csv (%d rows)" % len(out))
    print("  weighting basis: BW %.2f%% vs HC 7.1%% -> ratio %.2f (gap ratio %.2f)"
          % (np.median(pct), np.median(pct) / 7.1, 20.4 / 11.1))


if __name__ == "__main__":
    main()
