
# Reusable Workflow Reference: PR Workflows

<!-- agent-hint
covers: index of the reusable PR workflows
source: OpenVoiceOS/gh-automations:.github/workflows/build-tests.yml, OpenVoiceOS/gh-automations:.github/workflows/channel-compat.yml, OpenVoiceOS/gh-automations:.github/workflows/python-support.yml, OpenVoiceOS/gh-automations:.github/workflows/opm-check.yml, OpenVoiceOS/gh-automations:.github/workflows/license-check.yml, OpenVoiceOS/gh-automations:.github/workflows/repo-health.yml, OpenVoiceOS/gh-automations:.github/workflows/skill-check.yml, OpenVoiceOS/gh-automations:.github/workflows/locale-check.yml, OpenVoiceOS/gh-automations:.github/workflows/spec-lint.yml, OpenVoiceOS/gh-automations:.github/workflows/ovoscope.yml, OpenVoiceOS/gh-automations:.github/workflows/intent-case-tests.yml, OpenVoiceOS/gh-automations:.github/workflows/tts-intelligibility.yml, OpenVoiceOS/gh-automations:.github/workflows/golden-utterances.yml, OpenVoiceOS/gh-automations:.github/workflows/locale-lint.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && uv run --no-project --with pyyaml python3 tools/check_docs.py syntax docs/gh-automations-pr-workflows.md
see: gh-automations-overview.md
-->

!!! abstract "In a nutshell"
    An index of the shared workflows that check a pull request. They cover build/install/test matrices, plugin (OPM) detection, licenses, and repository health. They run [skill tests](testing-your-skill.md) with [ovoscope](ovoscope-overview.md), including golden-utterance runs. They also check skills, the locale build, locale lint, [specs](spec-tooling.md), intent cases, and TTS intelligibility. Most post a section to the shared OVOS PR Checks comment (see the [PR Checks Comment Pattern](gh-automations-pr-comment-scripts.md#pr-checks-comment-pattern)). For version-bump and release workflows, see [Release Workflows](gh-automations-release-workflows.md). For lint, coverage, security scans, and notifications, see [Quality Workflows](gh-automations-quality-workflows.md). Start with the [gh-automations overview](gh-automations-overview.md) for the big picture, or the full [Workflow Reference index](gh-automations-workflows.md).

All reusable workflows are in `.github/workflows/` of [OpenVoiceOS/gh-automations](https://github.com/OpenVoiceOS/gh-automations) and are called via:

```yaml
uses: OpenVoiceOS/gh-automations/.github/workflows/<name>.yml@dev

```

> **Ref:** Always use `@dev`.

The [Workflow Reference index](gh-automations-workflows.md) gives the purpose of each
workflow that this manual documents, and the page that documents it. The gh-automations
repository documents [`home-assistant-e2e.yml`](https://github.com/OpenVoiceOS/gh-automations/blob/dev/docs/workflow-reference.md#home-assistant-e2eyml),
which tests an integration against a real Home Assistant. Four topic pages specify the
checks that this page indexes:

- [Build Checks](gh-automations-build-checks.md): `build-tests.yml`, `channel-compat.yml`, and the deprecated `python-support.yml`.
- [Plugin, License, and Repo Checks](gh-automations-plugin-repo-checks.md): `opm-check.yml`, `license-check.yml`, `repo-health.yml`.
- [Skill and Locale Checks](gh-automations-repo-skill-checks.md): `skill-check.yml`, `locale-check.yml`, `spec-lint.yml`.
- [Skill Test Workflows](gh-automations-skill-test-workflows.md): `ovoscope.yml`, `intent-case-tests.yml`, `tts-intelligibility.yml`, `golden-utterances.yml`, `locale-lint.yml`.

---
**Read next:** [Build Checks](gh-automations-build-checks.md)
**Related:** [gh-automations Overview](gh-automations-overview.md) · [Plugin, License, and Repo Checks](gh-automations-plugin-repo-checks.md) · [Skill and Locale Checks](gh-automations-repo-skill-checks.md) · [Skill Test Workflows](gh-automations-skill-test-workflows.md) · [Workflow Reference](gh-automations-workflows.md) · [Quality Workflows](gh-automations-quality-workflows.md) · [Release Workflows](gh-automations-release-workflows.md)
