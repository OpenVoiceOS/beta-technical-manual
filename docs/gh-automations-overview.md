
# gh-automations
<!-- agent-hint
covers: the gh-automations reusable workflows, how to call them, the release pipeline and the helper scripts
source: OpenVoiceOS/gh-automations:.github/workflows/publish-alpha.yml, OpenVoiceOS/gh-automations:.github/workflows/publish-stable.yml, OpenVoiceOS/gh-automations:.github/workflows/changed-files.yml, OpenVoiceOS/gh-automations:scripts/docs_only.py, OpenVoiceOS/gh-automations:scripts/_version_utils.py, OpenVoiceOS/gh-automations:docs/maintenance.md, OpenVoiceOS/OpenVoiceOS:.github/workflows/alpha_constraints.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gh-automations-workflows.md
-->

!!! abstract "In a nutshell"
    `gh-automations` is a shared toolbox of ready-made automation recipes that every OVOS code project can borrow, instead of each one writing its own. These recipes handle the repetitive chores around publishing software: running tests, checking licences, bumping version numbers, and pushing releases out. The recipe lives in one place, so fixing or improving it once updates every project that uses it. This is a developer/maintainer reference. See the [Workflow Reference](gh-automations-workflows.md) for the full list, or the [Glossary](glossary.md).

