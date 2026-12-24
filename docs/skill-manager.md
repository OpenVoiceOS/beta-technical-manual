# Skill Manager

<!-- agent-hint
covers: skill discovery, loading, connectivity gating, blacklist and the bus events of the skill manager
source: OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/skills.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-runtime-requirements.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    The Skill Manager is the part of OVOS that finds all your installed [skills](skill-examples.md) and starts them when the assistant boots. By default it loads every installed skill at startup. With an optional setting, it delays a skill that needs a network or the internet until that connection is available. The Skill Manager keeps re-checking, so a skill you install later appears without a restart. See [Skill Installer](skill-installer.md) for how skills get added, or the [Glossary](glossary.md) for terms.

**Module:** `ovos_core.skill_manager.SkillManager`: [`ovos_core/skill_manager.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/skill_manager.py)

The `SkillManager` is a core component of `ovos-core`. It is a daemon `Thread` that owns the full lifecycle of skill plugins: discovery, loading, connectivity-gating, and graceful shutdown.

**In plain terms:** when OVOS starts, the SkillManager finds every installed skill and loads it. If `skills.use_deferred_loading` is on, a skill that needs a network or the internet waits for that connection. The SkillManager re-scans periodically, so newly installed skills show up without a restart.

Before the first load, the manager waits until the intent service is ready. By default, `ovos-core` runs the intent service in the same process. If you start `ovos-core` with `--disable-intent-service`, run `ovos-intent-service` as a separate process. The manager then asks it with `mycroft.intents.is_ready`. The limit of the wait is `skills.intent_service_timeout` seconds (default `300`). After that limit, the manager thread raises `RuntimeError` and loads no skill.

!!! warning "Alpha channel only"
    This page describes a prerelease of `ovos-core` (`pip install -U --pre ovos-core`). The stable release `ovos-core` 2.1.1 differs in these points:

    - It always applies the network and internet gate. It has no `skills.use_deferred_loading` setting, and it always listens for the six connectivity events.
    - It waits for the intent service with no time limit. It has no `skills.intent_service_timeout` setting.
    - Its `ovos-core` command ignores `--disable-intent-service`. Use `python -m ovos_core --disable-intent-service`.
    - It loads one skill after another. It has no `skills.parallel_load_workers` setting.
    - It has no `skillmanager.rescan` request, and it handles no install or uninstall event.
    - It has no retry delay for a load that raises before a loader exists. It does not log `Load of skill <skill_id> failed!` for that load.
    - `load_plugin_skills()` returns `True` after each load attempt, also when the skill fails to load.
    - After a load attempt, the manager emits `mycroft.skills.train` and waits up to 60 seconds for `mycroft.skills.trained`.
    - It installs the stable `ovos-workshop` 7.0.6, which does not log `Skill loading failed with <exception>`. When a skill class raises, that version logs the warning `Legacy skill: <exception>` and creates the skill again without arguments. If the startup of the second instance fails, it logs `Skill __init__ failed with <exception>`. If the second creation raises, the manager logs `Load of skill <skill_id> failed!` and no `mycroft.skills.loading_failure` event is emitted.

---

??? abstract "Technical Reference"

    - `SkillManager.run()`: [`ovos_core/skill_manager.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/skill_manager.py). This is the main loop. It re-scans for new skills every 30 s via `self._stop_event.wait(30)`.


    - `SkillManager.load_plugin_skills()`: [`ovos_core/skill_manager.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/skill_manager.py). It loads discovered skills via `PluginSkillLoader` (from `ovos_workshop.skill_launcher` in [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop), see [Workshop](workshop-overview.md)). It applies each skill's `RuntimeRequirements` (`network_before_load` / `internet_before_load`) as the connectivity gate. A skill whose loader reports a failed load stays tracked, and the re-scan does not retry it. The exception is a loaded skill whose reload fails after an upgrade: the manager stops tracking it, and a later re-scan tries to load it again. A skill whose load raises before a loader exists backs off: the first retry waits 30 s, and each next wait doubles, up to 15 minutes. `load_plugin_skills()` returns `True` only when at least one skill finished loading.


    - `SkillManager._sync_skill_loading_state()`: [`ovos_core/skill_manager.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/skill_manager.py). It queries connectivity (via `ovos.PHAL.internet_check` / GUI state) and emits `mycroft.network.connected` / `mycroft.internet.connected`. `load_plugin_skills()` applies the gate on every call. When `skills.use_deferred_loading` is off, the startup load and the 30 s re-scan pass `network=True` and `internet=True`, so the gate passes every skill. A direct call to `load_plugin_skills()` with no arguments reads the connectivity events. The manager does not set these events when deferred loading is off, so that call skips skills that need the network or the internet.
    

