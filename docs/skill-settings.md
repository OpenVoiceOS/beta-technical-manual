# Skill Settings

<!-- agent-hint
covers: skill settings storage, defaults, change callback, file watching, remote and private settings, and a community settings UI
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/settings.py, OpenVoiceOS/ovos-workshop:ovos_workshop/app.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, OpenVoiceOS/ovos-utils:ovos_utils/events.py, OpenVoiceOS/ovos-utils:ovos_utils/file_utils.py, TigreGotico/json_database:json_database/__init__.py, OscillateLabsLLC/ovos-skill-config-tool:README.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-settings-meta.md
-->

!!! abstract "In a nutshell"
    "Settings" are a skill's saved preferences, such as a username, an API key, or a chosen option. They stick around even after a restart. The sections below show how a skill reads and writes those values, and how it reacts when a user changes them. For an optional (legacy) settings form used by community config tools, see [Skill Settings Meta](skill-settings-meta.md). For term definitions, see the [Glossary](glossary.md).

Settings provide per-skill persistent key-value storage backed by a JSON file. They let users configure skill behavior: changing defaults, providing API keys, or adjusting integration preferences.

!!! tip "Which file does what"
    | File | Holds | Covered on |
    |---|---|---|
    | `settings.json` | The stored runtime values: what the user set, what the skill stored (its defaults, for example), and the first-run flag. | The sections below. |
    | `settingsmeta.json`/`.yaml` | The UI declaration: which fields a settings UI should show. | [Skill Settings Meta](skill-settings-meta.md) |
    | `skill.json` | Metadata that describes the skill to skill stores (id, name, description, author), and the example phrases for the homescreen. | [Skill Packaging: skill.json](skill-json.md) |

---

## Quick start

Building on the `MyFirstSkill` from [Your First Skill](first-skill.md), here is the smallest useful
use of settings: a greeting that remembers a name the user gave it once.

`ovos_skill_my_first/locale/en-us/SetName.intent`, one example phrase per line:

```text
call me {name}
my name is {name}
set my name to {name}
```

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class MyFirstSkill(OVOSSkill):

    def initialize(self):
        # a default is only applied the first time — after that, whatever
        # the user (or a previous run) stored takes over
        self.settings.setdefault("name", "friend")

    @intent_handler("Hello.intent")
    def handle_hello(self, message):
        self.speak_dialog("hello", {"name": self.settings.get("name", "friend")})

    @intent_handler("SetName.intent")
    def handle_set_name(self, message):
        name = message.data.get("name")
        if name:
            self.settings["name"] = name
            self.speak(f"Okay, I'll call you {name} from now on")
```

Add a `{name}` placeholder to `hello.dialog` (see [Statements](statements.md) for the mustache
syntax) and the greeting picks up the stored name automatically, even after a restart.

---

## Storage Location

```text
$XDG_CONFIG_HOME/<base_folder>/skills/<skill_id>/settings.json

```

!!! info "Settings are per skill, not per user"
    There is one `settings.json` per `skill_id` and no built-in partitioning by user, voice,
    or session. "Each household member gets their own preferences" is not something the
    settings system can express — a skill that needs per-user preferences must key its own
    storage on something it can observe, such as the `session_id` of remote clients.

`<base_folder>` defaults to `mycroft` for backwards compatibility. The
`OVOS_CONFIG_BASE_FOLDER` environment variable changes it
(see [ovos-config](https://github.com/OpenVoiceOS/ovos-config) and
[Locations](locations-ref.md)). Set the variable for every OVOS service,
so that all of them use the same folder. On most Linux
installs `XDG_CONFIG_HOME` is `~/.config`, so the default path is
`~/.config/mycroft/skills/<skill_id>/settings.json`.

For `OVOSAbstractApplication`:

```text
$XDG_CONFIG_HOME/<base_folder>/apps/<skill_id>/settings.json

```

!!! tip
    Never hardcode this path in a skill — use `self.settings_path` (or
    `self.file_system` for other files) so it always resolves correctly
    regardless of how the running system is configured.

---

## Accessing Settings

`self.settings` is a [`JsonStorage`](https://github.com/TigreGotico/json_database) dict-like object. Read and write it like a normal dict:

```python

# Read with default
name = self.settings.get("username", "stranger")

# Write
self.settings["username"] = "Alice"

# Persist immediately
self.settings.store()

```

The skill also saves `settings.json` after each intent handler and each handler that `add_event()` registers, and at shutdown. It does not save after a handler that `schedule_event()` or `schedule_repeating_event()` calls, so call `self.settings.store()` in such a handler. It saves only when a top-level value differs from the copy that it keeps. It can miss a change inside a stored list or dictionary, such as `self.settings["items"].append(x)`. Call `self.settings.store()` after such a change.

Read a setting with `.get(key, default)`. A read such as `self.settings["key"]` raises `KeyError` if the key is absent.

Do not access `self.settings` in `__init__()` before `super().__init__()`. That access raises `AttributeError`. Declare `def __init__(self, *args, **kwargs)` and call `super().__init__(*args, **kwargs)`, so that the base class receives `bus` and `skill_id`. The settings are loaded when that call returns.

The skill loader passes `bus` and `skill_id` to your class. If `__init__()` does not accept them, the skill fails to load. If the base class does not receive them, the skill does not start. In that case `self.settings` is a plain dictionary of defaults, and the skill logs a warning.

Do not replace the whole `self.settings` dict:

```python

