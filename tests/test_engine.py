"""Tests for the chaos-be-gone workflow-sanity engine and CLI."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from cbg.cli import main
from cbg.engine import RuleEngine, validate_manifest

_MANIFEST = {
    "rules": [
        {"id": "ci-present", "type": "ci-present", "severity": "error"},
        {"id": "hooks-configured", "type": "hooks-configured", "severity": "error"},
        {"id": "gitignore-present", "type": "gitignore-present", "severity": "error"},
        {"id": "readme-present", "type": "readme-present", "severity": "error"},
        {"id": "no-workflow-secrets", "type": "no-workflow-secrets", "severity": "error"},
    ]
}


def _sane_repo(root: Path) -> None:
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / ".github" / "workflows" / "ci.yml").write_text("name: ci\n", encoding="utf-8")
    (root / ".githooks").mkdir()
    (root / ".githooks" / "pre-commit").write_text("#!/bin/sh\n", encoding="utf-8")
    (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (root / "README.md").write_text("# repo\n", encoding="utf-8")


class EngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())

    def test_sane_repo_passes(self) -> None:
        _sane_repo(self.root)
        self.assertEqual(RuleEngine(_MANIFEST).scan(self.root, strict=True), [])

    def test_empty_repo_flags_everything(self) -> None:
        ids = {v.rule_id for v in RuleEngine(_MANIFEST).scan(self.root, strict=True)}
        self.assertIn("ci-present", ids)
        self.assertIn("hooks-configured", ids)
        self.assertIn("gitignore-present", ids)
        self.assertIn("readme-present", ids)

    def test_workflow_secret_flagged(self) -> None:
        _sane_repo(self.root)
        wf = self.root / ".github" / "workflows" / "leak.yml"
        wf.write_text('env:\n  token: "abcdef123456"\n', encoding="utf-8")
        ids = {v.rule_id for v in RuleEngine(_MANIFEST).scan(self.root, strict=True)}
        self.assertIn("no-workflow-secrets", ids)


class ManifestTests(unittest.TestCase):
    def test_valid_manifest(self) -> None:
        self.assertEqual(validate_manifest(_MANIFEST), [])

    def test_unknown_type_rejected(self) -> None:
        self.assertTrue(validate_manifest({"rules": [{"id": "x", "type": "bogus"}]}))


class CliTests(unittest.TestCase):
    def test_sane_repo_exits_zero(self) -> None:
        root = Path(tempfile.mkdtemp())
        _sane_repo(root)
        self.assertEqual(main(["check", str(root), "--json"]), 0)


if __name__ == "__main__":
    unittest.main()
