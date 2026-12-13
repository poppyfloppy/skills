"""Check project mode selection through the CLI and session hook."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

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

    def run_session_hook(
        self, contents='{"experimental":true}', *, start_dir=None, plugin_root=ROOT, event=""
    ):
        self.config.write_text(contents, encoding="utf-8")
        return subprocess.run(
            ["bash", ROOT / "hooks/session-start.sh"],
            cwd=ROOT, check=True, text=True, capture_output=True,
            input=event,
            env={
                **os.environ,
                "CLAUDE_PROJECT_DIR": str(start_dir or self.project),
                "CLAUDE_PLUGIN_ROOT": str(plugin_root),
                "GIT_CEILING_DIRECTORIES": str(self.project.resolve().parent),
            },
        ).stdout

    def test_session_hook_uses_current_project(self):
        output = self.run_session_hook()
        self.assertIn("experimental=true", output.splitlines())
        self.assertIn("## Платформа", output)

    def test_session_hook_uses_git_root_from_subdirectory(self):
        subprocess.run(["git", "init", "-q", self.project], check=True)
        subdir = self.project / "src"
        subdir.mkdir()
        (subdir / self.config.name).write_text('{"experimental":true}', encoding="utf-8")
        output = self.run_session_hook('{"experimental":false}', start_dir=subdir)
        self.assertIn("experimental=false", output.splitlines())
        self.assertNotIn("experimental=true", output.splitlines())

    def test_session_hook_uses_current_checkout_after_compaction(self):
        checkout = self.project / "other checkout"
        subprocess.run(["git", "init", "-q", checkout], check=True)
        (checkout / self.config.name).write_text('{"experimental":false}', encoding="utf-8")
        output = self.run_session_hook(event=json.dumps({"source": "compact", "cwd": str(checkout)}))
        self.assertIn("experimental=false", output.splitlines())
        self.assertNotIn("experimental=true", output.splitlines())

    def test_bad_session_event_preserves_profile_without_guessing_mode(self):
        invalid_number = json.dumps({"cwd": str(self.project), "other": float("nan")})
        for event in ("{", invalid_number):
            with self.subTest(event=event):
                output = self.run_session_hook(event=event)
                self.assertNotIn("Traceback", output)
                self.assertNotIn("experimental=true", output.splitlines())
                self.assertNotIn("experimental=false", output.splitlines())
                self.assertIn("Проверь .dev-flow.json", output)
                self.assertIn("platform: claude-code", output.splitlines())

    def test_session_hook_reports_invalid_config_in_context(self):
        output = self.run_session_hook('{"experimental":"true"}')
        self.assertIn(str(self.config), output)
        self.assertIn("experimental=false", output.splitlines())
        self.assertIn("platform: claude-code", output.splitlines())

    def test_session_hook_keeps_profile_without_mode_reader(self):
        (self.project / "platforms").symlink_to(ROOT / "platforms")
        output = self.run_session_hook(plugin_root=self.project)
        self.assertIn(".dev-flow.json", output)
        self.assertIn("platform: claude-code", output.splitlines())