# WRONG — erases every stored key, user values and __mycroft_skill_firstrun included
self.settings = {"key": "value"}

# CORRECT — update individual keys
self.settings["key"] = "value"

```

---

## Default Values

Set each default with `self.settings.setdefault(key, value)`, not by replacing `self.settings`. `setdefault` keeps a value that the stored settings file already has. A plain assignment such as `self.settings[key] = value` always overwrites the user's value.

The `__mycroft_skill_firstrun` key is managed automatically to track first-run state.

---

## Change Callback

Set `self.settings_change_callback` to a callable with no arguments. The skill calls it after it reloads a changed settings file, and after it applies remote settings. An assignment such as `self.settings[key] = value` does not call it directly. A save of `settings.json` by the skill is also a file change: when the file watcher reports it, the skill reloads the file and calls the callback. See [File Watching](#file-watching).

```python
def initialize(self):
    self.settings_change_callback = self.on_settings_changed
    self.on_settings_changed()  # Also apply current values immediately

def on_settings_changed(self):
    self.log.info("Settings updated!")
    self._apply_new_volume(self.settings.get("volume", 50))

```

---

## File Watching

Settings changes can arrive two ways:

1. **Bus event** (`ovos.skills.settings_changed`): emitted by the file watcher of [ovos-core](https://github.com/OpenVoiceOS/ovos-core). This is the primary mechanism in a standard setup.


2. **Local file watcher**: enabled by setting `monitor_own_settings: true` in the skill's own settings. The skill reads this key when it starts. Useful in isolated setups, for example containers, where the skill and core do not share a filesystem.

`ovos-core` watches only `$XDG_CONFIG_HOME/<base_folder>/skills/`. It does not report a change to the settings file of an `OVOSAbstractApplication` under `apps/`. For such an application, set `monitor_own_settings: true` in that file. To turn the watcher of `ovos-core` off, start the service with `python -m ovos_core --disable-file-watcher`.

The file watchers react to a write into `settings.json`. They do not react when a program writes a temporary file and renames it over `settings.json`. To load such a save, send the `ovos.skills.settings_changed` message with the `skill_id` in its data. The skill then reloads the file and calls `settings_change_callback`.

!!! warning "Alpha channel only"
    In the `json_database` prereleases from 1.0.4a1, `JsonStorage.store()` saves with a temporary file and a rename, so the file watchers do not react to that save. The stable `json_database` 0.10.1 writes into the file, and the file watchers react to it.

---

## Remote Settings

Skills can receive remote settings updates via `mycroft.skills.settings.changed`. Only settings for this skill (keyed by `skill_id`) are applied. After applying remote settings the file watcher is started if not already running.

---

## Private Settings

Skills also have `self.private_settings` (`PrivateSettings`), a separate `JsonStorage` for data that does not belong in `settings.json`. The file is `$XDG_CACHE_HOME/json_database/<skill_id>.json`, usually `~/.cache/json_database/<skill_id>.json`. `OVOS_CONFIG_BASE_FOLDER` does not change this path.

The skill does not save this file automatically. Call `store()` after each change:

```python
self.private_settings["token"] = token
self.private_settings.store()
```

The file is plain JSON and is not encrypted. It is in the cache directory, so a cache cleanup can delete it. A backup of `~/.config` does not include it.

---

## Web-Based Settings UI (Community)

A community-built web interface, [OVOS Skill Config Tool](https://github.com/OscillateLabsLLC/ovos-skill-config-tool), provides a modern UI for configuring OVOS skills.

**Features:**

- Clean UI for managing skill-specific settings


- Grouping and organization of skills


- Dark mode support


- Built-in Basic Authentication

**Installation:**

```bash
pip install ovos-skill-config-tool
ovos-skill-config-tool

```

Open `http://localhost:8000` on the same machine, or `http://<device-ip>:8000` from another machine. The default user name and password are `ovos` / `ovos`.

By default, the server listens on all network interfaces, so each device on your network can reach it. Change the credentials, or set `CONFIG_HOST=127.0.0.1` to allow only the local machine. `CONFIG_PORT` changes the port. See [Production Hardening](production-hardening.md).

Customize credentials via environment variables:

```bash
export OVOS_CONFIG_USERNAME=myuser
export OVOS_CONFIG_PASSWORD=mypassword

```

---

## Tips

- Always use `.get(key, default)` for safe reads.


- Use settings in `__init__()` only after `super().__init__(*args, **kwargs)`. `initialize()` also works, but it is a legacy method.


- Use `settings_change_callback` to keep your skill reactive to user changes.


- `self.private_settings` keeps data out of `settings.json`. It does not encrypt the data. Call `store()` after each change.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Filesystem](skill-filesystem.md)
**Related:** [Decorators](decorators.md) · [Filesystem Access](skill-filesystem.md) · [Configuration Management](config.md) · [Session Aware Skills](session.md) · [User-configurable behavior](recipe-reactive-settings.md) · [A skill with a settings UI](recipe-settings-ui.md)
