
# Reusable Workflow Reference
<!-- agent-hint
covers: index of the reusable workflows of gh-automations, with the page that documents each one
source: OpenVoiceOS/gh-automations:.github/workflows/changed-files.yml, OpenVoiceOS/gh-automations:.github/workflows/lint.yml, OpenVoiceOS/gh-automations:.github/workflows/publish-alpha.yml, OpenVoiceOS/gh-automations:.github/workflows/type-check.yml, OpenVoiceOS/gh-automations:.github/workflows/skill-check.yml, OpenVoiceOS/gh-automations:docs/index.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gh-automations-overview.md
-->

!!! abstract "In a nutshell"
    An index to the detailed reference for every shared automation recipe ("workflow") that OVOS projects can plug in. The full specs are split by lifecycle stage: [release](gh-automations-release-workflows.md) (publish, version bump), [PR](gh-automations-pr-workflows.md) (build, test, and other checks that run on pull requests, itself an index to several topic pages), and [quality](gh-automations-quality-workflows.md) (lint, coverage, security scans, notifications). This index is aimed at maintainers wiring up a project's testing and release machinery; if you just want the big picture of what these automations are for, start with the [gh-automations overview](gh-automations-overview.md). See also the [Glossary](glossary.md).

All reusable workflows are in `.github/workflows/` and are called via:

```yaml
uses: OpenVoiceOS/gh-automations/.github/workflows/<name>.yml@dev

```

> **Ref:** Always use `@dev`.

## Workflow index

