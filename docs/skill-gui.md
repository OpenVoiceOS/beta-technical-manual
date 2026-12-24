# GUI Skills (GUIInterface)

<!-- agent-hint
covers: how a skill uses self.gui, its SYSTEM_* helpers and custom pages, and what the standalone ovos-gui-api-client interface changes.
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-utils:ovos_utils/gui.py, OpenVoiceOS/ovos-gui:ovos_gui/namespace.py, OpenVoiceOS/ovos-gui:ovos_gui/page_dispatch.py, OpenVoiceOS/ovos-gui-api-client:ovos_gui_api_client/__init__.py, OpenVoiceOS/architecture:gui-1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gui-status.md
-->

!!! abstract "In a nutshell"
    When an OVOS device has a screen, a skill can show things on it: text, images, a page of results. A skill author uses a small Python toolkit to push data to the screen and ask for a page to be displayed. It is a developer topic. For the GUI rework, see [GUI Adapters](gui-adapters.md). Voice should stay the main way you interact, while the screen is a bonus. See the [Glossary](glossary.md) for terms.

!!! danger "The OVOS GUI is deprecated — see [Screens on OVOS](gui-status.md) for the full picture"
    The skill GUI API is legacy. OVOS has no generally usable GUI, and no stable release
    contains the replacement. Voice is the primary interface.

