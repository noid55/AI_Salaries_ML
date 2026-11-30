# Presentation log

**What this is:** a running history of everything we do that should end up on a slide or that we might be asked about in the questions round (9/10 Dec). Whoever builds the slides can work from this file alone, without digging through commits and chats.

**How to use it**
- Add an entry whenever you finish something presentation-relevant: a number, a decision, a figure, something that failed.
- Newest entries go at the bottom. Don't edit old entries. If a decision changes, add a new entry that says so.
- Keep entries short and concrete. Numbers beat adjectives.
- Slide sections follow the exam's suggested structure: **Problem · Data · Pipeline · Results · GenAI · Limitations**.

**Entry template**

```
### YYYY-MM-DD: short title
- **Who:** name
- **Slide section:** Problem / Data / Pipeline / Results / GenAI / Limitations
- **What:** what was done or decided
- **Why it matters for the slides:** the point it makes, or the question it prepares us for
- **Source:** file, function, figure or commit
```

---

## Entries

### 2026-11-30: Exact duplicates dropped (151,445 → 71,913 rows)
- **Who:** Eirik (decision log by the team)
- **Slide section:** Data
- **What:** Dropped all exact duplicate rows, 52.5% of the raw data. The duplicate rate rises from 0% in 2020 to about 55% in 2024, because the source is a weekly snapshot that re-includes older rows.
- **Why it matters for the slides:** Examiners will very likely ask about a 53% drop. Our answer: with a random train/test split, identical rows land on both sides and inflate the test score (leakage). Caveat to admit: there's no ID column, so some "duplicates" may be different people with identical entries.
- **Source:** `Wash_data.py` `_drop_duplicates`, `decisions.md` §1–2

### 2026-11-30: Job title categories, "Other" from 56% to 24%
- **Who:** Team (Ramlah: title rows 142–282; Eirik: keyword fallback and overrides)
- **Slide section:** Pipeline (our improvement over the Kaggle notebook)
- **What:** The Kaggle notebook's keyword rules left 56% of rows as "Other / Unclassified". Our process: hand-categorised titles, then a keyword fallback, then explicit overrides for titles listed under two categories. "Other" is now **24.0%** of rows (after dedup). Generic titles ("Engineer", "Manager", "Associate") stay in "Other" on purpose.
- **Why it matters for the slides:** a clear before/after number that shows our own contribution. Be ready to say why we didn't force the generic titles into a category: guessing adds noise.
- **Source:** `Wash_data.py` (`role_family_rules`, `KEYWORD_RULES`, `OVERRIDES`), `decisions.md` §3

### 2026-11-30: AI exposure scores joined (the Kaggle notebook never did this)
- **Who:** Eirik
- **Slide section:** Pipeline / Data
- **What:** The ILO GenAI exposure scores (Gmyrek et al., 2025) are collapsed to one row per ISCO occupation. Each job category is mapped to an ISCO code (`CATEGORY_TO_ISCO`), then joined on it. The join is checked: many-to-one, row count unchanged.
- **Why it matters for the slides:** this is what puts "AI impact" into the project. Limitations to admit:
  - 24% of rows ("Other") have no score.
  - The score has only 6 distinct values (0.44–0.57), because every category is a tech job.
  - Job category fully decides the score, which affects how feature importance should be read.
  - ISCO has no "data scientist" or "ML engineer", so the mapping is a judgement call.
- **Source:** `Pipeline.py` §5, `decisions.md` §4 and §6

### 2026-11-30: Salary-band target (binning rule), NOT DECIDED YET
- **Who:** Team (open)
- **Slide section:** Pipeline / Results
- **What:** If we choose classification, salary has to be cut into bands, for example low / medium / high by quantiles or by fixed USD limits. The rule isn't in the code yet.
- **Why it matters for the slides:** the binning rule defines what "correct" means in the confusion matrix and what accuracy measures. Expect the question "why these bands?". Update this entry with the chosen rule, the cut-off values and the class sizes once it's decided.
- **Source:** to be added (model notebook)

