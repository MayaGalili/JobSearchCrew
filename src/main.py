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
    master_profile = Path("master_profile.md").read_text(encoding="utf-8")
    raw_job_input = get_job_input()
    job_description = fetch_job_description(raw_job_input)


    inputs = {
        "job_input": (
           job_description
        ),
        "master_profile": master_profile,
    }

    os.makedirs("outputs", exist_ok=True)
    try:
        result = Jobsearchagents().crew().kickoff(inputs=inputs)
        if result.pydantic:
            render_cv_docx(result.pydantic)
        else:
            print("Warning: No structured pydantic output was returned.")
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")
