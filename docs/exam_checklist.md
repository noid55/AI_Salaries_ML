# DATA3800 exam project checklist

*Made 29 Nov 2026 from "Exam and final presentation instructions", the report template and our Kaggle notebook summary. All times are Oslo time.*

**Key legend**
- ✅ the Kaggle notebook already covers it (we can reuse and explain it)
- 🟡 the notebook covers part of it, so we need to finish it
- ❌ a gap: the notebook doesn't do it at all
- 🎤 matters for the presentation (put it on a slide, or be ready for a question about it)
- 👤 A / B / C = who owns it (see "Who does what" at the bottom)
- `[x]` = done in our repo · **Status:** notes = what our `pipeline` branch actually has (last checked Mon 30 Nov, 17:00, commit `931c2c3`)

---

## 📊 Progress (updated Mon 30 Nov)

| Section | Done | Partial | Missing |
|---|---|---|---|
| 1. Delivery and admin | 0 | 0 | 5 (+1 to check) |
| 2. Data and cleaning | 6 | 3 | 1 |
| 3. Models and evaluation | 0 | 0 | 8 |
| 4. GenAI / agent | 2 | 1 | 4 |
| 5. Notebooks and code | 2 | 1 | 2 |
| 6. Report | 0 | 1 | 3 + sections |
| 7. Presentation | 0 | 0 | 3 |

*Sections 1, 6 and 7 aren't in the repo, so their status is only what we know. Tick them yourselves as you go.*

**Where we are:** the data stage is basically frozen (`clean_salaries.csv`, 71,913 rows × 21 columns, exposure scores joined). Everything from features onward (model, figures, agent, notebook) is still to do, and that is most of the grade. The "Mon 30 Nov 12:00 data frozen" milestone is met. The "Mon evening baseline model" milestone is next.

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
- [ ] 🟡 **Decide on outliers.** The notebook only *flags* them. For a model, decide whether to drop, cap or keep them, and why. 🎤 👤 A
  - **Status: partial.** Flagged with IQR (2.4% of rows, `salary_outlier_flag`), but no drop, cap or keep decision yet. Tip: if the target is quantile-based salary bands, outliers matter much less.
- [x] 🟡 **Job title categories.** The notebook leaves 56% of rows as "Other". Your hand categorisation (`unique_job_titles.csv`) is a real improvement. Finish it and report the new "Other" share. 🎤 *Great before/after slide.* 👤 A + C
  - **Status: done.** "Other / Unclassified" went from **56% to 24.0%**: exact rules, then a keyword fallback, then `OVERRIDES` for titles listed under two categories. Still open: merge the tiny classes (NLP, 19 rows; Database & Network, 93 rows)?
- [x] ❌ **Join the AI exposure scores.** The notebook never actually does this. If "AI impact" is in the title, the model needs this number. 🎤 👤 A
  - **Status: done.** `Pipeline.py` §5 collapses the file to one row per ISCO code, maps each category to an ISCO code (`CATEGORY_TO_ISCO`), and joins on it with `validate="m:1"` and a check that no rows are lost.
  - **Still open:** 24% of rows ("Other") have no score. Keep them with a flag, impute, or drop? Also, exposure takes only 6 values (0.44–0.57), and job category fully decides it. 🎤
- [ ] ❌ Write down which preprocessing steps we took over from the notebook and which we changed. The instructions ask for this explicitly when using a pre-cleaned dataset. 👤 C
  - **Status: partial.** Mostly covered in `decisions.md`, but not yet as one explicit "taken over / changed / skipped" list for the report.
- [ ] ❌ Feature engineering: encoding categorical columns (one-hot, ordinal for experience level), maybe log of salary 👤 A
  - **Status: missing.**
- [x] 🎤 Keep a **decision log** from now on: every choice, and why. It feeds both the report's Methodology section and the questions round. 👤 everyone
  - **Status: done and in use** (`decisions.md`, 6 sections plus open team questions). Keep adding to it.

## 3. Models and evaluation (the biggest part of "ML pipeline quality", 40%)

**First, a choice the team has to make together:** regression (predict the salary in USD) or classification (predict a salary band, for example low / medium / high).

The instructions require a confusion matrix, which only makes sense for classification, and residuals, which only make sense for regression. **The simplest safe route is to do classification as the main task** (gives the confusion matrix), and optionally a quick regression alongside (gives residuals and R²). Ask yourselves: which question is more useful for someone looking at AI jobs? That answer goes on the "problem" slide.

**Status (Mon 30 Nov): nothing in this section exists yet**, and the classification vs regression choice is still open in `decisions.md`. The course flow to follow is `lab_week_44.ipynb`: `train_test_split`, `LogisticRegression` as the baseline, `DecisionTreeClassifier` / `RandomForestClassifier`, `classification_report`, `confusion_matrix`. scikit-learn is not installed in our `.venv` yet.
🎤 **Idea for the feature-importance slide:** exposure is fully decided by `job_category`, so a random forest will split the credit between them. Training one variant *with exposure but without category* answers "does AI exposure matter?" more fairly.

