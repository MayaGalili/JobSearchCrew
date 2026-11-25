from datetime import datetime
from pathlib import Path
from docxtpl import DocxTemplate
from docxtpl import DocxTemplate
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import ScrapeWebsiteTool, SerperDevTool
from pydantic import BaseModel, Field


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
  nrgene_bullets: list[str] = Field(
      ..., min_length=3, max_length=4, description="Bullets for NRGene"
  )
  gm_bullets: list[str] = Field(
      ..., min_length=2, max_length=3, description="Bullets for General Motors"
  )
  emc_bullets: list[str] = Field(
      ..., min_length=1, max_length=2, description="Bullets for EMC"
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

def render_cv_docx(
    cv_data,
    template_path: str = "cv_template.docx",
    output_dir: str = "outputs",
    ) -> Path:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path(output_dir) / f"Maya_Galili_CV_{timestamp}.docx"

        doc = DocxTemplate(template_path)
        doc.render(cv_data.model_dump())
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
            tools=[ScrapeWebsiteTool(), SerperDevTool()],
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
            human_input=True, 
        )

    @task
    def gap_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config["gap_analysis_task"], # type: ignore[index]
            output_pydantic=FitAnalysisReport,
        )

    @task
    def cv_tailoring_task(self) -> Task:
        return Task(config=self.tasks_config["cv_tailoring_task"]) # type: ignore[index]

    @task
    def audit_cv_task(self) -> Task:
        return Task(
        config=self.tasks_config["audit_cv_task"],  # type: ignore[index]
        output_pydantic=TailoredCVContent,
    )

    @crew
    def crew(self) -> Crew:
        """Creates the Jobsearchagents crew"""
        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            tracing=True
            )
