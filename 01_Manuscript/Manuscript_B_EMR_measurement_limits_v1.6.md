# How electronic health records under-measure maternal exposures: differential recording completeness, layer-specific ascertainment, and the inflation of complete-case estimates

Rui Jin¹*†, Xingyu Zhang¹, Shouhong Yang¹, Lu Xu¹ and Yan Gao¹†

¹ Department of Neonatal Medical Center, Lianyungang Maternal and Child Health Hospital, 669 Qindongmen Street, Lianyungang 222006, China

**Correspondence:** 449378708@njmu.edu.cn (R.J.); yanggao11@163.com (Y.G.)

**ORCID:** 0009-0001-1803-3420 (R.J.)

* Rui Jin is the first author. † Rui Jin and Yan Gao are joint corresponding authors.

---

## Abstract

**Background.** Studies of maternal exposures in neonatal intensive care usually identify exposure from diagnosis codes and estimate effects in complete cases, assuming that what is recorded does not depend on exposure or outcome. We asked how far that fails, what mechanism is required for bias, and how much of an exposure survives three measurement layers.

**Methods.** In MIMIC-III (7,992 admissions; 182 infants of diabetic mothers) we compared recording completeness by exposure group for two one-off measurements, and estimated the effect of maternal diabetes by complete-case analysis, imputation and weighting. We simulated recording that depends on group and, within group, on the outcome, calibrated it to the observed gap and inflation, and derived a closed form for the bias.

**Results.** Birth weight was recorded for 149 of 182 exposed infants (81.9%) and 4,799 of 7,810 others (61.4%), a gap of 20.4 percentage points. Complete-case analysis gave +702.1 g (95% CI 541.3 to 862.8) against +480.1 g by imputation and +491 to +500 g otherwise; the excess was 222 g, 31.6% of its own value (95% CI 21% to 39% by paired bootstrap), and because most of it came from covariate composition the corrected estimates are upper bounds. A gap alone produced no bias when recording was independent of outcome within group: the bias is σ²·E(w′)/E(w), which vanishes when the gradient is zero, whatever the gap, and the approximation matched the simulation to 0.7 percentage points. Head circumference, with a gap of 11.1 points, showed 7% inflation (95% CI −2 to 16). In MIMIC-IV, where birth weight is a DRG band recorded for 95.5% of admissions, the gap was 1.6 points and complete-case and weighted estimates agreed to the third decimal. Maternal hypertension was documented in 0 of 7,992 admissions by code, 542 (6.8%) by text and 0 by linkage, against 19.5% in a registry: codes understated it 28-fold, the attainable layer 2.9-fold. The hypertension pathway was untestable (14 infants).

**Conclusions.** The two biases compound; what drives the bias is who is recorded within a group, not how unequally the groups are recorded.

**Keywords:** electronic health records; measurement error; missing data; complete-case analysis; multiple imputation; phenotyping; neonatal intensive care

---

## Background

Electronic health record (EHR) studies in perinatal and neonatal research are attractive for the obvious reasons: large samples, real-world exposure, outcomes recorded at the point of care. They are also subject to two failures that are easy to overlook because they leave no visible trace in a results table. The first is ascertainment: an exposure that exists in the clinical record may be absent from the coded fields, present only in narrative text, or present nowhere that can be linked to the infant [1, 2]. The second is recording completeness: an outcome that is measured for most patients may be measured for systematically different subsets, and a complete-case analysis silently restricts the sample to those subsets [3, 4].

Both failures are usually discussed as caveats. They are better treated as quantities. How much of the exposure does each layer recover, and against what denominator? How much does complete-case analysis inflate the estimate, and in which direction? Under what conditions does a recording difference actually bias an estimate — since it is widely assumed, incorrectly, that any differential missingness does so.

We address these questions in a database that is unusually well suited to them because both failures occur in it at the same time and in the same direction. MIMIC-III contains 7,992 neonatal intensive-care admissions [5]. It has no maternal records and no mother–infant linkage, so maternal exposures must be inferred from the infant's record. For maternal diabetes this is possible through a newborn-side proxy code; for maternal hypertensive disease it is not possible at the code layer at all, because the relevant codes are assigned to the mother. At the same time, birth weight — the outcome of interest — is missing for more than a third of admissions, and missing non-randomly with respect to the exposure.

The clinical motivation is not incidental. Maternal diabetes raises birth weight and hypertensive disorders of pregnancy lower it, and both are common in preterm infants [6, 7]; they co-occur often enough that their joint effect has been examined for composite obstetric outcomes [8]. A database that can see the first exposure and cannot see the second, while losing the outcome differentially, will produce a literature in which one pathway is repeatedly confirmed and the other is repeatedly absent — not because of biology but because of measurement. Our aim is to make that mechanism explicit and quantifiable, and to give a small set of reporting quantities that would expose it in any similar study. What we add is a derivation, a demonstration and a decomposition: a one-line expression for the bias under a logistic recording model, which shows that the quantity usually reported as its cause is not the quantity that causes it; the demonstration of that claim in a real database; and the arithmetic showing how little of a conventional 'correction' corrects for missingness at all. The expression earns its place because it replaces a simulation with a formula: it returns the direction and the magnitude of the bias from the recording parameters alone, and it shows that the between-group gap in recording — the quantity almost always reported — is neither necessary nor sufficient. The identity is standard selection algebra; the contribution is not a new estimator but an evaluation of a standard analytic practice — what follows from writing the recording model down for a birth-weight field, and what it implies for the default of complete-case analysis. The clinical counterpart of the analysis below — whether maternal diabetes and hypertensive disease act as opposing pathways on birth weight, and what happens when both are present — is reported in a companion paper, which takes the corrected estimate established here as one of its three sources of evidence.

## Methods

### Data source and study population

MIMIC-III v1.4 is a de-identified critical-care database from the Beth Israel Deaconess Medical Center, 2001–2012, containing 61,532 intensive-care stays, of which 7,992 are neonatal (first care unit NICU) [5]. The analysis used the neonatal subset throughout. Access was granted after PhysioNet credentialing (record jin449378708; data use agreement accepted 31 March 2020). Reporting follows STROBE [9] and, for the record-based components, RECORD [10].

