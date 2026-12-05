#!/usr/bin/env python
import os
from pathlib import Path
import warnings

from crew import Jobsearchagents, render_cv_docx

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

from utils.job_fetcher import fetch_job_description

def get_job_input() -> str:
  print("\nEnter job URL or paste job description:")
  print("When finished, press Enter and then Ctrl+D (on Mac/Linux):\n")

  lines = []
  try:
    while True:
      lines.append(input())
  except EOFError:
    pass
  return "\n".join(lines).strip()

def run():
  """
  Run the crew.
  """
  try:
    raw_job_input = get_job_input()
    job_description = fetch_job_description(raw_job_input, fallback_to_cli=True)
    master_profile = Path("resource/master_profile.md").read_text(encoding="utf-8")

    os.makedirs("outputs", exist_ok=True)


    inputs = {
        "job_input": job_description,
        "master_profile": master_profile,
    }

    crew_manager = Jobsearchagents()
    result = crew_manager.evaluation_crew().kickoff(inputs=inputs)
    if len(result.tasks_output) != 2:
        raise RuntimeError(
            "The research phase must return exactly two task outputs "
            "(job research and fit analysis)."
        )

    research_output = result.tasks_output[0].raw
    gap_analysis_output = result.tasks_output[1].raw

    print("\n" + "=" * 60)
    print("JOB & COMPANY RESEARCH:")
    print("=" * 60)
    print(research_output)
    print("\n" + "=" * 60)
    print("FIT & GAP ANALYSIS:")
    print("=" * 60)
    print(gap_analysis_output)
    print("=" * 60 + "\n")

    decision = input(
        "Continue to create and audit a tailored CV? (y/N): "
    ).strip().lower()
    if decision not in {"y", "yes"}:
        print("Process stopped by user. No CV generated.")
        return

    print("\nPhase 2: Generating and auditing the tailored 1-page CV...\n")
    cv_inputs = {
        **inputs,
        "research_output": research_output,
        "gap_analysis_output": gap_analysis_output,
    }
    cv_result = crew_manager.tailoring_crew().kickoff(inputs=cv_inputs)

    if cv_result.pydantic:
      render_cv_docx(cv_result.pydantic)
    else:
      print("Warning: No structured pydantic output was returned.")
  except Exception as e:
    raise Exception(f"An error occurred while running the crew: {e}")
