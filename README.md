# Survey Reasoning with Statistics — public companion development release

Open fictional teaching data, real NCHS NHANES public-use data, and reproducible Unit 1 and real-data screen checks for Nicholas Elliott Karlson's developing Book 15, *Survey Reasoning with Statistics: Sampling Design, Weights, and Design-Based Inference*, in the NEKpress Research: Proof-First Guides series.

**Development release.** The book and this companion are not KDP ready. Tonmick people and colleges are fictional; NHANES records represent real survey participants. This independent public root contains no private manuscript, Git history, generator, hidden simulator truth, or author-only extension.

## Start

- [Data dictionary](data/DICTIONARY.csv) and nine fictional Tonmick CSVs in [data/](data/) (including the three-wave follow-up required for Unit 10).
- [Real NHANES files](data/real/nhanes_2021_2023/) and [field/provenance guide](data/NHANES_FIELDS.md): two official XPT files and the frozen 11,933-row derived analysis CSV.
- [Constructed toy frames](data/toy/README.md) and two independent Python routes for F0–F2, F7 and F11.
- [Source and estimand boundaries](SOURCE.md), [unit map](UNIT_MAP.md), and [quality assessment](DATA_QUALITY.md).
- [Licenses](LICENSES.md) and [citation](CITATION.cff).
- [Reader landing page](docs/index.html), suitable for GitHub Pages after a separate publication step.

From the repository root, with Python 3.10+:

```sh
python3 -m pip install -r requirements-local.txt
python3 scripts/check_release.py
python3 scripts/verify.py
python3 scripts/verify_real.py
python3 scripts/verify_toy.py
python3 scripts/toy_refusal_tests.py
python3 scripts/refusal_tests.py
python3 scripts/verify.py --base-r   # requires Rscript
```

Unit 1 asks whether 40% part-time among invitees is a population share. The complete frame contains 15,227 part-time entrants of 63,168 (24.11%). The actual unequal-probability design yields an HT estimate of 25.37% and a first-stage design SE of 1.55 percentage points for this **frame-known auxiliary variable**. The conditional second-stage variance is zero for this indicator because exactly forty part-time entrants are invited per selected college. These numbers do not validate stress, nonresponse assumptions, or the withdrawal benchmark. See [the calculation contract](SOURCE.md).

The release gate enforces a positive file and field list, original source hashes, key joins, selection counts and probability identities. Two Python routes independently reproduce the real adult and sparse subgroup screens from the released CSV; the Unit 1 example also has a base-R route for local use. CI executes Python only. A matching source hash proves file identity, not survey validity. The private book holds the full twelve-unit print and scientific receipts; this public companion checks the released data and selected worked calculations, including three wholly constructed lessons, not every book estimator. Its toy scripts have scalar and NumPy routes; recorded Ubuntu R evidence remains with the private book. The F11 fixed filters have no probability-design SE.

The repository target is [nicholaskarlson/survey](https://github.com/nicholaskarlson/survey). This local starter is not evidence that the remote or Pages exists. Issues and errata should be enabled and verified at publication.
