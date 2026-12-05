# JobSearchCrew

JobSearchCrew uses [CrewAI](https://docs.crewai.com) to research a job, compare it
with **your** profile, and generate a factual, one-page tailored CV (`.docx`).

It works in two phases:

1. **Analyze fit and gaps** - researches the role and company, compares it with your
   profile, and gives fit scores.
2. **Generate the CV** - runs only after you review Phase 1 and approve. It drafts the
   CV, audits it against your profile (nothing invented), and fills your Word template.

You can use it from a web UI (Gradio) or from the terminal.

## Quick start

### 1. Prerequisites

- Python 3.10-3.13
- [uv](https://docs.astral.sh/uv/) (Python package/project manager). Install it with
  `curl -LsSf https://astral.sh/uv/install.sh | sh` (macOS/Linux) or see the uv docs
  for Windows.
- An [OpenAI API key](https://platform.openai.com/api-keys)
- A [Serper API key](https://serper.dev) (web search used by the research agent)

### 2. Get the code and install dependencies

```bash
git clone <this-repo-url>
cd JobSearchCrew
uv sync
```

`uv sync` creates a `.venv` and installs everything. You never need to activate it:
put `uv run` in front of commands and uv uses the project environment for you.

### 3. Create your `.env` file

Copy the example and fill it in:

```bash
cp .env.example .env
```

```dotenv
OPENAI_API_KEY=your-openai-key
SERPER_API_KEY=your-serper-key
USER_NAME=Your_Name
```

| Variable | What it is for |
|----------|----------------|
| `OPENAI_API_KEY` | Runs the agents (default model `gpt-4o-mini`). |
| `SERPER_API_KEY` | Google search for company/job research. |
| `USER_NAME` | Only used to name the output file: `Your_Name_CV_<timestamp>.docx`. |

Rules: one `KEY=value` per line, no spaces around `=`, no quotes needed. `.env` is
git-ignored. Never commit it.

### 4. Add your own profile and CV template

Put two files in the `resource/` folder (see [Personalize it](#personalize-it)):

- `resource/master_profile.md` - your career facts (replace the example)
- `resource/cv_template.docx` - your Word CV layout (you create this, it is not in the repo)

### 5. Run it

```bash
uv run jobsearchcrew-ui     # web UI at http://127.0.0.1:7860
# or
uv run jobsearchagents      # terminal version
```

Always run commands from the repository root (the folder with `pyproject.toml`).

## Personalize it

### `resource/master_profile.md` - your facts

This is the **only source of truth** for the agents. The CV writer may use nothing that
is not written here, and an auditor agent removes anything unsupported. So be complete
and accurate. Plain Markdown, for example:

```markdown
# Target & Location
Senior ML Engineer, Tel Aviv

# Summary
...

# Core Technical Skills
- AI / ML: ...
- Development & Data: ...
- Architecture: ...

# Professional Experience
## Company A - Role (2021-2024)
- What you did, with numbers where you can
## Company B - Role (2018-2021)
- ...

# Education
...
```

> The repo currently contains the author's real profile. Overwrite it with yours. If
> you push your fork to a public repo, don't publish personal data: run
> `git rm --cached resource/master_profile.md` and add the path to `.gitignore`.

### `resource/cv_template.docx` - your CV layout

Create a normal Word document with your own design, then insert these
[docxtpl](https://docxtpl.readthedocs.io) (Jinja) placeholders as plain text:

| Placeholder | Filled with |
|-------------|-------------|
| `{{ target_title }}` | Job title the CV is aimed at |
| `{{ summary }}` | 2-3 line professional summary |
| `{% for bullet in nrgene_bullets %}` `{{ bullet }}` `{% endfor %}` | Bullets for your 1st (most recent) job |
| `{% for bullet in gm_bullets %}` `{{ bullet }}` `{% endfor %}` | Bullets for your 2nd job |
| `{% for bullet in emc_bullets %}` `{{ bullet }}` `{% endfor %}` | Bullets for your 3rd job |
| `{{ skills_ai }}` | AI skills line |
| `{{ skills_dev_data }}` | Development & data skills line |
| `{{ skills_arch }}` | Architecture skills line |

Put each `{% for %}` / `{% endfor %}` in its own paragraph so the bullets come out as a
list. Keep the Word styling you want on the `{{ bullet }}` paragraph.

> **Important:** the CV structure is currently built for **three jobs**, and the field
> names (`nrgene_bullets`, `gm_bullets`, `emc_bullets`) are the author's former employers.
> They are just labels: the first, second, and third job in your profile map to them in
> order. You can keep the names as-is, or rename them (and the matching placeholders in
> your template) in the `TailoredCVContent` class in [src/crew.py](src/crew.py). If you
> change the number of jobs, update that class and the template together.

### Optional tweaks

- **Model**: `llm:` per agent in [src/config/agents.yaml](src/config/agents.yaml)
  (default `openai/gpt-4o-mini`).
- **Region focus**: the researcher is written around the Israeli tech market. Edit the
  wording in `agents.yaml` and `tasks.yaml` for another market.
- **CV style rules** (word counts, one page, tone):
  [src/skills/one-page-cv-tailor/SKILL.md](src/skills/one-page-cv-tailor/SKILL.md).

## Run it

| I want to... | Command |
|--------------|---------|
| Use the web UI | `uv run jobsearchcrew-ui` |
| Use the terminal | `uv run jobsearchagents` |
| Run the tests | `PYTHONPATH=src uv run python -m unittest discover -s tests -v` |

You do **not** need `crewai run` - the commands above are all you need.

### Web UI

Open http://127.0.0.1:7860 after starting it.

1. Paste a public job URL, or the full job description.
2. Click **Analyze Fit & Gaps** and review the score, strengths, and gaps.
3. Click **Approve & Generate 1-Page CV**.
4. Preview the CV and download the `.docx`.

If a URL is login-protected or blocked, paste the job description text instead.

### Terminal

Run `uv run jobsearchagents`, paste a job URL or description, then press `Ctrl+D`
(macOS/Linux) or `Ctrl+Z` then Enter (Windows). After the analysis you are asked
`Continue to create and audit a tailored CV? (y/N):`. Type `y` to continue; anything
else stops.

## Output files

Written to `outputs/` (git-ignored):

- `company_and_jd_brief.md` - job requirements and company research
- `fit_analysis.json` - fit score, strengths, gaps, recommendations
- `tailored_cv.json` - audited CV content
- `<USER_NAME>_CV_<timestamp>.docx` - your tailored CV

## Optional: trace a run

Crews have CrewAI tracing enabled. To see agent steps, tool calls, and LLM prompts in
[CrewAI AMP](https://app.crewai.com):

```bash
uv run crewai login            # one-time browser sign-in
uv run crewai traces status    # also: enable / disable
```

Tracing is optional; runs work without logging in. Locally you can also use
`uv run crewai log-tasks-outputs` and `uv run crewai replay -t <task_id>`.

## Project layout

```text
resource/
  master_profile.md      # YOUR facts (edit this)
  cv_template.docx       # YOUR Word template (create this, git-ignored)
src/
  app.py                 # Gradio frontend
  main.py                # CLI frontend
  crew.py                # Crews and CV data structure
  config/
    agents.yaml          # Agent roles, goals, models
    tasks.yaml           # Task descriptions and outputs
  skills/one-page-cv-tailor/SKILL.md   # CV style rules
  utils/job_fetcher.py   # URL fetching and job text cleanup
outputs/                 # Generated files
.env                     # YOUR API keys (create from .env.example)
```

## Troubleshooting

- **`OPENAI_API_KEY is required`** or search errors: check `.env` exists in the repo
  root and has no typos, extra spaces around `=`, or stray text on the key lines.
- **`FileNotFoundError ... resource/...`**: `resource/master_profile.md` or
  `resource/cv_template.docx` is missing, or you are not running from the repo root.
- **Output file is named `None_CV_...docx`**: `USER_NAME` is not set in `.env`.
- **Template errors when generating the CV**: a placeholder is misspelled or a
  `{% for %}` has no matching `{% endfor %}`. Compare with the table above.
- **A URL cannot be scraped**: paste the full job description instead.
- **Port 7860 already in use**: stop the other process, or change the launch port in
  `launch_app()` in `src/app.py`.
- **No CV download appears**: make sure Phase 1 succeeded and you clicked the approval
  button; check the terminal output for errors.
- **Import errors**: run `uv sync` again, then
  `uv run python -c "import src.app; print('OK')"`.
