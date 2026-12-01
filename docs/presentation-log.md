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

### 2026-11-30: Agent design: Gemini with tool calling over our data
- **Who:** Eirik
- **Slide section:** GenAI
- **What:** The agent uses Gemini (free API key) with tool calling. The LLM can't see the CSV; it calls our Python tools in `agent/tools.py`: `salary_stats` (median salary in USD and row count for job category + experience + country), `ai_exposure` (ILO score), and later `predict_band` (the team's model). Proposed question it answers: "Given a job, experience level and country, give the salary band and explain why, including AI exposure."
- **Why it matters for the slides:** this is how we meet "must use our model output or our data, not just chat". Good demo point: the tools return the row count, so the agent can warn that Senior Data Scientist in Norway is based on 1 row, versus 3,434 rows in the US. Expect the question "how do you stop the LLM from inventing numbers?" Answer: every number comes from a tool call on our data.
- **Source:** `agent/tools.py`, `decisions.md` §8

### 2026-11-30: Agent tools return errors instead of crashing
- **Who:** Eirik
- **Slide section:** GenAI
- **What:** For bad input (e.g. experience "senior" instead of "SE", or an unknown job category), the tools return an `{"error": ...}` dict listing the valid values instead of raising an exception. Gemini reads the error and retries with a valid value.
- **Why it matters for the slides:** a robustness point and a demo example: ask in plain words ("senior data scientist in Norway") and show the agent mapping it to our codes. Prepares us for "what happens if the user types something unexpected?"
- **Source:** `agent/tools.py` (`salary_stats`, `ai_exposure`)

### 2026-11-30: Agent loop and system prompt (first version)
- **Who:** Eirik
- **Slide section:** GenAI
- **What:** `agent/agent.py` connects Gemini to our tools. The system prompt says: take every number from the tools, map plain words to our codes, always state how many salaries the median is based on, warn under 10, and decline off-topic questions. Each tool call is printed (e.g. `[tool] salary_stats({'role': 'Data Scientist', 'experience': 'SE', 'country': 'NO'})`).
- **Why it matters for the slides:** the printed tool calls make a strong demo/screenshot: they show the answer is grounded in our data, not invented. Expect "how did you design the prompt?" and "what if the user asks something off-topic?"
- **Source:** `agent/agent.py` (`SYSTEM_PROMPT`, `ask`), `decisions.md` §8

### 2026-11-30: First working agent run (demo example)
- **Who:** Eirik
- **Slide section:** GenAI / Limitations
- **What:** Asked "What does a senior data scientist earn in Norway?". The agent called `salary_stats(Data Scientist, SE, NO)`, `ai_exposure(Data Scientist)` and `predict_band(...)`, then answered: median $76,508 based on **1** salary, with a warning that fewer than 10 records makes it uncertain; exposure 0.56 (ILO 2025, mapped to "Mathematicians, Actuaries and Statisticians"); band model not ready yet. Follow-up "And in the US?" kept the context: $167,500 from 3,434 records.
- **Why it matters for the slides:** a ready-made demo dialogue and screenshot: the agent translated plain words into our codes, used only our data, and flagged the thin Norwegian sample itself. Also a limitation: the data is 84% US companies, so most other countries have very few rows. Model note: `gemini-3.8-flash` returned 503 (overloaded), so we use `gemini-3.5-flash`.
- **Source:** `agent/agent.py`, run on 30 Nov

### 2026-11-30: Agent recovered from its own wrong argument (demo example)
- **Who:** Eirik
- **Slide section:** GenAI
- **What:** For "What does a senior ML engineer earn in Germany?" Gemini first called the tools with role "Machine Learning Engineer". The tools returned an error listing the valid categories, and Gemini called them again with "ML Engineer" and answered correctly.
- **Why it matters for the slides:** live proof that returning error dicts (instead of crashing) lets the agent correct itself. Good screenshot: the printed tool calls show both attempts.
- **Source:** `agent/tools.py` (`_check_role`), run on 30 Nov

