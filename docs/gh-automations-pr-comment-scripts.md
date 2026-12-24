
# Reusable Workflow Reference: PR Comment Pattern and Scripts

<!-- agent-hint
covers: the shared OVOS PR Checks comment (marker, section titles and IDs) and the gh-automations scripts
source: OpenVoiceOS/gh-automations:scripts/update_pr_comment.py, OpenVoiceOS/gh-automations:scripts/check_opm.py, OpenVoiceOS/gh-automations:scripts/_version_utils.py, OpenVoiceOS/gh-automations:scripts/check_repo_health.py, OpenVoiceOS/gh-automations:.github/workflows/license-check.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gh-automations-overview.md
-->

!!! abstract "In a nutshell"
    This page documents machinery that most of the reusable workflows share: the pattern that lets many workflows post their result as a named section in a single shared PR comment, and the Python scripts that these workflows check out at run time to do their work. For the coverage and security workflows, see [Coverage and Security Workflows](gh-automations-coverage-security.md). For lint, type-check, docs, and notification workflows, see [Lint and Docs Workflows](gh-automations-lint-docs.md). Start with the [gh-automations overview](gh-automations-overview.md) for the big picture, or the full [Workflow Reference index](gh-automations-workflows.md).

Each workflow starts its PR-comment section title with an emoji tag. This page names those titles in backticks without the emoji, except in the code blocks.

---
## PR Checks Comment Pattern

The following workflows post their results as named sections in a **single shared PR comment** rather than separate bot comments. Each section title starts with an emoji tag. The tables below give the title text and name that tag in words.

| Workflow | Section title | Tag emoji |
|----------|---------------|-----------|
| `repo-health.yml` | `Repo Health` (+ `Welcome` for first-time contributors) | clipboard (+ waving hand) |
| `release-preview.yml` | `Release Preview` | label |
| `pip-audit.yml` | `Security (pip-audit)`, or `Security (pip-audit: <category>)` when `sarif_category` is not `pip-audit` | lock |
| `license-check.yml` | `License Check` | balance scale |
| `license-check.yml` (`wheel_licences` job, runs unless the input is `off`) | `Wheel licences` | package |
| `build-tests.yml` | `Build Tests` | hammer |
| `opm-check.yml` | `Plugin Detection` | plug |
| `channel-compat.yml` | `Channel Compat — <channel>` | satellite antenna |
| `downstream-check.yml` | `Downstream Dependents` | link |
| `locale-check.yml` | `Locale Build` | globe |
| `spec-lint.yml` | `Spec Lint` | test tube |

| Workflow | Section title | Tag emoji |
|----------|---------------|-----------|
| `ovoscope.yml` | `Skill Tests (ovoscope)` (+ `Bus Coverage`) | plug (+ bus) |
| `intent-case-tests.yml` | `Intent-Case Accuracy`, with ` (<lang>)` for a language shard | target |
| `tts-intelligibility.yml` | `TTS Intelligibility` | speaking head |
| `coverage.yml` | `Coverage` | bar chart |
| `skill-check.yml` | `Skill` | microphone |
| `type-check.yml` | `Type Check` | magnifying glass |
| `docs-check.yml` | `Docs` | books |
| `lint.yml` | `Lint`, or `Lint (<section_key>)` when `section_key` is set | magnifying glass |
| `python-support.yml` *(deprecated)* | `Python Support` | snake |

The section IDs are `health`, `welcome`, `release`, `security` (or `security-<category>`), `license`, `wheel-licences`, `build`, `opm`, `channel-<channel>`, `downstream`, `locale`, `spec-lint`, `ovoscope`, `bus-coverage`, `intent-accuracy` (or `intent-accuracy-<lang>`), `tts-intelligibility`, `coverage`, `skill`, `type_check`, `docs_check`, `lint` (or `lint-<section_key>`) and `python_support`.

The HTML marker `<!-- ovos-pr-checks -->` identifies the comment in its body. Each workflow manages its own section. The script picks the heading and the signature at random when it creates the comment. It picks a random flavor line each time it writes a section.

