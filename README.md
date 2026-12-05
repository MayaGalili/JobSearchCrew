<div align="center">

# 🎯 JobSearchCrew

**Stop rewriting your CV for every application. Let a crew of AI agents research the role, audit your fit, and tailor a one-page `.docx`—without inventing a single fact.**

[![Python 3.10–3.13](https://img.shields.io/badge/Python-3.10--3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CrewAI](https://img.shields.io/badge/Orchestration-CrewAI-FF4B4B)](https://docs.crewai.com)
[![Gradio](https://img.shields.io/badge/UI-Gradio-F97316?logo=gradio&logoColor=white)](https://www.gradio.app/)
[![uv](https://img.shields.io/badge/Package%20Manager-uv-DE5FE9)](https://docs.astral.sh/uv/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[How It Works](#-how-it-works) • [Quick Start](#-quick-start) • [Try a Sample Job](#-try-it) • [Make It Yours](#-make-it-yours) • [Troubleshooting](#-troubleshooting)

</div>

---

Paste a job link or description. **JobSearchCrew** researches the role and company, gives you an honest **fit score and gap analysis**, and—*only after you approve*—generates an audited, **one-page CV** poured directly into your own Word template.

<div align="center">
  <img src="examples/app_screenshot.png" alt="JobSearchCrew Web UI" width="850" />
</div>

## ✨ Why JobSearchCrew?

- **🎯 Know Before You Apply:** Get an objective match percentage, strengths, gaps, and positioning advice before spending an hour tailoring an application.
- **🛡️ Zero Hallucinations (Auditor Guardrail):** The writer agent is strictly bound to your master profile, and a dedicated **Fact Auditor** agent cross-checks every bullet point and strips anything unsupported.
- **📄 Your Design, Not a Generic Export:** Output is rendered directly into your own `.docx` template via `docxtpl`, preserving your exact typography, layout, and contact header.
- **✋ Human-in-the-Loop Control:** Execution pauses after the gap analysis. Nothing is written or exported until you review the fit and click **Approve**.
- **🔒 Local-First Privacy:** Your profile and Word template live locally in a git-ignored `resource/` folder, and personal contact info stays inside your template—never sent to the LLM.

---

## ⚙️ How It Works

```mermaid
flowchart LR
    A[Job URL or<br/>Description] --> B[🔍 Researcher<br/>Role & Company]
    B --> C[📊 Gap Analyst<br/>Fit Score vs. Profile]
    C --> D{✋ You Review<br/>& Approve?}
    D -- Yes --> E[✍️ CV Writer<br/>Tailored Draft]
    E --> F[🛡️ Fact Auditor<br/>Verifies Every Claim]
    F --> G[📄 Your Word Template<br/>One-Page .docx]

```

| Phase | Agents | Deliverables |
| --- | --- | --- |
| **1. Evaluate Fit & Gaps** | **Researcher**, **Gap Analyst** | Company & JD brief, overall match %, score breakdown, strengths, gaps, and positioning tips |
| **2. Tailor & Audit CV** *(Post-Approval)* | **CV Writer**, **Fact Auditor** | Fact-checked structured content rendered into your one-page `.docx` template |

Run it via the **Gradio Web UI** (recommended) or directly from the **Terminal**.

---

## 🚀 Quick Start

### Prerequisites

* **Python 3.10–3.13** and **[uv](https://docs.astral.sh/uv/)** (`curl -LsSf https://astral.sh/uv/install.sh | sh` on macOS/Linux)
* **[OpenAI API Key](https://platform.openai.com/api-keys)** (runs the agents)
* **[Serper API Key](https://serper.dev)** (powers Google search for the Researcher agent)

### 1. Clone & Install

```bash
git clone <this-repo-url>
cd JobSearchCrew
uv sync

```

> `uv sync` creates `.venv` and installs all dependencies automatically. Prefix commands with `uv run`—no manual environment activation needed.

### 2. Configure Environment Variables

```bash
cp .env.example .env

```

Edit `.env` (one `KEY=value` per line, no spaces around `=`; `.env` is git-ignored):

```dotenv
OPENAI_API_KEY=your-openai-key
SERPER_API_KEY=your-serper-key
USER_NAME=Your_Name

```

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | Authenticates LLM calls (default: `openai/gpt-4o-mini`). |
| `SERPER_API_KEY` | Enables live web search for company and role research. |
| `USER_NAME` | Sets the exported filename: `<USER_NAME>_CV_<timestamp>.docx`. |

### 3. Add Your Profile & Word Template

Copy the provided sample files ("Jane Doe") into `resource/` (git-ignored) and replace them with your own details (see [Make It Yours](https://www.google.com/search?q=%23-make-it-yours)):

```bash
mkdir -p resource
cp examples/master_profile.example.md resource/master_profile.md
cp examples/cv_template.example.docx resource/cv_template.docx

```

### 4. Launch the Web UI

```bash
uv run jobsearchcrew-ui

```

Open **[http://127.0.0.1:7860](http://127.0.0.1:7860)** in your browser.

---

## 🧪 Try It

1. Paste a public job URL or full job description into the input box. *(Note: Login-walled or bot-protected URLs cannot be scraped—paste the text directly).*
2. Click **Analyze Fit & Gaps** and inspect your match score, strengths, and gaps.
3. Click **Approve & Generate 1-Page CV** to run the writer + auditor pipeline.
4. Preview the final CV in the UI and download your `.docx`.

```text
Senior AI & Python Engineer
Company: NorthStar AI Labs
Location: Haifa, Israel (Hybrid)

About the Role:
We are building multi-agent AI workflows and scalable data pipelines for enterprise code and document intelligence. Looking for a hands-on engineer to architect production LLM systems and backend services.

Requirements:
- 5+ years of production Python experience, Docker, and AWS.
- Hands-on experience building LLM agents, RAG pipelines, and structured outputs (Pydantic, LangGraph, or CrewAI).
- Strong algorithmic and data processing background (SQL, pandas, graph/time-series analysis).
- B.Sc. or M.Sc. in Computer Science or related field.

Nice to Have:
- Experience with Kubernetes (K3s) or on-prem LLM deployment.
- Static code analysis (AST) or CI/CD automation.

```

### Command Reference

| Action | Command |
| --- | --- |
| **Launch Web UI** | `uv run jobsearchcrew-ui` |
| **Run CLI Mode** | `uv run jobsearchagents` *(paste JD, then `Ctrl+D` on macOS/Linux or `Ctrl+Z` + `Enter` on Windows)* |
| **Run Unit Tests** | `PYTHONPATH=src uv run python -m unittest discover -s tests -v` |

> You do **not** need `crewai run`; the entrypoints above handle the two-phase workflow directly.

---

## 🛠️ Make It Yours

### 1. `resource/master_profile.md` (Your Source of Truth)

The CV writer can **only** draw from this file, and the auditor strips anything not grounded here. Be thorough and include metrics. Start from [examples/master_profile.example.md](https://www.google.com/search?q=examples/master_profile.example.md):

```markdown
# Target & Location
Senior AI / Software Engineer, Haifa & Northern Israel

# Summary
...

# Core Technical Skills
- AI / ML: ...
- Development & Data: ...
- Architecture: ...

# Professional Experience
## Company A - Role (2021-2026)
- Quantified achievement or system built
## Company B - Role (2018-2021)
- ...

# Education
...

```

### 2. `resource/cv_template.docx` (Your Layout)

Edit [examples/cv_template.example.docx](https://www.google.com/search?q=examples/cv_template.example.docx) in Word (update your name, contact header, company headers, dates, and education) or add these [docxtpl](https://docxtpl.readthedocs.io) Jinja tags to your own `.docx`:

| Placeholder | Populated With |
| --- | --- |
| `{{ target_title }}` | Target job title tailored to the role |
| `{{ summary }}` | 2–3 line professional summary |
| `{%p for bullet in job1_bullets %}` `{{ bullet }}` `{%p endfor %}` | Bullets for your 1st (most recent) role |
| `{%p for bullet in job2_bullets %}` `{{ bullet }}` `{%p endfor %}` | Bullets for your 2nd role |
| `{%p for bullet in job3_bullets %}` `{{ bullet }}` `{%p endfor %}` | Bullets for your 3rd role |
| `{{ skills_ai }}` | AI / ML skills line |
| `{{ skills_dev_data }}` | Development & data skills line |
| `{{ skills_arch }}` | Architecture & infrastructure skills line |

> **Formatting Tip:** Place each `{%p for ... %}` and `{%p endfor %}` on its own separate paragraph. The `p` tag tells `docxtpl` to strip those control lines cleanly without leaving blank spacing. Apply your preferred bullet style to the `{{ bullet }}` paragraph.

* **Changing the number of roles:** By default, the template maps your top three roles (`job1_bullets`–`job3_bullets`) from newest to oldest. To adjust this, update `TailoredCVContent` in [src/crew.py](https://www.google.com/search?q=src/crew.py), the output schema in `audit_cv_task` inside [src/config/tasks.yaml](https://www.google.com/search?q=src/config/tasks.yaml), and your `.docx` template together.
* **Switching LLM models:** Edit the `llm:` field per agent in [src/config/agents.yaml](https://www.google.com/search?q=src/config/agents.yaml) (defaults to `openai/gpt-4o-mini`).
* **Regional market tuning:** The researcher prompt is calibrated for the Israeli tech ecosystem; adjust [src/config/agents.yaml](https://www.google.com/search?q=src/config/agents.yaml) and [src/config/tasks.yaml](https://www.google.com/search?q=src/config/tasks.yaml) to target other regions.
* **CV length & tone rules:** Customize writing constraints in [src/skills/one-page-cv-tailor/SKILL.md](https://www.google.com/search?q=src/skills/one-page-cv-tailor/SKILL.md).

---

## 📦 Outputs & Observability

### Generated Artifacts (`outputs/`, git-ignored)

* `company_and_jd_brief.md` — Researched company profile and extracted job requirements
* `fit_analysis.json` — Structured fit score, strengths, gaps, and positioning strategy
* `tailored_cv.json` — Fact-audited CV JSON payload
* `<USER_NAME>_CV_<timestamp>.docx` — Ready-to-send, one-page Word CV

### Optional: Execution Tracing

CrewAI tracing is enabled so you can inspect agent steps, tool calls, and prompts in [CrewAI AMP](https://app.crewai.com):

```bash
uv run crewai login            # one-time browser authentication
uv run crewai traces status    # enable or disable tracing

```

Locally, you can also inspect task outputs with `uv run crewai log-tasks-outputs`.

---

## 📂 Project Structure

```text
JobSearchCrew/
├── examples/
│   ├── master_profile.example.md      # Sample profile template
│   ├── cv_template.example.docx       # Sample Word template
│   └── app_screenshot.png             # Web UI preview
├── resource/                          # YOUR private files (git-ignored)
│   ├── master_profile.md              # Your factual career profile
│   └── cv_template.docx               # Your styled Word template
├── src/
│   ├── app.py                         # Gradio two-phase web UI
│   ├── main.py                        # CLI interactive runner
│   ├── crew.py                        # CrewAI definitions & Pydantic schemas
│   ├── config/
│   │   ├── agents.yaml                # Agent personas, goals, and LLMs
│   │   └── tasks.yaml                 # Task prompts and structured outputs
│   ├── skills/
│   │   └── one-page-cv-tailor/SKILL.md # 1-page CV formatting & tone rules
│   └── utils/
│       └── job_fetcher.py             # URL scraper & text sanitizer
├── outputs/                           # Generated CVs & analysis (git-ignored)
├── .env                               # YOUR API keys (git-ignored)
└── pyproject.toml                     # Project dependencies & CLI scripts

```

---

## 🩺 Troubleshooting

* **`OPENAI_API_KEY is required` or search failures:** Verify `.env` exists in the repository root with no spaces around `=` or extra quotes.
* **`FileNotFoundError ... resource/...`:** Ensure `resource/master_profile.md` and `resource/cv_template.docx` exist and that you are running commands from the repo root.
* **Output file is named `None_CV_...docx`:** Set `USER_NAME=Your_Name` inside `.env`.
* **Word template rendering error:** Check that every `{%p for ... %}` tag has a matching `{%p endfor %}` and that placeholder names match the table above.
* **Job URL fails to scrape:** Many job boards block automated scrapers—copy and paste the full job description text into the box instead.
* **Port `7860` already in use:** Stop the existing process or update the port in `launch_app()` inside [src/app.py](https://www.google.com/search?q=src/app.py).
* **No `.docx` download button appears:** Confirm Phase 1 completed without errors and that you clicked **Approve & Generate 1-Page CV**.
* **Import errors:** Re-sync dependencies with `uv sync` and verify via `uv run python -c "import src.app; print('OK')"`.

---

## 📄 License

Distributed under the MIT License. See [LICENSE](https://www.google.com/search?q=LICENSE) for details.