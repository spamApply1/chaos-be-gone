# chaos-be-gone (cbg)

A manifest-driven **workflow-sanity gate** for agentic codebases — a sibling to
[slop-be-gone](https://github.com/spamApply1/slop-be-gone) and
[design-be-gone](https://github.com/spamApply1/design-be-gone). Where those
enforce code hygiene and design consistency, `cbg` enforces that a repo has a
sane, reproducible workflow.

## Rules

| rule | what it enforces |
| --- | --- |
| `ci-present` | a workflow exists under `.github/workflows` |
| `hooks-configured` | version-controlled hooks ship in `.githooks/` |
| `gitignore-present` | a `.gitignore` exists at the root |
| `readme-present` | a README exists at the root |
| `no-workflow-secrets` | no hardcoded secrets in workflow files |

Every rule ships enabled at `error` severity in the default manifest.

## Usage

```bash
python3 -m cbg.cli check path/to/repo
python3 -m cbg.cli check path/to/repo --json --strict
python3 -m cbg.cli validate --manifest my-manifest.json
```

Exit code is `0` when clean and `1` when any violation is found.

## Tests

```bash
PYTHONPATH="$PWD" python3 -m unittest discover -s tests -t .
```

## Why

One repo in a family of standards frameworks. The goal is to keep pushing
enforcement outward — code, design, workflow — until intent itself is an
executable standard.