### Exposure constructs and the three measurement layers

Each construct was queried at three layers, defined by the question the layer can answer rather than by the table it lives in:

- **Layer 1, diagnosis code.** Is the construct present in coded diagnosis fields? Maternal hypertensive disease was queried as ICD-9 642.x and maternal diabetes as ICD-9 648.0x on the neonatal record; the newborn-side proxies were ICD-9 775.0 (infant of a diabetic mother) and ICD-9 760.0 (hypertension affecting the fetus or newborn). Administrative admission text (`admissions.diagnosis`) was searched as part of this layer because it is a coded, non-narrative field.
- **Layer 2, clinical text.** Is the construct present in narrative notes? Regular-expression search across all `noteevents` text for pre-eclampsia, eclampsia, gestational hypertension and pregnancy-induced hypertension; and separately for gestational diabetes and infant-of-diabetic-mother phrasing.
- **Layer 3, mother–infant linkage.** Can the exposure and the outcome be attached to the same pregnancy through a structured maternal record? This layer requires either a maternal record linked to the infant or a structured maternal diagnosis carried on the infant's record.

A layer was classified as usable only if it both captured the construct and allowed it to be attached to the outcome; a construct detected but not attachable was recorded as unusable rather than as present. The three layers are shown in Figure 1, and the crosswalk from each construct to its query, table, field and code is given in Additional file 1: Table S1.

### Second database

The layer queries were repeated in MIMIC-IV v1.0, which covers the same hospital a decade later and contains both adult obstetric admissions and a neonatal module of 61,627 NICU admissions [11]. MIMIC-IV records ICD-9 codes before October 2015 and ICD-10 codes after, so the same construct can be queried in both coding systems within one database — a property MIMIC-III does not have.

The database also carries a second form of the outcome. Birth weight is not charted there, but it is recorded indirectly: the APR-DRG allocation for every neonatal admission names a birth-weight band (above 2,499 g, then 500 g steps down to 500–749 g and 500 g or less). Of 13,729 admissions to a neonatal intensive-care unit, 13,112 (95.5%) carry such a band. We treated the band as an ordinal outcome and repeated the complete-case and weighted contrast on it, with the same exposure definition (ICD-9 775.0 or ICD-10 P70.0/P70.1) and adjustment for preterm coding and calendar year. Gestational age is not available in this module, so the adjustment is coarser than in MIMIC-III; that limitation is relevant to the size of the estimate, not to whether the complete-case bias appears.

### Structured reference

Because a prevalence cannot be interpreted without a denominator, the same constructs were counted in a cohort in which they are structured maternal variables on the infant's own record: 384 infants born before 32 weeks' gestation or below 1,500 g at site 072 of the Chinese Neonatal Network (CHNN) [12]. There, `Diabetics` and `HypertensionPreclampsia` are recorded by the contributing site and require no inference. This cohort is not offered as an external validation of MIMIC-III — the populations differ — but as the reference against which the loss of information at each layer can be scaled.

### Recording completeness and the effect estimate

Birth weight was taken from `chartevents` itemid 3723 (Birth Weight), which is charted in kilograms, restricted to 0.3–7.0 kg and converted to grams, and aggregated to the infant as the lowest recorded value. Itemid 3580 (Present Weight) was not used: it tracks current rather than birth weight, and including it would have mixed a postnatal measurement into the outcome. Recording completeness was computed separately for infants of diabetic mothers and for all other neonates, and the difference expressed in percentage points (Δp).