## Skill Discovery

Skills are Python packages. They register themselves via the `opm.skill` entry point group. [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) ([Plugin Manager](plugin-manager.md)) also accepts the `ovos.plugin.skill` group as a deprecated alias. It discovers the skills with `find_skill_plugins()`, which returns a `{skill_id: SkillClass}` dict.

```python
from ovos_plugin_manager.skills import find_skill_plugins
plugins = find_skill_plugins()

```

The SkillManager loads only skills that are installed as plugins. It does not load a skill folder from a skills directory. To run a skill from a folder, use `ovos-skill-launcher <skill_id> <path>`. See [Composable Deployments](composable-deployments.md).

## Connectivity Gating

!!! note
    A skill declares its needs in `RuntimeRequirements` (`network_before_load`,
    `internet_before_load`, …). See [Runtime Requirements](skill-runtime-requirements.md) for the
    full picture. The gating described below is **opt-in**: it only applies when
    `skills.use_deferred_loading` is set to `true` in config. With the default configuration,
    every installed skill loads unconditionally at startup regardless of its declared
    requirements.

When `skills.use_deferred_loading` is enabled, the skill manager defers loading a skill until
the network and internet requirements in its `RuntimeRequirements` are met:

| Event | Action |
|---|---|
| Startup (offline) | Load skills with no network/internet requirement |
| `mycroft.network.connected` | Load skills requiring network |
| `mycroft.internet.connected` | Load skills requiring internet |
| `mycroft.gui.available` | Run one more load pass. No skill is gated on a GUI |

