"""Workflow-sanity rule engine.

Repo-level checks that enforce a sane, reproducible workflow: CI present, hooks
wired, a gitignore and readme in place, and no secrets baked into workflow
files. Mirrors the slop-be-gone contract so it drops into the same gates.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

RULE_TYPES = frozenset(
    {
        "ci-present",
        "hooks-configured",
        "gitignore-present",
        "readme-present",
        "no-workflow-secrets",
    }
)

_SECRET_PATTERNS = (
    r"AKIA[0-9A-Z]{16}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"(?i)(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*['\"][^'\"]{6,}['\"]",
)


@dataclass
class Violation:
    rule_id: str
    path: str
    line: int | None
    message: str
    severity: str = "error"


def _has_glob(root: Path, pattern: str) -> bool:
    return any(root.glob(pattern))


def _ci_present(rule: dict, root: Path) -> list[Violation]:
    if _has_glob(root, ".github/workflows/*.yml") or _has_glob(root, ".github/workflows/*.yaml"):
        return []
    rule_id = rule.get("id", "ci-present")
    return [Violation(rule_id, ".", None, "no CI workflow under .github/workflows")]


def _hooks_configured(rule: dict, root: Path) -> list[Violation]:
    if (root / ".githooks").is_dir() and any((root / ".githooks").iterdir()):
        return []
    rule_id = rule.get("id", "hooks-configured")
    return [Violation(rule_id, ".", None, "no version-controlled hooks in .githooks/")]


def _gitignore_present(rule: dict, root: Path) -> list[Violation]:
    if (root / ".gitignore").is_file():
        return []
    rule_id = rule.get("id", "gitignore-present")
    return [Violation(rule_id, ".", None, "no .gitignore at the repo root")]


def _readme_present(rule: dict, root: Path) -> list[Violation]:
    if any((root / name).is_file() for name in ("README.md", "README.rst", "README.txt")):
        return []
    rule_id = rule.get("id", "readme-present")
    return [Violation(rule_id, ".", None, "no README at the repo root")]


def _iter_workflow_files(root: Path) -> list[Path]:
    workflows = root / ".github" / "workflows"
    if not workflows.is_dir():
        return []
    return sorted(p for p in workflows.rglob("*") if p.is_file())


def _no_workflow_secrets(rule: dict, root: Path) -> list[Violation]:
    rule_id = rule.get("id", "no-workflow-secrets")
    out: list[Violation] = []
    for path in _iter_workflow_files(root):
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pattern in _SECRET_PATTERNS:
            match = re.search(pattern, content)
            if match is None:
                continue
            line = content.count("\n", 0, match.start()) + 1
            rel = path.relative_to(root).as_posix()
            out.append(Violation(rule_id, rel, line, "possible hardcoded secret in workflow"))
            break
    return out


_RULES = {
    "ci-present": _ci_present,
    "hooks-configured": _hooks_configured,
    "gitignore-present": _gitignore_present,
    "readme-present": _readme_present,
    "no-workflow-secrets": _no_workflow_secrets,
}


class RuleEngine:
    def __init__(self, manifest: dict):
        self.rules = [r for r in manifest.get("rules", []) if r.get("enabled", True)]

    def scan(self, root: Path, strict: bool = False) -> list[Violation]:
        violations: list[Violation] = []
        for rule in self.rules:
            handler = _RULES.get(rule.get("type"))
            if handler is None:
                continue
            found = handler(rule, root)
            severity = rule.get("severity", "error")
            for violation in found:
                violation.severity = severity
            violations.extend(found)
        if strict:
            return violations
        return [v for v in violations if v.severity == "error"]


def validate_manifest(manifest: dict) -> list[str]:
    problems: list[str] = []
    rules = manifest.get("rules")
    if not isinstance(rules, list) or not rules:
        return ["manifest must define a non-empty 'rules' array"]
    for index, rule in enumerate(rules):
        label = rule.get("id", f"rule[{index}]")
        if rule.get("type") not in RULE_TYPES:
            problems.append(f"{label}: unknown rule type {rule.get('type')!r}")
        if rule.get("severity", "error") not in {"error", "warning"}:
            problems.append(f"{label}: severity must be error or warning")
    return problems