??? info "📐 Formal specification"
    The **forward** model a skill targets is **[OVOS-GUI-1 — GUI Display Subsystem](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md)** (a formal [architecture spec](architecture-specs.md)). Under it, `self.gui` declares display intent by naming a template from the **closed `SYSTEM_*` vocabulary** (`SYSTEM_text`, `SYSTEM_image`, `SYSTEM_list`, `SYSTEM_weather`, `SYSTEM_confirm`, …) and pushing flat session-data. Interchangeable **render backends** draw it, routed by `session_id`. Two rules matter for skill authors. A skill **MUST NOT** invent template names or ship its own home/resting screen (the resting display is owned entirely by the backend, §6.9). Image keys carry an `http(s)` URL or `data:` URI, **never a local filesystem path**. The `show_*` helpers below map onto these templates, except `show_input_box()` ([ovos-gui#159](https://github.com/OpenVoiceOS/ovos-gui/issues/159)) and the notification methods. The custom-`.qml` path is legacy and unsupported under OVOS-GUI-1. Where this manual and the spec differ, the spec is the canonical target.

Many OVOS devices have a screen. A skill can drive that screen the same way it
speaks: through a small Python API. You set some values, ask for a page to be
shown, and any connected GUI client (Qt shell, web, terminal, ...) renders it.

**In plain terms:** `self.gui` is a dict-like object. You put data in it
(`self.gui["name"] = "OVOS"`), then call a `show_*` method to display a page.

Under the hood, `self.gui` is a `SkillGUI` instance (a subclass of `GUIInterface`)
created automatically for every `OVOSSkill`. In `ovos-workshop` the base class
lives in `ovos_bus_client.apis.gui.GUIInterface`. The skill wrapper is
`ovos_workshop.skills.ovos.SkillGUI`, namespaced to your `skill_id`.

The source is in [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) (`SkillGUI`)
and [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client) (`GUIInterface`).

!!! note "`self.gui` uses the `ovos-bus-client` interface"
    The standalone [`ovos-gui-api-client`](https://github.com/OpenVoiceOS/ovos-gui-api-client)
    package has its own `GUIInterface`. No published `ovos-workshop` binds `self.gui` to it. In
    `ovos-workshop` 0.0.15 or later, `self.gui` is the
    `ovos_bus_client.apis.gui.GUIInterface`-based `SkillGUI` described above.

    That interface takes a `ui_directories` argument. It is a `dict` that maps a framework name,
    such as `"qt5"`, to a local resource directory. `GUIInterface` copies these directories to
    the GUI cache and uses them to resolve a relative image name. It does not use them to resolve a
    page name: it sends the name as given, without a `.qml` extension.

## Quick start

```python
def handle_hello(self, message):
    self.gui["name"] = "OpenVoiceOS"
    self.gui.show_text("Hello from OVOS!")
```

`self.gui` behaves like a dictionary. When a page of the skill is shown, each changed
value goes to the GUI at once. Before that, the values wait, and the `show_*` call sends them. The keys you set are visible to the page under the
skill's namespace.

!!! tip "You should see"
    A skill does not draw the page. Three parts must run: the skill, the
    [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) service on the same messagebus, and a
    screen client that connects to `ovos-gui`. The legacy screen stack is
    [`ovos-shell`](ovos-shell.md) with [`mycroft-gui-qt5`](qt5-gui.md). With these parts,
    `handle_hello` shows a text page that reads "Hello from OVOS!". If no page shows, make sure
    that `ovos-gui` runs and that the screen client is connected to it.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 or later also needs a GUI adapter plugin. See
    [GUI Adapter Plugins](gui-adapters.md).

---

## Standard page templates

To get a unified look and feel without writing any UI code, `GUIInterface`
provides ready-made `SYSTEM_*` page templates. You call a helper, it sets the
needed values and shows the matching template. Each GUI client renders them
according to its local capabilities.

#### Text

Display simple strings of text. The legacy text page changes the font size to fit the text on the
screen. It does not split the text into pages.

```python
gui.show_text(text, title=None, override_idle=None, override_animations=False)
```

#### Static Image

Display a static image such as a jpeg or png.

```python
gui.show_image(url, caption=None, title=None, fill=None,
               background_color=None, override_idle=None,
               override_animations=False)
```

`fill` accepts `"PreserveAspectFit"`, `"PreserveAspectCrop"`, or `"Stretch"`.
`url` may be a local file path or an `http(s)` URL. Missing local files are
logged and the call returns without showing anything.

!!! warning "Alpha channel only"
    With `ovos-bus-client` 2.11.21a1 or later, `show_image()` and `show_animated_image()`
    encode a local file as a base64 `data:` URI before the message goes on the bus. An
    `http(s)` URL or a `data:` URI passes through unchanged, so the bus carries only the forms
    that the OVOS-GUI-1 spec allows. Earlier versions put the local file path on the bus.

#### Animated Image

Display an animated image such as a gif (same arguments as `show_image`).

```python
gui.show_animated_image(url, caption=None, title=None, fill=None,
                        background_color=None, override_idle=None,
                        override_animations=False)
```

#### HTML Snippet

Display a local HTML snippet. Complex JavaScript may not be supported by all
clients.

```python
gui.show_html(html, resource_url=None, override_idle=None,
              override_animations=False)
```

#### Remote URL

Display a webpage. Only supported by clients with a full browser engine.

```python
gui.show_url(url, override_idle=None, override_animations=False)
```

#### Input Box

Show a fullscreen text-entry UI with confirm/cancel buttons.

!!! warning "The legacy screen stack does not draw this page"
    `ovos-gui` 1.3, `mycroft-gui-qt5` and `ovos-shell` contain no `SYSTEM_InputBox` page. Ask the
    question by voice with `self.get_response()`.

!!! warning "Alpha channel only"
    With `ovos-gui` 1.6.0a1 or later, the base class of the GUI adapters drops this page
    ([ovos-gui#159](https://github.com/OpenVoiceOS/ovos-gui/issues/159)). An adapter can handle
    it: see [Supporting `SYSTEM_input`](gui-adapters.md#supporting-system_input).

```python
gui.show_input_box(title=None, placeholder=None, confirm_text=None,
                   exit_text=None, override_idle=None,
                   override_animations=False)
```

#### Notifications

```python
gui.show_notification(content, duration=10, action=None,
                      noticetype="transient", style="info", callback_data=None)
gui.show_controlled_notification(content, style="info")
gui.remove_controlled_notification()
```

`style` is one of `info`, `warning`, `success`, `error`. `noticetype` is
`transient` (auto-timeout) or `sticky`.

!!! warning "These methods need a legacy handler"
    The three methods emit `ovos.notification.api.*` messages. `ovos-gui` does not handle these
    topics itself. Legacy components provide notification widgets:
    [`ovos-gui-plugin-shell-companion`](https://github.com/OpenVoiceOS/ovos-gui-plugin-shell-companion),
    an extension for `ovos-shell`, and
    [`ovos-PHAL-plugin-notification-widgets`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-notification-widgets).

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 or later does not forward the `ovos.notification.api.*` topics to GUI
    adapter plugins. `ovos-gui` 1.6.0a2 or later forwards `ovos.notification.set` and
    `ovos.notification.clear`.

!!! note "`override_idle`"
    `override_idle=True` keeps your page up indefinitely. An `int` delays the
    return to the idle/home screen for that many seconds. `override_animations=True`
    sends `__animations` in the `gui.page.show` message, but no `ovos-gui` release or GUI
    adapter acts on it.

The shipped `GUIInterface` also carries three animation helpers beyond the templates above:
`show_face(awake=True, ...)` (the classic assistant face), `show_loading_animation(text, ...)`,
and `show_status_animation(text, success, ...)`.

!!! warning "A wider template surface in the standalone package"
    The templates above are what `ovos_bus_client.apis.gui.GUIInterface` ships. The
    standalone **`ovos-gui-api-client`** `GUIInterface` (from
    [ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client), which no released
    `ovos-workshop` binds to `self.gui`) adds more `SYSTEM_*` helpers: `show_list`, `show_grid`,
    `show_table`, `show_weather`, `show_clock`, `show_timer`, `show_map`, `show_media_player`,
    and the two voice-first dialogue helpers `show_confirm(question, ...)` and
    `show_select(items, prompt=None, ...)`.

    Behavior notes for that package:

    - **Methods that are absent.** The standalone `GUIInterface` has no `show_page()`,
      `show_pages()`, `remove_page()`, `remove_pages()`, `show_input_box()`,
      `remove_input_box()`, `show_notification()`, `show_controlled_notification()` or
      `remove_controlled_notification()`. It has no `connected` property and no
      `ui_directories` argument.
    - **Renamed and added methods.** `show_loading()` takes the place of
      `show_loading_animation()`. `show_status()` takes the place of `show_status_animation()`.
      `show_error()` is an additional helper.
    - **`fill` vocabulary is different.** The standalone `FillMode` enum uses `"fit"` / `"crop"` /
      `"stretch"`, not the `"PreserveAspectFit"` / `"PreserveAspectCrop"` / `"Stretch"` values
      of the `ovos_bus_client` `show_image()`.
    - **Dialogue helpers.** These are visual accompaniments to a spoken question. The
      skill must still ask and handle the voice response, and must not block on a GUI
      event. A display layer can offer a touch answer, but the reply shape is not fixed. The
      package documents `<skill_id>.confirm.response` with `{"confirmed": bool}` and
      `<skill_id>.select.response` with `{"value": ...}`. The OVOS-GUI-1 spec defines the reply
      as a `gui.interaction` message with the event `confirm` or `select`.
    - **Values from the display.** The interface registers a `<skill_id>.set` handler, so the
      display layer can push value changes back into the skill's session data.

---

## Custom pages

Templates cover common cases, but you can also ship your own pages. Put each page in a
framework folder of the skill, for example `gui/qt5/foodplaces.qml`. Request it by name without
the extension:

```python
def handle_food_places(self, message):
    self.gui["foodPlaces"] = results
    self.gui.show_page("foodplaces")   # gui/qt5/foodplaces.qml
```

For pages and for the relative image names of `show_image()` and `show_animated_image()`,
`ovos-workshop` reads only the subfolders of `gui/`, so it does not find a file directly in
`gui/`. Put shared images in `gui/all/`. The icon of `register_homescreen_app()` is an
exception: its path is relative to `gui/`.

When the skill has a legacy `ui/`
folder, `ovos-workshop` reads that folder as `qt5` and ignores `gui/`. `ovos-gui` 1.3 resolves
the name to `foodplaces.qml` for `qt5` and `qt6`.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 or later does not resolve skill page files. It gives the page name to the
    `on_legacy_page` hook of each GUI adapter that has one. An adapter without the hook shows
    nothing for the page.
    [`ovos-legacy-mycroft-gui-plugin`](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin)
    does not have the hook.

For the Qt/QML client, custom pages are `.qml` files. See
[Mycroft-GUI QT5](qt5-gui.md) for the QML component reference, theming, event
handling, and resting faces. Other clients resolve the same logical page name to
their own format.

Useful page-control methods:

```python
gui.show_pages(page_names, index=0, override_idle=None,
               override_animations=False, remove_others=False)
gui.remove_page(page)
gui.remove_pages(page_names)
gui.clear()     # reset values + pages; ovos-gui removes the skill from the display stack
gui.release()   # clear() and also send mycroft.gui.screen.close
```

Other members:

- `gui.connected`: `True` when a GUI application runs on a device with a screen, or when
  `ovos-gui` reports a connected client.
- `gui.send_event(event_name, params=None)`: send an event to the page.
- `gui.set_on_gui_changed(callback)`: run `callback` when the GUI changes a value.
- `gui.remove_input_box()`: remove the input box page. When the skill has no other page, it
  calls `release()`.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 or later has no handler for `gui.page.delete`, `gui.page.delete.all` or
    `gui.event.send`. Thus `remove_page()`, `remove_pages()`, `remove_all_pages()` and
    `send_event()` have no effect on the screen, and `remove_input_box()` has an effect only when
    it calls `release()`. To remove the content of a skill, use `gui.clear()` or `gui.release()`.

With `"gui": {"disable_gui": true}` in [`mycroft.conf`](config.md), the page methods, value
updates and `send_event()` send nothing. The notification methods and `release()` still send
their messages.

---

## Usage in Skills

`self.gui` provides a `GUIInterface` under the `self.skill_id` namespace, so two
skills setting `self.gui["name"]` never collide.

```python
def handle_hello(self, message):
    self.gui["name"] = "OpenVoiceOS"
    self.gui.show_text("Hello from OVOS!")
```

To react to clicks/events coming back from the page, register a bus handler:

```python
def initialize(self):
    self.gui.register_handler("skill.foo.event", self.handle_foo_event)

def handle_foo_event(self, message):
    self.speak(message.data["string"])
```

`register_handler` adds the prefix `<skill_id>.` to the name, so this handler listens on
`<skill_id>.skill.foo.event`. A page of the skill that calls
`triggerGuiEvent("skill.foo.event", {...})` reaches it.

For idle and home screens see [Home Screen](homescreen.md). For media playback see
[ovos-media](ovos-media.md). Under OVOS-GUI-1, the media subsystem drives the
`SYSTEM_media_player` template, and an ordinary skill must not send it.

---
**Read next:** [Runtime Requirements in OVOS](skill-runtime-requirements.md)
**Related:** [Resource Files](resource-files.md) · [Screens on OVOS](gui-status.md) · [GUI Service (ovos-gui)](gui-service.md) · [GUI Adapter Plugins](gui-adapters.md)
