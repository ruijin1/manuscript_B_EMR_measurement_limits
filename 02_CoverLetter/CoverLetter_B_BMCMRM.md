# Cover letter

**To:** The Editors, *BMC Medical Research Methodology*

**Manuscript type:** Research article

**Title:** How electronic health records under-measure maternal exposures: differential recording completeness, layer-specific ascertainment, and the inflation of complete-case estimates

**Authors:** Rui Jin, Xingyu Zhang, Shouhong Yang, Lu Xu, Yan Gao

Dear Editors,

We submit the above manuscript for consideration as a research article in *BMC Medical Research Methodology*, for the collection *Real-world evidence and data quality in healthcare*. The fit is close: the paper is an empirical study of how the provenance and completeness of routinely collected data change the estimates drawn from them, which is the subject of that collection. The collection asks for evaluation and validation of existing approaches rather than clinical findings; this paper is of that kind — an evaluation of the two defaults of real-world evidence generation, code-based ascertainment and complete-case analysis, with the recording parameters that determine when each fails.

**What the paper asks.** Two decisions are made silently in almost every electronic-health-record study of maternal exposures: exposure is identified from diagnosis codes, and effects are estimated in complete cases. Both assume that what is recorded does not depend on the exposure or the outcome. We asked how far that assumption fails, what mechanism is actually required for it to bias an estimate, and how much of an exposure survives each of three measurement layers — codes, clinical text, and mother–infant linkage.

**What we found.** Four results, in increasing order of general interest.

Complete-case analysis of the effect of maternal diabetes on birth weight in MIMIC-III overestimated that effect by 222 g, or 31.6%, because birth weight was recorded for 81.9% of exposed and 61.4% of unexposed infants.

Simulation showed that the recording gap alone does not produce this. With recording depending on group but not on the outcome within a group, a gap of 35 percentage points left the estimate unbiased; with equal recording rates but unequal within-group outcome dependence, the estimate was inflated by 18.7%. The gap is a marker; the within-group gradient is the mechanism. This distinction matters practically, because "differential missingness" in a limitations paragraph usually means the version that does no harm.

Ascertainment of maternal hypertensive disease was 0% at the code layer, 6.8% at the text layer and impossible by linkage, against 19.5% in a structured registry. Code-based identification made the exposure appear 28 times rarer; the attainable layer reduced this to 2.9-fold. Across four databases the pattern was the same and the reason was structural: maternal codes are abundant where the mother is the patient and absent where the infant is, so the exposure and the outcome are recorded on different patients. The consequence in the study database was that the hypertensive pathway could not be tested at all — 14 exposed infants, an adjusted interval spanning zero.

Finally, we asked whether the differential is a property of one charting system. MIMIC-IV covers the same hospital a decade later, in the ICD-10 era, and does not chart birth weight at all: it records an administrative APR-DRG birth-weight band, present for 95.5% of neonatal admissions. There the recording gap was 1.6 percentage points rather than 20.4, and the complete-case and weighted odds ratios agreed to the third decimal (0.468 against 0.467). That is the closed form working in both directions — where a field is filled in for almost everyone, there is no within-group gradient for the selection to act on. The corollary is useful to readers on its own: studies built on claims data with DRG birth-weight bands are substantially protected against this bias, and studies built on charted weights are not.

**Why *BMC Medical Research Methodology*.** The journal's scope names "empirical studies of the associations between choice of methodology and study outcomes", which is what this paper is. It is about how measurement choices produce findings rather than about the findings themselves, and it is written to give other analysts three reportable quantities: the recording gap by exposure group, the layer behind every prevalence, and an estimate corrected for the missingness. Each is cheap and each is currently absent from most papers of this type. The simulation is fully reproducible from the published parameters and is supplied as code, as is the script that produces the closed-form comparison and the second-database analysis.

**What we have tried to avoid.** We do not claim that text mining solves the problem, because the text layer has no natural denominator and cannot be validated without linkage; we report its yield as a lower bound on documentation. We do not present the calibrated recording gradient as identified, and we show the grid at three gradients so the dependence is visible. And we separate limitations that further data would remove from those that are structural, rather than listing eighteen of them.

**Related manuscript.** A companion manuscript from the same project, submitted separately, reports the clinical analysis for which these records were used: opposing maternal metabolic pathways and birth weight in extremely preterm infants. The two papers share the MIMIC-III extract (7,992 neonatal admissions) and the CHNN return, so the overlap is confined to the data source. This paper reports the measurement properties, the ascertainment of each exposure by layer, and the bias analysis; the companion reports the four-group clinical analysis and uses one estimate from this paper as an input. No finding is reported in both, and the derivation and estimator comparison appear only here. Neither paper has been published, and neither is under consideration elsewhere.

**Declarations.** The manuscript is not under consideration elsewhere and has not been published. All authors have read and approved the submission and declare no competing interests. MIMIC-III and MIMIC-IV are de-identified and distributed under data use agreements; the institutional ethics committee has confirmed that secondary analysis of anonymised public data does not require ethical review. No specific funding. No large language model was used to generate data, analyses or conclusions; language-editing assistance was limited to readability and is disclosed in the manuscript. Seven additional files accompany the submission (Additional file 1, supplementary tables S1–S11; 2, analysis code; 3, console run logs; 4 and 5, supplementary figures; 6, machine-readable result files; 7, data sources), each cited in the manuscript in that order.

Yours sincerely,

**Rui Jin**, on behalf of all authors
Department of Neonatal Medical Center
Lianyungang Maternal and Child Health Hospital
669 Qindongmen Street, Lianyungang 222006, China
Email: 449378708@njmu.edu.cn
ORCID: 0009-0001-1803-3420