### 2026-11-30: Free-tier quota limits the agent (about 20 requests per model per day)
- **Who:** Eirik
- **Slide section:** Limitations
- **What:** After a few test runs, Gemini returned 429 RESOURCE_EXHAUSTED: the free tier allows 20 requests per model per day. One question costs 2 to 3 requests (tool call round trip, plus a retry if a tool returns an error), so roughly 7 to 10 questions per model per day.
- **Why it matters for the slides:** an honest limitation of a free LLM API, and a risk for the live demo. Mitigation: switch to another model (the limit is per model), keep a backup key, and record a fallback demo video.
- **Source:** error output 30 Nov, README troubleshooting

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

### 2026-12-01: Agent connected to the trained model
- **Who:** Eirik (model by A)
- **Slide section:** GenAI / Results
- **What:** `predict_band` now loads `results/salary_band_model.joblib` and predicts Low / Medium / High. Live run, "senior data scientist working remotely in the US": the agent called `predict_band` (with remote_ratio=100), `salary_stats` and `ai_exposure`, and answered **High** (46% High, 39% Medium, 15% Low), stated the assumptions and the 52% accuracy, gave the median $167,500 from 3,434 salaries as a benchmark, and presented exposure 0.56 as context only.
- **Why it matters for the slides:** this closes the loop data → model → agent, which is what the GenAI part is graded on. Good question to prepare: the median ($167,500) is in the Medium range, but the model says High. Answer: the model is uncertain between those two (46% vs 39%), and Medium is its weakest band, which is exactly why the agent shows probabilities and accuracy.
- **Source:** `agent/tools.py` (`predict_band`), `agent/agent.py` (`SYSTEM_PROMPT`), `decisions.md` §8

