import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

import main
from crew import Jobsearchagents


class RunFlowTests(unittest.TestCase):
    def setUp(self):
        self.manager_patcher = patch("main.Jobsearchagents")
        self.manager_class = self.manager_patcher.start()
        self.addCleanup(self.manager_patcher.stop)

        self.manager = self.manager_class.return_value
        evaluation_result = SimpleNamespace(
            tasks_output=[
                SimpleNamespace(raw="Research brief"),
                SimpleNamespace(raw="Fit analysis"),
            ],
            raw="Fit analysis",
        )
        self.manager.evaluation_crew.return_value.kickoff.return_value = (
            evaluation_result
        )

        self.patches = [
            patch("main.get_job_input", return_value="https://example.test/job"),
            patch("main.fetch_job_description", return_value="Job description"),
            patch.object(main.Path, "read_text", return_value="Master profile"),
            patch("main.os.makedirs"),
            patch("main.render_cv_docx"),
        ]
        self.mocks = [patcher.start() for patcher in self.patches]
        self.addCleanup(lambda: [patcher.stop() for patcher in self.patches])

    def test_declining_after_review_does_not_start_cv_crew(self):
        output = io.StringIO()
        with patch("builtins.input", return_value="n"), redirect_stdout(output):
            main.run()

        self.manager.evaluation_crew.return_value.kickoff.assert_called_once_with(
            inputs={
                "job_input": "Job description",
                "master_profile": "Master profile",
            }
        )
        self.manager.tailoring_crew.assert_not_called()
        self.assertIn("Research brief", output.getvalue())
        self.assertIn("Fit analysis", output.getvalue())
        self.assertIn("No CV generated", output.getvalue())

    def test_approval_runs_tailoring_with_both_analysis_results(self):
        cv_content = object()
        self.manager.tailoring_crew.return_value.kickoff.return_value = (
            SimpleNamespace(pydantic=cv_content)
        )

        with patch("builtins.input", return_value="yes"):
            main.run()

        self.manager.tailoring_crew.return_value.kickoff.assert_called_once_with(
            inputs={
                "job_input": "Job description",
                "master_profile": "Master profile",
                "research_output": "Research brief",
                "gap_analysis_output": "Fit analysis",
            }
        )
        self.mocks[4].assert_called_once_with(cv_content)


class CrewWiringTests(unittest.TestCase):
    def test_dependent_tasks_use_the_task_instances_in_the_crew(self):
        manager = Jobsearchagents()
        research_crew = manager.evaluation_crew()
        tailoring_crew = manager.tailoring_crew()

        self.assertIs(research_crew.tasks[1].context[0], research_crew.tasks[0])
        self.assertIs(tailoring_crew.tasks[1].context[0], tailoring_crew.tasks[0])


if __name__ == "__main__":
    unittest.main()
