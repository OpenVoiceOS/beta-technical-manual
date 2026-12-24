
# Reusable Workflow Reference: Quality Workflows

<!-- agent-hint
covers: index of the reusable quality workflows
source: OpenVoiceOS/gh-automations:.github/workflows/coverage.yml, OpenVoiceOS/gh-automations:.github/workflows/lint.yml, OpenVoiceOS/gh-automations:.github/workflows/changed-files.yml, OpenVoiceOS/gh-automations:.github/workflows/redistribution-guard.yml, OpenVoiceOS/gh-automations:.github/workflows/markdown-check.yml, OpenVoiceOS/gh-automations:docs/maintenance.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && uv run --no-project --with pyyaml python3 tools/check_docs.py syntax docs/gh-automations-quality-workflows.md
see: gh-automations-overview.md
-->

!!! abstract "In a nutshell"
    This index points to the shared workflows for code quality and housekeeping. They cover coverage reports, dependency security scans, license redistribution checks, lint, type checks, docs presence, Markdown content checks, and Matrix chat notifications. The index also points to the shared PR-comment pattern and Python scripts. For version-bump and release workflows, see [Release Workflows](gh-automations-release-workflows.md). For the checks that run on a pull request (build tests, plugin detection, skill checks), see [PR Workflows](gh-automations-pr-workflows.md). Start with the [gh-automations overview](gh-automations-overview.md) for the big picture, or the full [Workflow Reference index](gh-automations-workflows.md).

All reusable workflows are in `.github/workflows/` of [OpenVoiceOS/gh-automations](https://github.com/OpenVoiceOS/gh-automations) and are called via:

```yaml
uses: OpenVoiceOS/gh-automations/.github/workflows/<name>.yml@dev

```

> **Ref:** Always use `@dev`.

The individual workflows are listed once, in the
[Workflow Reference index](gh-automations-workflows.md). The quality and
housekeeping ones are specified in detail on three topic pages:

- [Coverage and Security Workflows](gh-automations-coverage-security.md): `coverage.yml`, `pip-audit.yml`, `downstream-check.yml`, `redistribution-guard.yml`, and the deprecated `coverage-pages.yml`.
- [Lint and Docs Workflows](gh-automations-lint-docs.md): `lint.yml`, `type-check.yml`, `docs-check.yml`, `markdown-check.yml`, `notify-matrix.yml`.
- [PR Comment Pattern and Scripts](gh-automations-pr-comment-scripts.md): the shared OVOS PR Checks comment mechanism and the Python scripts the workflows check out at run time.

`coverage.yml` calls the helper workflow `changed-files.yml`. On a pull request that changes only documentation, `coverage.yml` skips its coverage job. See [Documentation-only pull requests](https://github.com/OpenVoiceOS/gh-automations/blob/dev/docs/maintenance.md#documentation-only-pull-requests).

---
**Read next:** [gh-automations Coverage and Security Workflows](gh-automations-coverage-security.md)
**Related:** [gh-automations Overview](gh-automations-overview.md) · [PR Comment Pattern and Scripts](gh-automations-pr-comment-scripts.md) · [Workflow Reference](gh-automations-workflows.md) · [PR Check Workflows](gh-automations-pr-workflows.md) · [Release Workflows](gh-automations-release-workflows.md)