### 2026-12-01: One notebook that runs the whole project
- **Who:** Eirik (built from A's `Pipeline.py` and `modelling.py`)
- **Slide section:** Pipeline
- **What:** `AI_Salaries_ML.ipynb` runs everything top to bottom on a fresh kernel in about 40 seconds: load → explore (2 figures) → clean → exposure join → bands → models (Table 1) → confusion matrix and feature importance (Figures 3–6) → ablation (Table 2) → agent. It checks that it rebuilds `clean_salaries.csv` exactly and reproduces every number in `results/` (e.g. tuned forest 0.516 accuracy, baseline 0.332). The agent section runs the tools without a key, and skips the LLM call cleanly if there is no key or Gemini is busy.
- **Why it matters for the slides:** this is the "end to end" requirement and the source for the pipeline diagram (fetch → clean → categorise → exposure join → model → agent). The safe-skip design means the examiners can run it without our API key.
- **Source:** `AI_Salaries_ML.ipynb`

### 2026-12-01: Agent switches model automatically on 503 / 429
- **Who:** Eirik
- **Slide section:** GenAI / Limitations
- **What:** The agent now tries five free Gemini models in order (`MODELS` in `agent/agent.py`). If one is overloaded (503) or out of daily quota (429), it moves to the next and keeps the conversation. Tested: simulated failures on the first two models, then real 429s on two more, and it switched each time; only when the last model also fails does it stop with the error.
- **Why it matters for the slides:** the free tier is unreliable (we hit both errors on 30 Nov), and this makes the live demo much safer. Answers "what if the API fails during the demo?". Still keep the recorded fallback video.
- **Source:** `agent/agent.py` (`MODELS`, `SalaryChat`, `ask`)

### 2026-12-01: Table 1 and Table 2 use different forests (ablation note)
- **Who:** Eirik (found in the PR #2 review)
- **Slide section:** Results
- **What:** The ablation (Table 2) retrains a random forest with default settings, so its "Full model" row is 0.511 accuracy, while the tuned forest in Table 1 (`min_samples_leaf=20`, the saved model) is 0.516. Notebook section 9 and `decisions.md` §7 now say this.
- **Why it matters for the slides:** an examiner comparing the two tables will ask why "Full model" is lower than the best model. Answer: the ablation compares rows with each other using the same model each time, so the conclusion (exposure adds nothing beyond job category) holds; the 0.005 gap is just the tuning. Related question from PR 1: the tuned forest (0.516) and logistic regression (0.515) are a tie on the test set.
- **Source:** `AI_Salaries_ML.ipynb` section 9, `modelling.py` NOTE in section 9, `decisions.md` §7

### 2026-12-01: Course topics mapped to the project (Q&A prep)
- **Who:** Eirik (with Claude)
- **Slide section:** Results / Limitations / Q&A
- **What:** Went through all lectures and labs (weeks 34–45 + guest lecture) and mapped each to our pipeline. Two course concepts we don't show yet: (1) overfitting as train score vs test score (week 44), since Table 1 only has test scores; (2) choosing the model on a validation set or with cross-validation (week 45), since the tuned forest was chosen on the test set. Suggested fixes: add a train accuracy column, and 5-fold `cross_val_score` on the training set to pick the model and show mean ± std (which also settles the LR vs RF tie). Also a limitation: the split is random, not by year, so it ignores drift (week 45).
- **Why it matters for the slides:** the questions cover course themes as well as the project. Prepared answers using our own examples: median vs mean (skew), quantile bands make outliers harmless, ordinal vs one-hot encoding, 33% baseline = base rate, leakage prevention, small-n categories (CLT), agent = LLM + tools (guest lecture), and "how do you know the agent is right?".
- **Source:** `/mnt/project-files/Data science/Exam project/curriculum_summary.md` (project files)

### 2026-12-01: Report draft filled in (Methods, Results, Discussion, GenAI)
- **Who:** Eirik (draft with Claude)
- **Slide section:** Pipeline / Results / Limitations
- **What:** New draft `docs/Exam/AI Exposure and Salary - filled draft.docx` (original untouched). Adds a Kaggle-vs-ours comparison table (the notebook leaves 56% "Other", never joins exposure, trains no model), a pipeline diagram (`figures/report_pipeline.png`), a cleaned salary histogram with the band cut-offs marked (`figures/report_salary_distribution.png`), and median salary per exposure value with the categories behind each value (`figures/report_exposure_vs_salary.png`). Also states the test-set standard error: with 14,383 test rows, accuracy near 0.5 has a standard error of about 0.4 points (sqrt(0.5*0.5/14,383)).
- **Why it matters for the slides:** the pipeline diagram and the Kaggle-vs-ours table are ready-made for the 2-minute pipeline slide. The standard-error number is the one-line answer to "is the forest better than logistic regression?" (0.516 vs 0.515: no, a tie). The report says openly that no cross-validation was run and that the forest was picked on the test set; expect a question on it.
- **Source:** `docs/Exam/AI Exposure and Salary - filled draft.docx`, `figures/report_*.png`


### 2026-12-01: Cross-validation and the overfitting check (Table 1 updated)
- **Who:** Eirik (with Claude)
- **Slide section:** Results / Q&A
- **What:** Table 1 now has 5-fold cross-validation on the training set (macro F1 mean ± std) and train accuracy next to test accuracy. Logistic regression 0.514 ± 0.005 (train 0.517, test 0.515); default forest 0.500 ± 0.002 (train 0.531, test 0.511); forest with `min_samples_leaf=20` 0.505 ± 0.004 (train 0.519, test 0.516). Logistic regression wins in all 5 folds. The default forest's train-test gap is 0.02 and `min_samples_leaf=20` shrinks it to 0.003.
- **Why it matters for the slides:** answers "is your model overfitting?" (no, the gap is tiny) and "how did you choose the model?" (cross-validation on training data, test used once). Train and test are both ~0.52, so the limit is missing information in the data, not the model. Team decision: keep the forest (feature importance, agent, gap only ~0.01); answer to "why not logistic regression?" is in `decisions.md` §7.
- **Source:** `modelling.py` cell 6, notebook section 7, `results/model_comparison.csv`, `decisions.md` §7
