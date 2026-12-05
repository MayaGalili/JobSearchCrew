# JobSearchCrew

JobSearchCrew uses CrewAI to turn a job URL or pasted job description into a tailored CV for the candidate profile in `master_profile.md`. It researches the role and company, evaluates candidate fit and gaps, then waits for your approval before starting CV creation.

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
crewai login
crewai run
```

Paste a job URL or the full job description at the prompt, then press Enter and `Ctrl+D` (Mac/Linux).
Review the printed research brief and fit/gap analysis. Enter `y` or `yes` to continue to CV tailoring and auditing; any other response stops the run without generating a CV.

To use the Gradio interface instead of the CLI:

```bash
uv run jobsearchcrew-ui
```

The UI runs the same research and fit/gap crew first. It displays the analysis and enables CV generation only after you approve it.

Generated files are saved in `outputs/`, including:

- `company_and_jd_brief.md`
- `fit_analysis.json`
- `tailored_cv.json` (audited structured CV content used to render the Word CV)
- `Maya_Galili_CV_<timestamp>.docx`
