# JobSearchCrew

JobSearchCrew uses CrewAI to turn a job URL or pasted job description into a tailored CV for the candidate profile in `master_profile.md`.

The crew researches the role and company, calculates a fit analysis, drafts a one-page CV, and audits it for factual accuracy.

## Setup

Requires Python 3.10-3.13 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Create a `.env` file with:

```text
OPENAI_API_KEY=your-key
SERPER_API_KEY=your-key
```

## Run

From the project root:

```bash
crewai run
```

Paste a job URL or the full job description at the prompt, then press Enter and `Ctrl+D` (Mac/Linux).

Generated files are saved in `outputs/`, including:

- `company_and_jd_brief.md`
- `fit_analysis.json`
- `tailored_cv.md`
- `Maya_Galili_CV_<timestamp>.docx`
