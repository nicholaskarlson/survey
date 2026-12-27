# Constructed Book 15 teaching frames

These four tiny CSVs are wholly constructed teaching material, separate from both the released fictional Tonmick World ordinary records and the real NCHS NHANES files. They correspond to the book's Start Here F0–F2, F7 PPS, and F11 fixed-selection lessons. Their headers and SHA-256 hashes are frozen in `RELEASE_FILES.json`; the scalar and NumPy examples in `examples/toy/` independently recompute selected claims through `scripts/verify_toy.py`.

| File | Columns and interpretation | Design or selection boundary |
| --- | --- | --- |
| `school_cells.csv` | School/group, population and invitation counts, fixed outcome | Four known outcome-constant cells; not Tonmick students. |
| `srs_six.csv` | Six finite units and outcomes | All 15 unordered two-unit SRSWOR samples and 36 ordered with-replacement pairs. |
| `pps_four.csv` | Four units, sizes, outcomes, certainty and marked-draw flags | A is forced; B/C/D have a specified two-slot PPSWOR ticket design. These are not Tonmick's college probabilities. |
| `nonprobability_eight.csv` | Eight fixed outcomes, A/B groups and two selection flags | No random sample; full-frame y is privileged retrospective audit truth, not information available from real volunteers. |

No original Tonmick person row, private manuscript, hidden generator truth, derived filter roster, or new NHANES row was added by this toy export. The public companion's existing original Tonmick files have a separate prior release contract. See `LICENSES.md` for the toy data's attribution and code license.
