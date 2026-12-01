# Decision log

Format: what we found, what we decided, why. Add new entries at the bottom of each section.

## 1. Data loading
- Found: `Salaries.csv` and `Exposure.csv` were saved with `to_csv` without `index=False`, so they contain an unnamed index column ("Unnamed: 0").
- Problem: with that column present, no rows count as identical, so the duplicate drop removes 0 rows.
- Decision: load both files with `index_col=0`.
- Result: the duplicate drop now removes 79,532 rows (151,445 -> 71,913).

## 2. Duplicates
- Found: 79,532 of 151,445 rows (52.5%) are exact duplicates. The rate rises from 0% (2020) to about 55% (2024).
- Decision: drop exact duplicates for the main model.
- Why: with a random train/test split, identical rows land on both sides, which inflates test scores (leakage). It also stops very common profiles from dominating by repetition.
- Caveat: there is no ID column, so identical rows may be different people with similar entries (coarse features, round salaries). We cannot prove which.
- To do: run the same baseline and random forest with duplicates kept, and compare in one small table.

## 3. Job title categories
- Starting point: the Kaggle notebook left 56% of rows as "Other".
- Our work: manual rules in `Wash_data.py` brought "Other / Unclassified" to 29.2% of rows (after deduplication).
- Decision: add a keyword fallback (e.g. "computer vision", "mlops", "architect", "analyst") for titles with no exact match. "Other" is now 24.0% of rows.
- Decision: 11 titles were listed under more than one real category, and the last one in the dictionary won silently. We now resolve them explicitly in `OVERRIDES`. Each override keeps the category that was already winning, so numbers did not change.
- Decision: generic titles ("Engineer", "Manager", "Product Manager", "Associate", "Consultant") stay in "Other". They are ambiguous, and guessing would add noise.
- Decision: merge NLP and Computer Vision into ML Engineer, and Database & Network Engineer into DevOps & Infrastructure Engineer, because classes of 19, 142 and 93 rows are too small to learn from. The original is kept as `job_category_detailed`. Side effect: merged database/network rows now use ISCO 2522 (exposure 0.57) instead of 2529 (0.49).

## 4. AI exposure data
- Source: ILO GenAI exposure scores (Gmyrek et al., 2025).
- Found: `Exposure.csv` is at task level (3,265 rows). The columns `mean_score_2025`, `SD_2025` and `mean_score_2023` are constant within each ISCO occupation (427 occupations).
- Decision: collapse to one row per ISCO occupation (`exposure_occ`) using the file's own `mean_score_2025` as the main exposure feature. We do not recompute the mean from task scores.
- Plan: map each job category (about 13) to an ISCO code and join `exposure_occ` on it, rather than mapping all 422 titles.
- Limitation to report: exposure will be constant within each job category, so it is strongly tied to `job_category`. This affects how we interpret feature importance for "does AI exposure matter?".

## 5. Other cleaning
- Experience level, employment type and remote ratio are decoded to readable labels.
- Salary outliers (IQR rule) are only flagged so far (2.4% of rows). To do: decide whether to drop, cap or keep them for the model, and why.
- To do: encoding (ordinal for experience level, one-hot for the rest), possibly log of salary.

## 6. Category -> ISCO bridge (joining exposure scores)
- Why: salaries only have job titles and our categories, while exposure scores are indexed by ISCO occupation codes. We need a bridge.
- Decision: map each job category to one ISCO code (`CATEGORY_TO_ISCO` in `Pipeline.py`) and join `exposure_occ` on it (many-to-one, checked with `validate="m:1"`, row count asserted unchanged).
- Mapping: Data Analyst and AI Architect -> 2511 Systems Analysts; Data Engineer -> 2519; Data Scientist and Research Scientist -> 2120; ML Engineer, AI Engineer, Software Engineer, Computer Vision and NLP -> 2512 Software Developers; DevOps & Infrastructure -> 2522; Database & Network -> 2529; Analytics Manager -> 1330.
- Caveat: ISCO-08 has no "data scientist" or "ML engineer" occupation, so these are judgement calls (least certain: Data Analyst, Data Engineer, Research Scientist, AI Architect).
- Why category-level and not title-level: fast, explainable, and the categories are needed as a model feature anyway. Title-level mapping would only help the generic "Other" titles ("Engineer", "Manager", "Associate" = 53% of "Other" rows), which no ISCO code fits.
- Possible later improvement: title-level overrides for mappable "Other" titles, with category-level as fallback.
- Result: 24% of rows ("Other / Unclassified") have no exposure score. ~~OPEN: keep with a missing-value flag, impute median plus flag, or drop for the exposure analysis?~~ Decided in §7: keep them, with the median plus a missing flag.
- Limitation: exposure takes only 6 distinct values (0.44 to 0.57), because every category is a tech job. It is therefore almost redundant with `job_category`, and the effect of exposure on salary may look small. We will report this as a finding about the narrow exposure range within AI/data jobs, not as a pipeline bug.
- ~~OPEN: is exposure a model feature or something the agent explains afterwards, given the point above?~~ Decided in §7: it is a model feature.

