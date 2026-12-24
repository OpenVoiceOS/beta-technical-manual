# OpenVoiceOS Home Screen

<!-- agent-hint
covers: the resting screen, the homescreen manager and its bus messages, gui.idle_display_skill and the resting_screen_handler decorator.
source: OpenVoiceOS/ovos-gui:ovos_gui/namespace.py, OpenVoiceOS/ovos-gui:ovos_gui/service.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/homescreen.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/idle_display_skill.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gui-adapters.md
-->

!!! abstract "In a nutshell"
    The home screen (or "resting screen") is what a device with a display shows when it sits
    idle. It typically shows the clock, date, weather, and small widgets, much like a smart
    speaker's standby face. When nothing else is shown, OVOS falls back to this screen. The
    sections below cover the **legacy** screen stack, which is deprecated and mainly relevant to
    **Mark 2** devices. In the GUI rework, which only alpha releases contain, the home screen is a job for the display
    backend rather than a skill. See the [Glossary](glossary.md) for terms.

!!! danger "The OVOS GUI is deprecated. See [Screens on OVOS](gui-status.md) for the full picture"
    The home screen is part of the legacy stack. OVOS has no generally usable GUI, and no
    stable release contains the replacement.

The home screen is what a device with a display shows when it is idle: clock, date, weather,
widgets, and so on. It is an ordinary **skill** that registers a *resting screen*.

On `ovos-gui` 1.3.x, the configured homescreen skill is asked to display its idle page when it
registers. It is also asked when a `homescreen.manager.show_active` message arrives, for example from
a back action on the [GUI](gui-service.md). Its namespace then stays in the namespace stack. Thus its
page shows again when the namespaces above it are removed.

