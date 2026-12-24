# User-configurable behavior: settings + settingsmeta + live reload

<!-- agent-hint
covers: skill settings, settingsmeta and live reload
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/settings.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-utils:ovos_utils/file_utils.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && uv run --no-project --with pyyaml python3 tools/check_docs.py syntax docs/recipe-reactive-settings.md
see: skill-settings.md
-->

!!! abstract "In a nutshell"
    You build an `OVOSSkill` that reacts to a changed setting, using `settings_change_callback` alongside a `settingsmeta.yaml` field declaration.

**When you'd want this:** a skill has a behavior that the user can tune, such as a unit system, a greeting name, or an API key. The skill must react to a changed value. The change can arrive through a write into `settings.json` or through a `mycroft.skills.settings.changed` message.

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class GreeterSkill(OVOSSkill):
    def initialize(self):
        self.settings_change_callback = self.on_settings_changed
        self._apply_settings()

    def _apply_settings(self):
        self.greeting_name = self.settings.get("name", "friend")
        self.use_title_case = self.settings.get("shout", False)

    def on_settings_changed(self):
        # called after a write into settings.json, or after a
        # mycroft.skills.settings.changed message for this skill
        self._apply_settings()
        self.log.info(f"settings updated, now greeting as {self.greeting_name}")

    @intent_handler("greet.intent")
    def handle_greet(self, message):
        name = self.greeting_name.upper() if self.use_title_case else self.greeting_name
        self.speak_dialog("greeting", {"name": name})
```

The handler needs two files in the folder that holds the skill's `__init__.py`.

`locale/en-us/greet.intent`:

```text
greet me
say hello to me
```

`locale/en-us/greeting.dialog`:

```text
Hello {name}
```

`settingsmeta.yaml` (the optional form shown by web/companion-app settings UIs):

```yaml
skillMetadata:
  sections:
    - name: "Greeter"
      fields:
        - name: "name"
          type: "text"
          label: "What should I call you?"
          value: "friend"
        - name: "shout"
          type: "checkbox"
          label: "SHOUT the greeting"
          value: "false"
```

### Moving parts

- `self.settings_change_callback` is a plain attribute that you assign a callable to. There is no decorator for it. The skill calls it with no arguments after it reloads `settings.json`, and after it applies a `mycroft.skills.settings.changed` message.
- By default, the reload starts with the `ovos.skills.settings_changed` message from the [ovos-core](https://github.com/OpenVoiceOS/ovos-core) file watcher. The skill starts its own watcher when its settings have `monitor_own_settings: true`, or after it applies a remote change. See [File Watching](skill-settings.md#file-watching) and [Remote Settings](skill-settings.md#remote-settings).
- Read settings with `.get(key, default)`. A fresh install has no user values in `settings.json`. The skill does not read `settingsmeta.yaml`. A default in that file reaches `settings.json` only when a settings UI saves it.
- To set a default from the skill, call `self.settings.setdefault(key, value)` in `initialize()`. Then call `self.settings.store()` to write the file.
- `settingsmeta.yaml`/`.json` is descriptive only. It drives a *UI* for editing settings, and does not itself create or validate keys. See [Skill Settings Meta](skill-settings-meta.md) for the full field-type table and where the file must live.

!!! warning "A save that replaces the file does not call the callback"
    The file watcher reacts to a write into `settings.json`. It does not react when a program writes a temporary file and renames it over `settings.json`.

    To load such a save, send the `ovos.skills.settings_changed` message with the `skill_id` in its data. The skill then reloads the file and calls the callback. Do not restart the skill service first: at shutdown, the skill can write its old values over the file.

!!! warning "Alpha channel only"
    [OVOS Control Panel](https://github.com/OpenVoiceOS/ovos-control-panel) saves `settings.json` with a temporary file and a rename. So does `JsonStorage.store()` in `json_database` 1.0.4a1 and later. The stable `json_database` 0.10.1 writes into the file, so the file watcher reacts to it.

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Skill Settings](skill-settings.md) · [Skill Settings Meta](skill-settings-meta.md) · [A skill with a settings UI](recipe-settings-ui.md)
