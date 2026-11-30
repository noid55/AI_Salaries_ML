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
- **Source:** `agent/tools.py`, `decisions.md` §7

### 2026-11-30: Agent tools return errors instead of crashing
- **Who:** Eirik
- **Slide section:** GenAI
- **What:** For bad input (e.g. experience "senior" instead of "SE", or an unknown job category), the tools return an `{"error": ...}` dict listing the valid values instead of raising an exception. Gemini reads the error and retries with a valid value.
- **Why it matters for the slides:** a robustness point and a demo example: ask in plain words ("senior data scientist in Norway") and show the agent mapping it to our codes. Prepares us for "what happens if the user types something unexpected?"
- **Source:** `agent/tools.py` (`salary_stats`, `ai_exposure`)