## 7. Modelling (`modelling.py`, PR #1)
- Decision: the main task is **classification** of salary band (Low / Medium / High). Why: the exam requires a confusion matrix, and a band is easier to explain to someone looking at AI jobs than a dollar estimate. Regression stays optional.
- Decision: the bands are terciles of `salary_in_usd`, computed on the **training set only** (cut-offs at 110,000 and 170,805 USD). Why: equal-sized classes make the baseline 33%, so accuracy is easy to read. Computing the cut-offs after the split keeps test salaries out of the target definition.
- Decision: **keep outliers.** Why: with rank-based bands, an extreme salary is simply "High" and can't pull the model. `salary_outlier_flag` is not used as a feature, because it is computed from the salary (that would be leakage).
- Decision: **AI exposure is a model feature.** The 24% "Other" rows without a score are kept. Their missing value is filled with the training median, and a missing-indicator column is added. This happens inside the scikit-learn `Pipeline`, fitted on training data only.
- Decision: random 80/20 split, seed 42. Limitation: the split mixes 2020–2025, so it doesn't test how well we predict future years.
- Result: baseline accuracy 0.332, logistic regression 0.515, random forest (`min_samples_leaf=20`) 0.516. In the ablation, removing exposure changes nothing, because exposure is a lookup of job category. Note: the ablation uses a default forest (no `min_samples_leaf`), so its "Full model" row (0.511) differs from the tuned forest in Table 1 (0.516); the rows are compared with each other, not with Table 1.
- Update 1 Dec: model selection now uses **5-fold cross-validation on the training set** (`StratifiedKFold`, seed 42, macro F1), and Table 1 shows **train accuracy** next to test accuracy. Results (CV mean ± std / train / test accuracy): logistic regression 0.514 ± 0.005 / 0.517 / 0.515; default forest 0.500 ± 0.002 / 0.531 / 0.511; forest with `min_samples_leaf=20` 0.505 ± 0.004 / 0.519 / 0.516. Logistic regression has the higher CV score in all 5 folds (by 0.005 to 0.018).
- Finding: overfitting is small. The default forest has the largest train-test gap (0.02), and `min_samples_leaf=20` closes it (0.003). Train and test scores are both about 0.52, so the ceiling is the information in the features (no company, city or skills; self-reported salaries), not overfitting.
- Decision 1 Dec (team): We keep the tuned random forest (`min_samples_leaf=20`) as the final model, although cross-validation gives logistic regression a slightly higher score (macro F1 0.514 vs 0.505, better in all 5 folds). Reasons: (1) the difference is about one point, and both reach the same test accuracy (0.515 vs 0.516); (2) the forest gives the feature importance chart the exam requires and is the model the agent's `predict_band` uses; (3) the forest barely overfits (train-test gap 0.003). That a linear model does as well tells us the effects are mostly additive (experience, country and role each add to the salary), so the forest's ability to model interactions doesn't help here.
- Review note (OPEN): the keyword fallback in `Wash_data.py` maps the one-word titles "Analyst" (2,783 rows) to Data Analyst and "Architect" (543 rows) to AI Architect. That conflicts with the rule in §3 that generic titles stay in "Other". Without these two rules, "Other" would be about 28.6% instead of 24.0%. Options: keep them and write down why (in an AI/data salary survey, "Analyst" most likely means data analyst), or drop them and rerun `Pipeline.py` and `modelling.py`.
- Reproducibility: `requirements.txt` pins `scikit-learn==1.9.1`, because the saved model (`results/salary_band_model.joblib`) only loads reliably with that version. Checked 30 Nov: a fresh environment reproduces every number, and `Pipeline.py` rebuilds the same `clean_salaries.csv`.

## 8. AI agent
- Decision (Eirik, 30 Nov): the agent uses Google Gemini through its free API key, with tool calling.
- Why: free and reliable is what the checklist asks for, and tool calling lets the LLM fetch real numbers from our data instead of making them up.
- How it works: the LLM never reads the CSV. It chooses which Python function to call (`agent/tools.py`), we run it, and the result goes back to the LLM, which writes the answer.
- Tools: `salary_stats(role, experience, country)` returns median `salary_in_usd` and row count; `ai_exposure(role)` returns `exposure_2025`; `predict_band(...)` predicts the salary band with the team's model (see "Connected (1 Dec)" below).
- Proposed purpose (not final): "Given a job, experience level and country, give the salary band and explain why, including how exposed the job is to AI."
- Design choice: tools return the row count with every median, so the agent can warn about tiny samples (e.g. Senior Data Scientist in Norway has only 1 row, while the US has 3,434).
- OPEN: filter country on `company_location` (where the company is) or `employee_residence` (where the person lives)?
- Built (30 Nov): `agent/agent.py` creates a Gemini chat with the three tools and a system prompt. The SDK's automatic function calling runs the tools for us. The tool calls are printed, so the demo shows where each number comes from.
- Draft system prompt rules: every number from a tool; map plain words to our codes (Norway -> NO, senior -> SE); retry on tool errors; always state the row count and warn when the median rests on fewer than 10 salaries; decline off-topic questions. Temperature 0.2 for consistent answers. The threshold of 10 is a judgement call, open for the team.
- API key: read from a local `.env` file (in `.gitignore`); `.env.example` shows the format. The key never goes into git or the zip.
- Connected (1 Dec): `predict_band` now uses the team's model (`results/salary_band_model.joblib`, see §7). The user gives job, experience and country (optionally remote ratio and company size). The exposure score is looked up from the category, and the remaining features get the most common value in the data (full-time, 2025, same country for company and employee, company size M). The tool returns the band, its USD range, the class probabilities, the assumptions and the model's caveats. Sanity check from A reproduced exactly (High 0.47 / Medium 0.37 / Low 0.17).
- Decision: the system prompt tells the agent to state the 52% accuracy and to present AI exposure as context, never as the reason for the salary, because the ablation in §7 shows exposure adds nothing beyond job category.

## Open team questions
- ~~Classification (salary band) or regression, or both?~~ Decided in §7: classification.
- ~~Is AI exposure a model feature, or only something the agent explains afterwards?~~ Decided in §7: it is a model feature.
- Keep or drop the keyword rules for "Analyst" and "Architect"? (§7)
- ~~Which LLM tool for the agent?~~ Decided: Gemini, free API key (see §8).