| Workflow | Purpose | Documented on |
|----------|---------|---------------|
| `publish-alpha.yml` | Bumps the version on PR merge to `dev` and opens a release PR to `master`. A merge that changes only documentation makes no version bump and no release PR. With `skip_bot_prs: true` (the default), a merged PR from `allcontributors[bot]` or `pre-commit-ci[bot]` makes none either. | [Release Workflows](gh-automations-release-workflows.md#publish-alphayml) |
| `publish-stable.yml` | Removes the alpha suffix and tags a stable GitHub release on push to `master`. | [Release Workflows](gh-automations-release-workflows.md#publish-stableyml) |
| `release-preview.yml` | Predicts the next version from PR labels/title and posts a preview to the PR comment. | [Release Workflows](gh-automations-release-workflows.md#release-previewyml) |
| `build-tests.yml` | Runs build, install, and optional tests across a Python version matrix. | [Build Checks](gh-automations-build-checks.md#build-testsyml) |
| `changed-files.yml` | Tells a workflow if a pull request changes only documentation. `build-tests.yml`, `coverage.yml` and `ovoscope.yml` call it. On such a pull request, `build-tests.yml` tests only the first entry of `python_versions`. `coverage.yml` and `ovoscope.yml` skip their test job. | [Documentation-only pull requests](https://github.com/OpenVoiceOS/gh-automations/blob/dev/docs/maintenance.md#documentation-only-pull-requests) |
| `channel-compat.yml` | Runs the test suite against the version ranges of an OVOS distro release channel. | [Build Checks](gh-automations-build-checks.md#channel-compatyml) |
| `opm-check.yml` | Verifies the package is discoverable and valid as an OVOS plugin (OPM). | [Plugin, License, and Repo Checks](gh-automations-plugin-repo-checks.md#opm-checkyml) |
| `ovoscope.yml` | Runs ovoscope end-to-end skill tests on a single Python version. | [Skill Test Workflows](gh-automations-skill-test-workflows.md#ovoscopeyml) |
| `home-assistant-e2e.yml` | Runs `pytest` against a real Home Assistant with fake MQTT devices. Home Assistant runs in the `ha-testbed` container. | [`home-assistant-e2e.yml`](https://github.com/OpenVoiceOS/gh-automations/blob/dev/docs/workflow-reference.md#home-assistant-e2eyml) |
| `license-check.yml` | Checks installed dependencies against the OVOS universal donor license policy. | [Plugin, License, and Repo Checks](gh-automations-plugin-repo-checks.md#license-checkyml) |
| `repo-health.yml` | Checks for required repo files and greets first-time contributors. | [Plugin, License, and Repo Checks](gh-automations-plugin-repo-checks.md#repo-healthyml) |
| `skill-check.yml` | Analyses an OVOS skill repo for locale structure and `skill.json` validity. By default it also runs `spec-lint.yml` as a second job (`spec_lint: false` turns it off). | [Skill and Locale Checks](gh-automations-repo-skill-checks.md#skill-checkyml) |
| `python-support.yml` *(deprecated)* | Legacy install matrix across Python versions and install modes. | [Build Checks](gh-automations-build-checks.md#python-supportyml-deprecated) |
| `locale-check.yml` | Verifies locale folders are correctly included in the package build. | [Skill and Locale Checks](gh-automations-repo-skill-checks.md#locale-checkyml) |
| `spec-lint.yml` | Runs `ovos-spec-lint` against a skill's locale folder for OVOS-INTENT-1/2 conformance. | [Skill and Locale Checks](gh-automations-repo-skill-checks.md#spec-lintyml) |
| `intent-case-tests.yml` | Runs the file-based ovoscope intent-routing accuracy matrix, sharded by language. | [Skill Test Workflows](gh-automations-skill-test-workflows.md#intent-case-testsyml) |
| `tts-intelligibility.yml` | Scores TTS output intelligibility via a synthesize-then-transcribe round trip. | [Skill Test Workflows](gh-automations-skill-test-workflows.md#tts-intelligibilityyml) |
| `coverage.yml` | Runs `pytest --cov`, posts a coverage report, and optionally deploys HTML to `gh-pages`. | [Coverage and Security Workflows](gh-automations-coverage-security.md#coverageyml) |
| `coverage-pages.yml` *(deprecated)* | Legacy coverage-to-`gh-pages` deployment, replaced by `coverage.yml`. | [Coverage and Security Workflows](gh-automations-coverage-security.md#coverage-pagesyml-deprecated) |
| `pip-audit.yml` | Scans dependencies for known CVEs and optionally uploads a SARIF report. | [Coverage and Security Workflows](gh-automations-coverage-security.md#pip-audityml) |
| `downstream-check.yml` | Reports which packages depend on a given package, using `pipdeptree`. | [Coverage and Security Workflows](gh-automations-coverage-security.md#downstream-checkyml) |
| `lint.yml` | Runs `ruff` and `actionlint` by default, and `pre-commit` when `pre_commit: true`. An `actionlint` finding fails the job. Set `actionlint_fail: false` to report it only. | [Lint and Docs Workflows](gh-automations-lint-docs.md#lintyml) |
| `type-check.yml` | Runs `mypy`. Type errors fail the job only with `fail_on_errors: true`. The job always fails when `mypy` finds no source file to check, or does not run. | [Lint and Docs Workflows](gh-automations-lint-docs.md#type-checkyml) |
| `docs-check.yml` | Verifies required documentation files exist and optionally lints Markdown. With `docs_standard: true` it also runs the OVOS docs standard check; `hf_space` names the Space the README must link, and `fail_on_standard: true` fails the job on a finding. | [Lint and Docs Workflows](gh-automations-lint-docs.md#docs-checkyml) |
| `notify-matrix.yml` | Sends a message to the OVOS Matrix channel. | [Lint and Docs Workflows](gh-automations-lint-docs.md#notify-matrixyml) |
| `golden-utterances.yml` | Runs a skill's golden-utterance corpus with `ovoscope golden`. | [Skill Test Workflows](gh-automations-skill-test-workflows.md#golden-utterancesyml) |
| `locale-lint.yml` | Runs `ovos-spec-lint` on the locale folder in one job, and the OVOS locale checks in a second job. | [Skill Test Workflows](gh-automations-skill-test-workflows.md#locale-lintyml) |
| `markdown-check.yml` | Lints a Markdown-content repository (a spec set, a docs tree, a blog) with `markdownlint-cli2`, and checks every link with `lychee`. Each job fails on a finding. | [Lint and Docs Workflows](gh-automations-lint-docs.md#markdown-checkyml) |
| `redistribution-guard.yml` | Fails a build that redistributes a library whose licence exception holds only without redistribution. | [Coverage and Security Workflows](gh-automations-coverage-security.md#redistribution-guardyml) |

The [PR Checks Comment Pattern](gh-automations-pr-comment-scripts.md#pr-checks-comment-pattern) and [Scripts Reference](gh-automations-pr-comment-scripts.md#scripts-reference) sections describe the shared PR comment and the Python scripts that most of these workflows use. `coverage-pages.yml`, `golden-utterances.yml`, `home-assistant-e2e.yml`, `markdown-check.yml`, `notify-matrix.yml` and `redistribution-guard.yml` do not use the scripts. Both sections are on the PR Comment Pattern and Scripts page.

---

*Source code: [OpenVoiceOS/gh-automations](https://github.com/OpenVoiceOS/gh-automations).*

---
**Read next:** [PR Check Workflows](gh-automations-pr-workflows.md) · [Quality Workflows](gh-automations-quality-workflows.md)
**Related:** [gh-automations Overview](gh-automations-overview.md) · [Release Workflows](gh-automations-release-workflows.md) · [Release Flow](gh-automations-release.md) · [Contributing](contributing.md)
