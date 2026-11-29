# Real NHANES public-use files

The `data/real/nhanes_2021_2023/raw/` directory contains unmodified NCHS public-use `DEMO_L.xpt` and `DPQ_L.xpt`. `derived/nhanes_2021_2023_design_dpq.csv` is the Book 15 frozen analysis extract. It retains the public sequence key `SEQN`, masked strata/PSU design fields, MEC weight, nine DPQ item fields, explicitly recoded valid-item fields, complete-case flags and symptom-screen score. It has 11,933 rows, including outside-domain participants for the masked-design variance. These are **real** participants, not Tonmick students. Do not attempt re-identification or linkage to identify anyone.

| Field or family | Meaning and rule |
| --- | --- |
| `SEQN` | Public NCHS participant sequence number; not a Tonmick ID. |
| `RIDAGEYR`, `RIAGENDR`, `DMDEDUC2` | Public age, sex code and education code; apply official codebooks. |
| `WTMEC2YR`, `SDMVSTRA`, `SDMVPSU` | MEC weight and public masked design variables; retain all design rows for domain linearization. |
| `DPQ010`–`DPQ090` | Nine raw depression-screener responses. Numeric codes 7/9 or blank do not contribute as valid item scores. |
| `DPQ010_clean`–`DPQ090_clean` | Only valid 0–3 item scores; otherwise blank. |
| `in_dpq_file`, `eligible_adult_18p`, `eligible_adult_20p`, `pos_mec_weight`, `dpq_valid_items`, `dpq_complete_9` | Source membership, adult flags, positive-weight and item-completeness audits. |
| `phq9_total`, `phq9_ge_10` | Sum of nine clean items if complete, and a ≥10 **symptom screen**, never a clinical diagnosis. |
| `domain_primary_adult_phq9`, `domain_adult20_educ_phq9` | Analysis eligibility flags; the primary adult screen is positive MEC weight, age 18+, and nine valid items. |

Official codebooks: [DEMO_L](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/DEMO_L.htm), [DPQ_L](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/DPQ_L.htm). Use the [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html) and [suggested citation](https://wwwn.cdc.gov/nchs/nhanes/NhanesCitation.aspx). No CC BY or MIT license in this repository is asserted over NCHS data. The fixed CSV is distributed to make Book 15's complete-case computation reproducible; it does not adjust for missing DPQ items.