- [ ] ❌ Train/test split, with a sentence on why that split (and a fixed random seed so results repeat) 👤 A
- [ ] ❌ **Baseline model.** Something simple, for example always predicting the most common band, or logistic / linear regression. 🎤 👤 A
- [ ] ❌ **At least one improved model**, for example a decision tree or random forest (both are in the course material) 🎤 👤 A
- [ ] ❌ Right metrics for the task:
  - Classification: accuracy, precision, recall, F1
  - Regression: MAE or RMSE, and R²
- [ ] ❌ **Required figure/table: model comparison table**, baseline against improved 🎤 👤 A
- [ ] ❌ **Required figure: confusion matrix** 🎤 👤 A
- [ ] ❌ **Required figure: feature importance chart** 🎤 *This is probably your best slide: does AI exposure actually matter for salary, or is it mostly experience and country?* 👤 A
- [ ] ❌ **Required figure (if you do regression): residuals or predicted vs actual** 👤 A
- [ ] ❌ A one or two sentence interpretation under **every** figure and table. What does it show, what is the trade-off or limitation? 👤 A writes a draft, C polishes
- [ ] 🎤 If a model does badly, explain **why**. The instructions say a high score is not what earns the grade; the reasoning is.

## 4. GenAI / agent component (10%, plus part of the presentation)

**Status (Mon 30 Nov): nothing in the repo yet.** The tool choice is still an open team question in `decisions.md`.

- [ ] ❌ Decide what the agent does. Example that fits our data: *"Given a job, experience level and country, predict the salary band and explain in plain language why, including how exposed this job is to AI."* 🎤 👤 B
- [x] ❌ Pick a tool: an LLM API (Gemini, OpenAI), Hugging Face, LangChain, or a local model with Ollama. Free and reliable beats fancy. 👤 B
  - **Status:** Gemini (free API key) with tool calling. Tool skeletons in `agent/tools.py` on the `agent` branch.
- [ ] 🟡 **It must use our model output or our data**, not just chat. This is literally what it's graded on. 👤 B
  - **Status:** uses our data via tools (`agent/tools.py`), tested live 30 Nov. Model output still missing (`predict_band` is a placeholder).
- [ ] ❌ Make it work inside the notebook (or a small script the notebook calls), so the "end to end" requirement holds 👤 B
- [x] ❌ Don't put an API key in the zip. Explain in the README how to add one. 👤 B
  - **Status:** key lives in `.env` (git-ignored), `.env.example` and README explain the setup.
- [ ] ❌ Save a screenshot or sample dialogue for the report 👤 B
- [ ] ❌ Record a short demo video as a fallback in case the live demo fails 🎤 👤 B

## 5. Notebooks and code (part of "technical integration", 10%)

- [ ] 🟡 Runs **top to bottom** without errors on a fresh kernel. A notebook that only shows charts, or has loose snippets, counts as **incomplete**. 👤 A + B
  - **Status: missing.** We have **no Jupyter notebook yet**, only `.py` scripts (`Pipeline.py` + `Wash_data.py`), and the exam asks for notebooks. Also, `Pipeline.py` §5 sits outside `if __name__ == "__main__"` but uses `clean_salary_df`, so it only works when run as a script. Moving it into a notebook removes that problem.
- [ ] ❌ Separate sections for data preparation, modelling, evaluation and the agent 👤 A
  - **Status: partial for the data part.** `Pipeline.py` has numbered sections 1–8, and `Wash_data.py` splits cleaning into functions. Sections 3, 6, 7 and 8 are empty placeholders. There is no modelling, evaluation or agent section yet.
- [ ] ❌ States the Python version and main libraries (pandas, scikit-learn, etc.), for example with a `requirements.txt` 👤 B
  - **Status: missing.** There is no `requirements.txt`, and `README.md` is just the title.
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

1. Classification, regression, or both? (See section 3.) **Still open, and it blocks all model work. Settle it first.**
2. ~~Keep or change the duplicate rule?~~ **Decided:** drop exact duplicates (`decisions.md` §2).
3. Is AI exposure a feature in the model, or something the agent explains afterwards? (A feature makes the "AI impact" story stronger.) **Still open.** The join is done, so it can be a feature. Also decide what to do with the 24% of rows that have no score.
4. Which LLM tool for the agent, and does anyone already have a free API key working? **Decided: Gemini, free API key (Eirik).**
5. *(new)* Outliers: drop, cap or keep for the model?
6. *(new)* Merge the tiny categories (NLP, Database & Network) before modelling?
