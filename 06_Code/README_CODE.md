# Code for Manuscript B

**Title:** How electronic health records under-measure maternal exposures: differential recording completeness, layer-specific ascertainment, and the inflation of complete-case estimates

Python 3.13. Dependencies: numpy, pandas, scipy, statsmodels, scikit-learn, matplotlib, openpyxl.

## Scripts that reproduce the reported results

| Script | What it produces |
|---|---|
| `sap_run_mimic_layer.py` | Table 1 and Table 2: recording completeness by exposure group; complete case (unadjusted and adjusted), multiple imputation (M = 20) and inverse-probability weighting |
| `cc_bias_simulation_B.py` | Simulation grid: bias as a function of the recording gap and the within-group gradient (Figure 2, right) |
| `closed_form_bias_B.py` | Closed-form bias expression (Equation 1) evaluated on the same grid; comparison with the simulated medians |
| `gradient_sensitivity_B.py` | Sensitivity of the calibrated recording gradient (Table S7) |
| `bw_paired_bootstrap_B.py` | Paired bootstrap of the complete-case excess (2,000 resamples; 28.9%, 95% CI 20.6–39.1) |
| `second_outcome_B.py` | Head circumference within the same database as the internal comparison (recording gap 11.1 points; inflation 7.1%) |
| `mimiciv_band_analysis.py` | MIMIC-IV DRG birth-weight band analysis (resulting recording gap 1.6 points; OR 0.468 vs 0.467) |
| `cross_db_ascertainment_survey.py`, `fig6_layer_ascertainment.py`, `mimiciii_7750_profile.py`, `mimiciii_check_7750.py` | Exposure ascertainment at the code, text and linkage layers (Figure 3, Table 4) |
| `build_figures_B.py` | Figures 1–3 and Supplementary Figures S1–S2 (17 cm, 600 dpi, PNG + PDF) |

## Shared with the companion manuscript

Three scripts are common to both papers and appear in both code sets: `sap_run_mimic_layer.py` (MIMIC-III estimates), `dual_pathway_mimic_downarm_grade.py` (exposure ascertainment grading), and `sap_export_tables.py` (summary export).

## Data access

MIMIC-III v1.4 and MIMIC-IV v1.0 are available from PhysioNet under data use agreements and cannot be redistributed. The CHNN site-072 return is not publicly available and is available from the corresponding author on reasonable request and subject to local approval.

Variable definitions (item identifiers, DRG band definitions, code lists) are given in the scripts.

- `generalized_form_B_v2.py`: generalised bias identity for skewed and binary outcomes; simulation check (Table S12 in the companion manuscript).
