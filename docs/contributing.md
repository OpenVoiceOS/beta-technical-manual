# Contributing & Project Status

<!-- agent-hint
covers: how a change reaches a release, where the code is, the spec conformance checks, local tests, and where to ask
source: OpenVoiceOS/gh-automations:.github/workflows/publish-alpha.yml, OpenVoiceOS/gh-automations:.github/workflows/ovoscope.yml, OpenVoiceOS/gh-automations:scripts/docs_only.py, OpenVoiceOS/ovos-test-harness:.github/workflows/backcompat_matrix.yml, OpenVoiceOS/ovos-core:.github/workflows/build_tests.yml, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-utils:pyproject.toml, OpenVoiceOS/ovos-dinkum-listener:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: dev-environment.md
-->

!!! abstract "In a nutshell"
    OVOS is built from many small, independent repositories rather than one monolith. This
    page is a map for anyone who wants to send in a fix: how a change actually gets from your
    laptop into a released package, where the code lives, how "does this actually follow the
    spec" gets checked, and where to ask if you get stuck.

Fixing a bug in a core repo itself, rather than a skill or plugin? See
[Development Environment](dev-environment.md) for cloning, an editable install, running the
service you're changing, and reloading your changes while you work.

## How a change reaches a release

Most OVOS Python packages publish through one shared pipeline,
[`gh-automations`](https://github.com/OpenVoiceOS/gh-automations). The
[gh-automations overview](gh-automations-overview.md) describes it in full. Other repositories do
not publish through it. [`ovos-installer`](https://github.com/OpenVoiceOS/ovos-installer), for
example, has a `main` branch and no `dev` branch. Before you cut a branch, look at the branches of
the repository. If there is no `dev` branch, branch from the default branch and open the pull
request against it.

The steps for a package are:

1. **Branch**: fork the repo on GitHub, clone your fork, and cut a feature branch **from
   `dev`**, never from `master` and never directly on `dev`. The **PR
   title** (not the branch name) must carry the conventional-commit prefix
   (`fix:`, `feat:`, …) — a per-repo labeller reads the title to apply the label that
   decides the version bump on merge. See
   [Version bump rules](gh-automations-release.md#version-bump-rules). Do not edit `version.py`
   or `CHANGELOG.md`. The release workflow writes `version.py` after the merge. In repositories
   that generate a changelog, it also writes `CHANGELOG.md`.
2. **Pull request into `dev`**: opening a PR against `dev` triggers the shared **OVOS PR
   Checks**: build/install/test, license and dependency scanning, plugin-manifest detection
   (for plugin repos), coverage, and a version-bump preview. On a PR from a branch of the
   repository itself, these checks post their results as a single comment on the PR. On a PR
   from a fork, the checks have a read-only token and post no comment. Open the **Checks** tab
   of the PR and read the log of each check. If you have no merged commit or PR in the
   repository yet, GitHub starts the checks only after a maintainer approves the run. A
   maintainer then decides on the merge. The checks
   are advisory: no repository of the OpenVoiceOS organisation requires a check on `dev`, so
   GitHub lets a maintainer merge a PR that has a failed check. Fix each failure before you ask
   for the merge, because the code on `dev` goes into the next alpha. Push the fix to the same
   branch, and the checks run again. See
   [What GitHub enforces](gh-automations-overview.md#what-github-enforces).
3. **Merge to `dev`**: a merged PR triggers an automatic alpha release to PyPI, so the change
   is installable (as a pre-release) right away. For a PR that a person opens, there are two
   main exceptions. The first is a PR
   from a fork, in a repository whose release workflow starts on `pull_request` and not on
   `pull_request_target`. The merge then has a read-only token and publishes nothing. The
   change goes out with a later alpha, or when a maintainer runs the release workflow by hand.
   The second is a PR that changes only documentation. It makes no alpha and no release PR,
   whatever its title is. The
   [alpha release rules](gh-automations-release.md#alpha-release-on-pr-merge-to-dev) list the
   files that count as documentation.
4. **Promotion to stable**: each alpha release opens a release PR to `master` from a
   `release-<version>` branch cut from `dev`, and closes the earlier one that is still open. A
   maintainer reviews and merges it to tag and publish the stable release.

See [Release Flow](gh-automations-release.md) and [Workflow Reference](gh-automations-workflows.md)
for the full mechanics, including how versions are bumped from conventional-commit prefixes.
[Release Channels](release-channels.md) shows how a user installs the stable or the alpha
versions.

## Finding the code

OVOS is split across many small repositories: one per plugin, one per core service, one per
skill. The [OVOS Repository Index](ecosystem-index.md) is the map of the public repositories of
the project. For the full list, look at the
[OpenVoiceOS organization](https://github.com/OpenVoiceOS). The
[Plugin Ecosystem](plugins-index.md) page is the narrower view of installable plugins by category
(STT, TTS, wake word, and so on). Start there rather than guessing a repo name.

## How "spec-correct" is checked

Core subsystems (the messagebus, the audio pipeline, OCP, and others) are backed by written
[**architecture specs**](https://github.com/OpenVoiceOS/architecture). See the
[spec index](architecture-specs.md). Conformance to those specs
isn't just asserted in prose. [`ovos-test-harness`](https://github.com/OpenVoiceOS/ovos-test-harness)
is an executable conformance suite that exercises a running OVOS instance against the spec's
observable behavior. See [Specs & Tooling](spec-tooling.md) for how the specs, the harness, and
the message-spec definitions fit together.

The harness also runs a **mixed-version back-compat matrix**: two package sets alive at once
(a skill container and a core in separate venvs, talking through a real
[`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus)),
covering old/new version boundaries and cells pinned to the live release channels' constraints
files. Heavier tiers run on pushes to `dev` and on a schedule, not on every PR. If your change
touches a wire surface (bus topics, session fields, registration payloads), expect it to land as
a matrix cell. The
[`backcompat_matrix.yml`](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/.github/workflows/backcompat_matrix.yml)
workflow lists every cell, and
[`build_venvs.sh`](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/test/backcompat/build_venvs.sh)
holds the version pins. The
[matrix tables](https://github.com/OpenVoiceOS/ovos-test-harness#mixed-version-back-compat-matrix)
explain the main cells. See [ovos-test-harness](spec-test-harness.md) for the model of the
harness.

## Testing your change locally

The shared **OVOS PR Checks** above catch a broken change, but waiting for CI to tell you is the
slow way to find out. Run the same kind of check locally first:

- **Skills and plugins**: use [`ovoscope`](ovoscope-overview.md), the official end-to-end test
  tool ([repository](https://github.com/OpenVoiceOS/ovoscope)). It runs a small in-process
  pretend assistant, so you can confirm a request is understood and answered correctly without
  real hardware or a full install. [Test Your Skill](testing-your-skill.md) shows how to write
  the first test. Most `ovos-skill-*` repositories run their `ovoscope` E2E tests through the
  shared [`ovoscope.yml`](gh-automations-skill-test-workflows.md#ovoscopeyml) workflow. The
  workflow runs on each PR that changes more than documentation. In those repositories, put the
  test for your change in `test/end2end/`, and the PR check runs it.
- **Core repositories** ([`ovos-core`](https://github.com/OpenVoiceOS/ovos-core),
  [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client),
  [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils), and the other libraries under
  [the repository index](ecosystem-index.md)): run that repo's own `pytest` suite from a
  checkout before opening the PR. The name of the test extra differs per repo, so check
  `pyproject.toml` first: `uv` only prints a warning when an extra does not exist. Many core
  repos use `test`: run `uv pip install -e ".[test]"`, then `pytest`.
  [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) uses `tests`.
  Some repos have no test extra: run `uv pip install -e . pytest`. For `ovos-utils`, run
  `uv pip install -e ".[extras]" pytest`. `ovos-core` needs more extras. On Debian or Ubuntu,
  install the system packages `swig`, `libssl-dev`, `portaudio19-dev` and `libpulse-dev`. Then
  run `uv pip install -U --prerelease=allow -e ".[mycroft,plugins,skills-essential,test]"`,
  `pytest test/unittests` and `pytest test/end2end`.
  See [Development Environment](dev-environment.md) for the full local setup.

Either way, the goal is the same. Catch a failure on your own machine, where you can iterate on
it in seconds, instead of finding out from a CI comment minutes later.

## Writing a skill or plugin

If you're contributing a new ability rather than a core fix, start with
[Your first skill](first-skill.md) for the step-by-step tutorial, or
[Anatomy of a Skill](skill-structure.md) for the reference structure. For plugins (a new STT
engine, TTS voice, wake word, and so on), browse the [Plugin Ecosystem](plugins-index.md) page for the
category you're extending, and use an existing plugin in that category as a template. The plugin
base classes referenced throughout this manual (for example, the [TTS plugin template](tts-plugin-development.md#plugin-template))
are the contract your plugin's entry point needs to satisfy.

## Contributing to language support

Want to help a language rather than fix code? Translating skill text is a separate path from
adding parser/STT/TTS support: see [Contributing Translations](ovos-localize-tutorial.md) for
translation work, and [Adding a New Language](lang-support.md#adding-a-new-language) for the
full path to full language support.

## Where to ask

- **[Skills channel on OVOS Chat](https://matrix.to/#/#openvoiceos-skills:matrix.org)**: quick
  questions while writing a skill.
- **[Open Conversational AI forum](https://community.openconversational.ai/)**: longer
  questions, design discussion, or anything that needs more than a chat message.

See [Skill Dev FAQ](skill-dev-faq.md) for answers to the questions that come up most, and
[Troubleshooting](troubleshooting.md#where-to-ask-for-help) for what to include when you ask
for help (a log excerpt or `ovos-busmon` export for the stage where things went wrong).

---
**Read next:** [gh-automations Overview](gh-automations-overview.md)
**Related:** [Skill Dev F.A.Q.](skill-dev-faq.md) · [Your First Skill](first-skill.md) · [Plugin Ecosystem](plugins-index.md) · [Troubleshooting & Debugging](troubleshooting.md)