### 2026-11-30: First model results (baseline vs logistic regression vs random forest)
- **Who:** Person A
- **Slide section:** Results
- **What:** Target: salary band from tercile cut-offs of 110,000 and 170,805 USD, computed on the training set (57,530 rows; 19,201 Low / 19,153 Medium / 19,176 High). Test set: 14,383 rows. 80/20 random split, seed 42, 53 features after preprocessing. Results (accuracy / macro-F1): baseline most-frequent 0.332 / 0.166; logistic regression 0.516 / 0.504; random forest 0.511 / 0.501. The models beat the baseline by about 18 points, but the random forest does not beat the simpler logistic regression (the gap is within test-set noise of about ±0.4 points). The Medium band is hardest (recall 0.29); the model over-predicts High (recall 0.68, precision 0.50).
- **Why it matters for the slides:** the honest message is that job category, experience, country, size, year and remote ratio explain about half of salary band, and the rest depends on information we don't have (skills, employer, negotiation). Expect the question "why is the random forest not better?". Answer: the features are coarse and the untuned forest overfits; we report this rather than hide it. Binning also forces near-identical salaries into different classes around the cut-offs.
- **Source:** `modelling.py`, `results/model_comparison.csv`, `figures/confusion_matrix.png`

### 2026-11-30: Outliers kept; missing exposure imputed with a flag
- **Who:** Person A
- **Slide section:** Pipeline
- **What:** The 1,754 IQR-flagged salary outliers (2.4%) are kept for the model. The IQR lower bound is negative (-45,472 USD), so every flagged row is a high salary. Rows without an exposure score (24%, "Other / Unclassified") are kept: median imputation plus a missing-value flag. The final script drops no rows.
- **Why it matters for the slides:** with quantile-based bands the size of an extreme salary doesn't matter, only its rank, so dropping or capping outliers would remove real high earners without helping the model. Dropping the 24% would remove our largest group.
- **Source:** `modelling.py` (preprocessing), `decisions.md` §5–6

### 2026-11-30: Updated model results after scaling and a constrained forest
- **Who:** Person A
- **Slide section:** Results
- **What:** Numeric features are now standardised, which removed the logistic regression convergence warning. Results on the 14,383-row test set (accuracy / macro-F1): baseline 0.332 / 0.166; logistic regression 0.515 / 0.514; random forest 0.511 / 0.501; random forest with min_samples_leaf=20 0.516 / 0.509. These numbers replace the earlier logistic regression figure (0.516 / 0.504), which was before scaling. All three real models lie within about 0.5 points, which is inside the test-set noise (about ±0.4 points).
- **Why it matters for the slides:** the model type is not the bottleneck. Three different models give the same score, so the limit comes from the features (no skills, employer or negotiation data). Likely question: "why is the random forest not better than logistic regression?". Models were compared on the test set; with differences this small the selection risk is minor, but cross-validation would be the cleaner method.
- **Source:** `modelling.py` cell 6, `results/model_comparison.csv`

### 2026-11-30: Ablation, AI exposure adds nothing beyond job category
- **Who:** Person A
- **Slide section:** Results
- **What:** Random forest with features removed (accuracy / macro-F1): full 0.511 / 0.501; without exposure_2025 0.511 / 0.501; without job_category 0.507 / 0.501; without both 0.485 / 0.465. Removing exposure changes nothing; removing both costs 2.6 points of accuracy.
- **Why it matters for the slides:** this answers "does AI exposure matter for salary?". Within AI/data jobs it carries no predictive information beyond the job category, because it is a lookup of the category (6 values, range 0.44–0.57). It is not evidence that exposure has no effect on pay in general. The category itself explains only a small part of the signal; experience, country and size do most of the work (to be confirmed with the feature importance chart). Single split, untuned forest, so differences under about 0.5 points are not meaningful.
- **Source:** `modelling.py` cell 9, `results/ablation.csv`, `decisions.md` §6