```text
<!-- ovos-pr-checks -->
## Beep boop! Here's the latest status of your PR checks. 🤖

I've aggregated the results of the automated checks for this PR below.

<!-- section:health -->
### 📋 Repo Health

A quick checkup for the repository! 🩺

✅ All required files present.
...
<!-- /section:health -->

<!-- section:build -->
### 🔨 Build Tests

I tried building your changes, and here's what happened! 🔨

✅ All versions pass
...
<!-- /section:build -->

<!-- section:opm -->
### 🔌 Plugin Detection

Let's see if this plugin can be found by the plugin manager! 🔌

✅ **Plugin Status: PASS**
...
<!-- /section:opm -->

<!-- section:ovoscope -->
### 🔌 Skill Tests (ovoscope)

I ran the end-to-end skill tests to see how your skill behaves in the real world! 🎤

✅ **9/9** passed
...
<!-- /section:ovoscope -->

<!-- section:coverage -->
### 📊 Coverage

I've been crunching the numbers! Here's how the test coverage changed. 📈

📊 **87.3%** total coverage (advisory — no minimum set, nothing enforced)
...
<!-- /section:coverage -->

<!-- section:license -->
### ⚖️ License Check

Legal eagle here! Checking those licenses. ⚖️

✅ No license violations found (42 packages).
...
<!-- /section:license -->

<!-- section:security -->
### 🔒 Security (pip-audit)

I've scanned the dependencies for any hidden surprises. 🔍

✅ No known vulnerabilities found (42 packages scanned).
...
<!-- /section:security -->

<!-- section:release -->
### 🏷️ Release Preview

A sneak peek into the future! 🔮

**Current:** `0.0.1a4` → **Next:** `0.0.2a1`
...
<!-- /section:release -->

---
_Generated with ❤️ by OVOS Automations_
```

Sections appear as each workflow completes. Reruns update only the relevant section without touching others.