The manager reads only `network_before_load` and `internet_before_load`. It does not read
`gui_before_load` or `requires_gui`. See
[Runtime Requirements](skill-runtime-requirements.md#deferred-loading-before-load-gating-only).

Network/internet state is queried from [PHAL](phal.md) at startup via `ovos.PHAL.internet_check`. It falls back to a direct HTTP check if PHAL is unavailable.

## Loading a Skill

The loading process follows this flow:

```mermaid
flowchart LR
    A["load_plugin_skills()"] --> B["find_skill_plugins()<br/>{skill_id: SkillClass}"]
    B --> C["_get_plugin_skill_<br/>loader()<br/>build a<br/>PluginSkillLoader"]
    C --> D["_load_plugin_skill()<br/>instantiate &<br/>start the skill"]
```

*Diagram: skill loading runs left to right from load_plugin_skills, through find_skill_plugins and building a PluginSkillLoader, to _load_plugin_skill instantiating and starting the skill.*

Each skill gets its own bus connection when `websocket.shared_connection` is `false` in config (see `_get_internal_skill_bus()`), providing isolation from "BusBricker" style attacks.

By default the manager loads one skill after another. `skills.parallel_load_workers` (default `1`) sets how many skills one discovery pass loads at the same time. `0`, a negative value or a value that is not a whole number gives `1`. The manager reads the value on each pass.

```json
{
  "skills": {
    "parallel_load_workers": 4
  }
}
```

### What a load failure looks like

A skill whose class raises during instantiation is logged loudly in `skills.log` and skipped.
It cannot match when the error comes from the startup that the `OVOSSkill` constructor runs,
`initialize()` included. The intents that the skill registered before the error are removed with
a `detach_skill` message. An error that the skill's own `__init__()` raises after
`super().__init__()` gets no such cleanup, and the registered intents stay. The signatures to
grep for:

```text
ERROR - Skill loading failed with <exception>   # the class raised, traceback follows
ERROR - Skill <skill_id> failed to load
```

The manager logs `Load of skill <skill_id> failed!` when an exception leaves the loader. It also
logs this line when the load raises before a loader exists. An example is an error while the
manager opens the private bus connection of the skill. In these two cases, no
`mycroft.skills.loading_failure` event is emitted.

A skill whose module does not import is different. Discovery logs
`Failed to load plugin entry point <entry point>: <error>` once, and the manager never sees the
skill. No `mycroft.skills.loading_failure` event is emitted for it.

On the bus, a failed load emits `mycroft.skills.loading_failure`. Its true complement is
`mycroft.skills.loaded` (plural), fired on **every** successful load path. The singular
`mycroft.skill.loaded` below is an extra emission specific to the Skill Manager's
plugin-skill path, with no failure counterpart. "Installed but never matches" reports should check for these before
anything else. See the [Troubleshooting](troubleshooting.md#stage-4-which-pipeline-stage-matched-or-didnt)
funnel.

## Blacklisting

Skills listed in `skills.blacklisted_skills` in `mycroft.conf` are skipped at load time. The recommended approach is to uninstall unwanted skills rather than blacklist them.

## Intent Training

Each successfully loaded skill is announced on the bus as `mycroft.skills.loaded`
(plural) with the skill id. This event fires on every load path. Plugin-skill
loads through the manager also emit a singular `mycroft.skill.loaded`. Both
are useful for tooling that waits for a specific skill to become available. After new skills are loaded, the manager requests pipeline
re-training:

```text
mycroft.skills.train  →  (pipeline plugins that need it train, e.g. padatious)
```

The manager emits `mycroft.skills.train` and moves on. It waits for nothing. The
[Padatious pipeline plugin](padatious-pipeline.md)
([GitHub](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin)) does announce
`mycroft.skills.trained`. It does so when a training round leaves its models up to date, and when
there is nothing to train. A failed round does not announce it. Tooling that needs a
deterministic "training done" signal can watch for that event. The manager itself never does.

The manager itself never blocks on `mycroft.skills.trained`. The event exists (see
above) but nothing in core does a `wait_for_response` on it. A single responder cannot
speak for every loaded pipeline.

## Settings File Watcher

When the `SkillManager` starts with `enable_file_watcher=True`, a `FileWatcher` monitors the `skills/` folder under the XDG config path (`~/.config/mycroft/skills/` by default). A change to a `settings.json` file in a skill folder emits:

```text
ovos.skills.settings_changed  {skill_id: "..."}

```

## Bus Events Handled

| Event | Handler |
|---|---|
| `skillmanager.list` | `send_skill_list` |
| `skillmanager.activate` | `activate_skill` |
| `skillmanager.deactivate` | `deactivate_skill` |
| `skillmanager.keep` | `deactivate_except` |
| `skillmanager.rescan` | `handle_rescan_request` (the response carries the loaded skill ids in `loaded`) |
| `ovos.skills.install.complete`, `ovos.pip.install.complete` | `handle_install_complete` (reloads upgraded skills and loads new skills) |
| `ovos.skills.uninstall.complete`, `ovos.pip.uninstall.complete` | `handle_uninstall_complete` (unloads skills whose package is not installed) |
| `mycroft.network.connected` | `handle_network_connected` \* |
| `mycroft.internet.connected` | `handle_internet_connected` \* |
| `mycroft.gui.available` | `handle_gui_connected` \* |
| `mycroft.network.disconnected` | `handle_network_disconnected` \* |
| `mycroft.internet.disconnected` | `handle_internet_disconnected` \* |
| `mycroft.gui.unavailable` | `handle_gui_disconnected` \* |

\* The six connectivity events are subscribed **only** when deferred loading is on, which it
is not by default. With the default configuration the skill manager does not listen for them,
so emitting one loads no skill. Other components, such as `ovos-skill-boot-finished`, can still
react to `mycroft.network.connected`, `mycroft.internet.connected` and `mycroft.gui.available`.
The `skillmanager.*` events and the installer events above are always subscribed.

The three disconnect handlers only clear the stored state. No skill is unloaded when the
network, the internet or the GUI goes away.

The `skillmanager.*` requests take this data and send these replies:

| Request | Data | Reply |
|---|---|---|
| `skillmanager.list` | none | `mycroft.skills.list`, with one `{"active": bool, "id": "<skill_id>"}` entry for each skill, keyed by skill id |
| `skillmanager.activate` | `{"skill": "<skill_id>"}` or `{"skill": "all"}` | `skillmanager.activate.response` for each skill that it activates |
| `skillmanager.deactivate` | `{"skill": "<skill_id>"}` | `skillmanager.deactivate.response` if the skill is found |
| `skillmanager.keep` | `{"skill": "<skill_id>"}` | none |
| `skillmanager.rescan` | none | `skillmanager.rescan.response`: `{"loaded": [...]}`, the ids that this scan loaded. The list is empty before the manager is ready |

The manager also answers `mycroft.skills.is_alive`, `mycroft.skills.is_ready` and
`mycroft.skills.all_loaded` with `{"status": bool}`. It emits `mycroft.skills.initialized` when
the startup load ends.

---
**Read next:** [Intent Service](intent-service.md) · [Skill Installer](skill-installer.md)
**Related:** [ovos-core Overview](core.md) · [Anatomy of a Skill](skill-structure.md) · [Runtime Requirements](skill-runtime-requirements.md)
