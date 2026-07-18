# chaos-be-gone (cbg)

**Stop agent-built repos from shipping without the boring workflow rails.**

`chaos-be-gone` is a manifest-driven workflow-sanity gate for agentic
codebases: repos where code generation is fast enough to outrun repo hygiene.
It checks whether the project has the basic operating system of a real repo:
CI, committed hooks, an ignore file, a README, and workflow files without
obvious hardcoded secrets.

## ⚡ Quickstart

```bash
python3 -m pip install -e .
PYTHONPATH="$PWD" python3 -m cbg.cli check . --json --strict
```

A sane repo returns the best JSON:

```json
[]
```

Validate the bundled policy before wiring it into CI or hooks:

```bash
PYTHONPATH="$PWD" python3 -m cbg.cli validate --manifest cbg/data/default_manifest.json
# Manifest is valid.
```

Run it against another repository:

```bash
PYTHONPATH="$PWD" python3 -m cbg.cli check path/to/repo \
  --manifest my-workflow-manifest.json --json --strict
```

## 🧱 What it enforces

Every bundled rule is enabled at `error` severity in
`cbg/data/default_manifest.json`.

| Rule | What fails | Why nerds care |
| --- | --- | --- |
| `ci-present` | No `.yml` or `.yaml` workflow under `.github/workflows/` | Generated code needs an automated backstop, not vibes. |
| `hooks-configured` | Missing or empty `.githooks/` directory | Local gates become versioned infrastructure instead of tribal knowledge. |
| `gitignore-present` | No root `.gitignore` | Build junk and local state stay out of history. |
| `readme-present` | No root `README.md`, `README.rst`, or `README.txt` | Every repo gets an entry point for humans and agents. |
| `no-workflow-secrets` | Workflow files with private keys, AWS key shapes, or literal credential assignments | CI config is scanned for high-signal secret leaks before commit. |

## 🧠 How it works

- The CLI contract matches the sibling gates: `check`, `--manifest`, `--json`,
  and `--strict`.
- The engine applies repo-structure checks from the manifest, then scans only
  workflow files for the built-in secret patterns.
- Manifest validation rejects unknown rule kinds and invalid severities.
- Exit code `0` means clean. Exit code `1` means at least one blocking violation.
  With `--strict`, warnings would block too.
- It is local-first and boring by design: no hosted service required, just a
  Python CLI that fails early.

## 🧬 Part of the be-gone ecosystem

The family is a set of small, composable enforcement gates for codebases where
AI agents generate large chunks of the tree:

- [slop-be-gone](https://github.com/spamApply1/slop-be-gone) — code hygiene:
  comments, file shape, Python traps, secrets, debug leftovers, and more.
- [design-be-gone](https://github.com/spamApply1/design-be-gone) — design
  standards: markup shape, heading discipline, filename case, and exports.
- [chaos-be-gone](https://github.com/spamApply1/chaos-be-gone) — workflow
  sanity: CI, hooks, ignore files, README presence, and workflow secret checks.

Use them together as a quality firewall for local AI code factories: one gate
for code, one for design, one for workflow.

## 🧾 Manifest shape

A manifest is a JSON object with a non-empty `rules` array:

```json
{
  "version": 1,
  "rules": [
    { "id": "ci-present", "type": "ci-present", "enabled": true },
    { "id": "no-workflow-secrets", "type": "no-workflow-secrets" }
  ]
}
```

Each rule supports `enabled` and `severity` (`error` or `warning`). Keep the
policy small, readable, and committed next to the code it protects.

## 🧪 Development

```bash
PYTHONPATH="$PWD" python3 -m unittest discover -s tests -t .
PYTHONPATH="$PWD" python3 -m cbg.cli check . --json --strict
```

This repository also ships a version-controlled pre-commit hook in `.githooks/`:

```bash
git config core.hooksPath .githooks
```

## 🧭 Philosophy

The north star is brutally simple: define reality with standards and intent.
A repo should have one canonical way to exist before agents start multiplying
files inside it.

If that sounds useful, ⭐ star the repo, run it on a half-feral project, and
compose a manifest that makes chaos expensive.
