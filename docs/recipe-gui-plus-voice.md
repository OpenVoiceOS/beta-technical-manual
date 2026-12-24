# GUI + voice together: show a page while speaking, update it live

<!-- agent-hint
covers: a skill that shows a GUI page while it speaks and updates the page later
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/ovos-utils:ovos_utils/gui.py, OpenVoiceOS/ovos-gui:ovos_gui/namespace.py, OpenVoiceOS/ovos-gui:ovos_gui/page_dispatch.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/__init__.py, OpenVoiceOS/ovos-skill-camera:__init__.py, OpenVoiceOS/ovos-skill-wallpapers:__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-gui.md
-->

!!! abstract "In a nutshell"
    You build an `OVOSSkill` that shows a GUI page at the same moment it speaks, and keeps the page in sync afterward, using `self.gui` session data and `show_page`.

**When you'd want this:** a skill on a screen-equipped device (a Mark 2, say) should show a result, such as a weather card, a list, or a picture, at the same moment it speaks about it, and keep the screen in sync as things change (e.g. counting down a timer).

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class WeatherCardSkill(OVOSSkill):
    @intent_handler("weather.intent")
    def handle_weather(self, message):
        temperature = self._get_temperature()  # however this skill fetches it

        self.gui["temperature"] = temperature
        self.gui["condition"] = "Sunny"
        self.gui.show_page("weather", override_idle=True)  # no time limit

        self.speak_dialog("weather", {"temp": temperature})

        self.cancel_scheduled_event("weather_refresh")
        self.schedule_repeating_event(self.handle_temperature_update, None, 300,
                                      name="weather_refresh")

    def handle_temperature_update(self, message):
        # runs every 300 seconds: fetch the value again, do not speak
        self.gui["temperature"] = self._get_temperature()

    def can_stop(self, message):
        return self.gui.page is not None

    def stop(self):
        showing = self.gui.page is not None
        self.cancel_scheduled_event("weather_refresh")
        self.gui.release()
        return showing
```

`gui/qt5/weather.qml` renders `temperature`/`condition` as GUI session data. See [Skill GUI](skill-gui.md) for the page and session-data lifecycle. Each folder in `gui/` holds the pages for one framework, such as `gui/qt5/` or `gui/qt6/`. The `gui/all/` folder holds shared files, such as images. If the skill has a `ui/` folder, OVOS reads it as `qt5` and ignores `gui/`.

!!! warning "Alpha channel only"
    Stable `ovos-gui` 1.3.x loads this `.qml` file. From `ovos-gui` 1.6.0a1, a page name without the `SYSTEM_` prefix goes to the `on_legacy_page` hook of each [GUI adapter](gui-adapters.md). An adapter without that hook ignores the page. The Qt adapter, [`ovos-legacy-mycroft-gui-plugin`](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin), does not implement the hook. So it does not draw this `weather` page. Template helpers, such as `show_text` and `show_image`, do not use that hook.

### Files

The skill also needs these three files.

`locale/en-us/weather.intent`:

```text
what is the weather
show me the weather
```

`locale/en-us/weather.dialog`:

```text
It is {temp} degrees.
```

`gui/qt5/weather.qml`:

```qml
import QtQuick 2.4
import QtQuick.Controls 2.2
import QtQuick.Layouts 1.4
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    ColumnLayout {
        anchors.fill: parent
        Label { text: sessionData.temperature + "°" }
        Label { text: sessionData.condition }
    }
}
```

See [Mycroft-GUI QT5](qt5-gui.md) for the QML components.

### Moving parts

- `self.gui` is a `SkillGUI` instance from [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop). `SkillGUI` is a subclass of `GUIInterface` from [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client). The skill creates it during startup, so you do not import or construct it. The [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) [service](gui-service.md) receives its page requests.
- `self.gui["key"] = value` sets session data that the page reads. `self.gui.show_page(name, override_idle=...)` requests that page.
- `override_idle` sets how long the page stays. With an integer, `ovos-gui` removes the page after that number of seconds. With `True`, there is no time limit, and the skill removes the page with `self.gui.release()`. Without `override_idle`, the page stays for 30 seconds. A page from another skill can cover it.
- Updating `self.gui[...]` again while the page is already showing (as in `handle_temperature_update`) pushes fresh data to an already-visible page without calling `show_page` again.
- `schedule_repeating_event` calls the handler every 300 seconds. A scheduled event carries the `data` that you gave when you scheduled it. So the handler fetches the new value itself. See [Scheduling Events](ovos-skill.md#scheduling-events).
- `stop` cancels the refresh and releases the screen. A skill that implements `stop` must also implement `can_stop`. When `can_stop` returns `True`, OVOS calls `stop` on a stop command.
- !!! danger "This is the legacy GUI stack"
    Everything in this recipe targets the **deprecated** `.qml`-based GUI stack, which [Screens on OVOS](gui-status.md) documents as kept only for devices that already have it, such as the Mark 2. The planned replacement is the [GUI rework](gui-adapters.md) (spec OVOS-GUI-1), which instead has a skill declare intent via a closed `SYSTEM_*` template vocabulary rather than shipping custom `.qml`. No stable release contains the rework, so do not build against it. [Screens on OVOS](gui-status.md) gives the state of both stacks.

!!! tip "Full production example"
    [`ovos-skill-camera`](https://github.com/OpenVoiceOS/ovos-skill-camera) runs a similar sequence: `show_text` with `speak` for an optional countdown, then a request to the camera PHAL plugin and `show_image` for the photo file. [`ovos-skill-wallpapers`](https://github.com/OpenVoiceOS/ovos-skill-wallpapers) shows the other half of the lifecycle, calling `gui.release()` to hand screen ownership back to the homescreen when the skill is done with it.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Skill GUI](skill-gui.md) · [Screens on OVOS](gui-status.md) · [GUI rework](gui-adapters.md) · [`ovos-skill-camera`](https://github.com/OpenVoiceOS/ovos-skill-camera)