The effect of maternal diabetes on birth weight was estimated four ways: complete case, unadjusted; complete case, adjusted for gestational-age band, sex and calendar year; multiple imputation with chained equations (M = 20, Rubin's rules) on the full 7,992 admissions [13]; and inverse-probability weighting for being a complete case, with weights estimated on all 7,992 admissions and applied to the complete-case sample (n = 4,948) [14]. Gestational-age bands were derived from ICD-9 765.2x and 765.0x. The charted free-text gestational-age field was not used as a continuous variable because it mixes gestational age with postmenstrual-age text.

Confidence intervals for the four estimators are analytic. The excess of the complete-case over the corrected estimate is not: both are computed from the same admissions and are strongly correlated, so combining their standard errors would misstate the uncertainty of their difference. That excess was therefore given a paired bootstrap over admissions — 2,000 resamples with replacement, with the complete-case and weighted estimates recomputed in every resample and a percentile interval taken from the replicate distribution. The same device was applied to head circumference, so the two outcomes are presented on one footing.

### Simulation: what kind of missingness produces inflation

A simulation was built to separate two mechanisms that are often conflated. In each replicate, birth weight was drawn for 7,992 infants (182 exposed), with a true exposure difference fixed at the imputation estimate (+480.1 g) and a within-group SD of 600 g. The probability of the weight being missing was modelled as logistic(a_g + b_g·z), where z is birth weight centred at 3,300 g and scaled by 100 g, and a_g was solved numerically so that each group's mean missingness matched a target. The non-exposed gradient b_non was the free parameter; the exposed gradient was fixed at zero, reflecting more complete and less size-dependent recording in that group.

Two families were then compared. In the first, b_non = 0: recording differs between groups but not with the outcome within a group. In the second, b_non > 0: recording depends on the outcome within the group, with unequal strength between groups. b_non was calibrated so that the median simulated inflation equalled the observed inflation at the observed Δp; the calibrated value is a property of the data, not an assumption, and the sensitivity of the conclusion to it is shown by repeating the grid at b = 0.10 and b = 0.35 per 100 g. Each grid point used 300 replicates with a conditional-expectation estimator (no Bernoulli sampling), which removes Monte Carlo noise from the recorded-group means.

Fixing the exposed-group gradient at zero is an assumption, and a consequential one: if recording in the exposed group also depended on size, the contrast could move either way. A second grid therefore repeated the calculation at the observed gap with the exposed gradient set to +0.15, 0, −0.15 and −0.30 per 100 g while holding the unexposed gradient at its calibrated value (400 replicates per scenario).

### Analytic approximation

The simulation turns out not to be necessary to see the mechanism. Write w_g(Y) for the probability that a weight is recorded in group g. For Y ~ N(μ_g, σ²) and any bounded w, Stein's lemma gives E[Y·w(Y)] = μ_g·E[w(Y)] + σ²·E[w′(Y)], so the mean of the recorded subgroup is

    E[Y | recorded, g] = μ_g + σ²·E[w_g′(Y)] / E[w_g(Y)]        (1)

and the complete-case contrast is the true contrast plus σ²·[E(w₁′)/E(w₁) − E(w₀′)/E(w₀)]. With w_g(Y) = 1 − Λ(a_g + b_g·z) the derivative is w_g′ = −(b_g/100)·Λ(1 − Λ), so each group's bias is proportional to its own recording gradient, and the recording rate enters only through the denominator. The expectations in (1) were evaluated by numerical quadrature and compared with the simulation at every grid point. The normality assumption is relaxed in Additional file 1: Table S12, where the same identity is re-expressed for skewed and binary outcomes.

### Illustrative consequence: an untestable pathway

To show what the two failures cost in practice, the hypertensive pathway was estimated in the same database by the only route available at the code layer: ICD-9 760.0 on the neonatal record, against birth weight, unadjusted and adjusted for gestational-age band, sex and year, with stratification by gestational-age band.

### Software and ethics

Analyses used Python 3.13 (pandas, numpy, scipy, statsmodels); the simulation is reproduced in full in the analysis code and its console output is archived (Additional files 2 and 3). MIMIC-III and MIMIC-IV are de-identified, credential-controlled databases distributed under data use agreements; access was granted after PhysioNet credentialing (record jin449378708; agreements accepted 31 March 2020). The CHNN reference cohort is this centre's own returned site data, de-identified. The Chinese Neonatal Network database was approved by the Ethics Committee of Children's Hospital of Fudan University (CHFU 2018-296), recognised by all participating sites, with a waiver of informed consent; the secondary analysis of the site-072 return was approved by the Ethics Committee of Lianyungang Maternal and Child Health Hospital (approval no. 2026-XM-053).

## Results

### Recording completeness differs by exposure group

Birth weight was recorded for 149 of the 182 infants of diabetic mothers (81.9%) and for 4,799 of the 7,810 other neonates (61.4%); 3,044 admissions (38.1%) had no recorded weight (Table 1; the analysis set is shown in Additional file 4: Figure S1, and completeness by gestational-age band in Additional file 1: Table S2). The gap between groups was 20.4 percentage points, in the direction that favours the exposed group.

### Complete-case analysis inflates the estimate by a third

The four analytic approaches gave (Table 2, Figure 2, left panel; Additional file 1: Table S3): complete case unadjusted +702.1 g (95% CI 541.3 to 862.8); complete case adjusted +491.0 g (371.8 to 610.1; n = 4,504 after excluding 444 admissions without a gestational-age band); multiple imputation +480.1 g (324.3 to 636.0); and inverse-probability weighting +500.0 g (338.2 to 661.8). The two corrected estimates agree within 20 g. The unadjusted complete-case estimate exceeds them by 222 g, which is 31.6% of its own value, or 46.2% above the corrected estimate — the two percentages differ only in their denominator, and the choice of denominator should be stated whenever an "inflation" is reported. Paired bootstrapping over 2,000 resamples gave an excess of 203 g (95% CI 147 to 250) over the weighted estimate, or 28.9% of the complete-case value (95% CI 20.6% to 39.1%), positive in every replicate. Against imputation the excess is 20 g larger, at 222 g and 31.6%, because the imputation estimate sits 20 g below the weighted one; the interval is reported on the weighted basis because that is the comparator used for head circumference.

Adjustment alone moves the estimate by 211 g, because gestational age predicts both the exposure and the probability of being recorded. Most of the difference between the complete-case and corrected estimates is therefore carried by covariates rather than by the missingness model — a decomposition taken up below. That does not make adjustment a substitute for handling the missingness: it captures the channel through which selection operates, not the selection itself, and it cannot reach outcome dependence within a covariate stratum. The residual gap between the adjusted and imputed estimates (11 g) is small for the same reason.

### A recording gap alone does not bias the estimate

The simulation reproduced the observed inflation and, more importantly, showed what does and does not produce it (Figure 2, right panel; Additional file 1: Table S4 and Additional file 5: Figure S2). When recording depended on group but not on the outcome within group (b_non = 0), the median absolute bias across the whole grid of gaps from 0 to 35 percentage points was 0.55% (range −1.0% to +0.9%). A 35-point difference in recording completeness, with no outcome dependence, left the estimate essentially unbiased.

When recording depended on the outcome within the unexposed group, bias appeared and grew monotonically with the gap. The calibrated gradient was b_non = 0.20 per 100 g — in unexposed infants, each additional 100 g of birth weight carried about 18% lower odds that the weight was recorded — and at the observed gap of 20.4 points this gradient reproduced an inflation of 30.9% against 31.6% observed. The same gap produced 21% inflation at b = 0.10 per 100 g and 37% at b = 0.35. The calibration does not identify the gradient uniquely; it establishes that a mechanism of this shape is sufficient, and that a gap-only mechanism is not.

### Where the threshold lies

Two features of the grid matter for how results should be reported. First, at the calibrated gradient a gap of zero still produced 18.7% inflation, because the two groups were selected differently within themselves even when their overall recording rates were equal. Differential missingness between groups is therefore neither necessary nor sufficient for bias: what does the work is outcome-dependent recording within a group, and a gap of zero is no protection. Second, once a within-group gradient is present, inflation rises steeply with the gap: it exceeded 25% beyond about 10 percentage points at the calibrated gradient, and at 35 points it spanned 27.5% to 45.4% across the three gradients examined. Below 5 points the inflation was under 28% at every gradient.

### The conclusion does not depend on the exposed-group assumption

Holding the exposed-group gradient at zero was the one free assumption in the calibration, and relaxing it does not overturn the result (Additional file 1: Table S5). At the observed gap, with the unexposed gradient at its calibrated value, inflation was 21.4% when the exposed gradient was +0.15 per 100 g, 31.3% at zero, 39.2% at −0.15 and 42.7% at −0.30; every replicate in every scenario was positive. An opposite-direction gradient in the exposed group therefore raises the inflation rather than removing it, and no plausible value of that gradient brings the bias to zero.

### What the corrected estimates do and do not correct

The 222 g difference between the complete-case and corrected estimates invites the reading that imputation has recovered the true effect. It has not, and the arithmetic shows why. Of the 222 g, 211 g (95%) is removed simply by adjusting the complete-case estimate for gestational-age band, sex and calendar year; the remaining 11 g (5%) is removed by modelling the missingness. The correction is therefore overwhelmingly a correction for differential covariate composition among recorded infants, not for outcome-dependent recording.

This matters because the second component is the one that cannot be fixed this way. When the probability of a value being missing depends on that value, the data are missing not at random, and neither multiple imputation nor inverse-probability weighting is guaranteed to recover the true effect: imputation assumes that missingness is explainable by observed variables, and here the strongest predictor of missingness is the unobserved weight itself. What the corrected estimators do remove is the part of the bias carried by observed covariates; what they leave is the part carried by the weight itself.

The direction of what remains is known, however, and it is the same as the direction of the observed bias: unexposed infants who were heavier were less likely to have a weight recorded, so the recorded unexposed group is lighter than the true one and the exposure contrast is biased upward. The model-based estimates are therefore best described as upper bounds on the true effect, and the 31.6% as a property of this database at this recording pattern rather than a constant to be transferred elsewhere. Identifying the effect properly requires either a linked record in which the weight is recorded independently of its value, or an external source of outcome ascertainment; neither is available here.

### A closed form, and what it settles

The same picture follows analytically, and more sharply than the simulation gives it (Figure 2, dashed curves; Additional file 1: Table S6). Equation (1) implies that when b = 0 the bias is exactly zero at every recording gap, because E[w′] = 0 whenever the recording probability does not depend on the outcome; the small non-zero values the simulation produced at b = 0 (median 0.55%) are Monte Carlo noise around an exact zero, not evidence of bias. When b is not zero, the bias at a gap of zero is already σ²·E[w′]/E[w], which is why two groups can be equally incomplete and still differ.

The approximation reproduced the simulation at all 60 grid points, with a maximum absolute discrepancy of 0.7 percentage points where b > 0 and 1.0 points at b = 0, both within simulation error. Two consequences follow. A study does not need to simulate in order to know the sign of its bias: the sign is the sign of the within-group gradient, and the recording gap does not enter it. And the magnitude can be computed in one line for any assumed gradient, which makes the simulation a convenience rather than a requirement.

Two qualifications on the approximation should be stated. First, it assumes a normal outcome and a logistic recording model, but this is a convenience for the one-line expression rather than a condition for the mechanism: the identity generalises to any outcome distribution as bias = E[(Y−μ)·w(Y)]/E[w(Y)], of which equation (1) is the normal case by Stein's lemma, and for a binary outcome it reduces to p(1−p)[w(1)−w(0)]/E[w], requiring no derivative at all. Across gamma outcomes with skew 0.4–1.0 the normal form underestimated the magnitude of the bias by 2–11 g (about 3–4%) but preserved its sign, its independence of the recording gap and its order of magnitude; at b = 0 the generalised bias was zero at every gap (Additional file 1: Table S12). Second, it treats the gradient as known, which it is not: the expression says what a given gradient would cost, not what the gradient in a particular database is. That is precisely why the empirical anchor of the previous section is still needed, and why Table 3 asks for the recording pattern to be reported rather than assumed away.

### A second measurement in the same database

The same infants carry a second one-off measurement, recorded by the same staff in the same records: head circumference. Its recording gap is smaller — 68.5% of exposed against 57.4% of unexposed infants, 11.1 percentage points against 20.4 for birth weight — and so, if the gap were the mechanism, its inflation should be smaller too. Complete-case analysis gave +1.676 cm (SE 0.270) against +1.558 cm (SE 0.262) by inverse-probability weighting, an excess of 0.118 cm or 7.1% of the complete-case estimate (bootstrap 95% CI −2.2% to +16.0%; 94% of replicates positive; Additional file 1: Table S7, and the replicate values themselves in Additional file 6).

The two outcomes do not behave as a gap-driven mechanism would require. On the weighting basis used for both, the recording gap is 1.8 times larger for birth weight (20.4 against 11.1 points) but the inflation is 4.1 times larger (28.9% against 7.1%), and the two bootstrap intervals do not overlap (20.6% to 39.1% against −2.2% to +16.0%). The closed form says why: inflation depends on the within-group gradient, and a measurement that staff record less selectively has a smaller gradient at any gap. This comparison is within one database, so it cannot show that the mechanism replicates in another health system; what it does show is that the gap — the quantity usually reported — does not track the bias across two measurements made on the same infants in the same records.

### A second database, a different recording mechanism

MIMIC-IV records birth weight as an administrative band rather than as a charted value, and it records it almost always: 97.1% of exposed and 95.4% of unexposed admissions carried a band, a gap of 1.6 percentage points against 20.4 for the charted weight in MIMIC-III. The exposure is also three times as common here (546 admissions against 182), so the comparison has more power even though the outcome is coarser.

The bias behaved as Equation (1) predicts for an outcome with little within-band gradient. Among 13,112 admissions with a band, 11.9% of exposed and 20.2% of unexposed infants fell below 2,000 g. The complete-case odds ratio was 0.468 (95% CI 0.354 to 0.618); after weighting for being a complete case it was 0.467 (0.355 to 0.614), a difference in the third decimal place, and a proportional-odds estimate across the seven occupied bands gave 0.554 per band step (Additional file 1: Table S8).

Two things follow. The recording differential is not a property of one charting system or one coding era; it tracks how completely a field is filled in, and in this database the field is filled in for almost everyone, so the bias has nothing to work on. That is a useful boundary rather than a disappointment: a study using claims data with DRG birth-weight bands is substantially protected against this bias, and a study using charted weights is not, and the difference lies in the recording mechanism rather than in the outcome being measured.

### Layer-specific ascertainment

Querying maternal hypertensive disease at the three layers gave (Table 4, Figure 3; Additional file 1: Table S9): 0 of 7,992 admissions at the code layer, although 44 records in the whole database carry ICD-9 642.x, none of them neonatal; 542 admissions (6.8%) at the clinical-text layer, of which 506 also had a birth weight; and 0 at the linkage layer, because no mother–infant linkage exists in this database. In the structured reference cohort the same construct was present in 75 of 384 infants (19.5%).

The scale of the loss depends on the denominator chosen, and this is the practical point. Restricted to codes, and taking successively narrower denominators, the prevalence was 0.18% of all NICU admissions, 0.40% of preterm-coded admissions and 0.69% of admissions with a birth weight below 1,500 g — against 19.5% in the registry, a 28-fold discrepancy. Moving to the only layer that can see the construct reduces the discrepancy to 2.9-fold (6.8% against 19.5%). Neither number is an error in the usual sense: both are correct counts. They differ because the code layer cannot be used as a denominator for a construct it does not record.

The pattern is not specific to this database, and in one case it can be shown inside a single one. MIMIC-IV draws on the same hospital a decade later and contains both populations: 3,870 adult obstetric admissions and 61,627 neonatal admissions. The maternal codes appear on 3,870 obstetric records and on **none** of the neonatal records; what appears on the neonatal side is the proxy — 622 admissions coded 775.0 under ICD-9 and 773 coded P70.0 or P70.1 under ICD-10, 1,395 in all (Additional file 1: Table S10). The construct is recorded, in the same institution, on whichever patient the code belongs to, and the neonatal record is the wrong place to look for it.

That replication settles two things the single-database result could not. The failure is not an artefact of ICD-9, because it persists in a second database in which ICD-10 codes are also available and the exposed group is seven times larger. And it is not a small-sample artefact, because the zero is over 61,627 admissions. In the adult databases the complementary case holds: eICU carries 853 maternal codes and no infant at all, and a Chinese paediatric database carries 1,432 preterm codes and not one maternal diagnosis. Wherever the construct and the outcome sit on different patients, the layer that would join them is the one that is absent.

### The exposure the code layer misses entirely

The diabetes construct shows the same pattern in a milder form. The newborn-side proxy code identified 181 admissions (2.26%) while narrative text identified 446 (5.58%). Here the code layer is not absent but partial, which is the more dangerous situation: a code-based prevalence of 2.26% looks like a plausible number and would not prompt the question that a zero would.

### Consequence: a pathway that cannot be tested

The hypertensive pathway, estimated by the only code available (ICD-9 760.0), rested on 14 infants. The unadjusted difference was −686.6 g (95% CI −978.6 to −394.6; d = −0.74) — an implausibly large effect that reflects the severity of the cases that received the code rather than the effect of the exposure. Adjustment for gestational-age band, sex and year reduced it to −281.8 g (−738.5 to +174.8; P = 0.23), with a minimum detectable effect at 80% power of 417 g (Additional file 1: Table S11). Stratification was not possible: the four gestational-age bands contained 2, 3, 1 and 0–1 exposed infants, with minimum detectable effects of 188 g, 1,206 g and undefined. The pathway is therefore not "null" in this database; it is unmeasured, and the correct report is that it could not be tested.

This is the compounding we set out to describe. The exposure invisible to the code layer is the same exposure whose effect the literature most often fails to detect, and in this database the outcome is additionally missing more often in exactly the group that would have supplied the contrast.

## Discussion

### Principal findings

In a neonatal intensive-care database, complete-case analysis of the effect of maternal diabetes on birth weight overestimated it by 222 g — 31.6% of the complete-case value (95% CI 21% to 39%) — because birth weight was recorded 20.4 percentage points more often in exposed infants. Adjustment for covariates accounted for 95% of that difference; modelling the missingness accounted for the remaining 5%. The correction is therefore mainly one for differential composition, and because the remainder is not identifiable here, the corrected estimates are upper bounds. Simulation showed that the gap alone is not sufficient: bias requires recording that depends on the outcome within a group, at about 18% lower odds per 100 g, and the magnitude is bracketed between 21% and 43% across plausible exposed-group patterns. Ascertainment of maternal hypertensive disease was 0% by code, 6.8% by text and impossible by linkage, against 19.5% in a structured registry — 28 times rarer by code, 2.9 times rarer at the attainable layer — so the hypertensive pathway could not be tested while the diabetic pathway could. In a second database from the same institution, where the outcome is a birth-weight band recorded for 95.5% of admissions, the gap was 1.6 points and the bias was absent: the same mechanism with almost nothing to act on.

### The gap is a marker, not the mechanism

The most transferable finding is negative and slightly counter-intuitive: differential recording between exposure groups does not, by itself, bias a complete-case estimate. If missingness depends on group only — which is what "differential missingness" usually means in a limitations paragraph — the recorded subsample in each group is a random subsample of that group, and the contrast survives. Bias requires that within a group the probability of being recorded depends on the outcome, and that this dependence differs between groups. The simulation shows it in both directions: unequal recording rates with no within-group gradient left the estimate unbiased at every gap up to 35 points, and equal rates with unequal gradients inflated it by 18.7%.

This changes what a study should report. "Birth weight was missing in 38% of records, similarly across groups" is reassuring but uninformative; "recorded for 82% of exposed and 61% of unexposed infants, and larger infants were less likely to have a weight recorded" lets a reader judge the estimate. We would suggest the recording gap, by exposure group, become a standard item in EHR-based perinatal studies, as a baseline table already is.

### Denominators, layers and the appearance of rarity

The ascertainment results make a related point about prevalence. A construct can be counted correctly and still be reported wrongly, if the denominator belongs to a different layer than the numerator. Maternal hypertension here is 0% of NICU admissions by code and 6.8% by text; both are accurate about their own layer, and the second describes the clinical population. The 28-fold figure is not an error rate but the ratio of a true prevalence to an artefact of layer choice.

The corollary is that a zero is safer than a small number. An investigator who queries 642.x and finds nothing will suspect the query. An investigator who queries a newborn-side proxy and finds 2.26% will not, and will proceed. Partial ascertainment is therefore more hazardous than absent ascertainment, which is an argument for reporting the layer alongside every prevalence rather than leaving it to the methods section.

The cross-database pattern sharpens it. In MIMIC-IV the same construct appears 3,870 times on obstetric admissions and never on a neonatal one from the same institution: where only the mother is a patient the codes are present and the infant is absent, and the reverse holds elsewhere. The problem is not that these databases measure maternal exposures badly but that they record them on a different patient, so an infant-only record depends on a proxy, and the performance of that proxy — not the sample size — is the binding constraint.

### What the text layer is and is not

The clinical-text layer recovers most of what codes lose, and our results are not an endorsement of text mining without qualification. Text-derived exposure has no natural denominator — the 6.8% is a proportion of admissions with notes, and the note corpus is itself shaped by who was admitted and for how long. Nor is it validated: without linkage a regex match cannot be checked against a maternal diagnosis, so sensitivity and specificity are unknown and 6.8% is a lower bound on documentation, not a prevalence. What the layer does provide is enough exposure to make an analysis possible.

### Relation to previous work

The problems themselves are well described: EHR data are shaped by clinical and administrative processes rather than by research requirements [1, 15], code-based phenotypes vary widely in performance [2], and complete-case analysis is biased when missingness depends on the outcome [3, 4]; the standard remedies are established [13, 14]. Less often done is quantifying, in one database, how large the two problems are together, and separating the mechanism that matters from the one that merely looks as though it should.

Independent evidence from a different setting supports the mechanism rather than a particular direction of the bias. In a population-representative cohort in Côte d'Ivoire (7,542 monitored pregnancies, 7,325 live births) with 38.4% of birth weights unobserved — almost the same missingness as the 38.1% here — Koné and colleagues [16] compared complete-case analysis, multiple imputation, and a Heckman selection model for the effect of antenatal supplementation on birth weight. Under outcome-dependent missingness, complete-case analysis (+22.5 g, 95% CI -13.7 to 58.7) and multiple imputation (+22.4 g) were both attenuated and non-significant, whereas the Heckman model gave +53.2 g (95% CI 12.7 to 93.6, P = 0.010). The bias there was downward, whereas ours is upward — which is precisely what the mechanism predicts: the sign of the complete-case distortion is set by the within-group outcome-recording gradient, not by the difference in recording rates between exposure groups, so gradients of opposite sign push the estimate in opposite directions. That application is not a replication of our estimate (different population, exposure, and outcome source), but it provides independent empirical support, in the same journal, for the claim that outcome-dependent missingness biases complete-case and imputation estimates and that its direction is not determined by the coverage gap alone.

### Limitations

Four limitations are structural and cannot be removed by collecting more of the same data. First, this is one American centre's records, from 2001–2012 in MIMIC-III and 2008–2019 in MIMIC-IV; coding practice, note style and admission thresholds have all changed, so the magnitudes should not be transported elsewhere without re-estimation. Two eras and two recording mechanisms at one institution are a stronger test than one, but they are still one institution, and the population and case mix are shared. Second, the reference prevalence comes from a Chinese cohort of extremely preterm infants, not from the MIMIC-III population; it scales the loss of information, it does not estimate the true American prevalence. Third, the simulation is a model, and its calibrated gradient is one value consistent with the observed inflation rather than the true one, which is why the grid is reported at three gradients. Fourth, the text layer cannot be validated without linkage, so its sensitivity and specificity remain unknown. The second outcome and the second database strengthen the claim about the mechanism but not about the magnitude: the head-circumference comparison is within one database, and the MIMIC-IV band is coarser than the charted weight and lacks gestational age, so neither shows that the 31.6% would reproduce elsewhere.

Five limitations could be removed with further work. The hypertensive pathway would become testable with a database carrying maternal records or a mother–infant link, and the required sample is not large: the minimum detectable effect of 417 g at 14 exposed infants would fall to about 100 g with roughly 250 exposed infants, which a linked population database would supply. The simulation could be extended to exposures measured with error as well as outcomes measured incompletely, since the two interact and we have treated them separately. A quantitative bias analysis could be run in the study itself rather than in a simulation, giving an adjusted estimate with a bias interval. The code-layer performance could be benchmarked against a chart review, which would convert our lower bound into a sensitivity. And the recording gap could be examined over calendar time, since coding completeness improved across the study period and a time-varying gap would change the appropriate analysis.

## Conclusions

In a large neonatal database, the exposure that diagnosis codes could not see was also the exposure whose outcome was most often missing, and the two failures pushed estimates in the same direction. Complete-case analysis inflated the estimable pathway by a third; the non-estimable pathway produced either an implausibly large effect or an uninformative null, depending on adjustment. Neither is visible in a conventional results table. Reporting the recording gap by exposure group, the measurement layer behind every prevalence, and one estimate corrected for the missingness would make both visible, at a cost of three numbers per analysis.

## Declarations

**Ethics approval and consent to participate.** MIMIC-III and MIMIC-IV are de-identified, credential-controlled databases distributed under data use agreements; access was granted after completion of the PhysioNet credentialing process (record jin449378708; agreements accepted 31 March 2020). The CHNN reference cohort is this centre's returned site-072 data, de-identified. The network database was approved by the Ethics Committee of Children's Hospital of Fudan University (CHFU 2018-296) and the secondary analysis of the site-072 return by the Ethics Committee of Lianyungang Maternal and Child Health Hospital (approval no. 2026-XM-053), both with a waiver of informed consent.

**Consent for publication.** Not applicable.

**Availability of data and materials.** The datasets supporting the conclusions of this article are included within the article and its additional files, with the exceptions listed below. MIMIC-III v1.4 [5] and MIMIC-IV v1.0 [11] are available from PhysioNet (https://physionet.org) under data use agreements and cannot be redistributed; the item identifiers, DRG band definitions and code lists used to derive every variable are given in the analysis code (Additional file 2). Analysis code, the simulation script, the calibrated grid and the archived console output are provided as Additional files 2 and 3, and the simulation can be re-run from the published parameters alone. The machine-readable result files — the 2,000 bootstrap replicates and the four simulation grids — are provided as Additional file 6, and the source, version and access route for every dataset used are listed in Additional file 7. The CHNN site-072 return is available from the corresponding author on reasonable request and subject to the registry's data-sharing terms. The analysis code is archived in a citable, versioned Zenodo release (DOI `10.5281/zenodo.25561170`); the archived version corresponds to the code supplied as Additional file 2.

**Competing interests.** The authors declare that they have no competing interests.

**Funding.** This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors.

**Authors' contributions.** RJ conceived the study, designed the measurement framework and drafted the manuscript. XZ extracted and verified the record-level data used in the ascertainment queries and contributed to data curation. SY performed the audit of the admission-date fields and contributed to data curation. LX carried out the statistical analysis and the simulation. YG supervised the study and critically revised the manuscript. All authors read and approved the final manuscript.

**Acknowledgements.** The authors thank the Chinese Neonatal Network for the return of this centre's site-072 records. The CHNN was not involved in the design, analysis, interpretation or writing of this report.

**Use of artificial intelligence.** No large language model was used to generate the data, the analyses or the conclusions. Language-editing assistance was limited to readability and did not affect the data, analyses or interpretation. The authors reviewed and take full responsibility for the content.

## References

1. Hripcsak G, Albers DJ. Next-generation phenotyping of electronic health records. J Am Med Inform Assoc. 2013;20:117–21.
2. Agniel D, Kohane IS, Weber GM. Biases in electronic health record data due to processes within the healthcare system: retrospective observational study. BMJ. 2018;360:k1479.
3. Sterne JAC, White IR, Carlin JB, et al. Multiple imputation for missing data in epidemiological and clinical research: potential and pitfalls. BMJ. 2009;338:b2393.
4. Little RJA, Rubin DB. Statistical Analysis with Missing Data. 3rd ed. Hoboken: Wiley; 2019.
5. Johnson AEW, Pollard TJ, Shen L, Lehman LH, Feng M, Ghassemi M, et al. MIMIC-III, a freely accessible critical care database. Sci Data. 2016;3:160035. doi:10.1038/sdata.2016.35
6. Metzger BE, Lowe LP, Dyer AR, et al. Hyperglycemia and adverse pregnancy outcomes. N Engl J Med. 2008;358:1991–2002.
7. Ge J, Gu X, Jiang S, Yang L, Li X, Jiang S, et al. Impact of hypertensive disorders of pregnancy on neonatal outcomes among infants born at 24+0–31+6 weeks' gestation in China: a multicenter cohort study. Front Pediatr. 2023;11:1005383. doi:10.3389/fped.2023.1005383
8. Shao J, Li X, Wang L, Dong B. Impact of gestational diabetes mellitus and hypertensive disorders of pregnancy on adverse pregnancy outcomes: a retrospective cohort study. Front Endocrinol. 2026;17:1805525. doi:10.3389/fendo.2026.1805525
9. Vandenbroucke JP, von Elm E, Altman DG, et al. Strengthening the Reporting of Observational Studies in Epidemiology (STROBE): explanation and elaboration. Int J Surg. 2014;12:1500–24.
10. Benchimol EI, Smeeth L, Guttmann A, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12:e1001885.
11. Johnson AEW, Bulgarelli L, Shen L, Gayles A, Shammout A, Horng S, et al. MIMIC-IV, a freely accessible electronic health record dataset. Sci Data. 2023;10:1. doi:10.1038/s41597-022-01899-x
12. Hei M, Li X, Shi Y, Cao Y, Sun J, Wu H, et al. Chinese Neonatal Network: a national protocol for collaborative research and quality improvement in neonatal care. BMJ Open. 2022;12:e051175. doi:10.1136/bmjopen-2021-051175
13. White IR, Royston P, Wood AM. Multiple imputation using chained equations: issues and guidance for practice. Stat Med. 2011;30:377–99.
14. Seaman SR, White IR. Review of inverse probability weighting for dealing with missing data. Stat Methods Med Res. 2013;22:278–95.
15. Farmer R, Mathur R, Bhaskaran K, et al. Promises and pitfalls of electronic health record analysis. Diabetologia. 2018;61:1191–8.
16. Koné S, Bonfoh B, Dao D, Koné I, Fink G. Heckman-type selection models to obtain unbiased estimates with missing measures outcome: theoretical considerations and an application to missing birth weight data. BMC Med Res Methodol. 2019;19:231. doi:10.1186/s12874-019-0840-7

## Tables

**Table 1.** Birth-weight recording completeness by exposure group in MIMIC-III (7,992 neonatal admissions).

| Group | Admissions | Weight recorded | Weight missing | Recorded (%) |
|---|---|---|---|---|
| Infants of diabetic mothers | 182 | 149 | 33 | 81.9 |
| All other neonates | 7,810 | 4,799 | 3,011 | 61.4 |
| Total | 7,992 | 4,948 | 3,044 | 61.9 |

Recording gap Δp = 20.4 percentage points. The 182 infants correspond to 181 distinct admissions; the difference arises because one admission contributed two infant-level records.

**Table 2.** Effect of maternal diabetes on birth weight under four analytic approaches.

| Approach | Effect (g) | 95% CI | n | Comment |
|---|---|---|---|---|
| Complete case, unadjusted | +702.1 | 541.3 to 862.8 | 4,948 | 149 exposed against 4,799 |
| Complete case, adjusted | +491.0 | 371.8 to 610.1 | 4,504 | gestational-age band, sex, year |
| Multiple imputation (M = 20) | +480.1 | 324.3 to 636.0 | 7,992 | chained equations, Rubin's rules |
| Inverse-probability weighting | +500.0 | 338.2 to 661.8 | 7,992 | weights estimated on all 7,992; applied to complete cases (n = 4,948) |

Complete-case unadjusted exceeds the corrected estimates by 222 g: 31.6% of its own value, 46.2% of the corrected value. Paired bootstrap 95% CI for the excess 147 to 250 g, or 20.6% to 39.1% against the weighted estimate, positive in 2,000 of 2,000 resamples.

**Table 3.** Three quantities that would expose both problems in any comparable study.

| Quantity | Why it is the one to report | MIMIC-III value | Effect of omitting it |
|---|---|---|---|
| Completeness of the outcome, by exposure group | It is the only observable marker of the recording process; a single overall missingness figure conceals the gap | 81.9% exposed vs 61.4% unexposed (Δp = 20.4 points) | A "38% missing, similar across groups" statement would be reassuring but false |
| The measurement layer behind every prevalence | A prevalence is defined by its numerator's layer, and layers are not interchangeable | maternal hypertension 0% (code), 6.8% (text), unobtainable (linkage), 19.5% (registry) | Code-only figures understate the exposure 28-fold and can convert a testable pathway into an untestable one |
| At least one estimate that does not condition on completeness, with its assumption stated | Complete-case analysis is a choice, not a default; the corrected estimate bounds the answer even when it does not identify it | +702.1 g (complete case) against +480.1 g (imputation), +491.0 g (adjusted), +500.0 g (IPW) | The reported effect is 31.6% too large and the direction of the error, though predictable, is invisible |

The fourth column gives what this database returns for each. None of the three is expensive: all are computable from data already in hand at the point of analysis, and the third requires only that a second estimator be run alongside the first.

**Table 4.** Ascertainment of maternal exposures by measurement layer in MIMIC-III.

| Layer | Query | Maternal hypertension | Maternal diabetes |
|---|---|---|---|
| L1 diagnosis code | ICD-9 642.x / 648.0x on neonatal record | 0 / 7,992 (0%) | 0 / 7,992 (0%) |
| L1 code, newborn proxy | ICD-9 775.0 / 760.0 | 14 / 7,992 (0.18%) | 181 / 7,992 (2.26%) |
| L2 clinical text | regex across all note text | 542 / 7,992 (6.78%) | 446 / 7,992 (5.58%) |
| L2 with outcome attached | text-positive and weight recorded | 506 / 7,992 (6.33%) | — |
| L3 mother–infant linkage | structured maternal diagnosis | 0 (no linkage exists) | 0 (no linkage exists) |
| Structured reference | CHNN site 072, maternal variable | 75 / 384 (19.53%) | 60 / 384 (15.63%) |

The code layer understates the reference prevalence 28-fold (0.69% against 19.53% in the narrowest code-only denominator); the text layer understates it 2.9-fold.

## Figure legends

**Figure 1. The same construct at three measurement layers.** Each band states the question the layer can answer, the query used, what it returned and how the result should be read. A layer counted as usable only if it captured the construct and allowed it to be attached to the outcome.

**Figure 2. Complete-case inflation.** Left: the effect of maternal diabetes on birth weight estimated four ways, with 95% confidence intervals; the dotted line marks the imputation estimate and the arrow the 222 g (31.6%) by which the complete-case estimate exceeds it. Right: inflation as a function of the recording gap between groups, at four recording gradients. Coloured lines are simulated medians, the shaded band is the 95% simulation interval at the calibrated gradient, thin black dashed lines are the closed-form approximation of Equation (1) and lie on top of the simulated curves, the dotted grey line is the null mechanism (recording independent of outcome within group), and the star is the observed MIMIC-III value.

**Figure 3. Ascertainment depends on the denominator and on the layer.** Left: maternal hypertension as a proportion of successively narrower code-based denominators, against the structured registry — the 28-fold discrepancy. Right: the same construct layer by layer within one database, against the same registry — the 2.9-fold discrepancy once the attainable layer is used.

**Additional file 4: Figure S1. Study flow.** Identification of the analysis set, the recording gap, and the ascertainment query at each layer.

**Additional file 5: Figure S2. The simulation grid.** The full simulation grid at four recording gradients, with the 95% simulation interval and the observed value.

## Additional files

**Additional file 1.** *File format:* XLSX. *Title:* Tables S1–S12. *Description:* S1, crosswalk from construct to layer to query, table, field and code, with the usability classification; S2, recording completeness by exposure group with the gestational-age band distribution; S3, the four estimators with standard errors, sample sizes and both percentage expressions of the inflation; S4, the full simulation grid; S5, sensitivity of the inflation to the recording gradient in the exposed group; S6, the closed-form approximation against the simulation at all 60 grid points; S7, the two one-off measurements compared, with the bootstrap interval; S8, the second database (MIMIC-IV birth-weight DRG band); S9, ascertainment by database and layer, including the comparison databases; S10, the layer failure in two databases and two coding systems; S11, the hypertension arm in detail, with the minimum detectable effect for each stratum; S12, the generalised bias identity for skewed and binary outcomes with the simulation check.

**Additional file 2.** *File format:* ZIP. *Title:* Analysis code (Python 3.13). *Description:* Every script used to derive the variables, fit the models, run the simulation and generate the figures and tables, with the item identifiers, DRG band definitions and code lists needed to reproduce them from the source databases, and the simulation seeds.

**Additional file 3.** *File format:* PDF. *Title:* Frozen console run logs. *Description:* Unedited console output of the analysis pipeline, as run.

**Additional file 4.** *File format:* PDF. *Title:* Figure S1. Study flow. *Description:* Identification of the analysis set, the recording gap, and the ascertainment query at each layer.

**Additional file 5.** *File format:* PDF. *Title:* Figure S2. The simulation grid. *Description:* The full simulation grid at four recording gradients, with the 95% simulation interval and the observed value.

**Additional file 6.** *File format:* ZIP. *Title:* Machine-readable result files. *Description:* The 2,000 paired-bootstrap replicates for birth weight (complete-case and weighted estimate, excess and inflation in each resample) and the four simulation grids, as comma-separated values.

**Additional file 7.** *File format:* XLSX. *Title:* Data sources and availability. *Description:* Source, version, file name, access route and licence for every dataset used.