The aggregation logic lives in `scripts/update_pr_comment.py`, see the [Scripts Reference](#scripts-reference) below.

### Adding a new section

To add a new check type to the aggregated comment from any workflow:

1. Generate the section content as a markdown file (e.g. `/tmp/my-section.md`).


2. Check out gh-automations and call the script:

```yaml

- name: Checkout gh-automations scripts
  if: github.event_name == 'pull_request'
  uses: actions/checkout@v7
  with:
    repository: OpenVoiceOS/gh-automations
    ref: dev
    path: _gh_automations/

- name: Post section to PR comment
  if: github.event_name == 'pull_request'
  run: |
    python3 _gh_automations/scripts/update_pr_comment.py \
      --repo "${{ github.repository }}" \
      --pr "${{ github.event.pull_request.number }}" \
      --section-id "my-check" \
      --title "🔍 My Check" \
      --content-file /tmp/my-section.md
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

```

The `permissions: pull-requests: write` must be declared on the calling job.

A GitHub API error does not fail the step. Without write permission, the script prints a warning, posts nothing and exits 0. A pull request from a fork has a read-only token, so the result is the same. The script fails when `GITHUB_TOKEN` is not set. If it finds more than one checks comment, it merges their sections into the first one and deletes the others.

---

## Scripts Reference

The workflows check out the [gh-automations](https://github.com/OpenVoiceOS/gh-automations) repository at run time and run the scripts from it. The scripts are not installed as a Python package.

### `scripts/_version_utils.py`

Shared version-block parsing utilities, imported by the version, release and repo-health scripts.

**Key functions:**

- `read_version(version_file: str) -> tuple[int, int, int, int]`, parses `START_VERSION_BLOCK/END_VERSION_BLOCK`, returns `(major, minor, build, alpha)`


- `format_version(major, minor, build, alpha) -> str`, formats PEP 440 string


- `write_version_block(version_file, major, minor, build, alpha)`, rewrites only the block, preserving all surrounding content


- `find_version_file(repo_root, hint)`, returns the `hint` path if that file exists. If not, it looks for `version.py` in the repository root. Then it looks in the top-level folders, but not in `test`, `docs` and similar folders. Last, it looks in the package folder that `pyproject.toml` names. The version, release and repo-health scripts use it.

### `scripts/update_version.py`

Bumps the version in a `version.py` file.

**Key function:** `update_version(part: str, version_file: str) -> str`

The script stops with an error if `__version__` in the file differs from the version block.

```text
usage: update_version.py <part> [--version-file <path>]    (default: version.py)

part: major | minor | build | alpha

```

Bump rules:

| Part | Effect |
|------|--------|
| `major` | `MAJOR += 1`, `MINOR = 0`, `BUILD = 0`, `ALPHA = 1` |
| `minor` | `MINOR += 1`, `BUILD = 0`, `ALPHA = 1` |
| `build` | `BUILD += 1`, `ALPHA = 1` |

| Part | Effect |
|------|--------|
| `alpha` | `ALPHA += 1`. If currently stable (`ALPHA == 0`), `BUILD += 1` first |

### `scripts/remove_alpha.py`

Sets `VERSION_ALPHA = 0` in a `version.py` file (declares stable).

**Key function:** `update_alpha(version_file: str)`

```text
usage: remove_alpha.py [--version-file <path>]    (default: version.py)

```

### `scripts/get_version.py`

Reads and prints the version string from a `version.py` file. Works without installing the package.

**Key function:** `get_version(version_file: str) -> str`

```text
usage: get_version.py [--version-file <path>]    (default: version.py)

```

Output example: `1.2.3a4` or `1.2.3`

### `scripts/check_downstream.py`

Reports which installed packages depend on a given package, using `pipdeptree`. Output is sorted deterministically. `downstream-check.yml` uploads it as a workflow artifact. The `commit_branch` input of that workflow is deprecated and ignored.

**Key function:** `get_downstream(package_name: str) -> str`

**Helper:** `sort_pipdeptree_output(text: str) -> str`

```text
usage: check_downstream.py --package <name> [--output <file>]    (default: downstream_report.txt)

```

Requires `pipdeptree` to be installed in the environment before calling.

### `scripts/check_opm.py`

Detects and validates OVOS plugins via [OPM](plugin-manager.md) ([ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)). Supports multi-plugin-type repos. Outputs a structured JSON report.

**Key functions:**

- `auto_detect_plugin_types()`, reads the plugin entry point groups in `pyproject.toml`: the `opm.*` groups and the legacy names, such as `mycroft.plugin.tts` and `ovos.plugin.skill`. When `pyproject.toml` gives none, it reads `setup.py`.


- `validate_plugin_import(module_path, class_name)`, imports the class, measures time in ms, detects missing dependencies


- `check_plugin_interface(plugin_cls, short_type)`, verifies `issubclass()` against the correct abstract base (~30 types, including the `agents.*` family, `vc`, and `wake_word.verifier`)


- `extract_metadata()`, reads name, version, authors, description, homepage, requires_python


- `extract_system_deps()`, reads `[tool.ovos.build] system-dependencies`


- `validate_config_docs(repo_root)`, searches for `settingsmeta.json`


- `collect_issues(result)`, aggregates issues list


- `compute_status(issues)`, returns `pass`, `warning`, or `fail`


- `check_opm(plugin_type, entry_point, output_json, ...)`, main entry point

```text
usage: check_opm.py \
    [--plugin-type <type>] \
    [--entry-point <id>] \
    [--output-json <path>] \
    [--validate-interface | --no-validate-interface] \
    [--test-import | --no-test-import] \
    [--perf-threshold-ms <ms>]

```

`--plugin-type` is `auto` (the default) or a type name from `PLUGIN_TYPE_FINDERS` in the script, such as `tts`, `agents.chat` or `vc`. The import and interface checks read the entry points from `pyproject.toml` only.

An import that takes longer than `--perf-threshold-ms` (default 500) is an error. An import that takes longer than half of that value is a warning.

The status does not set the exit code. A detected plugin with the status `fail` still gives exit code 0. See [gh-automations#191](https://github.com/OpenVoiceOS/gh-automations/issues/191). For a plugin repository, the script exits 1 when `ovos-plugin-manager` is not installed.

`--entry-point` is a legacy option for skills. It applies when `pyproject.toml` declares that name as a skill entry point, or declares no plugin entry points. If OPM finds the skill, the script exits 0 at once and the report keeps the status `pass`. If OPM does not find a skill that `pyproject.toml` declares, the script exits 1. In the other cases, with an explicit `--plugin-type` and `--entry-point`, the script exits 1 when OPM finds no plugin of that type. With `--plugin-type auto`, the script exits 0 before it uses `--entry-point` if it finds no plugin entry point group in `pyproject.toml` or `setup.py`.

### `scripts/check_skill.py`

Analyses a checked-out OVOS skill repository. Outputs a JSON report. Stdlib only.

**Key functions:**

- `is_skill_repo(repo_root)`


- `find_locale_dir(repo_root, override="")`


- `check_translation_completeness(locale_dir, en_us_files)`


- `run_checks(repo_root, locale_dir_override="")`

```text
usage: check_skill.py [--repo-root .] [--locale-dir ""] [--output-json /tmp/skill-report.json]

```

### `scripts/check_release.py`

Reads `version.py`, predicts next version from PR labels/title. Stdlib only.

**Key functions:**

- `detect_bump_part(labels, pr_title)`


- `compute_next_version(major, minor, build, alpha, part)`


- `run_checks(version_file, pr_labels_json, pr_title)`

```text
usage: check_release.py [--version-file version.py] \
    [--pr-labels-json "[]"] \
    [--pr-title ""] \
    [--output-json /tmp/release-report.json]

env vars (override CLI): PR_LABELS_JSON, PR_TITLE

```

### `scripts/update_pr_comment.py`

Manages the shared **OVOS PR Checks** comment on a pull request. Finds the comment by the invisible HTML marker `<!-- ovos-pr-checks -->`, then replaces or appends the named section. Creates the comment if it doesn't exist yet.

Uses only Python stdlib (`urllib`, `json`, `re`), no extra dependencies.

**Key logic:**

- `find_ovos_comments(repo, pr_number)`, reads the first page of the PR comments API (30 comments by default) and returns the comments that carry the marker. It reads no more pages. If the checks comment is not on the first page, the script creates a second comment.


- `insert_or_replace_section(body, section_id, title, content)`, regex replace within `<!-- section:X --> … <!-- /section:X -->` delimiters

```text
usage: update_pr_comment.py \
    --repo owner/repo \
    --pr 123 \
    --section-id coverage \
    --title "📊 Coverage" \
    --content-file /tmp/section.md

environment: GITHUB_TOKEN   (required)

```

### Other scripts

- `scripts/aggregate_python_results.py`: combines the per-version results of the Python matrix jobs into one Markdown table for the PR comment.
- `scripts/build_espeak_ng.sh`: builds espeak-ng from source at a pinned tag into a prefix, and prints the version of the built program. Usage: `build_espeak_ng.sh <version> <prefix>`.
- `scripts/check_locale_build.py`: checks that the locale folders exist in the source tree, are in the package data, and are in the built package.
- `scripts/check_release_channels.py`: compares a predicted version with the constraints files of the [ovos-releases](https://github.com/OpenVoiceOS/ovos-releases) [channels](release-channels.md).
- `scripts/check_repo_health.py`: checks the required files and the version block markers, and writes the JSON report that `repo-health.yml` formats and posts. The greeting for first-time contributors is a separate step of `repo-health.yml`.
- `scripts/check_test_path_coverage.py`: reports the test files that an explicit `test_path` allowlist of `build-tests.yml` leaves out.
- `scripts/check_docs_standard.py`: checks `README.md` and `docs/` against the OVOS docs standard. `docs-check.yml` runs it when `docs_standard` is `true`.
- `scripts/check_wheel_licences.py`: checks the licence metadata of a built wheel against the licence files and the large data files that the wheel ships. `license-check.yml` runs it in the `wheel_licences` job.
- `scripts/docs_only.py`: tells if a pull request changed only documentation. `changed-files.yml` runs it. `publish-alpha.yml` also runs it, and makes no alpha for a documentation-only merge.
- `scripts/unreleased_prs.py`: lists the labels of the pull requests merged to a branch since its last alpha. `publish-alpha.yml` uses it for a manual run.
- `scripts/format_ovoscope_results.py`: formats an [ovoscope](ovoscope-overview.md) ([repository](https://github.com/OpenVoiceOS/ovoscope)) pytest JSON report into the PR Checks section.
- `scripts/format_tts_intel.py`: reads the TTS-intelligibility markers from a pytest JSON report and writes a per-voice WER/CER table.
- `scripts/locale_gate.py`: runs the review-stage checks on a locale PR in one `ovos-skill-*` checkout, and exits non-zero when a check fails. With `--base <ref>`, a finding does not fail the run in two cases. In the first case, it exists at the merge base of `HEAD` and `<ref>`. In the second case, it is about a file name that the locale is forced to mirror. Without `--base`, each finding fails the run.
- `scripts/pip_audit_report.py`: turns a pip-audit JSON report into annotations, a job summary and the PR comment section.
- `scripts/pip_audit_sarif.py`: converts a pip-audit JSON report into a SARIF 2.1.0 report.
- `scripts/ste_lint.py`: the STE and slop linter of the `ste-writing` skill. No reusable workflow runs it.

---

*Source code: [OpenVoiceOS/gh-automations](https://github.com/OpenVoiceOS/gh-automations).*

---
**Read next:** [gh-automations Quality Workflows](gh-automations-quality-workflows.md)
**Related:** [gh-automations Overview](gh-automations-overview.md) · [Coverage and Security Workflows](gh-automations-coverage-security.md) · [Lint and Docs Workflows](gh-automations-lint-docs.md) · [Workflow Reference](gh-automations-workflows.md) · [PR Workflows](gh-automations-pr-workflows.md) · [Plugin, License, and Repo Checks](gh-automations-plugin-repo-checks.md)
