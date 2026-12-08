import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class FlowModeTest(unittest.TestCase):
    def setUp(self):
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.project = Path(project.name)
        self.config = self.project / ".dev-flow.json"

    def read_mode(self):
        return subprocess.run(
            [sys.executable, ROOT / "scripts/flow-mode.py", self.project],
            check=True, text=True, capture_output=True,
        )

    def test_only_explicit_true_enables_experiments(self):
        self.assertEqual(self.read_mode().stdout.strip(), "experimental=false")
        for contents, expected in [
            ("{}", "experimental=false"),
            ('{"experimental":false}', "experimental=false"),
            ('{"experimental":true}', "experimental=true"),
        ]:
            with self.subTest(contents=contents):
                self.config.write_text(contents, encoding="utf-8")
                result = self.read_mode()
                self.assertEqual(result.stdout.strip(), expected)
                self.assertEqual(result.stderr, "")

    def test_invalid_config_reports_problem_and_uses_default(self):
        for contents in [
            "{", "[]", '{"experimental":"true"}', '{"experimental":1}',
            '{"experimental":true,"other":NaN}',
            '{"experimental":true,"other":Infinity}',
            '{"experimental":true,"other":-Infinity}',
        ]:
            with self.subTest(contents=contents):
                self.config.write_text(contents, encoding="utf-8")
                result = self.read_mode()
                self.assertEqual(result.stdout.strip(), "experimental=false")
                self.assertIn(".dev-flow.json", result.stderr)

    def test_session_hook_uses_current_project(self):
        self.config.write_text('{"experimental":true}', encoding="utf-8")
        result = subprocess.run(
            ["bash", ROOT / "hooks/session-start.sh"],
            cwd=ROOT, check=True, text=True, capture_output=True,
            env={**os.environ, "CLAUDE_PROJECT_DIR": str(self.project),
                 "CLAUDE_PLUGIN_ROOT": str(ROOT)},
        )
        self.assertIn("experimental=true", result.stdout.splitlines())
        self.assertIn("## Платформа", result.stdout)
