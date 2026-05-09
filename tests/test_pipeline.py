from pathlib import Path
import unittest

from token_plan_agent import run_agent_pipeline


class PipelineTest(unittest.TestCase):
    def test_pipeline_generates_report_for_sample_project(self) -> None:
        repo = Path(__file__).parent.parent / "examples" / "sample_project"
        result = run_agent_pipeline("评估示例项目", str(repo))

        self.assertGreaterEqual(result.scan.total_files, 2)
        self.assertTrue(result.plan)
        self.assertIn("Token Plan Agent Report", result.report)
        self.assertIn("CodeScannerAgent", result.report)


if __name__ == "__main__":
    unittest.main()