### 2026-11-30: Classification chosen; salary bands and leakage-safe features
- **Who:** Person A
- **Slide section:** Pipeline / Results
- **What:** Main task is supervised classification of salary band (Low / Medium / High); regression stays an optional extra that would reuse the same split. Bands are terciles of salary_in_usd computed on the training set: cut-offs 110,000 and 170,805 USD; training classes 19,201 Low / 19,153 Medium / 19,176 High. Random 80/20 split (57,530 train / 14,383 test), seed 42. Excluded from features: salary, salary_in_usd, salary_currency and salary_outlier_flag (they encode the target), plus job-title columns, ISCO_08, occupation_title and the *_label columns (redundant). Preprocessing lives inside a scikit-learn Pipeline and is fitted on training data only: ordinal experience level, one-hot for the other categoricals (categories under 100 rows grouped), median imputation plus missing flag for exposure, standardised numerics. 53 features after preprocessing. A guard in the code stops the script if a target-derived column enters the features.
- **Why it matters for the slides:** settles the "binning rule NOT DECIDED YET" entry above. Likely questions: "why these bands?" (equal-sized classes make the baseline 33% and accuracy easy to read; rank-based bands make outliers irrelevant) and "how did you avoid leakage?" (bands and preprocessing learned from training data only, target-derived columns excluded). Weakness to admit: salaries near a cut-off get different labels although they are almost identical.
- **Source:** `modelling.py` cells 3–5

### 2026-11-30: Confusion matrix and feature importance
- **Who:** Person A
- **Slide section:** Results
- **What:** Tuned random forest (min_samples_leaf=20), 14,383 test rows: accuracy 0.516 (7,420 correct). Recall per band: Low 0.53, Medium 0.33, High 0.69. About 80% of errors (5,583 of 6,963) are between neighbouring bands; 1,380 jump two bands. 46% of Medium rows are predicted High. Feature importance (impurity-based): experience level about 0.28, Data Analyst dummy 0.14, US residence 0.12, US company location 0.11, exposure 0.08. Without job_category, exposure roughly doubles from about 0.08 to about 0.14 (fourth, behind experience at about 0.31 and the two US location flags at about 0.15 each).
- **Why it matters for the slides:** the best slide for "does AI exposure matter?". Importance alone would mislead: exposure ranks fifth, yet the ablation shows removing it changes nothing, because it is a lookup of the job category. Importance measures how much the forest uses a feature, not what it adds. This confirms the ablation entry above. Expect "why is Medium so hard?": a narrow band between two wide ones, with many salaries near the cut-offs. Caveat: impurity importance splits credit between correlated features (residence and company location).
- **Source:** `figures/confusion_matrix.png`, `figures/confusion_matrix_normalized.png`, `figures/feature_importance_full.png`, `figures/feature_importance_no_category.png`

### 2026-11-30: Median salary by exposure value (descriptive)
- **Who:** Person A
- **Slide section:** Results / Limitations
- **What:** Median salary for the six exposure values (rows without a score excluded): 0.44 → 155,000 USD (1,014 rows); 0.49 → 110,000 (16,709); 0.53 → 160,000 (13,566); 0.55 → 135,700 (9,197); 0.56 → 149,080 (12,078); 0.57 → 150,000 (2,080). No monotonic trend (rank correlation across the six groups about -0.09, based on only six points).
- **Why it matters for the slides:** supports the ablation finding that exposure adds nothing beyond job category. Each exposure value is one or two job categories, so any pattern would reflect job type, not exposure. This is a limitation of our data (narrow range, all tech jobs), not a finding about exposure in general.
- **Source:** `results/exposure_vs_salary.csv`, `modelling.py` cell 10

### 2026-11-30: PR #1 review, reproducibility check and two likely questions
- **Who:** Eirik (review with Claude)
- **Slide section:** Pipeline / Limitations
- **What:** Ran `Pipeline.py` and `modelling.py` in a fresh environment with `requirements.txt` (scikit-learn 1.9.1). The clean CSV and every model number came out exactly the same, and `modelling.py` runs in about 40 seconds. No leakage found: duplicates are dropped before the split, the band cut-offs and preprocessing are learned on training data only, and the salary columns are blocked from the features. Two weak spots: (1) the keyword fallback maps the one-word titles "Analyst" (2,783 rows) and "Architect" (543 rows) to Data Analyst and AI Architect, although generic titles are supposed to stay in "Other". Without them, "Other" would be about 28.6%, not 24.0%. (2) The final forest was chosen on the test set, and it ties with logistic regression.
- **Why it matters for the slides:** we now have checked answers to "is it reproducible?" and "how did you avoid leakage?". Prepare for "how do you know a plain 'Architect' is an AI architect?" (the 56% → 24% slide) and "why the forest and not logistic regression?".
- **Source:** PR #1 review comment, `decisions.md` §7
