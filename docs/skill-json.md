# Skill Metadata File

<!-- agent-hint
covers: the skill.json metadata file, the fields that the runtime, the Skill store and CI read, and the opm.skill entry point
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/skills.py, OpenVoiceOS/ovos-core:ovos_core/skill_installer.py, OpenVoiceOS/OVOS-skills-store:scripts/apply_submission.py, OpenVoiceOS/OVOS-skills-store:.github/workflows/process_submission.yml, OpenVoiceOS/OVOS-skills-store:frontend/src/utils/icons.tsx, OpenVoiceOS/OVOS-skills-store:frontend/src/utils/audioQr.ts, OpenVoiceOS/gh-automations:scripts/check_skill.py, OpenVoiceOS/ovos-audio-transformer-plugin-ggwave:ovos_audio_transformer_plugin_ggwave/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-structure.md
-->

!!! abstract "In a nutshell"
    `skill.json` is a small "info card" for your skill: its name, a short description, an icon, and a few example phrases. Skill stores use a copy of this card to show your skill in their listings, much like the listing page for an app in an app store. The skill framework, `ovos-workshop`, reads only the example phrases. It does not change what the skill does. It just describes it. For the saved-preferences side of things, see [Skill Settings](skill-settings.md). For term definitions, see the [Glossary](glossary.md).

The `skill.json` file is an optional way to describe your Open Voice OS (OVOS) skill. It holds metadata for skill stores and CI checks, and the example phrases for the homescreen.

## Purpose

- Describes your skill to people and to skill stores.


- Supplies the example phrases that the [homescreen](homescreen.md) shows.


---

## Usage Guide

1. Create a `skill.json` file inside your skill's `locale/<language-code>` folder.


2. Fill in the metadata fields as needed (see below).


3. If your skill supports multiple languages, include a separate `skill.json` in each corresponding `locale` subfolder.

> **Warning:** Avoid using old `skill.json` formats found in some legacy skills where the file exists at the root level. These are deprecated.

---

## Example `skill.json`

```json
{
  "skill_id": "skill-xxx.exampleauthor",
  "source": "https://github.com/ExampleAuthor/skill-xxx",
  "package_name": "ovos-skill-xxx",
  "pip_spec": "ovos-skill-xxx @ git+https://github.com/ExampleAuthor/skill-xxx@main",
  "license": "Apache-2.0",
  "author": "ExampleAuthor",
  "extra_plugins": {
    "core": ["ovos-utterance-transformer-xxx"],
    "PHAL": ["ovos-PHAL-xxx"],
    "listener": ["ovos-audio-transformer-xxx", "ovos-ww-plugin-xxx", "ovos-vad-plugin-xxx", "ovos-stt-plugin-xxx"],
    "audio": ["ovos-dialog-transformer-xxx", "ovos-tts-transformer-xxx", "ovos-tts-plugin-xxx"],
    "media": ["ovos-ocp-xxx", "ovos-media-xxx"],
    "gui": ["ovos-gui-extension-xxx"]
  },
  "images": ["http://example.com/logo.png", "http://example.com/screenshot.png"],
  "name": "My Skill",
  "description": "Does awesome skill stuff!",
  "examples": [
    "do the thing",
    "say this to use the skill"
  ],
  "tags": ["productivity", "entertainment", "aliens"]
}
```

---

## Field Reference

None of these fields are enforced by [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) at runtime. Only `examples` is actually read (it is registered with the homescreen so it can show sample phrases for the skill). Everything else is a convention followed by skill-store and CI tooling.

Ecosystem lint tooling (the `check_skill.py` compliance check used in CI) treats `skill_id`, `name`, `description`, `examples`, and `tags` as the fields it expects to be present. Treat the rest as recommended, unless the Skill store requires it.

