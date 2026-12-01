# AI_Salaries_ML

DATA3800 exam project. We predict salaries for AI and data jobs and relate them to how exposed each job is to generative AI, using the ILO GenAI exposure scores (Gmyrek et al., 2025). A small LLM agent (Google Gemini) answers salary questions using our own data.

## Setup

Requires Python 3.13 or newer (we developed with 3.14.7, and checked that 3.13 also works; see `requirements.txt`). The pinned scikit-learn version must match the one that saved `results/salary_band_model.joblib`. From the project root, in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Project structure

| File / folder | What it does |
|---|---|
| `AI_Salaries_ML.ipynb` | **The main notebook.** Runs everything top to bottom: data, cleaning, exposure join, models, evaluation and the agent |
| `Import_Salaries_locally.py` | Downloads the raw salary data (ai-jobs.net) to `Salaries.csv` |
| `Import_Exposure_locally.py` | Converts the ILO exposure scores (`Exposure.xlsx`) to `Exposure.csv` |
| `Wash_data.py` | Cleaning: duplicates, job title categories, readable labels, outlier flag |
| `Pipeline.py` | Loads both datasets, cleans them, joins the exposure scores and writes `clean_salaries.csv` |
| `clean_salaries.csv` | The frozen, cleaned dataset (71,913 rows, 21 columns) that the models and the agent use |
| `agent/` | The LLM agent (see below) |
| `decisions.md` | Decision log: what we found, what we decided, and why |
| `docs/` | Exam checklist, presentation log and course material |

## Running the notebook

Open `AI_Salaries_ML.ipynb` from the project root (PyCharm or Jupyter, with the `.venv` kernel) and choose *Restart kernel and run all*. It takes about 4 minutes, mostly the 5-fold cross-validation in section 7. Section 10 calls Gemini only if you have added an API key (see below); without one it still runs and shows the tool output.

## Running the data pipeline

`clean_salaries.csv` is already in the repo, so you only need this to rebuild it:

```powershell
python Pipeline.py
```

## The AI agent

The agent answers one kind of question: *for a job, an experience level and a country, what is the typical salary, and how exposed is the job to generative AI?*

Gemini never reads the data directly. It calls our Python functions in `agent/tools.py`, and writes its answer from what they return:

- `salary_stats(role, experience, country)`: median salary in USD and how many salaries it is based on
- `ai_exposure(role)`: ILO GenAI exposure score for the job category
- `predict_band(role, experience, country, remote_ratio, company_size)`: salary band (Low / Medium / High) from our trained random forest (`results/salary_band_model.joblib`), with probabilities

### 1. Add a Gemini API key

1. Get a free key at https://aistudio.google.com/apikey
2. Create a file called `.env` in the project root (see `.env.example`):

   ```
   GEMINI_API_KEY=your-key-here
   ```

`.env` is in `.gitignore`, so the key is never committed or included in the zip. Never paste the key into the code.

### 2. Chat with the agent

Run from the project root (not from inside `agent/`):

```powershell
python -m agent.agent
```

Type a question, for example *"What does a senior data scientist earn in Norway?"*, and `quit` to stop. Each tool call is printed, so you can see where every number comes from:

```
[tool] salary_stats({'role': 'Data Scientist', 'experience': 'SE', 'country': 'NO'})
[tool] ai_exposure({'role': 'Data Scientist'})
```

### 3. Run a single prompt from Python or a notebook

```python
from agent.agent import create_chat, ask

chat = create_chat()
print(ask(chat, "What does a senior data scientist earn in Norway?"))
print(ask(chat, "And in the US?"))  # same chat, so it remembers the context
```

Call `create_chat()` again to start a fresh conversation. Use `ask(chat, question, show_tool_calls=False)` to hide the tool calls.

To run one prompt directly from PowerShell:

```powershell
python -c "from agent.agent import create_chat, ask; print(ask(create_chat(), 'What does a senior ML engineer earn in Germany?'))"
```

### Useful commands

| Command | What it does |
|---|---|
| `python agent/tools.py` | Tests the tools against known values from the data (no API key needed) |
| `python -m agent.list_models` | Lists the Gemini models your key can use |

### Troubleshooting

- **`503` or `429` errors**: the agent switches model automatically; see [Models and API errors](#models-and-api-errors) below.
- **`ModuleNotFoundError: No module named 'agent'`**: run the command from the project root, with `-m`.
- **API key errors**: check that `.env` is in the project root and the line is exactly `GEMINI_API_KEY=...` with no quotes or spaces.

### Models and API errors

The agent tries the models in the `MODELS` list at the top of `agent/agent.py`, in order. If a model is busy (503) or its daily quota is used up (429), it **switches to the next model automatically** and keeps the conversation so far. You will see a line like:

```
[gemini-3.5-flash-lite returned 503, switching to gemini-3.8-flash]
```

Only if every model fails does it stop with the error. To change the order, edit `MODELS`.

All models in the list are free on the Gemini API free tier and were available to our key on 30 Nov 2026 (checked against Google's pricing page and with `list_models`):

| Model | Notes |
|---|---|
| `gemini-3.5-flash-lite` | First choice. Smaller and faster, and usually available. |
| `gemini-3.8-flash` | Newest flash model. Often busy (503). |
| `gemini-3.6-flash` | Often busy (503). |
| `gemini-3.5-flash` | Not listed on the pricing page, but works on our free key. Tested with our tools: correct answers. |
| `gemini-4-hydrogen` | Last, because Google may use free-tier prompts to it to improve its products. |

Not on the free tier (do not use): `gemini-4-argon`, `gemini-4-carbon`, `gemini-4-neon`, and `gemini-3.1-pro-preview`. `gemini-3.7-flash` shows up in `list_models` but not on Google's pricing page, so we do not rely on it.

Run `python -m agent.list_models` to see the models your own key can use.

**`503 UNAVAILABLE` ("high demand")**
- Meaning: Google's servers for that model are overloaded. It is not your key or our code, and it does not use up your quota.
- Fix: the agent switches to the next model by itself. If all are busy, wait a minute and try again.

**`429 RESOURCE_EXHAUSTED` ("quota exceeded")**
- Meaning: you have used the free daily limit for that model, about 20 requests per model per day.
- One question uses 2 to 3 requests: one where Gemini asks for the tools, one where it writes the answer, plus one more if it has to retry after a tool error. That is only about 7 to 10 questions per model per day.
- Fix: the limit is per model, so the agent switches to the next model by itself. The quota resets daily, at about 09:00 Oslo time.

**Before a demo**
- Avoid testing on the same day, so the quota is full.
- Keep a second API key (from another team member) as a backup.
- Have a recorded demo ready in case all models are busy.

### Limitations

- About 84% of the rows are US companies, so many countries have only a few salaries. The agent reports the count and warns when it is below 10.
- "Other / Unclassified" jobs (24% of rows) have no exposure score, because no ISCO occupation fits them.
- The salary band model is right about 52% of the time (33% by chance), and Medium is its weakest band. The agent says so in every answer.
- The agent only knows what the tools return. It does not know about salaries after the dataset's last update.
