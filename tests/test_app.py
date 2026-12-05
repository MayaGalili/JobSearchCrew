import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src import app
from src.utils.job_fetcher import fetch_job_description


class JobFetcherTests(unittest.TestCase):
    def test_clean_mode_raises_instead_of_reading_terminal_input(self):
        with patch(
            "src.utils.job_fetcher.requests.get",
            side_effect=RuntimeError("blocked"),
        ):
            with self.assertRaisesRegex(
                ValueError,
                "Please paste the full job description text directly",
            ):
                fetch_job_description(
                    "https://example.com/job",
                    fallback_to_cli=False,
                )


class AppTests(unittest.TestCase):
    def test_analyze_stores_both_phase_inputs(self):
        eval_result = SimpleNamespace(
            pydantic=None,
            tasks_output=[
                SimpleNamespace(raw="Research brief"),
                SimpleNamespace(raw='{"overall_match_percentage": 85}'),
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            (Path(temp_dir) / "resource").mkdir()
            (Path(temp_dir) / "resource/master_profile.md").write_text(
                "Profile",
                encoding="utf-8",
            )
            with (
                patch.object(app, "PROJECT_ROOT", Path(temp_dir)),
                patch.object(app, "fetch_job_description", return_value="Job text"),
                patch.object(app, "Jobsearchagents") as manager_class,
            ):
                manager_class.return_value.evaluation_crew.return_value.kickoff.return_value = eval_result
                fit_markdown, session, approve_button = app.analyze_fit("Job text", {})

        self.assertIn("85%", fit_markdown)
        self.assertEqual(session["job_description"], "Job text")
        self.assertEqual(session["job_input"], "Job text")
        self.assertEqual(session["research_output"], "Research brief")
        self.assertTrue(approve_button.interactive)

    def test_approval_returns_no_cv_when_session_is_empty(self):
        preview, output_file = app.generate_cv({})
        self.assertIn("Analyze the role", preview)
        self.assertIsNone(output_file)


if __name__ == "__main__":
    unittest.main()
