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
- Open: "NLP" (19 rows) and "Database & Network Engineer" (93 rows) are very small classes. Consider merging them into larger categories before modelling.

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
- Result: 24% of rows ("Other / Unclassified") have no exposure score. OPEN: keep with a missing-value flag, impute median plus flag, or drop for the exposure analysis?
- Limitation: exposure takes only 6 distinct values (0.44 to 0.57), because every category is a tech job. It is therefore almost redundant with `job_category`, and the effect of exposure on salary may look small. We will report this as a finding about the narrow exposure range within AI/data jobs, not as a pipeline bug.
- OPEN: is exposure a model feature or something the agent explains afterwards, given the point above?

## 7. AI agent
- Decision (Eirik, 30 Nov): the agent uses Google Gemini through its free API key, with tool calling.
- Why: free and reliable is what the checklist asks for, and tool calling lets the LLM fetch real numbers from our data instead of making them up.
- How it works: the LLM never reads the CSV. It chooses which Python function to call (`agent/tools.py`), we run it, and the result goes back to the LLM, which writes the answer.
- Tools: `salary_stats(role, experience, country)` returns median `salary_in_usd` and row count; `ai_exposure(role)` returns `exposure_2025`; `predict_band(...)` is a placeholder until the team's model exists.
- Proposed purpose (not final): "Given a job, experience level and country, give the salary band and explain why, including how exposed the job is to AI."
- Design choice: tools return the row count with every median, so the agent can warn about tiny samples (e.g. Senior Data Scientist in Norway has only 1 row, while the US has 3,434).
- OPEN: filter country on `company_location` (where the company is) or `employee_residence` (where the person lives)?
- Built (30 Nov): `agent/agent.py` creates a Gemini chat with the three tools and a system prompt. The SDK's automatic function calling runs the tools for us. The tool calls are printed, so the demo shows where each number comes from.
- Draft system prompt rules: every number from a tool; map plain words to our codes (Norway -> NO, senior -> SE); retry on tool errors; always state the row count and warn when the median rests on fewer than 10 salaries; decline off-topic questions. Temperature 0.2 for consistent answers. The threshold of 10 is a judgement call, open for the team.
- API key: read from a local `.env` file (in `.gitignore`); `.env.example` shows the format. The key never goes into git or the zip.

## Open team questions
- Classification (salary band) or regression, or both? (Checklist suggests classification as the main task.)
- Is AI exposure a model feature, or only something the agent explains afterwards?
- ~~Which LLM tool for the agent?~~ Decided: Gemini, free API key (see section 7).