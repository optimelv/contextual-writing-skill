#!/usr/bin/env python3
"""Behavior checks for the private, opt-in personal writing profile."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "personal_learning.py"


class PersonalLearningTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name) / "private-profile"

    def run_tool(self, *args: str, input_text: str | None = None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--directory", str(self.directory), *args],
            input=input_text,
            capture_output=True,
            text=True,
            check=False,
        )

    def result(self, *args: str, input_text: str | None = None) -> dict:
        process = self.run_tool(*args, input_text=input_text)
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads(process.stdout)

    def test_opt_in_starts_empty_without_copying_a_profile(self) -> None:
        existing = Path(self.temporary.name) / "existing-personal-skill.md"
        existing.write_text("An unrelated preference: always rhyme.", encoding="utf-8")
        self.assertEqual(self.result("status"), {"enabled": False})
        self.assertFalse(self.directory.exists())
        enabled = self.result("enable")
        profile = Path(enabled["profile"]).read_text(encoding="utf-8")
        self.assertTrue(enabled["enabled"])
        self.assertIn("None recorded yet.", profile)
        self.assertNotIn("always rhyme", profile)
        self.assertEqual(existing.read_text(encoding="utf-8"), "An unrelated preference: always rhyme.")
        self.assertNotIn("words per sentence", profile)

    def test_save_pause_resume_and_restore(self) -> None:
        original = self.result("enable")
        profile = Path(original["profile"])
        blank = profile.read_text(encoding="utf-8")
        updated = blank.replace(
            "## Context-specific guidance\n\nNone recorded yet.",
            "## Context-specific guidance\n\n- Client emails: a warm tone. Basis: explicit preference.",
        )
        saved = self.result("save", "--expected-revision", original["revision"], input_text=updated)
        self.assertNotEqual(saved["revision"], original["revision"])
        self.assertEqual(profile.read_text(encoding="utf-8"), updated)
        self.assertIn(original["revision"], self.result("history")["revisions"])

        paused = self.result("disable")
        self.assertFalse(paused["enabled"])
        blocked = self.run_tool("save", "--expected-revision", saved["revision"], input_text=blank)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertEqual(profile.read_text(encoding="utf-8"), updated)
        self.assertEqual(self.result("enable")["revision"], saved["revision"])

        restored = self.result("restore", original["revision"], "--expected-revision", saved["revision"])
        self.assertEqual(restored["revision"], original["revision"])
        self.assertEqual(profile.read_text(encoding="utf-8"), blank)

    def test_stale_concurrent_updates_do_not_overwrite_each_other(self) -> None:
        initial = self.result("enable")
        profile = Path(initial["profile"])
        blank = profile.read_text(encoding="utf-8")
        proposals = [blank + "\nPreference A.\n", blank + "\nPreference B.\n"]
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(
                lambda text: self.run_tool("save", "--expected-revision", initial["revision"], input_text=text),
                proposals,
            ))
        self.assertEqual(sorted(result.returncode for result in results), [0, 1])
        self.assertIn(profile.read_text(encoding="utf-8"), proposals)
        self.assertIn("reload", next(result.stderr for result in results if result.returncode))

    def test_existing_unrelated_profile_is_preserved(self) -> None:
        self.directory.mkdir()
        profile = self.directory / "SKILL.md"
        profile.write_text("Existing content", encoding="utf-8")
        self.assertNotEqual(self.run_tool("enable").returncode, 0)
        self.assertEqual(profile.read_text(encoding="utf-8"), "Existing content")
        self.assertFalse((self.directory / "learning.json").exists())

    def test_disabling_does_not_depend_on_profile_or_valid_state(self) -> None:
        initial = self.result("enable")
        profile = Path(initial["profile"])
        original = profile.read_text(encoding="utf-8")
        profile.unlink()
        (self.directory / "learning.json").write_text("invalid", encoding="utf-8")
        self.assertEqual(self.result("disable"), {"enabled": False})
        self.assertFalse(json.loads((self.directory / "learning.json").read_text())["enabled"])
        profile.write_text(original, encoding="utf-8")
        self.assertFalse(self.result("status")["enabled"])

    def test_invalid_update_does_not_change_the_profile(self) -> None:
        initial = self.result("enable")
        profile = Path(initial["profile"])
        original = profile.read_text(encoding="utf-8")
        rejected = self.run_tool("save", "--expected-revision", initial["revision"], input_text="Not a profile")
        self.assertNotEqual(rejected.returncode, 0)
        self.assertEqual(profile.read_text(encoding="utf-8"), original)
        self.assertEqual(self.result("history")["revisions"], [])


if __name__ == "__main__":
    unittest.main()
