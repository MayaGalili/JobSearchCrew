import os
from datetime import datetime
from pathlib import Path
from docxtpl import DocxTemplate
from docxtpl import DocxTemplate
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool
from pydantic import BaseModel, Field

from dotenv import load_dotenv
load_dotenv(override=True)

search_tool = SerperDevTool(n_results=3)

user_name = os.getenv("USER_NAME")

class ScoreBreakdown(BaseModel):
  must_have_skills_score: int = Field(..., ge=0, le=100)
  nice_to_have_skills_score: int = Field(..., ge=0, le=100)
  domain_and_seniority_fit: int = Field(..., ge=0, le=100)


class FitAnalysisReport(BaseModel):
  role_title: str
  company_name: str
  overall_match_percentage: int = Field(..., ge=0, le=100)
  breakdown: ScoreBreakdown
  strengths: list[str]
  weaknesses_and_gaps: list[str]
  positioning_recommendations: list[str]

class TailoredCVContent(BaseModel):
  target_title: str = Field(..., description="Target role title under the name")
  summary: str = Field(..., description="3-line tailored professional summary")
  job1_bullets: list[str] = Field(
      ..., min_length=3, max_length=4, description="Bullets for the most recent job in the profile"
  )
  job2_bullets: list[str] = Field(
      ..., min_length=2, max_length=3, description="Bullets for the second job in the profile"
  )
  job3_bullets: list[str] = Field(
      ..., min_length=1, max_length=2, description="Bullets for the third job in the profile"
  )
  skills_ai: str = Field(
      ..., description="Comma-separated AI & Agents skills"
  )
  skills_dev_data: str = Field(
      ..., description="Comma-separated Development & Data skills"
  )
  skills_arch: str = Field(
      ..., description="Comma-separated Architecture & Engineering skills"
  )


def load_skill_text(skill_name: str) -> str:
    """Read SKILL.md body without YAML frontmatter."""
    skill_path = Path(__file__).parent / "skills" / skill_name / "SKILL.md"
    raw_text = skill_path.read_text(encoding="utf-8")
    parts = raw_text.split("---", 2)
    return parts[-1].strip() if len(parts) == 3 else raw_text.strip()

def render_cv_docx(
    cv_data,
    template_path: str = "resource/cv_template.docx",
    output_dir: str = "outputs",
    ) -> Path:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path(output_dir) / f"{user_name}_CV_{timestamp}.docx"

        doc = DocxTemplate(template_path)
        doc.render(cv_data.model_dump(), autoescape=True)
        doc.save(output_path)

        print(f"Saved tailored CV to: {output_path}")
        return output_path

@CrewBase
class Jobsearchagents():
    """Jobsearchagents crew"""

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'], # type: ignore[index]
            tools=[search_tool],
            max_iter=3,
            verbose=True,
            allow_delegation=False
        )

    @agent
    def gap_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['gap_analyst'], # type: ignore[index]
            verbose=True,
            allow_delegation=False
        )

    @agent
    def cv_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["cv_writer"], # type: ignore[index]
            verbose=True,
            allow_delegation=False,
        )

    @agent
    def critic(self) -> Agent:
        return Agent(
            config=self.agents_config["critic"], # type: ignore[index]
            verbose=True,
            allow_delegation=False,
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
        )

    @task
    def gap_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config["gap_analysis_task"], # type: ignore[index]
            output_pydantic=FitAnalysisReport,
        )

    @task
    def cv_tailoring_task(self) -> Task:
        task_config = self.tasks_config["cv_tailoring_task"].copy()
        skill_instructions = load_skill_text("one-page-cv-tailor")
        task_config["description"] = (
            f"{task_config['description']}\n\n"
            f"### Style & Formatting Guidelines (Follow Strictly):\n"
            f"{skill_instructions}"
        )
        return Task(config=task_config) # type: ignore[index]

    @task
    def audit_cv_task(self) -> Task:
        return Task(
        config=self.tasks_config["audit_cv_task"],  # type: ignore[index]
        output_pydantic=TailoredCVContent,
    )

    def evaluation_crew(self) -> Crew:
        """Run job research followed by candidate fit and gap analysis."""
        research_task = self.research_task()
        gap_analysis_task = self.gap_analysis_task()
        gap_analysis_task.context = [research_task]

        return Crew(
            agents=[self.researcher(), self.gap_analyst()],
            tasks=[research_task, gap_analysis_task],
            process=Process.sequential,
            verbose=True,
            tracing=True,
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Jobsearchagents crew"""
        research_task = self.research_task()
        gap_analysis_task = self.gap_analysis_task()
        cv_tailoring_task = self.cv_tailoring_task()
        audit_cv_task = self.audit_cv_task()

        gap_analysis_task.context = [research_task]
        cv_tailoring_task.context = [research_task, gap_analysis_task]
        audit_cv_task.context = [cv_tailoring_task]

        return Crew(
            agents=[
                self.researcher(),
                self.gap_analyst(),
                self.cv_writer(),
                self.critic(),
            ],
            tasks=[
                research_task,
                gap_analysis_task,
                cv_tailoring_task,
                audit_cv_task,
            ],
            process=Process.sequential,
            verbose=True,
            tracing=True,
        )

    def tailoring_crew(self) -> Crew:
        """Tailor and audit the CV after the user approves the fit analysis."""
        cv_tailoring_task = self.cv_tailoring_task()
        audit_cv_task = self.audit_cv_task()
        audit_cv_task.context = [cv_tailoring_task]

        return Crew(
            agents=[self.cv_writer(), self.critic()],
            tasks=[cv_tailoring_task, audit_cv_task],
            process=Process.sequential,
            memory=False,
            verbose=True,
            tracing=True,
        )