`gh-automations` (hosted at [OpenVoiceOS/gh-automations](https://github.com/OpenVoiceOS/gh-automations)) is the shared GitHub Actions automation library for OpenVoiceOS repositories.

## What it does, in plain terms

Instead of every OVOS repo copy-pasting its own CI/CD YAML, this repo holds a set of **reusable workflows**. Your repo's workflow file is just a few lines that *call* one of these. GitHub runs the shared definition with your inputs. Update the shared workflow once, and every repo that references it gets the change.

The workflows cover two jobs:

- **Release automation**: when a PR that changes more than documentation merges to `dev`, bump the version, publish an alpha to PyPI, and open a release PR to `master`. When the release PR merges, declare the version stable and tag it. See [Release Flow](gh-automations-release.md).
- **PR checks**: build/install/test, plugin detection, license/CVE scanning, coverage, linting, version preview, and more. Most of these post their result as a section in a single shared **OVOS PR Checks** comment on the PR. [Contributing](contributing.md#how-a-change-reaches-a-release) shows these checks from the side of a contributor.

### How to wire one into your repo

Add a workflow file under `.github/workflows/` in your repo that calls the reusable one. The `uses:` ref is **always `@dev`** (never a pinned tag or SHA):

```yaml
# .github/workflows/build_tests.yml
name: Run Build Tests
on:
  pull_request:
    branches: [dev]
  workflow_dispatch:

permissions:
  contents: read
  pull-requests: write

jobs:
  build_tests:
    uses: OpenVoiceOS/gh-automations/.github/workflows/build-tests.yml@dev
    secrets: inherit
    with:
      install_extras: 'test'
      test_path: 'test/'
```

`secrets: inherit` passes the secrets of your repo to the called workflow, for example `PYPI_TOKEN` and `MATRIX_TOKEN` for the publish workflows. The called workflow gets `GITHUB_TOKEN` without it, but the token cannot have more permissions than the caller grants. A caller with no `permissions:` block grants the default of your repo. A new repo in a personal account grants only read access to contents and packages. That is not sufficient for `build-tests.yml`, `publish-alpha.yml` or `publish-stable.yml`, so the examples of these workflows have a `permissions:` block. As an alternative, open **Settings → Actions → General → Workflow permissions** in your repo and select **Read and write permissions**. See [Workflow Reference](gh-automations-workflows.md) for every input.

!!! info "`install_extras` spellings"
    Every reusable workflow that takes `install_extras`, except `home-assistant-e2e.yml`, accepts a bare extras name (`'test'`), a bracketed list (`'[dev,test]'`), a full install target (`'.[dev]'`), or raw pip arguments (`'-r requirements/test.txt'`), and normalizes it. An example on the [Workflow Reference](gh-automations-workflows.md) pages can show one spelling, but all four forms work in these workflows.

    In `channel-compat.yml`, `intent-case-tests.yml`, `license-check.yml`, `pip-audit.yml`, `python-support.yml` and `tts-intelligibility.yml`, raw pip arguments replace the install target. For example, `'-r requirements/test.txt'` installs only what that file lists, not your package. In the `editable` mode of `python-support.yml`, this value makes the install fail, because the workflow puts `-e` before it. To install your package and a requirements file there, give `'. -r requirements/test.txt'`. In `ovoscope.yml`, raw pip arguments also replace the target, and the workflow then installs your package without its dependencies.

    `home-assistant-e2e.yml` passes the value directly to `uv pip install`, so give it a full install target or raw pip arguments.

### Scripts checkout

Several reusable workflows check this repo out again at runtime to reach `scripts/` (the PR-comment helper, version utilities, etc.). The ref comes from the `gh_automations_ref` input, which defaults to `dev`. Only `downstream-check.yml`, `publish-alpha.yml` and `publish-stable.yml` hard-code `ref: dev`. You do not write this step: it is inside the reusable workflow.

??? example "What the reusable workflow does internally"

    ```yaml

    - uses: actions/checkout@v7
      with:
        repository: OpenVoiceOS/gh-automations
        ref: ${{ inputs.gh_automations_ref }}
        path: _gh_automations/

    ```

---

## Worked example: wiring build-tests + publish-alpha + publish-stable together

A typical repo runs `build-tests.yml` on each PR, `publish-alpha.yml` when a PR merges to
`dev`, and `publish-stable.yml` when the resulting release PR merges to `master`:

??? example "Worked example: full workflow files"

    ```yaml
    # .github/workflows/build_tests.yml - test every PR into dev
    name: Run Build Tests
    on:
      pull_request:
        branches: [dev]
    permissions:
      contents: read
      pull-requests: write
    jobs:
      build_tests:
        uses: OpenVoiceOS/gh-automations/.github/workflows/build-tests.yml@dev
        secrets: inherit
        with:
          install_extras: 'test'
          test_path: 'test/'
    ```

    ```yaml
    # .github/workflows/publish_alpha.yml - bump + publish an alpha on merge to dev
    name: Publish Alpha Build
    on:
      workflow_dispatch:
      pull_request_target:
        types: [closed]
        branches: [dev]
    permissions:
      contents: write
      issues: read
      pull-requests: write
    jobs:
      publish_alpha:
        if: github.event.pull_request.merged == true || github.event_name == 'workflow_dispatch'
        uses: OpenVoiceOS/gh-automations/.github/workflows/publish-alpha.yml@dev
        secrets: inherit
        with:
          version_file: 'my_package/version.py'  # path to your version.py
          publish_pypi: true
          publish_prerelease: true
          update_changelog: true
    ```

    ```yaml
    # .github/workflows/publish_stable.yml - declare stable + publish on push to master
    name: Publish Stable Build
    on:
      push:
        branches: [master]
    permissions:
      contents: write
    jobs:
      publish_stable:
        uses: OpenVoiceOS/gh-automations/.github/workflows/publish-stable.yml@dev
        secrets: inherit
        with:
          version_file: 'my_package/version.py'  # path to your version.py
          publish_pypi: true
          sync_dev: true
    ```

The three form a pipeline. `build-tests` runs on each PR into `dev`. After the merge,
`publish-alpha` bumps the version, publishes a pre-release to PyPI, and opens the release PR to
`master`. With `publish_prerelease: true`, it also creates a GitHub pre-release tag.
A merge that changes [only documentation](#release) publishes nothing.

Merging that PR triggers `publish-stable`, which drops the alpha suffix,
tags the stable release, and publishes it. Set `version_file` in the `publish-stable.yml` call.
Without it, the job cannot find `version.py` and fails.

With `sync_dev: true`, `publish-stable` also pushes `master` to `dev`. The push is not forced.
If `dev` has commits that `master` does not have, the `sync_dev` job fails. Then merge `master`
into `dev` by hand.

The publish workflows need `PYPI_TOKEN` to upload to PyPI. Pass it with `secrets: inherit`, or name
it in a `secrets:` block. See [Release Flow](gh-automations-release.md) for the full diagram of
this same pipeline.

`publish-alpha` also needs a repository setting to open the release PR. In
**Settings → Actions → General → Workflow permissions**, select
**Allow GitHub Actions to create and approve pull requests**. Without this setting, the
`propose_release` job fails, also when the caller has the `permissions:` block.

GitHub blocks the `pull_request_target` event in public repositories by default. In a public
repository, open **Settings → Actions → Policies** and create a policy for the `publish-alpha` caller
file and the labeller file. Allow the events `pull_request_target` and `workflow_dispatch` in it. See
[Default policy for `pull_request_target`](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target#default-policy-for-pull_request_target).

Use `pull_request_target` in the `publish-alpha` caller. With `pull_request`, the merge of a PR from
a fork has a read-only token and no secrets, so it publishes nothing. The reusable workflow checks
out `dev` and the commits it writes, never the head of the PR. Do not add a job to the caller file
that checks out the head of the PR.

### How the version part is selected

`publish-alpha` selects the version part from the labels of the PR, not from its title. See the
[version bump rules](gh-automations-release.md#version-bump-rules).

| Label | Part that goes up |
|---|---|
| `breaking` | major |
| `feature` or `enhancement` | minor |
| `fix` or `bug` | build |
| none of these | alpha only (from a stable version, build also goes up) |

A manual run reads the labels of all PRs merged since the last alpha. To set the labels from
conventional-commit titles, add a labeller workflow:

```yaml
# .github/workflows/conventional-label.yaml
on:
  pull_request_target:
    types: [opened, edited]
name: conventional-release-labels
permissions:
  issues: write  # creates a label that the repository does not have
  pull-requests: write
jobs:
  label:
    runs-on: ubuntu-latest
    steps:
      - uses: bcoe/conventional-release-labels@v1
```

### What GitHub enforces

A failed check does not block a merge by itself. GitHub blocks the merge only when the settings of
the repository make that check a
[required status check](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#require-status-checks-before-merging).
A branch protection rule or a ruleset can do this. No repository of the OpenVoiceOS organisation
requires a check on `dev`, so the maintainer who merges must read the check results.
`publish-alpha` does not read them: it starts after a merge, even if a check failed.

To see which checks a repository requires on `dev`, use the [GitHub CLI](https://cli.github.com)
with your GitHub login. For another repository or branch, replace `ovos-core` or `dev`:

```bash
# checks that a branch protection rule requires
gh api repos/OpenVoiceOS/ovos-core/branches/dev --jq '.protection.required_status_checks.contexts'
# checks that a ruleset requires
gh api repos/OpenVoiceOS/ovos-core/rules/branches/dev --jq '[.[] | select(.type == "required_status_checks")]'
```

When both commands print `[]`, a failed check does not block the merge. Any other output names
the checks that must pass.

!!! warning "A required check on `dev` rejects the version push"
    Do not require a check on `dev` in a repository that uses `publish-alpha`. A required status
    check also applies to a direct push. `publish-alpha` pushes the version bump directly to `dev`
    with the default `GITHUB_TOKEN`, so GitHub rejects that push. The PR stays merged, but the
    workflow makes no alpha and no release PR.

---

## Reusable Workflows

Every reusable workflow lives in `.github/workflows/` and is called as:

```yaml
uses: OpenVoiceOS/gh-automations/.github/workflows/<name>.yml@dev

```

The filename below is the actual file in this repo (the `<name>.yml`). The name of the wrapper workflow in your own repo is up to you.

The tables of active workflows name the PR-comment sections that each workflow posts. The bot prefixes every section title with an emoji marker; the tables give the title text only.

### Release

| Workflow | Purpose |
|---|---|
| `publish-alpha.yml` | On a PR merge to `dev` or a manual run: bump version, optionally update changelog / tag pre-release / publish alpha to PyPI / notify Matrix, and open a release PR to `master`. PyPI publish and Matrix notify are jobs **inside** this workflow, gated by `publish_pypi` / `notify_matrix`. |
| `publish-stable.yml` | On push to `master`: remove the alpha suffix, tag the stable release, optionally publish to PyPI, notify Matrix, and sync `master` → `dev`. |
| `release-preview.yml` | Predict the next version from PR labels/title. Post a `Release Preview` section. |

A merge that changes only documentation publishes nothing: no version bump, no upload and no release
PR. These files are documentation:

- `README`, `README.rst`, `README.txt` and each `*.md` file in the root, but not a changelog or a
  license text.
- The `.md`, `.rst` and image files under `docs/`.

A manual run always bumps the version. With `skip_bot_prs: true` (the default), a merged PR from
`allcontributors[bot]` or `pre-commit-ci[bot]` also publishes nothing.

### Build & test

| Workflow | Purpose |
|---|---|
| `build-tests.yml` | Build/install/test matrix across Python versions. Posts `Build Tests`. The `gh_token` secret authenticates git clones of private dependencies. Set `test_path_strict: true` to fail, not warn, when `test_path` does not cover the tests. |
| `test.yml` | The CI of this repo: runs its own tests on pushes to `dev` and on pull requests. It is not a reusable workflow. |
| `channel-compat.yml` | Run the test suite at the versions an OVOS distro [release channel](release-channels.md) pins, to catch what is green on `dev` but broken on the fleet. Posts `Channel Compat — <channel>`. |
| `coverage.yml` | Run pytest with coverage. Post `Coverage`. With `deploy_pages: true`, a deploy step removes the files of the `gh-pages` branch and does not commit the report files. See [Behavior notes](gh-automations-coverage-security.md#behavior-notes) before you set it. The `timeout_minutes` input sets the job limit (default 45). |
| `golden-utterances.yml` | Run a skill's golden-utterance corpus (`test/end2end/golden_utterances*.jsonl`) with `ovoscope golden`, one MiniCroft per locale. |
| `ovoscope.yml` | Run [ovoscope](ovoscope-overview.md) end-to-end skill tests. Post `Skill Tests (ovoscope)`, and `Bus Coverage` when `bus_coverage` is `true` (the default). |
| `intent-case-tests.yml` | Run the file-based ovoscope intent-routing accuracy matrix (sharded by language). Post `Intent-Case Accuracy`. |
| `tts-intelligibility.yml` | Synthesise speech, transcribe it back with reference STT, and score WER/CER. Post `TTS Intelligibility`. |
| `opm-check.yml` | [OPM (OVOS Plugin Manager)](plugin-manager.md) plugin detection, interface validation, and import timing. Post `Plugin Detection`. |
| `changed-files.yml` | Tell the calling workflow if a PR changes only documentation (output `docs_only`). `build-tests.yml`, `coverage.yml` and `ovoscope.yml` call it. |
| `home-assistant-e2e.yml` | Run pytest against a real Home Assistant with fake MQTT devices. Home Assistant runs in the `ha-testbed` container. |

On a PR that changes [only documentation](#release), `coverage.yml` and `ovoscope.yml` skip their
job. `build-tests.yml` then runs only the first version of `python_versions`. Do not require a single
Python version as a status check, because that check waits without end on such a PR.

### Quality & policy

| Workflow | Purpose |
|---|---|
| `license-check.yml` | Scan dependencies for copyleft/incompatible licenses (universal-donor policy). Post `License Check`, and `Wheel licences` unless `wheel_licences` is `off`. |
| `pip-audit.yml` | Scan installed dependencies for CVEs, with optional SARIF upload. A finding is a warning and does not fail the job. Post `Security (pip-audit)`. |
| `lint.yml` | Run ruff and actionlint by default, and pre-commit when `pre_commit: true`. An actionlint finding fails the job (`actionlint_fail`, default `true`). Post `Lint`, or `Lint (<section_key>)` when `section_key` is set. |
| `markdown-check.yml` | For a repo of Markdown content: run markdownlint-cli2 on every Markdown file and lychee on every link. Each job fails on a finding. |
| `redistribution-guard.yml` | Fail when a built artifact contains a library whose licence exception holds only if we do not redistribute it. |
| `type-check.yml` | Run mypy. Post `Type Check`. A type error fails the job only with `fail_on_errors: true`. The job always fails when mypy finds no source file to check, or does not run. |
| `docs-check.yml` | Verify required docs files exist, with optional markdownlint and the opt-in OVOS docs standard check (`docs_standard`, `hf_space`, `fail_on_standard`). Post `Docs`. |
| `repo-health.yml` | Check required files and the version block, and greet first-time contributors. Post `Repo Health`, and `Welcome` on the PR of a first-time contributor. |

### Skills

| Workflow | Purpose |
|---|---|
| `skill-check.yml` | Locale structure, language coverage, `skill.json` validity. Post `Skill`. |
| `locale-check.yml` | Verify locale folders are correctly included in the package build. Post `Locale Build`. |
| `locale-lint.yml` | Two jobs: `spec` runs [`ovos-spec-lint`](spec-tooling.md) on the locale folders, and `policy` runs `scripts/locale_gate.py` against the base branch on pull requests. |
| `spec-lint.yml` | Run `ovos-spec-lint` against a skill's locale folder (OVOS-INTENT-1 / OVOS-INTENT-2). Post `Spec Lint`. Also invoked automatically from `skill-check.yml` (input `spec_lint`, default `true`), which is how it reaches every `ovos-skill-*` repo without per-repo caller changes; set `spec_lint: false` there to opt a repo out. |

### Notifications & dependency tracking

| Workflow | Purpose |
|---|---|
| `downstream-check.yml` | Report which packages in the alpha constraints depend on a given package. Post `Downstream Dependents`. |
| `notify-matrix.yml` | Send a message to the OVOS Matrix channel (the publish workflows duplicate this logic inline rather than calling it). |

### Deprecated (kept for backward compatibility)

Do not use these workflows in a new repository. Each file states its removal condition in its header.

| Workflow | Replacement |
|---|---|
| `python-support.yml` | `build-tests.yml` (multi-version build/install/test). |
| `coverage-pages.yml` | `coverage.yml` with `deploy_pages: true`. |

The `self-check-*.yml` files are internal checks of this repo. Other repos do not call them.

Full input/output/job reference: [Workflow Reference](gh-automations-workflows.md)

---

## Python Scripts

Located in `scripts/`. Checked out by the reusable workflows at run time, not installed as a package.

| Script | Key function | Purpose |
|---|---|---|
| `_version_utils.py` | `read_version` / `format_version` / `write_version_block` | Parse, format, and rewrite the `version.py` block. Shared by all version scripts |
| `update_version.py` | `update_version(part, version_file)` | Bump `VERSION_MAJOR/MINOR/BUILD/ALPHA` in `version.py` |
| `remove_alpha.py` | `update_alpha(version_file)` | Set `VERSION_ALPHA = 0` (declare stable) |
| `get_version.py` | `get_version(version_file)` | Read and print current version string |
| `check_downstream.py` | `get_downstream(package_name)` | Report reverse dependencies using `pipdeptree` |
| `update_pr_comment.py` | `find_ovos_comments` / `insert_or_replace_section` | Find-or-create and update sections of the shared OVOS PR Checks comment |
| `check_skill.py` | `run_checks(repo_root, ...)` | Skill locale / `skill.json` analysis |
| `check_release.py` | `run_checks(version_file, ...)` | Predict next version from PR labels/title |
| `check_opm.py` | `check_opm(plugin_type, entry_point, ...)` | OPM plugin detection, interface validation, import timing |
| `check_locale_build.py` | `find_locale_dirs(repo_root)` | Verify locale folders are included in the package build (backs `locale-check.yml`) |
| `check_repo_health.py` | `check_required_files(repo_root, ...)` | Repository health: required files and version block markers (backs `repo-health.yml`) |
| `format_tts_intel.py` | `_parse_marker` + report formatter | Format a TTS-intelligibility pytest json-report into a markdown table (backs `tts-intelligibility.yml`) |
| `check_release_channels.py` | `normalize_package_name` + channel check | Check a predicted version against the release channel constraints (backs `release-preview.yml`) |
| `aggregate_python_results.py` | `main()` | Aggregate Python version compatibility results across matrix jobs (backs `python-support.yml`) |
| `check_docs_standard.py` | `check(root, hf_space)` | Check `README.md` and `docs/` against the OVOS docs standard (backs `docs-check.yml`) |
| `check_test_path_coverage.py` | `uncovered(test_path, files)` | Report test files that `test_path` does not cover (backs `build-tests.yml`) |
| `check_wheel_licences.py` | `check(wheel_path, allow)` | Check that the license metadata of a wheel lists the licenses that the wheel ships (backs `license-check.yml`) |
| `docs_only.py` | `docs_only(files, expected)` | Tell if a PR changes only documentation (backs `changed-files.yml` and `publish-alpha.yml`) |
| `format_ovoscope_results.py` | `render(data, subfailures, ...)` | Format the ovoscope report for the PR comment (backs `ovoscope.yml`) |
| `locale_gate.py` | `main()` | Check the locale changes of a skill (backs `locale-lint.yml`) |
| `pip_audit_report.py` | `render_table(findings, ...)` | Make the warnings and the table from the pip-audit report (backs `pip-audit.yml`) |
| `pip_audit_sarif.py` | `build_sarif(dependencies, manifest)` | Convert the pip-audit report to SARIF (backs `pip-audit.yml`) |
| `unreleased_prs.py` | `unreleased_labels(commits, branch)` | List the labels of the PRs merged since the last alpha (backs `publish-alpha.yml`) |

The `scripts/` folder also holds `build_espeak_ng.sh`, a shell script. `build-tests.yml` and
`coverage.yml` run it to build espeak-ng from source.

All version scripts share the `version.py` block format:

```python

# START_VERSION_BLOCK
VERSION_MAJOR = 1
VERSION_MINOR = 2
VERSION_BUILD = 3
VERSION_ALPHA = 4   # 0 = stable

# END_VERSION_BLOCK

```

---

## Documentation

- [Release Flow](gh-automations-release.md): full lifecycle from alpha to stable to release channels
- [Workflow Reference](gh-automations-workflows.md): every input, output, job, and bot guard for each reusable workflow

---

## Related repos

| Repo | Role |
|---|---|
| [OpenVoiceOS/OpenVoiceOS](https://github.com/OpenVoiceOS/OpenVoiceOS) | Holds `constraints-alpha.txt`, `constraints-testing.txt` and `constraints-stable.txt`. Its workflows make the alpha file every 6 hours, and the testing and stable files on manual dispatch. `release-preview.yml` reads the release channels from this repository. `downstream-check.yml` reads `constraints-alpha.txt` from it by default (`constraints_url` input). Both workflows use the old name of the repository, `ovos-releases`. `channel-compat.yml` reads the `channel_url` input, which the caller must pass. |
| [raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) | Uses a `constraints-*.txt` URL as the `CONSTRAINTS` env var during image builds. |

---
**Read next:** [Workflow Reference](gh-automations-workflows.md)
**Related:** [Release Flow](gh-automations-release.md) · [PR Workflows](gh-automations-pr-workflows.md) · [Quality Workflows](gh-automations-quality-workflows.md) · [Release Workflows](gh-automations-release-workflows.md)
