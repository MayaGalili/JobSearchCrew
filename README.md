# JobSearchCrew

JobSearchCrew uses CrewAI to research a job, compare it with the candidate profile
in `master_profile.md`, and generate a factual, one-page tailored CV.

The application has two explicit phases:

1. **Analyze fit and gaps** - the evaluation crew researches the role and company,
   compares the candidate profile with the job requirements, and calculates fit scores.
2. **Generate the CV** - this starts only after you review Phase 1 and approve it.
   The tailoring crew drafts the CV, audits it against `master_profile.md`, and renders
   a `.docx` file.

Both the Gradio UI and CLI use the same `evaluation_crew()` and `tailoring_crew()`
implementations in [src/crew.py](src/crew.py).

## Requirements

- macOS, Linux, or Windows
- Python 3.10-3.13
- [uv](https://docs.astral.sh/uv/)
- An OpenAI API key
- A Serper API key for the web research tool

## Install locally

Run these commands from the repository root:

```bash
uv sync
```

Create a `.env` file in the repository root:

```dotenv
OPENAI_API_KEY=your-openai-key
SERPER_API_KEY=your-serper-key
USER_NAME=your-full-name
```

Do not commit `.env`. 

Update the following project files with your specific changes:

- `resource/master_profile.md`
- `resource/cv_template.docx`

Verify the installation:

```bash
uv run python -c "import src.app; print('Startup import OK')"
uv run python -m unittest discover -s tests -v
```

## Run the Gradio app

Start the local web interface:

```bash
uv run jobsearchcrew-ui
```

Open the local URL printed by Gradio, normally:

```text
http://127.0.0.1:7860
```

To launch from the module directly:

```bash
uv run python src/app.py
```

### UI workflow

1. Paste a public job URL or the complete job description in the text box.
2. Click **Analyze Fit & Gaps**.
3. Review the fit score, strengths, gaps, and positioning recommendations.
4. The **Approve & Generate 1-Page CV** button becomes available only after Phase 1
   succeeds.
5. Click the approval button to run the tailoring and audit tasks.
6. Preview the generated Markdown and download the generated `.docx` file.

Blocked or login-protected job URLs cannot be scraped from the UI. Paste the full
job description text instead. Phase 2 does not rerun Phase 1: its crew inputs come
from the Gradio session state.

## Run the CLI

The terminal workflow remains available:

```bash
uv run jobsearchagents
```

Paste a job URL or job description and press `Ctrl+D` on macOS/Linux
(or `Ctrl+Z` then Enter on Windows) when finished. The CLI prints the research and
fit/gap analysis, then asks:

```text
Continue to create and audit a tailored CV? (y/N):
```

Enter `y` or `yes` to continue. Any other response stops without creating a CV.

## Generated files

The application writes generated data to `outputs/` and creates `logs/` as needed:

- `company_and_jd_brief.md` - extracted requirements and company research
- `fit_analysis.json` - structured fit score, strengths, gaps, and recommendations
- `tailored_cv.json` - audited structured CV content used for Word rendering
- `<user_name>_CV_<timestamp>.docx` - downloadable tailored CV

## Trace a CrewAI run

All crews in [src/crew.py](src/crew.py) enable CrewAI tracing with `tracing=True`.
Tracing records agent decisions, task timelines, tool calls, LLM calls, and task
outputs in CrewAI AMP.

### Authenticate

Sign in once from the project environment:

```bash
uv run crewai login
```

The browser flow connects your local environment to your CrewAI AMP account.

### Check and control trace collection

```bash
uv run crewai traces status
uv run crewai traces enable
uv run crewai traces disable
```

### Run and inspect

Start the Gradio app or CLI, then run both phases:

```bash
uv run jobsearchcrew-ui
# or
uv run jobsearchagents
```

Open [CrewAI AMP](https://app.crewai.com) and navigate to the traces or executions
view. Find the run by its recent timestamp. A trace shows:

- the evaluation and tailoring crews separately
- each agent and task
- Serper search calls
- LLM prompts and responses
- task timing and failures
- structured fit analysis and CV audit outputs

CrewAI can also retrieve recent task outputs locally:

```bash
uv run crewai log-tasks-outputs
```

To replay a failed task, use the task ID displayed by CrewAI:

```bash
uv run crewai replay -t <task_id>
```

Tracing requires CrewAI AMP login and account access. `SERPER_API_KEY` and
`OPENAI_API_KEY` are still required for an actual run.

## Project layout

```text
src/
  app.py                 # Gradio frontend
  main.py                # CLI frontend
  crew.py                # Evaluation and tailoring crew definitions
  config/
    agents.yaml          # Agent roles and goals
    tasks.yaml           # Task descriptions and outputs
  utils/
    job_fetcher.py       # URL fetching and job text cleanup
outputs/                 # Generated analysis and CV files
logs/                    # Local log directory created by the app
master_profile.md        # Candidate facts used by both phases
cv_template.docx         # docxtpl template rendered in Phase 2
```

## Troubleshooting

- **`OPENAI_API_KEY is required`**: set the key in `.env` or export it in your shell.
- **A URL cannot be scraped**: paste the full job description directly into the UI.
- **The Gradio port is already used**: stop the existing process or configure a
  different launch port in `launch_app()`.
- **No CV download appears**: confirm Phase 1 succeeded and click the approval button;
  inspect the terminal and CrewAI trace if the audit task fails.
- **Import or packaging errors**: run `uv sync` again, then
  `uv run python -c "import src.app"`.