On the legacy stack (`ovos-gui` 1.3.x), `ovos-gui` tracks the configured homescreen via its
`HomescreenManager` (`ovos_gui/homescreen.py`). The GUI-1 rework removes that file, and the
legacy adapter plugin has its own `HomescreenManager`, a data broker (see
[Configuration](#configuration)).

The manager of `ovos-gui` 1.3.x only handles
**skill selection and lifecycle**: which homescreen skill is active, registering or removing candidate
homescreens, and asking the active one to display itself (`homescreen.manager.*` messages). It
does **not** push clock, weather, or widget data over the bus. A homescreen skill fetches or
computes whatever data it wants to show on its own.

| Message (`ovos-gui` 1.3.x) | Payload | Effect |
|---|---|---|
| `homescreen.manager.add` | `id` | A skill registers as a candidate. The configured one is asked to display |
| `homescreen.manager.remove` | `id` | Removes a candidate |
| `homescreen.manager.list` | none | The response has `homescreens` |
| `homescreen.manager.get_active` | none | The response has `homescreen`, the configured ID if that skill is registered |
| `homescreen.manager.set_active` | `id` | Writes `gui.idle_display_skill` to the configuration |
| `homescreen.manager.disable_active` | none | Sets `gui.idle_display_skill` to `null` |
| `homescreen.manager.show_active` | none | Asks the active homescreen to display |
| `homescreen.manager.activate.display` | `homescreen_id` | The manager sends it. The skill with that ID displays its page |
| `homescreen.manager.reload.list` | none | Skills register again |

## End-to-end resting-screen flow

```mermaid
sequenceDiagram
    participant Skill as Homescreen skill
    participant GUI as ovos-gui (HomescreenManager)
    participant Shell as GUI client (ovos-shell / Qt)

    Skill->>GUI: register as candidate homescreen
    Note over GUI: precondition: skill_id must match the configured idle_display_skill,<br/>otherwise it is registered but never asked to display
    Note over GUI: the skill registers, or homescreen.manager.show_active arrives (back action)
    GUI->>Skill: homescreen.manager.activate.display (homescreen_id)
    Skill->>Skill: @resting_screen_handler builds page data
    Skill->>GUI: gui.show_page (idle page + session data)
    GUI->>Shell: forward page + data over the GUI protocol
    Shell->>Shell: render idle/resting page (clock, weather, widgets)
```

*Diagram: the homescreen skill registers with the HomescreenManager in ovos-gui, which asks the configured skill to display its idle page. That page stays under the other namespaces and shows again when they are removed.*

## Configuration

Select a homescreen skill in `mycroft.conf`, or send `homescreen.manager.set_active` to
`ovos-gui` 1.3.x. The [Configuration Reference](config-reference.md#8-gui) lists the `gui` keys.

```json
{
  "gui": {
    "idle_display_skill": "ovos-skill-homescreen.openvoiceos"
  }
}

```

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later have no `HomescreenManager`, do not load GUI extensions and do not
    read `gui.idle_display_skill`. Neither `ovos-gui` nor the adapter
    `ovos-legacy-mycroft-gui-plugin` handles the `homescreen.manager.*` messages. Thus a
    `@resting_screen_handler` method or an `IdleDisplaySkill` is not called. When the namespace stack
    of a session empties, `ovos-gui` calls `on_idle` on each [GUI adapter](gui-adapters.md). The
    adapter decides what the resting display shows.

!!! warning "Alpha channel only"
    The `homescreen.data.*` / `homescreen.widget.*` messages below belong to
    `ovos-legacy-mycroft-gui-plugin` (`ovos_legacy_mycroft_gui/homescreen.py`), part of the
    [GUI adapter](gui-adapters.md) rework described in [GUI Service](gui-service.md). That
    plugin is not on PyPI. Do not rely on any
    of it on an installed system. It lets a display render a live idle screen
    without a skill polling its own data. The legacy stack in the other sections
    does not carry it.


    ### `homescreen.data.*`

    | Message | Emitted | Payload |
    |---|---|---|
    | `homescreen.data.time` | every **10 s** (via `ovos_date_parser.get_date_strings()`) | `time_string`, `date_string`, `weekday_string`, `day_string`, `month_string`, `year_string` |
    | `homescreen.data.weather` | every **900 s** (requested from the weather skill) | `weather_api_enabled`, `weather_code`, `weather_temp` |
    | `homescreen.data.wallpaper` | on `homescreen.wallpaper.set` (PHAL wallpaper manager) | `wallpaper_path`, `selected_wallpaper` |
    | `homescreen.data.notifications` | on `ovos.notification.update_counter` / `ovos.notification.update_storage_model` | `notification_counter`, `notification_model` |
    | `homescreen.data.apps` | when a skill registers/unregisters an app | `applications_model` |
    | `homescreen.data.examples` | on example registration, on `detach_skill` of a skill that has examples and no app, and every **900 s** to rotate the list | `skill_examples`, `skill_info_enabled`, `skill_info_prefix` |
    | `homescreen.data.connectivity` | on connectivity changes | `system_connectivity` (`"online"`, `"network"`, `"offline"`) |

    The plugin reads three optional keys for the examples from a `homescreen` section of
    `mycroft.conf`. The default file does not have this section:

    - `examples_enabled` (default `true`). The value of `skill_info_enabled` is `true` when this key
      is on and there is at least one example.
    - `examples_prefix` (default `false`) sets `skill_info_prefix`.
    - `randomize_examples` (default `true`) shuffles the list.

    ### `homescreen.widget.*`

    | Message | Emitted |
    |---|---|
    | `homescreen.widget.timer` | on `ovos.widgets.timer.update` / `.display` / `.remove` |
    | `homescreen.widget.alarm` | on `ovos.widgets.alarm.update` / `.display` / `.remove` |
    | `homescreen.widget.media` | on OCP player state changes (`gui.player.media.service.sync.status`) and track info responses |

    The timer and alarm payloads are `count` plus the fields of the source `widget` object. The media
    payload is `enabled`, `widget` and `state` (`playing`, `paused` or `stopped`). The `widget` field
    holds the track info. It is empty after a player state change.

    ### Consumed registration / lifecycle events

    | Message | Action |
    |---|---|
    | `homescreen.register.app` | Store the app entry, re-emit `homescreen.data.apps` |
    | `homescreen.register.examples` | Store examples per skill/lang, re-emit `homescreen.data.examples` |
    | `detach_skill` | Remove the skill from apps and examples. Re-emit `homescreen.data.apps` if the skill had an app, else `homescreen.data.examples` if it had examples |
    | `mycroft.ready` | Re-push all cached state (apps, connectivity, wallpaper, notifications) |

    At start, the manager sends `homescreen.metadata.get`. Skills then send their examples and apps
    again.

## Resting Faces

!!! warning "The resting screen belongs to the render backend"
    Per OVOS-GUI-1 §6.9, the home/resting screen is a **render-backend concern, not a skill
    concern**. Applications must not register a home or resting screen. The skill-side API
    below ([`@resting_screen_handler` and `@homescreen_app`](decorators.md), and the
    [`IdleDisplaySkill` base class](skill-classes.md)) works in
    [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) and carries no deprecation
    warning, but GUI-1 gives the resting display to the
    [GUI plugin / render backend](gui-adapters.md). It is documented here for
    skills that use it. Do not build a new skill against it.

The resting face API lets skill authors extend their skills with customized idle screens.
These screens display when there is no activity on the screen.

A skill can have only one `@resting_screen_handler`. If it has more, only one is registered. To use
the screen, set `gui.idle_display_skill` to the skill ID of that skill.

```python
import requests
from ovos_bus_client.message import Message
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler, resting_screen_handler


class CatSkill(OVOSSkill):
    def update_cat(self):
        r = requests.get('https://api.thecatapi.com/v1/images/search')
        return r.json()[0]['url']

    @resting_screen_handler("Cat Image")
    def idle(self, message):
        img = self.update_cat()
        self.gui.show_image(img)

    @intent_handler('show_cat.intent')
    def cat_handler(self, message):
        img = self.update_cat()
        self.gui.show_image(img)
        self.speak_dialog('mjau')

```

A more advanced example refreshes a webpage on a timer:

```python
from ovos_bus_client.message import Message
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler, resting_screen_handler

class WebpageHomescreen(OVOSSkill):

    def initialize(self):
        """Perform final setup of Skill."""
        # Disable manual refresh until this Homepage is made active.
        self.is_active = False
        self.disable_intent("refresh-homepage.intent")
        self.settings_change_callback = self.refresh_homescreen

    def get_intro_message(self):
        """Provide instructions on first install."""
        self.speak_dialog("setting-url")
        self.speak_dialog("selecting-homescreen")

    @resting_screen_handler("Webpage Homescreen")
    def handle_request_to_use_homescreen(self, message: Message):
        """Handler for requests from GUI to use this Homescreen."""
        self.is_active = True
        self.display_homescreen()
        self.refresh_homescreen(message)
        self.enable_intent("refresh-homepage.intent")

    def display_homescreen(self):
        """Display the selected webpage as the Homescreen."""
        default_url = "https://openvoiceos.github.io/status"
        url = self.settings.get("homepage_url", default_url)
        self.gui.show_url(url)

    @intent_handler("refresh-homepage.intent")
    def refresh_homescreen(self, message: Message = None):
        # default None: settings_change_callback invokes this with no arguments
        """Update refresh rate of homescreen and refresh screen.

        Defaults to 600 seconds / 10 minutes.
        """
        self.cancel_scheduled_event("refresh-webpage-homescreen")
        if self.is_active:
            self.schedule_repeating_event(
                self.display_homescreen,
                0,
                self.settings.get("refresh_frequency", 600),
                name="refresh-webpage-homescreen",
            )

    def shutdown(self):
        """Actions to perform when Skill is shutting down."""
        self.is_active = False
        self.cancel_all_repeating_events()

```

**Source:** [ovos-gui](https://github.com/OpenVoiceOS/ovos-gui) ·
[ovos-legacy-mycroft-gui-plugin](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin) ·
[ovos-shell](https://github.com/OpenVoiceOS/ovos-shell) ·
[ovos-skill-homescreen](https://github.com/OpenVoiceOS/ovos-skill-homescreen) (the default
homescreen skill. The repository is [archived](deprecated-repos.md)) ·
[OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md)

---
**Read next:** [GUI Adapters](gui-adapters.md)
**Related:** [Qt5 GUI](qt5-gui.md) · [OVOS Shell](ovos-shell.md) · [GUI Support (legacy, skills)](skill-gui.md) · [Bus Events](bus-events.md)
