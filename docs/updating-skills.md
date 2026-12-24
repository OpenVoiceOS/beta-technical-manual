# Updating Skills From Older OVOS

<!-- agent-hint
covers: skill API changes for a skill maintainer
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/settings.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/intent_topics.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: updating-from-older-ovos.md
-->

## In a nutshell

The entries below move a skill forward from an older OVOS install.
They are in date order: start at the version you run and read forward to
your target version. For the
big-ticket migrations (the changes with the widest blast radius, including
the `ovos-workshop` 4.0.0 → 7.0.0 release train), see
[Updating from Older OVOS](updating-from-older-ovos.md#big-ticket-migrations).

## If you maintain skills

Source repositories: [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop),
[ovos-core](https://github.com/OpenVoiceOS/ovos-core),
[ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client),
[ovos-utils](https://github.com/OpenVoiceOS/ovos-utils),
[ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools).

### Skill-settings file-store rewritten

[Skill settings](skill-settings.md) use `json_database` storage in the XDG config folder:
`$XDG_CONFIG_HOME/<base_folder>/skills/<skill_id>/settings.json`. The default base folder is
`mycroft`.

`ovos-workshop` `1.0.0` and later do not move a settings file from the old skill folder. The
default old path is `/opt/mycroft/skills/<skill_id>/settings.json`. Copy that file to the XDG
path yourself.

- Migration: rely on the `self.settings` API. Do not read or write the old
  non-XDG settings file path directly.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `3299173` | |
| Deprecated but functional | `3299173` to pre-`1.0.0` | `MycroftSkill` copies the old file once. From `ovos-workshop` `0.0.12`, it does this only under `mycroft-core` |
| Dropped | `1.0.0` | (ovos-workshop `2d684a1`, #235). The `json_database` store itself starts at ovos-core `3299173` (2022-02-02, #11) |

### Converse dispatch became bus-driven

[`converse`](converse.md) dispatch is event-based. `ConverseService` sends bus messages to the
skill. It does not call `converse()` in-process on a `MycroftSkill` instance. Fallback dispatch
also uses the bus: see the [fallback pipeline](fallback-pipeline.md).

- Migration: subclass `ovos_workshop.skills.converse.ConversationalSkill`. Implement
  `can_converse(message)` and `converse(message)`. The core does not call the `converse()`
  method of a plain `OVOSSkill`. `ovos-workshop` `5.0.0` made this split, and the name
  `can_converse` works from `7.0.1`. At `7.0.0` the converse ping still calls
  `can_answer`. See [the 7.0.0 release train](migration-workshop-7.md).
- If you drive converse with your own orchestrator, follow the message sequence in
  [Converse Pipeline](converse-pipeline.md).

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `4fff98e` | |
| Deprecated but functional | none | architecture change, not a deprecate-then-drop symbol |
| Dropped | `4fff98ecfc` (2022-02-02) | landed (ovos-core `4fff98e`, #32) |

### `ovos_workshop.skills.decorators.*` shim paths removed

The 2022 move of decorators from `skills.decorators.*` to top-level
`decorators.*` (`9ca2018`, 2022-06-02) had kept 4-line re-export shims at
the old paths. Those shims were deleted with no further compat.

- Migration: change `from ovos_workshop.skills.decorators.killable import
  killable_intent` to `from ovos_workshop.decorators.killable import
  killable_intent`. Use the same pattern for `ocp`, `layers` and
  `fallback_handler`. Pin a floor version if you need to support both
  paths at once; see [version gates](version-compat-guide.md).
- From `ovos-workshop` `5.0.0`, there is no `ovos_workshop.decorators.converse`
  module. Import `converse_handler` from `ovos_workshop.decorators`. This
  decorator has no effect from `5.0.0` up to and including stable `8.0.0`, so
  override `converse()` on a `ConversationalSkill`.

!!! warning "Alpha channel only"
    `converse_handler` takes effect on a `ConversationalSkill` from
    `ovos-workshop` `9.10.7a1`. The alphas from `8.0.1a1` to `9.10.6a1` ignore
    it.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `9ca2018` (2022-06-02) | |
| Deprecated but functional | `9ca2018` to pre-`1.0.0` | shim re-export |
| Dropped | `1.0.0` | (ovos-workshop `2d684a1`, #235) |

### mycroft-core `MycroftSkill` compat shim removed

The metaclass hack that let `isinstance(skill, MycroftSkill)` succeed for
both classic Mycroft skills and OVOS skills, and that auto-initialized
classic-style skills, was removed. Skills built for mycroft-core do not
load.

- Migration: subclass `ovos_workshop.skills.ovos.OVOSSkill` directly, following the
  [skill design guidelines](skill-design-guidelines.md).
  `SkillLoader` drives the whole skill lifecycle: `bus`/`skill_id`
  are passed to `__init__`, not injected via metaclass into a later
  `initialize()` call.
Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | pre-`2d684a1` | |
| Deprecated but functional | through `0.1.7` | with warnings |
| Dropped | `1.0.0` (ovos-workshop `2d684a1`, #235, 2024-10-15) | |

`ovos-workshop` `1.0.0` (`2d684a1`) removed the `MycroftSkill` class. The
skill loader kept a separate compatibility path until `7.0.7a1` (`421899f`).
The `8.0.0` tag adds only a version bump (`7c8a1e4`) that marks that removal
as breaking. `8.0.0` is the first stable release without that path: stable `7.0.6` still has it.

### `ovos_workshop.decorators.compat.backwards_compat` removed

The `backwards_compat(classic_core=, pre_008=, no_core=)` decorator, which
branched behavior by detecting `mycroft.version.CORE_VERSION_STR` /
`ovos_core.version`, was deleted along with the mycroft-skill compat shim.

- Migration: remove any use of `backwards_compat`. Branch on your own
  feature-detection logic if you still need version-conditional behavior.
Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | pre-`2d684a1` | |
| Deprecated but functional | unverified | |
| Dropped | `1.0.0` | (ovos-workshop `2d684a1`, #235) |

### `OVOSSkill._conditional_activate()` removed

The private helper that activated a skill again after a converse or fallback
handler is removed. Skill activation is the task of `ovos-core`. See
[Pipelines Overview](pipelines-overview.md) for how pipeline plugins are ordered
and dispatched.

!!! warning "Alpha channel only"
    From `ovos-workshop` `9.6.6a1`, the skill class does not emit
    `ovos.utterance.handled`. The intent orchestrator in `ovos-core` emits it.
    With stable `ovos-workshop` `8.0.0`, the skill class emits it.

- Migration: remove each override or call of `_conditional_activate`. Do not
  emit `ovos.utterance.handled` from your skill code. The framework emits it.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `6649c4f` | |
| Deprecated but functional | unverified | |
| Dropped | `2.0.0` (ovos-workshop `6649c4f`, #262, 2024-10-31) | |

### Backend settings sync removed from `OVOSSkill`

`enable_settings_manager` kwarg, `self.settings_manager`,
`self._settings_meta`, and `SkillSettingsManager` (Selene/backend
two-way settings sync, `settingsmeta.json` auto-upload) are all removed.

- Migration: remove `enable_settings_manager` from `super().__init__()`
  calls. Use `self.settings` (local `JsonStorage`) only. There is no
  backend settings sync in OVOS. See [Skill Settings Meta](skill-settings-meta.md)
  for the current `settingsmeta.json` schema.
Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `3c026c2` | |
| Deprecated but functional | unverified | |
| Dropped | `3.0.0` (ovos-workshop `3c026c2`, #295, 2024-11-19) | |

### Legacy non-installable skill loading removed

The skill loader in `ovos-workshop` (`skill_launcher.py`) does not support
classic Mycroft-style skills. `ovos-core` loads only installed skill plugins.

- Migration: package the skill as an installable Python package with an entry
  point in the `opm.skill` group (see [Skill Structure](skill-structure.md)).
  For development, `ovos-skill-launcher <skill_id> <path>` loads a skill folder
  that has an `__init__.py`.
- Delete the `create_skill()` function. The loader does not call it. The loader
  creates the class with `SkillClass(bus=bus, skill_id=skill_id)`. If your class
  defines `__init__`, it must accept both arguments and pass them to
  `super().__init__()`:

```python
from ovos_workshop.skills.ovos import OVOSSkill


class MySkill(OVOSSkill):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
```

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `421899f` | |
| Deprecated but functional | unverified | |
| Dropped | `7.0.7a1` (2025-06-21), first stable `8.0.0` | (ovos-workshop `421899f`, #362) |

`ovos-core`'s own equivalent removal of folder-based skill loading
(`_load_skill`, `_get_skill_directories`, `_unload_removed_skills`)
landed the same era in `62024dbf98` (#690, 2025-06-10, first stable `2.1.0`).

### Skill locale directories renamed to canonical BCP-47

Bundled locale directories under `ovos_workshop/locale/` were renamed from
short codes (`en`, `da`, `fa`, `uk`) to canonical BCP-47
(`en-US`, `da-DK`, `fa-IR`, `uk-UA`) to fix duplicate zip entries in wheel
builds.

!!! warning "Alpha channel only"
    The canonical folder names start at `ovos-workshop` `8.0.2a1`. Stable
    `8.0.0` has the short folder names.

- Migration: ship resource files under canonical BCP-47 folder names. Read them
  with `self.resources`.

!!! warning "Alpha channel only"
    From `ovos-utils` `0.10.0a1`, `ovos_utils.lang.get_language_dir()` is
    deprecated. To match a language tag to a folder yourself, use
    `ovos_spec_tools.closest_lang()`. `ovos-spec-tools` has only prereleases:
    `pip install -U --pre ovos-spec-tools`.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `e12559e` | |
| Deprecated but functional | unverified | |
| Dropped | `e12559e` (2026-04-03), post-`8.0.0`, first in `8.0.2a1` | (ovos-workshop `e12559e`, #392) |

### `_get_dialog()` removed as a public symbol

Module-level `_get_dialog()` does not exist in `ovos_workshop.skills.ovos`.

!!! warning "Alpha channel only"
    The removal starts at `ovos-workshop` `8.0.4a1`. Stable `8.0.0` has the
    function.

- Migration: use `self.speak_dialog(key)` or
  `self.resources.load_dialog_file(key)` for the dialog files of your skill.
  `CoreResources(lang)` from `ovos_workshop.resource_files` reads only the files
  that `ovos-workshop` ships. See [Resource Files](resource-files.md) for how
  dialog and vocab resources are organized and loaded.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `acbd438` | |
| Deprecated but functional | unverified | |
| Dropped | `acbd438` (2026-04-08), post-`8.0.0`, first in `8.0.4a1` | (ovos-workshop `acbd438`, #395) |

### Intent dispatch topics dropped the `.intent` suffix (2026-08, workshop 9.3.11a2)

Per-intent dispatch topics use the canonical `<skill_id>:<intent_name>` form. `ovos-workshop`
registers them without the `.intent` suffix of the resource file name. Nothing breaks: the
`ovos-bus-client` 2.8 bridge (and `FakeBus` in `ovos-utils` alphas, for tests) keeps literal
`.intent` listeners working in both directions. Compute the topic with
`ovos_spec_tools.intent_topics.canonical_intent_topic` instead of hard-coding either spelling.
Details and the either-side-modernizes rule:
[Bus namespace migration](bus-namespace-migration.md#intent-dispatch-topics-the-intent-suffix-is-gone).

!!! warning "Alpha channel only"
    `ovos-workshop` registers only the canonical topics from `9.3.11a2`. The alphas
    from `9.3.2a1` to `9.3.11a1` register both spellings. Stable
    `ovos-workshop` `8.0.0` registers the topics with the `.intent` suffix. The
    bridge starts at `ovos-bus-client` `2.8.0a1`; stable `1.5.0` does not have it.
    `ovos-spec-tools` has only prereleases: `pip install -U --pre ovos-spec-tools`.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `9.3.11a2` | |
| Deprecated but functional | `9.3.11a2` and later | the `ovos-bus-client` bridge keeps `.intent` listeners working |
| Dropped | `9.3.11a2` (skill registration) | (ovos-workshop `5ac9583`, #500, 2026-08-13) |

---

**Read next:** [Version-Compatible Skills & Plugins](version-compat-guide.md)
**Related:** [Updating from Older OVOS](updating-from-older-ovos.md) · [Migrating From Mycroft](migrating-from-mycroft.md) · [Testing Your Skill](testing-your-skill.md)
