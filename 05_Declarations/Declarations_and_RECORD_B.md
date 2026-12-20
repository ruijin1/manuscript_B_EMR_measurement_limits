# Declarations and RECORD / STROBE checklist — Manuscript B

**Title:** How electronic health records under-measure maternal exposures: differential recording completeness, layer-specific ascertainment, and the inflation of complete-case estimates

---

## 1. Declarations (as they appear in the manuscript)

**Ethics approval and consent to participate.** MIMIC-III and MIMIC-IV are de-identified databases distributed under data use agreements; the Medical Ethics Committee of Lianyungang Maternal and Child Health Hospital has confirmed that secondary analysis of anonymised public data does not require ethical review (reference AF/SW-14/01.0, 23 September 2026). Access to both was granted after PhysioNet credentialing (record jin449378708; agreements accepted 31 March 2020). The Chinese Neonatal Network database was approved by the Ethics Committee of Children's Hospital of Fudan University (CHFU 2018-296), recognised by all participating sites, with a waiver of informed consent; the secondary analysis of this centre's de-identified site-072 return was approved by the Ethics Committee of Lianyungang Maternal and Child Health Hospital (approval no. 2026-XM-053).

**Consent for publication.** Not applicable.

**Availability of data and materials.** The datasets supporting the conclusions of this article are included within the article and its additional files, with the exceptions listed below. MIMIC-III v1.4 [5] and MIMIC-IV v1.0 [11] are available from PhysioNet (https://physionet.org) under data use agreements and cannot be redistributed; the item identifiers, DRG band definitions and code lists used to derive every variable are given in the analysis code (Additional file 2). All analysis code, the simulation script, the calibrated grid and the archived console output are provided as Additional files 2 and 3, and the simulation can be re-run from the published parameters alone. The machine-readable result files are provided as Additional file 6, and the source, version and access route for every dataset used are listed in Additional file 7.

**Competing interests.** None declared.

**Funding.** None.

**Authors' contributions.** See `CRediT_and_author_confirmation.md`.

**Acknowledgements.** The authors thank the Chinese Neonatal Network for the return of this centre's site-072 records.

**Use of artificial intelligence.** No large language model was used to generate the data, the analyses or the conclusions. Language-editing assistance was limited to readability.

> ✅ 伦理信息已齐：MIMIC 豁免 `AF/SW-14/01.0`；CHNN 库 `CHFU 2018-296`；本院二次分析 `2026-XM-053`。

MIMIC 豁免件 `AF/SW-14/01.0` 的引用取自该件**逐字内容**（"research utilizing anonymized public data generally meets the criteria for exemption from ethical review"），出具日期 2026-09-23；但该件标题属另一篇稿件，投稿时按 `投稿包.../06_Ethics_documents/阅读说明.md` 路线 A 或 B 处理。

---

## 2. RECORD-specific items (for studies using routinely collected health data)

| RECORD item | Where addressed | Note |
|---|---|---|
| RECORD 1.1: The type of data used, and the purpose for which they were collected | Methods §Data source | MIMIC-III: de-identified critical-care records collected for clinical care and billing, 2001–2012 |
| RECORD 1.2: The research question could not have been answered using a different data source | Background ¶5; Discussion §"Denominators, layers…" | The co-occurrence of an invisible exposure and differentially missing outcome is what makes the database informative |
| RECORD 1.3: The study used a subset selected by a data-cleaning algorithm — describe | Methods §Data source; Fig S1 | NICU subset defined by first care unit; item IDs for birth weight; ICD-9 765.2x/765.0x for GA band |
| RECORD 6.1: Methods of selection of participants, codes/algorithms | Methods §Exposure constructs; S1 crosswalk | Every code, regex and item ID given with the layer it belongs to |
| RECORD 7.1: Complete list of codes and algorithms | S1 crosswalk | Construct × layer × query × table × field × yield |
| RECORD 12.1: Authors should describe access to the raw data | Declarations §Availability; Methods §Data source | PhysioNet credential; no redistribution permitted |
| RECORD 12.2: Linkage of datasets | Methods §Layer 3 | No mother–infant linkage exists; the layer is therefore classified unusable |
| RECORD 12.3: Data cleaning and validation | Methods §Recording completeness; §Simulation | Outcome validity not assumed: the recording process is the object of study |

---

## 3. STROBE checklist (items that apply)

| # | Item | Where addressed |
|---|---|---|
| 1 | Title and abstract | Title names all three findings; abstract structured |
| 2 | Background/rationale | Background ¶1–3 |
| 3 | Objectives | Background final ¶ (three questions) |
| 4 | Study design | Methods §Data source |
| 5 | Setting | Methods §Data source (single US academic centre, 2001–2012) |
| 6 | Participants | Methods §Data source; Fig S1 |
| 7 | Variables | Methods §Exposure constructs; §Recording completeness |
| 8 | Data sources and measurement | Methods §Exposure constructs; S1 |
| 9 | Bias | The entire Results section; §"Where the threshold lies" |
| 10 | Study size | Fixed by the database; MDEs reported (S6) |
| 11 | Quantitative variables | Outcome continuous (g); exposure binary; GA in bands |
| 12 | Statistical methods | Methods §Recording completeness; §Simulation |
| 13 | Participants / flow | Fig S1; Table 1 |
| 14 | Descriptive data | Table 1; S2 |
| 15 | Outcome data | Table 1; S2 |
| 16 | Main results | Tables 1–3; Figs 2–3 |
| 17 | Other analyses | Results §"Where the threshold lies"; S4 |
| 18 | Key results | Discussion §Principal findings |
| 19 | Limitations | Discussion §Limitations (4 structural + 5 removable) |
| 20 | Interpretation | Discussion §"The gap is a marker, not the mechanism" |
| 21 | Generalisability | Discussion §Limitations ¶1 |
| 22 | Funding | Declarations |

---

## 4. Items a methods reviewer is likely to check

| Question | Where answered |
|---|---|
| Is the bias real or an artefact of the estimator? | Three independent estimators (adjusted CC, MI, IPW) converge on +480 to +500 g; Table 2, S3 |
| Is the simulation calibrated to the data, or assumed? | Calibrated to the observed Δp and observed inflation; grid repeated at b = 0.10 / 0.35 (Fig 2 right; S4) |
| Does differential missingness alone bias the estimate? | No — demonstrated with b = 0 at every gap up to 35 points (Results §"A recording gap alone…") |
| Is the 31.6% or the 46.2%? | Both, with denominators stated (Results §"Complete-case analysis inflates…"; S3 note) |
| Is the text layer a solution? | No — no natural denominator, unvalidated, reported as a lower bound (Discussion §"What the text layer is and is not") |
| Why is the hypertension arm's crude effect so large? | Code-assignment selection, not a biological effect; stated in Results and in S6 note |
| Is the exposure "untestable" or "null"? | Untestable; stated explicitly in Results §"Consequence" and Conclusions |

---

## 4. BMC Medical Research Methodology submission-guideline compliance (2026-12-10)

Checked against the journal's published guide. Items that needed action:

| Guideline item | State before | State now |
|---|---|---|
| Additional files named "Additional file N", cited by that name and in sequence | "Supplementary Table S7", "Supplementary Data" | Additional files 1–7, first citations ascending (Methods to Declarations) |
| Additional-files list (file name, format, title, description) | absent | section "Additional files" added |
| Tables cited in sequence | Table 4 cited before Table 3 | the three-quantities table is Table 3, the ascertainment table is Table 4; citation order 1, 2, 3, 4 |
| Figures cited in sequence | Figure 1 never cited in the text | Figure 1 cited in Methods, section Exposure constructs; order 1, 2, 3 |
| Supplementary tables cited in sequence | first citations ran 7, 8, 2, 9, 11, 10 | renumbered S1–S11 in citation order; six tables that had no in-text citation now have one |
| Table title 15 words maximum | Table 4 title was 18 words | 11, 11, 11 and 9 words |
| Figure title 15 words maximum, legend 300 words maximum | title and legend ran together | titles 9 words or fewer, legends 114 words or fewer |
| Colour and shading not permitted in tables | header row shaded | shading removed |
| Double line spacing | headings at 1.5 | 2.0 throughout |
| "Availability of data and materials" in the prescribed form | free-form prose | opens with the prescribed sentence |
| Figures 170 mm maximum | 172.7 and 177.2 mm | 147.5-170.1 mm; 600-625 dpi |
| Cover letter must name the collection if submitting to one | not named | named (Real-world evidence and data quality in healthcare) |

Not applicable here: the software block in the availability section (project name, archived version DOI, licence). The analysis code is supplied as an additional file rather than as an archived software release; if the editors require the block, the code can be deposited in Zenodo and the DOI added at revision.
