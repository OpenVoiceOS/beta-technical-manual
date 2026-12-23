# Contributing & Project Status

!!! abstract "In a nutshell"
    OVOS is built from many small, independent repositories rather than one monolith. This
    page is a map for anyone who wants to send in a fix: how a change actually gets from your
    laptop into a released package, where the code lives, how "does this actually follow the
    spec" gets checked, and where to ask if you get stuck.

Fixing a bug in a core repo itself, rather than a skill or plugin? See
[Development Environment](dev-environment.md) for cloning, an editable install, running the
service you're changing, and reloading your changes while you work.

## How a change reaches a release

Every OVOS repository publishes through the same shared pipeline, described in full on the
[gh-automations](gh-automations-overview.md) page:

1. **Branch**: fork the repo on GitHub, clone your fork, and cut a feature branch **from
   `dev`**, never from `master` and never directly on `dev`. The **PR
   title** (not the branch name) must carry the conventional-commit prefix
   (`fix:`, `feat:`, …) — a per-repo labeller reads the title to apply the label that
   decides the version bump on merge. See
   [Version bump rules](gh-automations-release.md#version-bump-rules).
2. **Pull request into `dev`**: opening a PR against `dev` triggers the shared **OVOS PR
   Checks**: build/install/test, license and dependency scanning, plugin-manifest detection
   (for plugin repos), coverage, and a version-bump preview. These checks post their results
   as a single comment on the PR. A maintainer then decides on the merge. The checks are
   advisory: no repository of the OpenVoiceOS organisation requires a check on `dev`, so
   GitHub lets a maintainer merge a PR that has a failed check. Fix each failure before you ask
   for the merge, because the code on `dev` goes into the next alpha. Push the fix to the same
   branch, and the checks run again. See
   [What GitHub enforces](gh-automations-overview.md#what-github-enforces).
3. **Merge to `dev`**: a merged PR triggers an automatic alpha release to PyPI, so the change
   is installable (as a pre-release) right away.
4. **Promotion to stable**: each alpha release opens a release PR to `master` from a
   `release-<version>` branch cut from `dev`, and closes the earlier one that is still open. A
   maintainer reviews and merges it to tag and publish the stable release.

See [Release Flow](gh-automations-release.md) and [Workflow Reference](gh-automations-workflows.md)
for the full mechanics, including how versions are bumped from conventional-commit prefixes.

## Finding the code

OVOS is split across many small repositories: one per plugin, one per core service, one per
skill. The [OVOS Repository Index](ecosystem-index.md) is the map of every public repository in
the project. The [Plugin Ecosystem](plugins-index.md) page is the narrower view of installable
plugins by category (STT, TTS, wake word, and so on). Start there rather than guessing a repo
name.

## How "spec-correct" is checked

Core subsystems (the messagebus, the audio pipeline, OCP, and others) are backed by written
**architecture specs**. See the [spec index](architecture-specs.md). Conformance to those specs
isn't just asserted in prose. [`ovos-test-harness`](https://github.com/OpenVoiceOS/ovos-test-harness)
is an executable conformance suite that exercises a running OVOS instance against the spec's
observable behavior. See [Specs & Tooling](spec-tooling.md) for how the specs, the harness, and
the message-spec definitions fit together.

The harness also runs a **mixed-version back-compat matrix**: two package sets alive at once
(a skill container and a core in separate venvs, talking through a real `ovos-messagebus`),
covering old/new version boundaries and cells pinned to the live release channels' constraints
files. Heavier tiers run on pushes to `dev` and on a schedule, not on every PR. If your change
touches a wire surface (bus topics, session fields, registration payloads), expect it to land as a matrix
cell — see [ovos-test-harness](spec-test-harness.md) for the full grid and what each cell pins.

## Testing your change locally

The shared **OVOS PR Checks** above catch a broken change, but waiting for CI to tell you is the
slow way to find out. Run the same kind of check locally first:

- **Skills and plugins**: use [`ovoscope`](ovoscope-overview.md), the official end-to-end test
  tool. It runs a small in-process pretend assistant, so you can confirm a request is understood
  and answered correctly without real hardware or a full install. Most `ovos-skill-*`
  repositories run their `ovoscope` E2E tests on every PR through the shared
  [`ovoscope.yml`](gh-automations-skill-test-workflows.md#ovoscopeyml) workflow. In those
  repositories, the test you write for your change is also a test that the PR check runs.
- **Core repositories** (`ovos-core`, `ovos-bus-client`, `ovos-utils`, and the other libraries
  under [the repository index](ecosystem-index.md)): run that repo's own `pytest` suite from a
  checkout before opening the PR. The name of the test extra differs per repo, so check
  `pyproject.toml` first: `uv` only prints a warning when an extra does not exist. Many core
  repos, such as `ovos-core`, use `test`: run `uv pip install -e ".[test]"`, then `pytest`.
  `ovos-dinkum-listener` uses `tests`. Some repos, such as `ovos-number-parser`, have no test
  extra: run `uv pip install -e . pytest`. For `ovos-utils`, run
  `uv pip install -e ".[extras]" pytest`.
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
