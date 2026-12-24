# A skill with a settings UI: declare, edit, read, react

<!-- agent-hint
covers: declare, edit, read and react to skill settings
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-utils:ovos_utils/file_utils.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, TigreGotico/json_database:json_database/__init__.py, OscillateLabsLLC/ovos-skill-config-tool:ovos_skill_config/main.py, OscillateLabsLLC/ovos-skill-config-tool:ovos_skill_config/settingsmeta.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && uv run --no-project --with pyyaml python3 tools/check_docs.py syntax docs/recipe-settings-ui.md
see: skill-settings-meta.md
-->

!!! abstract "In a nutshell"
    You wire a `settingsmeta.json` field to a browser-based settings editor and an `OVOSSkill`'s own `settings_change_callback`, so a user can change a value with no terminal and no hand-edited JSON.

**When you'd want this:** a user should be able to change a skill's settings from a
browser, with no terminal and no hand-edited JSON, and the skill should pick up the
change immediately.

Three parts wire together: a `settingsmeta.json` field declaration, a settings-editing
UI that shows that field and saves its value, and the skill's own code that reads the
stored value and reacts when it changes.

`settingsmeta.json` goes in the settings folder of the skill, next to `settings.json`.
By default, that folder is `~/.config/mycroft/skills/<skill_id>/`:

```json
{
  "skillMetadata": {
    "sections": [
      {
        "name": "Greeter",
        "fields": [
          {"name": "volume", "type": "number", "label": "Reply volume (0-100)", "value": 50}
        ]
      }
    ]
  }
}
```

The web UI below reads only this JSON file, in this folder. It does not read a
`settingsmeta.yaml` file or a file in the skill package.
[`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) does not copy the file to
this folder, so put it there yourself. The `XDG_CONFIG_HOME` and
`OVOS_CONFIG_BASE_FOLDER` environment variables change the folder. If OVOS sets one of
them, set the same value for the web UI.

The skill code, in `__init__.py`:

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class GreeterSkill(OVOSSkill):
    def initialize(self):
        self.settings_change_callback = self.on_settings_changed
        self.on_settings_changed()  # apply the stored (or default) value now

    def on_settings_changed(self):
        self.volume = self.settings.get("volume", 50)
        self.log.info(f"reply volume is now {self.volume}")

    @intent_handler("greet.intent")
    def handle_greet(self, message):
        self.speak_dialog("greeting", {"volume": self.volume})
```

Run the skill one time, so that it writes `settings.json`, and put `settingsmeta.json`
next to that file. The web UI reads the form each time it loads the page. Then install and
run the community web UI to edit the value from a browser instead of a text editor:

```bash
pip install ovos-skill-config-tool
ovos-skill-config-tool
```

!!! danger "Change the default password"
    The web UI listens on all network interfaces and asks for a login. The default is
    `ovos` / `ovos`. The UI shows and edits the settings of all skills, API keys included.
    Before you start it, set `OVOS_CONFIG_USERNAME` and `OVOS_CONFIG_PASSWORD`. To allow
    only the device itself, set `CONFIG_HOST=127.0.0.1`.

Open `http://<device-ip>:8000`, or `http://localhost:8000` on the device itself. Log in,
find the skill by name, and change "Reply volume". Saving writes the new value to the
skill's `settings.json`. With `json_database` 0.10, the running skill notices the change
and calls `on_settings_changed()` without a restart.

!!! warning "Alpha channel only"
    With `json_database` 1.0.4a1 or later where the web UI runs, the UI saves a temporary
    file and renames it over `settings.json`. The OVOS file watcher does not react to a
    rename, so the running skill does not call `on_settings_changed()`. Stop the skill,
    save the value in the web UI, and start the skill again. The skill can write its own
    settings when it stops, so a value that you save before the stop can be lost. A stable
    install has `json_database` 0.10.

### Moving parts

- `settingsmeta.json` only declares the field for a UI to render; it does not create or
  validate the key by itself. See [Skill Settings Meta](skill-settings-meta.md) for the
  full field-type table.
- `self.settings.get("volume", 50)` reads the stored value, falling back to `50` if the
  key is absent (e.g. before any UI has ever saved a value). See [Skill
  Settings](skill-settings.md#accessing-settings).
- `self.settings_change_callback`, assigned in `initialize()`, is called with no
  arguments when the file watcher sees a write to `settings.json`, or a remote
  settings backend pushes an update for this skill. See [Skill Settings: Change
  Callback](skill-settings.md#change-callback).
- `OVOSSkill` comes from [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop).
  The file watcher is in [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core), which
  watches the `settings.json` files and sends `ovos.skills.settings_changed` on the bus.
- [`ovos-skill-config-tool`](https://github.com/OscillateLabsLLC/ovos-skill-config-tool)
  is the community web UI referenced above. It edits the same `settings.json` the skill
  itself reads; it does not talk to the skill process directly. See [Skill Settings:
  Web-Based Settings UI](skill-settings.md#web-based-settings-ui-community) for
  installation and default credentials, and
  [CLI Tools](cli-tools.md#configuring-skill-settings-from-a-browser-ovos-skill-config-tool)
  for the command.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Skill Settings Meta](skill-settings-meta.md) · [Skill Settings](skill-settings.md#accessing-settings) · [User-configurable behavior](recipe-reactive-settings.md)
