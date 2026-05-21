# 📊 Blood Report Analyzer — Evaluation Report

**Date:** 2026-03-23 21:09

---

## Field Extraction Metrics

| Metric | Value | Target |
|--------|-------|--------|
| **Precision** | 1.0 | — |
| **Recall** | 0.815 | — |
| **F1 Score** | 0.898 | > 0.87 |
| True Positives | 643 | — |
| False Positives | 0 | — |
| False Negatives | 146 | — |
| Total Files | 94 | — |

### F1 Target: ✅ PASSED (0.898 vs 0.87)

---

## Clinical Flag Precision

| Metric | Value | Target |
|--------|-------|--------|
| **Flag Precision** | 1.0 | > 0.90 |
| Total Flags | 31 | — |
| Correct Flags | 31 | — |
| False Positive Flags | 0 | — |

### Flag Precision Target: ✅ PASSED (1.0 vs 0.90)

---

## Per-File Breakdown

| File | Layout | P | R | F1 |
|------|--------|---|---|-----|
| patient1_cbc_20240209_001.pdf | mixed | 1.0 | 0.933 | 0.966 |
| patient1_thyroid_20240209_002.pdf | table | 1.0 | 1.0 | 1.0 |
| patient1_lipid_20240209_003.pdf | table | 1.0 | 0.833 | 0.909 |
| patient1_cbc_20240315_004.pdf | kv | 1.0 | 0.8 | 0.889 |
| patient1_thyroid_20240315_005.pdf | mixed | 1.0 | 0.6 | 0.75 |
| patient1_lipid_20240315_006.pdf | table | 1.0 | 1.0 | 1.0 |
| patient1_cbc_20240504_007.pdf | table | 1.0 | 0.8 | 0.889 |
| patient1_thyroid_20240504_008.pdf | kv | 1.0 | 0.6 | 0.75 |
| patient1_lipid_20240504_009.pdf | kv | 1.0 | 1.0 | 1.0 |
| patient1_cbc_20240610_010.pdf | kv | 1.0 | 0.867 | 0.929 |
| patient1_thyroid_20240610_011.pdf | mixed | 1.0 | 0.4 | 0.571 |
| patient1_lipid_20240610_012.pdf | kv | 1.0 | 1.0 | 1.0 |
| patient1_cbc_20240711_013.pdf | table | 1.0 | 0.867 | 0.929 |
| patient1_thyroid_20240711_014.pdf | kv | 1.0 | 0.2 | 0.333 |
| patient1_lipid_20240711_015.pdf | mixed | 1.0 | 1.0 | 1.0 |
| patient1_cbc_20240803_016.pdf | table | 1.0 | 0.867 | 0.929 |
| patient1_thyroid_20240803_017.pdf | kv | 0.0 | 0.0 | 0.0 |
| patient1_lipid_20240803_018.pdf | table | 1.0 | 1.0 | 1.0 |
| patient2_cbc_20240204_019.pdf | table | 1.0 | 0.933 | 0.966 |
| patient2_liver_20240204_020.pdf | table | 1.0 | 0.8 | 0.889 |
| patient2_lipid_20240204_021.pdf | table | 1.0 | 0.833 | 0.909 |
| patient2_cbc_20240220_022.pdf | mixed | 1.0 | 0.867 | 0.929 |
| patient2_liver_20240220_023.pdf | table | 1.0 | 0.6 | 0.75 |
| patient2_lipid_20240220_024.pdf | mixed | 1.0 | 1.0 | 1.0 |
| patient2_cbc_20240310_025.pdf | table | 1.0 | 0.8 | 0.889 |
| patient2_liver_20240310_026.pdf | table | 1.0 | 1.0 | 1.0 |
| patient2_lipid_20240310_027.pdf | kv | 1.0 | 1.0 | 1.0 |
| patient2_cbc_20240418_028.pdf | kv | 1.0 | 0.8 | 0.889 |
| patient2_liver_20240418_029.pdf | table | 1.0 | 0.8 | 0.889 |
| patient2_lipid_20240418_030.pdf | table | 1.0 | 1.0 | 1.0 |
| patient2_cbc_20240508_031.pdf | kv | 1.0 | 0.867 | 0.929 |
| patient2_liver_20240508_032.pdf | table | 1.0 | 0.8 | 0.889 |
| patient2_lipid_20240508_033.pdf | table | 1.0 | 1.0 | 1.0 |
| patient2_cbc_20240608_034.pdf | table | 1.0 | 0.8 | 0.889 |
| patient2_liver_20240608_035.pdf | kv | 1.0 | 0.8 | 0.889 |
| patient2_lipid_20240608_036.pdf | table | 1.0 | 1.0 | 1.0 |
| patient3_lipid_20240227_037.pdf | table | 1.0 | 1.0 | 1.0 |
| patient3_diabetes_20240227_038.pdf | table | 1.0 | 1.0 | 1.0 |
| patient3_lipid_20240330_039.pdf | table | 1.0 | 1.0 | 1.0 |
| patient3_diabetes_20240330_040.pdf | table | 1.0 | 1.0 | 1.0 |
| patient3_lipid_20240501_041.pdf | table | 1.0 | 0.833 | 0.909 |
| patient3_diabetes_20240501_042.pdf | table | 1.0 | 1.0 | 1.0 |
| patient3_lipid_20240610_043.pdf | mixed | 1.0 | 0.833 | 0.909 |
| patient3_diabetes_20240610_044.pdf | kv | 1.0 | 0.667 | 0.8 |
| patient3_lipid_20240720_045.pdf | kv | 1.0 | 0.833 | 0.909 |
| patient3_diabetes_20240720_046.pdf | table | 1.0 | 0.667 | 0.8 |
| patient3_lipid_20240826_047.pdf | kv | 1.0 | 0.833 | 0.909 |
| patient3_diabetes_20240826_048.pdf | kv | 1.0 | 0.333 | 0.5 |
| patient4_liver_20240216_049.pdf | mixed | 1.0 | 0.8 | 0.889 |
| patient4_cbc_20240216_050.pdf | table | 1.0 | 0.8 | 0.889 |
| patient4_thyroid_20240216_051.pdf | table | 1.0 | 0.8 | 0.889 |
| patient4_liver_20240321_052.pdf | mixed | 1.0 | 0.9 | 0.947 |
| patient4_cbc_20240321_053.pdf | kv | 1.0 | 0.867 | 0.929 |
| patient4_thyroid_20240321_054.pdf | table | 1.0 | 1.0 | 1.0 |
| patient4_liver_20240503_055.pdf | mixed | 1.0 | 0.9 | 0.947 |
| patient4_cbc_20240503_056.pdf | table | 1.0 | 0.8 | 0.889 |
| patient4_thyroid_20240503_057.pdf | kv | 1.0 | 0.2 | 0.333 |
| patient4_liver_20240610_058.pdf | mixed | 1.0 | 0.6 | 0.75 |
| patient4_cbc_20240610_059.pdf | kv | 1.0 | 0.867 | 0.929 |
| patient4_thyroid_20240610_060.pdf | table | 1.0 | 0.8 | 0.889 |
| patient4_liver_20240630_061.pdf | table | 1.0 | 0.9 | 0.947 |
| patient4_cbc_20240630_062.pdf | kv | 1.0 | 0.8 | 0.889 |
| patient4_thyroid_20240630_063.pdf | mixed | 1.0 | 0.4 | 0.571 |
| patient4_liver_20240817_064.pdf | mixed | 1.0 | 1.0 | 1.0 |
| patient4_cbc_20240817_065.pdf | mixed | 1.0 | 0.867 | 0.929 |
| patient4_thyroid_20240817_066.pdf | kv | 1.0 | 0.2 | 0.333 |
| patient4_liver_20240906_067.pdf | table | 1.0 | 0.9 | 0.947 |
| patient4_cbc_20240906_068.pdf | table | 1.0 | 0.867 | 0.929 |
| patient4_thyroid_20240906_069.pdf | kv | 1.0 | 0.6 | 0.75 |
| patient4_liver_20240928_070.pdf | table | 1.0 | 0.9 | 0.947 |
| patient4_cbc_20240928_071.pdf | table | 1.0 | 0.8 | 0.889 |
| patient4_thyroid_20240928_072.pdf | kv | 1.0 | 0.4 | 0.571 |
| patient5_lipid_20240131_073.pdf | table | 1.0 | 1.0 | 1.0 |
| patient5_lipid_20240327_074.pdf | kv | 1.0 | 1.0 | 1.0 |
| patient5_lipid_20240501_075.pdf | table | 1.0 | 1.0 | 1.0 |
| patient5_lipid_20240626_076.pdf | kv | 1.0 | 0.833 | 0.909 |
| patient5_lipid_20240731_077.pdf | table | 1.0 | 1.0 | 1.0 |
| patient5_lipid_20240907_078.pdf | table | 1.0 | 0.833 | 0.909 |
| patient5_lipid_20241102_079.pdf | kv | 1.0 | 0.833 | 0.909 |
| patient5_lipid_20241129_080.pdf | kv | 1.0 | 0.833 | 0.909 |
| patient6_liver_20240329_081.pdf | kv | 1.0 | 0.8 | 0.889 |
| patient6_thyroid_20240329_082.pdf | table | 1.0 | 0.8 | 0.889 |
| patient6_liver_20240507_083.pdf | kv | 1.0 | 1.0 | 1.0 |
| patient6_thyroid_20240507_084.pdf | mixed | 1.0 | 0.2 | 0.333 |
| patient6_liver_20240628_085.pdf | table | 1.0 | 0.7 | 0.824 |
| patient6_thyroid_20240628_086.pdf | table | 1.0 | 1.0 | 1.0 |
| patient6_liver_20240801_087.pdf | kv | 1.0 | 0.8 | 0.889 |
| patient6_thyroid_20240801_088.pdf | mixed | 1.0 | 0.4 | 0.571 |
| patient6_liver_20240922_089.pdf | table | 1.0 | 0.8 | 0.889 |
| patient6_thyroid_20240922_090.pdf | kv | 1.0 | 0.2 | 0.333 |
| patient6_liver_20241118_091.pdf | kv | 1.0 | 0.9 | 0.947 |
| patient6_thyroid_20241118_092.pdf | table | 1.0 | 1.0 | 1.0 |
| patient6_liver_20241204_093.pdf | table | 1.0 | 0.8 | 0.889 |
| patient6_thyroid_20241204_094.pdf | mixed | 1.0 | 0.2 | 0.333 |

---

## Performance by Layout Type

| Layout | Files | Precision | Recall | F1 |
|--------|-------|-----------|--------|-----|
| mixed | 17 | 1.000 | 0.769 | 0.870 |
| table | 46 | 1.000 | 0.864 | 0.927 |
| kv | 31 | 1.000 | 0.765 | 0.867 |