The [`skill-check.yml`](https://github.com/OpenVoiceOS/gh-automations/blob/dev/.github/workflows/skill-check.yml) workflow runs this check on the `en-US` file. It treats a repository as a skill only when `pyproject.toml`, `setup.py` or `setup.cfg` contains the text `ovos.plugin.skill`. It reports a skill that declares only `opm.skill` as not a skill repository, and it does not fail that skill on its `skill.json`. See [Repo and Skill Checks](gh-automations-repo-skill-checks.md#skill-checkyml).

| Field            | Type     | Recommended | Description |
|------------------|----------|----------|-------------|
| `skill_id`       | string   | Yes    | Unique ID, typically `repo.author` style (lowercase). |
| `source`         | string   | Required by the store | `github.com` URL of the skill repository. |
| `package_name`   | string   | Required by the store | Python package name: lowercase letters, digits and hyphens. |
| `pip_spec`       | string   | Optional | [PEP 508](https://peps.python.org/pep-0508/) install spec. |
| `license`        | string   | Optional | License ID (see [SPDX list](https://spdx.org/licenses/)). |
| `author`         | string   | Optional | Display name of the skill author. |
| `extra_plugins`  | object   | Optional | Companion plugins for other OVOS services (not this skill). It is a declaration only: no OVOS tool installs them, so tell your users to install them. |
| `icon`           | string   | Optional | Icon of the store card. The store shows only names from its [icon list](https://github.com/OpenVoiceOS/OVOS-skills-store/blob/master/frontend/src/utils/icons.tsx), for example `FaSun`, and shows a question mark for a URL. The submission validator accepts only a URL, so leave `icon` out of a submission. |
| `images`         | list     | Optional | Screenshots or promotional images. |
| `name`           | string   | Yes    | User-facing skill name (some skills use `title` instead or as well). |
| `description`    | string   | Yes    | Short, one-line summary of the skill. |
| `examples`       | list     | Yes    | Example utterances your skill handles: the only field `ovos-workshop` actually reads, to register with the homescreen. |
| `tags`           | list     | Yes    | Keywords for searchability. |

The Skill store validator ([`apply_submission.py`](https://github.com/OpenVoiceOS/OVOS-skills-store/blob/master/scripts/apply_submission.py)) requires these fields:

- `skill_id`, `source` and `package_name`.
- `name`, with 3 to 100 characters.
- `description`, with 10 to 500 characters.
- `examples` and `tags`, each with at least one entry.

For the store, `skill_id` has the form `name.author`. It contains lowercase letters, digits, hyphens and dots, and no underscores. When `license` is present, it must be in the validator's `ALLOWED_LICENSES` list.

!!! note
    In practice, real-world `skill.json` files vary quite a bit. Some use
    `title` instead of `name`, some carry a `category` string (e.g. `"Daily"`,
    `"Information"`, `"Configuration"`), and older, auto-generated `skill.json` files
    (from the legacy skills-manager tooling) carry many more fields
    (`version`, `url`, `requirements`, `platforms`, and more). Stick to the
    fields above when you write a skill. Anything extra is ignored by `ovos-workshop`.
    The Skill store groups listings by `tags`, not by `category`.

---

## Language Support

To support multiple languages, place a `skill.json` file in each corresponding `locale/<lang>` folder. Fields like `name`, `description`, `examples`, and `tags` can be translated for that locale.

`ovos-workshop` reads the file for the configured `lang` and for each language in `secondary_langs`. It sends the example phrases in the `homescreen.register.examples` bus message (`skill_id`, `utterances`, `lang`). See [Homescreen](homescreen.md). The Skill store keeps one entry for each skill, not one for each language.

---

## Installation Behavior

`package_name` and `source` tell skill-store tooling where a skill comes from. The Skill store requires both. `ovos-workshop` itself does not install skills or read these fields. No OVOS tool reads `pip_spec`.

To install a skill on a running device, see [Skill Installer](skill-installer.md).

---

## Packaging: the `opm.skill` Entry Point

`skill.json` describes a skill for listings and display, but it is not how OVOS *loads* an installed skill. A pip-installed skill is found through the `opm.skill` entry-point group (singular) declared in its `pyproject.toml` / `setup.py`:

```toml
[project.entry-points."opm.skill"]
"skill-xxx.exampleauthor" = "skill_xxx:MySkill"
```

The entry-point name is the `skill_id` and the value points at the skill class. `find_skill_plugins()` in [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) enumerates this group to load skills.

---

## Tips & Caveats

- `skill.json` takes no part in skill discovery. OVOS finds an installed skill through its `opm.skill` entry point.


- `extra_plugins` allows for declaring companion plugins your skill may require, but that aren't direct Python dependencies.


- The [Skill store](https://openvoiceos.github.io/OVOS-skills-store) shows `name`, `description`, `examples`, `tags`, `icon` and `author` from its own copy of the metadata. The [homescreen](homescreen.md) shows `examples`. Neither the store nor [`ovos-shell`](https://github.com/OpenVoiceOS/ovos-shell) displays `images`.

---

## Sharing your skill

Once your skill works, publishing it is the same as publishing any Python package:

1. **Push it to a GitHub repository** under your own account (or the `OpenVoiceOS` org if you're contributing an official skill). The `source` field in `skill.json` should point at it.
2. **Optionally publish it to PyPI** so it can be installed with a plain `pip install`, and set `package_name` in `skill.json` to that PyPI name. Build the artifact with `python -m build` (or `pip wheel . -w dist --no-deps`) and upload it with `twine upload dist/*`. Install the built wheel into a clean environment and confirm `ovos_plugin_manager.skills.find_skill_plugins()` lists your skill id before you upload: an editable install can hide a packaging mistake that a wheel exposes. A skill without a PyPI release can still be installed from git, for example `pip install git+https://github.com/ExampleAuthor/skill-xxx@main`. The install button of the Skill store sends `package_name` to `pip`, so that button needs a PyPI release.
3. **List it on the [OVOS Skill store](https://openvoiceos.github.io/OVOS-skills-store)**. Two submission paths feed the same catalog. Fill in the guided **Submit Skill** form on the store site, which prepares a GitHub issue for you. Or open a
   [skill-submission issue](https://github.com/OpenVoiceOS/OVOS-skills-store/issues/new?template=skill_submission.yml)
   on the [OVOS-skills-store](https://github.com/OpenVoiceOS/OVOS-skills-store) repo yourself.

    The automation reads only the JSON inside a code fence with the `json` language tag. In the issue that you write, paste your `skill.json` into the **JSON Payload** field with that fence around it. The automation does not read the other form fields. It runs only when the issue title starts with `[submission]`. When the JSON passes validation, the automation opens a pull request that adds a file to `raw_jsons/`. That file does not keep `pip_spec` or `category`. The store lists the skill after a maintainer merges that pull request.

    The store does not read the `skill.json` in your repository. It builds the listing from its own copy in [`raw_jsons/`](https://github.com/OpenVoiceOS/OVOS-skills-store/tree/master/raw_jsons). The listing shows `name`, `description`, `examples`, `tags`, `icon` and `author`, with a link to `source`.

    The install button of the store plays `package_name` as sound. A device hears it when [ovos-audio-transformer-plugin-ggwave](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-ggwave) is installed, has an entry in the `audio_transformers` configuration section, and its listening is enabled (see [Audio Transformers](audio-transformers.md)). The plugin then asks [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) to install that package with `pip`. `ovos-core` does this only when `skills.installer.allow_pip` is `true` (see [Skill Installer](skill-installer.md)).

    To change a listing, open a pull request that edits your file in `raw_jsons/`. A second submission does not update a listing. The automation finds a duplicate only when `raw_jsons/` already holds a file named after the `skill_id`, with each dot replaced by a hyphen (for example `skill-xxx-exampleauthor.json`).

!!! warning
    The **Submit Skill** form writes an icon name, for example `FaQuestion`, into the JSON block of the issue. The store validator accepts only a URL in `icon`, so the submission fails. Before you create the issue, delete the `"icon"` line from the JSON block.

!!! tip
    A complete, accurate `skill.json` is what makes the difference between a bare repository link
    and a nicely presented store entry. See the [Field Reference](#field-reference) above.

## Maintaining a published skill

Once a skill is out and installed by other people, changing it is a compatibility question
as much as a code change.

### Bumping the version

A skill's version lives in `pyproject.toml` (`version = "0.0.1"` in the [first-skill
tutorial](first-skill.md#step-5-make-it-installable)), the same as any other Python package.
Use [semver](https://semver.org). A backward-compatible fix or addition bumps the
patch or minor number. A change that breaks how the skill is used, its settings, or its
intents bumps the major number. OpenVoiceOS skill repositories keep the version in
`version.py` and bump it from pull request labels: see
[version bump rules](gh-automations-release.md#version-bump-rules).

### New release vs. new `skill_id`

`skill_id` is derived from the `opm.skill` entry-point key, in `<skill-name>.<author>` form
(see [Packaging: the `opm.skill` Entry Point](#packaging-the-opmskill-entry-point) and
[first-skill: Step 5](first-skill.md#step-5-make-it-installable)). Because the Skill store,
`SkillManager`, and the skill's settings folder all use `skill_id` as the key, treat it the same
way you would treat a package name:

- A change to intents, dialog, settings, or behavior that stays compatible, or one that
  intentionally breaks compatibility, is still **the same skill**: release a new version
  under the same `skill_id`.
- Renaming the skill in a way that changes the entry-point key is a **breaking rename**. It
  produces a new `skill_id`, which `SkillManager` treats as an entirely different skill.
  `pip` identifies the package by its package name, so an upgrade under the same package name
  installs the renamed skill. The renamed skill does not read the settings saved under the old
  `skill_id`, because the settings folder is named after the `skill_id`. Anyone depending on
  the old `skill_id` (other skills, automation, documentation) needs to switch over. Only do
  this deliberately, and update `skill.json`'s `skill_id` field and the entry-point key
  together so they stay in sync.

### Keeping `pip_spec` floors current

`dependencies` in `pyproject.toml` (for example `ovos-workshop>=0.0.1` in the [first-skill
tutorial](first-skill.md#step-5-make-it-installable)) pin a floor, not an exact version. If a
release relies on behavior only present from a newer `ovos-workshop` (or another dependency)
than the declared floor, raise that floor in the same release. An outdated floor lets
an installer set up a combination the skill was never tested against, which shows up later as
a hard-to-diagnose bug report rather than a clean install failure. The same applies to the
`pip_spec` field in `skill.json` itself if it carries a version constraint: keep it aligned
with what `pyproject.toml` actually requires. Run the skill's tests (see [Testing Your
Skill](testing-your-skill.md)) against the raised floor before releasing, not just against
whatever happens to already be installed in your dev environment.

---
**Read next:** [ovos-workshop Documentation](workshop-overview.md)
**Related:** [Customization](customization.md) · [Skill Structure](skill-structure.md) · [settingsmeta.json](skill-settings-meta.md) · [For Skill Maintainers](updating-skills.md)
