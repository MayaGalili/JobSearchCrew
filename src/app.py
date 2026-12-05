import json
import sys
from pathlib import Path
from typing import Any

import gradio as gr

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.crew import Jobsearchagents, render_cv_docx
from src.utils.job_fetcher import fetch_job_description


def _format_fit_report(eval_result: Any, gap_analysis_output: str) -> str:
    fit_model = getattr(eval_result, "pydantic", None)
    if fit_model is not None:
        data = fit_model.model_dump()
    else:
        try:
            data = json.loads(gap_analysis_output)
        except (json.JSONDecodeError, TypeError):
            data = None

    if not isinstance(data, dict):
        return (
            "## Fit & Gap Analysis\n\n"
            f"{gap_analysis_output}"
        )

    score = data.get("overall_match_percentage")
    breakdown = data.get("breakdown", {})
    lines = ["## Fit & Gap Analysis", ""]
    if score is not None:
        lines.extend([f"### Overall match: **{score}%**", ""])

    if isinstance(breakdown, dict) and breakdown:
        lines.append("### Score breakdown")
        for label, value in breakdown.items():
            title = label.replace("_", " ").title()
            lines.append(f"- **{title}:** {value}%")
        lines.append("")

    strengths = data.get("strengths", [])
    if strengths:
        lines.append("### Strengths")
        lines.extend(f"- {item}" for item in strengths)
        lines.append("")

    gaps = data.get("weaknesses_and_gaps", [])
    if gaps:
        lines.append("### Gaps and friction points")
        lines.extend(f"- {item}" for item in gaps)
        lines.append("")

    recommendations = data.get("positioning_recommendations", [])
    if recommendations:
        lines.append("### Positioning recommendations")
        lines.extend(f"- {item}" for item in recommendations)
        lines.append("")

    return "\n".join(lines)

from docx import Document

def _extract_full_cv_text(docx_path: str | Path) -> str:
    doc = Document(str(docx_path))
    blocks = []

    for section in doc.sections:
        for p in section.header.paragraphs:
            if p.text.strip():
                blocks.append(p.text.strip())

    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip().replace("\n", " ")
                for cell in row.cells
                if cell.text.strip()
            )
            if row_text and row_text not in blocks:
                blocks.append(row_text)

    for p in doc.paragraphs:
        if p.text.strip():
            blocks.append(p.text.strip())

    return "\n\n".join(blocks)

def _cv_markdown(cv_content: Any) -> str:
    if hasattr(cv_content, "model_dump"):
        data = cv_content.model_dump()
    elif isinstance(cv_content, dict):
        data = cv_content
    else:
        return str(cv_content)

    lines = [f"# {data.get('target_title', 'Tailored CV')}", "", data.get("summary", ""), ""]

    def append_bullets(label: str, bullets: Any) -> None:
        if bullets:
            lines.extend([f"## {label}", ""])
            lines.extend(f"- {bullet}" for bullet in bullets)
            lines.append("")

    append_bullets("Experience - NRGene", data.get("nrgene_bullets"))
    append_bullets("Experience - General Motors", data.get("gm_bullets"))
    append_bullets("Experience - EMC", data.get("emc_bullets"))

    skills = [
        ("AI", data.get("skills_ai")),
        ("Development & Data", data.get("skills_dev_data")),
        ("Architecture & Engineering", data.get("skills_arch")),
    ]
    populated_skills = [(label, value) for label, value in skills if value]
    if populated_skills:
        lines.append("## Skills")
        lines.append("")
        lines.extend(f"- **{label}:** {value}" for label, value in populated_skills)

    return "\n".join(lines).strip()


def analyze_fit(job_input: str, _session: dict[str, Any]):
    (PROJECT_ROOT / "logs").mkdir(parents=True, exist_ok=True)
    if not job_input or not job_input.strip():
        return "## Error\n\nPlease enter a job URL or paste the job description.", {}, gr.Button(interactive=False)

    try:
        job_description = fetch_job_description(job_input, fallback_to_cli=False)
        master_profile = (PROJECT_ROOT / "resource" / "master_profile.md").read_text(encoding="utf-8")
        inputs = {
            "job_input": job_description,
            "master_profile": master_profile,
        }

        eval_result = Jobsearchagents().evaluation_crew().kickoff(inputs=inputs)
        if len(eval_result.tasks_output) != 2:
            raise RuntimeError(
                "The research phase must return exactly two task outputs "
                "(job research and fit analysis)."
            )

        research_output = eval_result.tasks_output[0].raw
        gap_analysis_output = eval_result.tasks_output[1].raw
        session = {
            "job_description": job_description,
            "job_input": job_description,
            "master_profile": master_profile,
            "research_output": research_output,
            "gap_analysis_output": gap_analysis_output,
        }
        return (
            _format_fit_report(eval_result, gap_analysis_output),
            session,
            gr.Button(interactive=True),
        )
    except Exception as exc:
        return f"## Error\n\n{exc}", {}, gr.Button(interactive=False)


def generate_cv(session: dict[str, Any]):
    if not session:
        return "## Error\n\nAnalyze the role and approve the result first.", None

    try:
        cv_result = Jobsearchagents().tailoring_crew().kickoff(inputs=session)
        cv_content = cv_result.pydantic
        if cv_content is None:
            raise RuntimeError("No structured CV content was returned by the audit task.")

        output_dir = PROJECT_ROOT / "outputs"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = render_cv_docx(cv_content, output_dir=str(output_dir))
        return _extract_full_cv_text(output_path), str(output_path)
    except Exception as exc:
        return f"## Error\n\n{exc}", None


with gr.Blocks(title="JobSearchCrew") as demo:
    gr.Markdown("# JobSearchCrew")
    gr.Markdown("Research a role and review its fit gaps before generating a tailored CV.")

    session = gr.State({})

    gr.Markdown("## 1. Job and phase 1 analysis")
    job_input = gr.Textbox(
        label="Job URL or description",
        placeholder="Paste a job posting URL or the complete job description...",
        lines=10,
    )
    analyze_button = gr.Button("Analyze Fit & Gaps", variant="primary")
    fit_output = gr.Markdown(label="Fit and gap analysis")

    gr.Markdown("## 2. Approve and generate")
    approve_button = gr.Button(
        "Approve & Generate 1-Page CV",
        variant="primary",
        interactive=False,
    )
    cv_preview = gr.Markdown(label="Tailored CV preview")
    cv_file = gr.File(label="Download tailored CV")

    analyze_button.click(
        analyze_fit,
        inputs=[job_input, session],
        outputs=[fit_output, session, approve_button],
    )
    approve_button.click(
        generate_cv,
        inputs=[session],
        outputs=[cv_preview, cv_file],
    )


def launch_app() -> None:
    demo.launch()


if __name__ == "__main__":
    launch_app()
