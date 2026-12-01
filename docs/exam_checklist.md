# DATA3800 exam project checklist

*Made 29 Nov 2026 from "Exam and final presentation instructions", the report template and our Kaggle notebook summary. All times are Oslo time.*

**Key legend**
- ✅ the Kaggle notebook already covers it (we can reuse and explain it)
- 🟡 the notebook covers part of it, so we need to finish it
- ❌ a gap: the notebook doesn't do it at all
- 🎤 matters for the presentation (put it on a slide, or be ready for a question about it)
- 👤 A / B / C = who owns it (see "Who does what" at the bottom)
- `[x]` = done in our repo · **Status:** notes = what our `pipeline` branch actually has (last checked Mon 30 Nov, 23:30, after PR #1 added `modelling.py`)

---

## 📊 Progress (updated Mon 30 Nov)

| Section | Done | Partial | Missing |
|---|---|---|---|
| 1. Delivery and admin | 0 | 0 | 5 (+1 to check) |
| 2. Data and cleaning | 8 | 2 | 0 |
| 3. Models and evaluation | 7 | 2 | 0 (+1 not needed) |
| 4. GenAI / agent | 3 | 0 | 4 |
| 5. Notebooks and code | 3 | 1 | 1 |
| 6. Report | 0 | 1 | 3 + sections |
| 7. Presentation | 0 | 0 | 3 |

*Sections 1, 6 and 7 aren't in the repo, so their status is only what we know. Tick them yourselves as you go.*

**Where we are:** the data is frozen (`clean_salaries.csv`, 71,913 rows × 22 columns). `modelling.py` (PR #1) trains and evaluates the salary-band models, and saves all required figures and the model for the agent. Both Mon 30 Nov milestones are met on the data and model side. The biggest gaps now are **no Jupyter notebook**, connecting the agent to the model, the README, and the report.

---

## ⏰ The two hard deadlines

| What | When | Where |
|---|---|---|
| **Report (PDF) + one zip (notebooks, code, data)** | **Wednesday 2 December, 14:00** | WiseFlow, delivered once by the group |
| **Presentation** (15 min + 5 min questions) | 9 or 10 December, 15:00–17:00, slot depends on group number | N040.108, Pilestredet 32 |

**The honest picture:** today is Sunday 29 Nov, so we have about **2.5 working days** until the report deadline. The working demo and the agent are judged as part of the submission, so they need to work by Wednesday too, not by the presentation. The plan below is built around that.

### Our own internal deadlines (suggested)

| When | Milestone |
|---|---|
| **Sun 29 Nov, evening** | Research question agreed. Roles split. WiseFlow group created. Check our group number and presentation slot. |
| **Mon 30 Nov, 12:00** | ✅ Data is "frozen": duplicate decision made, job titles categorised, exposure scores joined. Everyone works from the same clean CSV after this. *(Done: `clean_salaries.csv` on the `pipeline` branch. Outliers and the "Other" rows' missing exposure are still open.)* |
| **Mon 30 Nov, evening** | Baseline model runs and gives numbers. The agent can answer one question using real data. |
| **Tue 1 Dec, 18:00** | Improved models, all required figures, agent connected to the model. Full report draft. |
| **Tue 1 Dec, evening** | Notebook runs top to bottom on a fresh kernel (restart and run all). Someone *other* than the author tries it. |
| **Wed 2 Dec, 12:00** | **Submit.** That leaves two hours of buffer before the 14:00 deadline for upload problems. |
| **3–8 Dec** | Slides, demo recording, two timed rehearsals. |

---

## 1. Delivery and admin

- [ ] ❌ Create the group in WiseFlow with **every member** in it, *before* delivering 👤 C
- [ ] ❌ Find our group number and presentation slot (the schedule lists Groups 1–18 on 9 and 10 Dec) 👤 C
- [ ] ❌ Deliver exactly **two files**: the report PDF and one zip 👤 C
- [ ] ❌ The zip has: notebooks, code, data files (or clear instructions for downloading them), and run instructions (a README) 👤 A + C
- [ ] ❌ Unzip the zip on another computer and run it before submitting. This catches missing files and hard-coded paths like `C:\Users\...` 👤 B
- [ ] ❓ GenAI workshop participation is worth **5%**. Check that all three of you are registered as having taken part.

## 2. Data and cleaning (part of "ML pipeline quality", 40%)

- [x] ✅ Fetch both sources reproducibly (salary survey + ILO exposure scores) 🎤
  - **Status: done.** `Import_Salaries_locally.py` and `Import_Exposure_locally.py` read straight from the GitHub URLs.
- [ ] ✅ Explore before cleaning: types, missing values, coded values
  - **Status: partial.** `Pipeline.py` prints `.shape` and `.info()` and notes the 6 nulls in the exposure file. Section "3. Explore data" is still empty: no `.describe()`, no value counts, no charts. The Kaggle notebook's 3 charts would fill this and give report figures.
- [x] 🟡 **Decide on duplicates.** The notebook drops all exact duplicates (151k → 72k rows). Agree as a team if that is right, and write down why. 🎤 *Examiners will very likely ask about a 53% drop.* 👤 A
  - **Status: done.** Drop exact duplicates (151,445 → 71,913). The reason is in `decisions.md` §2: leakage across the train/test split. Still open there: a small "duplicates kept vs dropped" model comparison.
- [x] ✅ Decode codes (EN → Entry-level, etc.)
  - **Status: done** in `Wash_data.py` (`experience_level_label`, `employment_type_label`, `work_mode`).
- [x] 🟡 **Decide on outliers.** The notebook only *flags* them. For a model, decide whether to drop, cap or keep them, and why. 🎤 👤 A
  - **Status: done.** Flagged with IQR (2.4% of rows, `salary_outlier_flag`) and **kept**. The target is a tercile band, so an extreme salary is just "High" and can't pull the model. The flag is not a feature. See `decisions.md` §7.
- [x] 🟡 **Job title categories.** The notebook leaves 56% of rows as "Other". Your hand categorisation (`unique_job_titles.csv`) is a real improvement. Finish it and report the new "Other" share. 🎤 *Great before/after slide.* 👤 A + C
  - **Status: done.** "Other / Unclassified" went from **56% to 24.0%**: exact rules, then a keyword fallback, then `OVERRIDES` for titles listed under two categories. The tiny classes are merged (NLP and Computer Vision into ML Engineer, Database & Network into DevOps), and the original is kept as `job_category_detailed`. ⚠️ From the PR #1 review: the keyword fallback categorises the one-word titles "Analyst" (2,783 rows) and "Architect" (543 rows). That conflicts with the "generic titles stay Other" rule. Without them, Other would be about 28.6%. The team still has to decide, see `decisions.md` §7. 🎤
- [x] ❌ **Join the AI exposure scores.** The notebook never actually does this. If "AI impact" is in the title, the model needs this number. 🎤 👤 A
  - **Status: done.** `Pipeline.py` §5 collapses the file to one row per ISCO code, maps each category to an ISCO code (`CATEGORY_TO_ISCO`), and joins on it with `validate="m:1"` and a check that no rows are lost.
  - **Decided:** the 24% "Other" rows are kept. Inside the model, the missing score is filled with the training median, plus a missing-indicator column. Exposure takes only 6 values (0.44–0.57), and job category fully decides it. 🎤
- [ ] ❌ Write down which preprocessing steps we took over from the notebook and which we changed. The instructions ask for this explicitly when using a pre-cleaned dataset. 👤 C
  - **Status: partial.** Mostly covered in `decisions.md`, but not yet as one explicit "taken over / changed / skipped" list for the report.
- [x] ❌ Feature engineering: encoding categorical columns (one-hot, ordinal for experience level), maybe log of salary 👤 A
  - **Status: done** in `modelling.py` cell 5: ordinal encoding for experience level, one-hot for the other categoricals (categories under 100 rows grouped), median imputation plus a flag for exposure, and scaled numerics. All of it sits inside a scikit-learn `Pipeline` fitted on the training data only. No log of salary, since classification doesn't need it.
- [x] 🎤 Keep a **decision log** from now on: every choice, and why. It feeds both the report's Methodology section and the questions round. 👤 everyone
  - **Status: done and in use** (`decisions.md`, 6 sections plus open team questions). Keep adding to it.

## 3. Models and evaluation (the biggest part of "ML pipeline quality", 40%)

**First, a choice the team has to make together:** regression (predict the salary in USD) or classification (predict a salary band, for example low / medium / high).

The instructions require a confusion matrix, which only makes sense for classification, and residuals, which only make sense for regression. **The simplest safe route is to do classification as the main task** (gives the confusion matrix), and optionally a quick regression alongside (gives residuals and R²). Ask yourselves: which question is more useful for someone looking at AI jobs? That answer goes on the "problem" slide.

**Status (Mon 30 Nov, late): mostly done in `modelling.py` (PR #1).** We chose classification of salary band (Low / Medium / High, with training-set tercile cut-offs at 110,000 and 170,805 USD), see `decisions.md` §7. With `requirements.txt`, the results reproduce exactly in a fresh environment. scikit-learn isn't installed in our `.venv` yet, so run `pip install -r requirements.txt` there.
🎤 **Idea for the feature-importance slide:** exposure is fully decided by `job_category`, so a random forest will split the credit between them. Training one variant *with exposure but without category* answers "does AI exposure matter?" more fairly.

- [x] ❌ Train/test split, with a sentence on why that split (and a fixed random seed so results repeat) 👤 A
  - **Status: done.** Random 80/20 split (57,530 / 14,383 rows), seed 42. Limitation: the random split mixes 2020–2025, so it doesn't test how well we predict future years.
- [x] ❌ **Baseline model.** Something simple, for example always predicting the most common band, or logistic / linear regression. 🎤 👤 A
  - **Status: done.** Most-frequent baseline: accuracy 0.332, macro F1 0.166.
- [x] ❌ **At least one improved model**, for example a decision tree or random forest (both are in the course material) 🎤 👤 A
  - **Status: done.** Accuracy / macro F1: logistic regression 0.515 / 0.514, random forest 0.511 / 0.501, random forest with `min_samples_leaf=20` 0.516 / 0.509. ⚠️ The forest was picked on the test set and is tied with logistic regression. Write one sentence on why it was chosen, or choose `min_samples_leaf` with `cross_val_score` on the training data.
- [x] ❌ Right metrics for the task:
  - Classification: accuracy, precision, recall, F1
  - Regression: MAE or RMSE, and R²
  - **Status: done.** Accuracy and macro F1 are in the comparison table, and `classification_report` gives precision, recall and F1 per band for the chosen model.
- [x] ❌ **Required figure/table: model comparison table**, baseline against improved 🎤 👤 A
  - **Status: done.** `results/model_comparison.csv`, plus the ablation in `results/ablation.csv`.
- [x] ❌ **Required figure: confusion matrix** 🎤 👤 A
  - **Status: done.** `figures/confusion_matrix.png` and `figures/confusion_matrix_normalized.png`.
- [x] ❌ **Required figure: feature importance chart** 🎤 *This is probably your best slide: does AI exposure actually matter for salary, or is it mostly experience and country?* 👤 A
  - **Status: done.** `figures/feature_importance_full.png` and `figures/feature_importance_no_category.png`. Lead with the ablation (exposure adds 0.000 beyond job category), because impurity importance splits the credit between exposure and category.
- [ ] ❌ **Required figure (if you do regression): residuals or predicted vs actual** 👤 A
  - **Status: not needed** unless we add the optional regression.
- [ ] 🟡 A one or two sentence interpretation under **every** figure and table. What does it show, what is the trade-off or limitation? 👤 A writes a draft, C polishes
  - **Status: partial.** Drafts are in `docs/presentation-log.md`. They still need to go under each figure in the notebook and the report.
- [ ] 🟡 🎤 If a model does badly, explain **why**. The instructions say a high score is not what earns the grade; the reasoning is.
  - **Status: partial.** The reasoning is in `docs/presentation-log.md` but not yet in the report: the Medium band is weak, about 80% of errors are between neighbouring bands, and we have no skill or employer features.

## 4. GenAI / agent component (10%, plus part of the presentation)

**Status (Tue 1 Dec):** the agent works on the `agent` branch (`agent/`, see README). Gemini with tool calling, tested live.

- [ ] ❌ Decide what the agent does. Example that fits our data: *"Given a job, experience level and country, predict the salary band and explain in plain language why, including how exposed this job is to AI."* 🎤 👤 B
- [x] ❌ Pick a tool: an LLM API (Gemini, OpenAI), Hugging Face, LangChain, or a local model with Ollama. Free and reliable beats fancy. 👤 B
  - **Status:** Gemini (free API key) with tool calling. Tool skeletons in `agent/tools.py` on the `agent` branch.
- [x] 🟡 **It must use our model output or our data**, not just chat. This is literally what it's graded on. 👤 B
  - **Status:** uses both: our data via `salary_stats`/`ai_exposure`, and the trained random forest via `predict_band` (connected 1 Dec, tested live).
- [x] ❌ Make it work inside the notebook (or a small script the notebook calls), so the "end to end" requirement holds 👤 B
  - **Status:** section 10 of `AI_Salaries_ML.ipynb` shows the tools and runs the agent (skips cleanly without a key or when Gemini is busy).
- [x] ❌ Don't put an API key in the zip. Explain in the README how to add one. 👤 B
  - **Status:** key lives in `.env` (git-ignored), `.env.example` and README explain the setup.
- [ ] ❌ Save a screenshot or sample dialogue for the report 👤 B
- [ ] ❌ Record a short demo video as a fallback in case the live demo fails 🎤 👤 B

## 5. Notebooks and code (part of "technical integration", 10%)

- [x] 🟡 Runs **top to bottom** without errors on a fresh kernel. A notebook that only shows charts, or has loose snippets, counts as **incomplete**. 👤 A + B
  - **Status (1 Dec): done, needs a second person to try it.** `AI_Salaries_ML.ipynb` runs top to bottom on a fresh kernel in about 40 s and reproduces `clean_salaries.csv` and every number in `results/`. Earlier note: we had only `.py` scripts (`Pipeline.py`, `Wash_data.py`, `modelling.py`), and the exam asks for notebooks. `modelling.py` already uses `# %%` cells, so it converts easily. Remove `matplotlib.use("Agg")` when converting, or the figures won't show inline. Also, `Pipeline.py` §5 sits outside `if __name__ == "__main__"` but uses `clean_salary_df`, so it only works when run as a script. Moving it into a notebook removes that problem.
- [x] ❌ Separate sections for data preparation, modelling, evaluation and the agent 👤 A
  - **Status (1 Dec):** the notebook has 11 numbered sections: setup, load, explore, clean, exposure join, bands and features, models, evaluation, ablation, agent, conclusions (to be written).
  - **Status: partial for the data part.** `Pipeline.py` has numbered sections 1–8, and `Wash_data.py` splits cleaning into functions. Sections 3, 6, 7 and 8 are empty placeholders. There is no modelling, evaluation or agent section yet.
- [x] ❌ States the Python version and main libraries (pandas, scikit-learn, etc.), for example with a `requirements.txt` 👤 B
  - **Status: done.** `requirements.txt` (UTF-8, Python 3.14) pins `scikit-learn==1.9.1`, which the saved model needs, plus the agent's libraries. I checked that `modelling.py` reproduces every number in a fresh environment. `README.md` is still just the title.
- [x] ❌ Comments and notebook text in **English** 👤 everyone
  - **Status: done so far.** Keep it up in the notebook.
- [x] ❌ No hard-coded paths to your own computers 👤 B
  - **Status: done so far.** All paths are relative (`Salaries.csv`, `Exposure.csv`, `clean_salaries.csv`). Don't put the untracked `AI_Salaries_ML/` folder (a second copy of the repo) in the zip.

## 6. Report (15%, and it carries the whole submission)

8–12 pages as a PDF, **not counting** references and appendix. 12 pt Arial, Calibri or Times New Roman. Report can be in English or Norwegian.

| Section in the template | Kaggle covers? | Owner |
|---|---|---|
| Front page: **group name/number, all members and student IDs**, project title | ❌ | C |
| 1. Introduction: problem, research question, hypothesis, social/business impact 🎤 | ❌ | C |
| 2. Data description: sources, size, features, preprocessing, descriptive stats and plots 🎤 | 🟡 notebook steps + its 3 charts | C, with A's numbers |
| 3. Methodology: which models, why, how the data was split | ❌ | A drafts, C edits |
| 4. Results and evaluation: comparison table, figures, metrics, why one model won 🎤 | ❌ | A drafts, C edits |
| 5. Discussion: limitations, data quality, bias, ethics 🎤 | 🟡 notebook lists some limitations | C |
| 6. GenAI / agent component, with screenshot or dialogue 🎤 | ❌ | B drafts, C edits |
| 7. Conclusion and next steps | ❌ | C |
| 8. References: **one consistent citation style**. Must cite the ILO exposure data (Gmyrek et al., 2025, CC BY), the aijobs.net salary data, and the Kaggle notebook | 🟡 sources known | C |
| 9. Appendix (optional) | — | C |

**Status (Mon 30 Nov):** C can start sections 2 (Data) and 5 (Discussion) now. `decisions.md` already covers most of the Methodology for data prep, and these numbers are ready to use: 151,445 → 71,913 rows, "Other" 56% → 24%, IQR outliers 2.4%, exposure range 0.44–0.57, and 24% of rows without a score.

- [ ] ❌ All figures and tables **numbered, with titles, labelled axes and legends** 👤 C
- [ ] ❌ Refer to the notebook instead of pasting code, e.g. "see Notebook section 3.2" 👤 C
- [ ] ❌ Limitations worth covering (from the Kaggle summary): 84% of rows are US companies, self-reported survey, the duplicate question, approximate job-to-occupation mapping, no inflation adjustment 🎤 👤 C

## 7. Presentation (10%, on 9 or 10 Dec)

15 minutes, then 5 minutes of questions. The instructions suggest this timing:

| Part | Time | Content | Owner |
|---|---|---|---|
| The problem | 2 min | What is happening with AI and jobs, who it affects. One slide. | C |
| The data | 2 min | Two sources, what one row is, 151k → 72k rows | A |
| The pipeline | 2 min | **One diagram:** fetch → clean → categorise → exposure join → model → agent | A |
| Results | 3 min | Comparison table + feature importance. Say what the numbers *mean*. | A |
| GenAI component | 4 min | Live demo, with the recording ready as backup | B |
| Limitations and next steps | 2 min | At least one thing that didn't work, and what you'd do with another month | C |

- [ ] ❌ Slides done by Fri 4 Dec 👤 C
- [ ] ❌ Two timed rehearsals. The common failure is 8 minutes on the problem and 90 seconds on results. 👤 everyone
- [ ] ❌ Everyone can explain every decision in the decision log, not just their own part. Questions cover the report **and** the general course topics. 👤 everyone

---

## Who does what (suggested split)

| Person | Role | Main items | Busiest days |
|---|---|---|---|
| **A** | Data and models | Duplicates, outliers, title categories, exposure join, encoding, split, baseline + improved models, all required figures | Mon–Tue |
| **B** | Agent and reliability | The agent, connecting it to the model, requirements file, README / run instructions, "does the zip run on another computer" test, demo recording | Mon–Wed |
| **C** | Report and presentation | WiseFlow group, report (owns the document, others send drafts), references, decision log, slides, rehearsal planning; helps A with job title categories | Tue–Wed, then 3–8 Dec |

**Why this split:** A's work blocks everyone else, so A should start first and freeze the data by Monday midday. B can start the agent straight away using the clean Kaggle CSV and swap in the real model on Tuesday. C can write the Introduction, Data and Discussion sections right away, since those don't depend on model results.

**Hand-offs to agree on:**
1. A → B and C: the frozen clean CSV (Mon 12:00)
2. A → B: the trained model and how to call it (Mon evening)
3. A and B → C: figures, numbers and a few sentences each (Tue 18:00)

---

## Quick questions to settle as a team tonight

1. ~~Classification, regression, or both?~~ **Decided:** classification of salary band (`decisions.md` §7).
2. ~~Keep or change the duplicate rule?~~ **Decided:** drop exact duplicates (`decisions.md` §2).
3. Is AI exposure a feature in the model, or something the agent explains afterwards? (A feature makes the "AI impact" story stronger.) **Decided:** it's a model feature. The 24% without a score get the median value plus a missing flag (`decisions.md` §7). The ablation shows it adds nothing beyond job category.
4. Which LLM tool for the agent, and does anyone already have a free API key working? **Decided:** Gemini, free API key (Eirik, `decisions.md` §8).
5. ~~Outliers: drop, cap or keep for the model?~~ **Decided:** keep (`decisions.md` §7).
6. ~~Merge the tiny categories (NLP, Database & Network) before modelling?~~ **Decided:** merged (`decisions.md` §3).
7. *(new)* Keep or drop the keyword rules for the one-word titles "Analyst" and "Architect"? (`decisions.md` §7)
