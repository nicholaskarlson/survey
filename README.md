# Survey Reasoning with Statistics — public companion starter

Open synthetic teaching data and reproducible Unit 1 calculations for Nicholas Elliott Karlson's developing Book 15, *Survey Reasoning with Statistics: Sampling Design, Weights, and Design-Based Inference*, in the NEKpress Research: Proof-First Guides series.

**Development release.** The book and this companion are not KDP ready. No person, college, or estimate here is real. The source is the frozen ordinary layer of Tonmick World v1.0.0. This independent public root contains no private manuscript, Git history, generator, hidden simulator truth, or author-only extension.

## Start

- [Data dictionary](data/DICTIONARY.csv) and [eight CSVs](data/) (the 63,168-entrant frame, college and registry totals, design and joint probabilities, invitations, baseline survey, respondent registry).
- [Source and estimand boundaries](SOURCE.md), [unit map](UNIT_MAP.md), and [quality assessment](DATA_QUALITY.md).
- [Licenses](LICENSES.md) and [citation](CITATION.cff).
- [Reader landing page](docs/index.html), suitable for GitHub Pages after a separate publication step.

From the repository root, with Python 3.10+:

```sh
python3 -m pip install -r requirements-local.txt
python3 scripts/check_release.py
python3 scripts/verify.py
python3 scripts/refusal_tests.py
python3 scripts/verify.py --base-r   # requires Rscript
```

Unit 1 asks whether 40% part-time among invitees is a population share. The complete frame contains 15,227 part-time entrants of 63,168 (24.11%). The actual unequal-probability design yields an HT estimate of 25.37% and a first-stage design SE of 1.55 percentage points for this **frame-known auxiliary variable**. The conditional second-stage variance is zero for this indicator because exactly forty part-time entrants are invited per selected college. These numbers do not validate stress, nonresponse assumptions, or the withdrawal benchmark. See [the calculation contract](SOURCE.md).

The release gate enforces a positive file and field list, original source hashes, key joins, selection counts and probability identities. Three independently written calculations compare with one expected-results record. A matching source hash proves file identity, not survey validity.

The repository target is [nicholaskarlson/survey](https://github.com/nicholaskarlson/survey). This local starter is not evidence that the remote or Pages exists. Issues and errata should be enabled and verified at publication.
