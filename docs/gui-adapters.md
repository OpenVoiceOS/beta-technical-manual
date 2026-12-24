# GUI Adapter Plugins

<!-- agent-hint
covers: GUI adapter plugins (opm.gui_adapter), the AbstractGUIPlugin handlers and hooks, router dispatch and adapter configuration.
source: OpenVoiceOS/ovos-gui:ovos_gui/namespace.py, OpenVoiceOS/ovos-gui:ovos_gui/page_dispatch.py, OpenVoiceOS/ovos-gui:ovos_gui/service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/gui.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/gui.py, OpenVoiceOS/ovos-gui-api-client:ovos_gui_api_client/__init__.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gui-status.md
-->

!!! abstract "In a nutshell"
    For developers: the prerelease design for how OVOS draws things on a screen, the planned replacement for the deprecated GUI. The idea: instead of OVOS talking to one kind of screen directly, it sends a generic "show this weather card" message. Small plugins called **adapters** translate that into whatever the actual display is (a touchscreen, a web browser, even a terminal). Several adapters can run at once, so the same content shows on multiple screens. No stable release contains it. See the [GUI Protocol](gui-protocol.md) for the legacy screen and the [Glossary](glossary.md) for terms.

!!! warning "Alpha channel only"
    The router, the adapter base class and the adapter loader are in alpha releases only. The
    router runs there, and it loads each installed adapter. For a Qt screen, the adapter is
    [`ovos-legacy-mycroft-gui-plugin`](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin)
    (see [Built-in adapters](#built-in-adapters)).

    A stable install has the [legacy GUI](gui-service.md). There is no generally usable OVOS GUI.
    For the screen of a **Mark 2**, see [Screens on OVOS](gui-status.md).

    | Part | Package | First release |
    |---|---|---|
    | Router | [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) | 1.6.0a1. Use 1.6.1a1 or later: these versions always install a plugin manager that has the loader |
    | `AbstractGUIPlugin` and `OVOSGUIAdapterFactory` | [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) | 3.3.0a1 |
    | Template-based `GUIInterface` for applications | [`ovos-gui-api-client`](https://github.com/OpenVoiceOS/ovos-gui-api-client) | 0.1.0 is the first stable release |
    | Qt adapter | `ovos-legacy-mycroft-gui-plugin` | None |
    | ag-ui adapter | `ovos-gui-plugin-ag-ui` | None, and the source is not public |

!!! note "Formal specification"
    [OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md), an
    [architecture spec](architecture-specs.md), defines the behavior of adapters. It does not
    fix the entry-point group name or the method signatures. The names on this page
    (`opm.gui_adapter`, `AbstractGUIPlugin`, `handle_show_*`) come from `ovos-plugin-manager`.

    The only routing key is **`session_id`**. There is no separate site, room or location key.
    Clients that show the same content share one `session_id`.

In the rework, `ovos-gui` does not render or talk to Qt clients directly, and it runs no
WebSocket server. It is a router that dispatches each display event to every installed **GUI adapter plugin**. Each
adapter translates template events into whatever protocol it needs (Qt WebSocket,
HTTP+SSE, curses, and more). Multiple adapters can run at once, so output can reach several
display types at the same time. With no adapter installed, the service runs and shows nothing.
An adapter that fails to load is logged and skipped.

Each skill has one **namespace**, named after its `skill_id`, with its data and its pages. Each
session has a stack of namespaces, and the top one shows. By default, a namespace leaves the
stack 30 seconds after its last page request.

!!! info "Adapters can add their own extra functionality (optional)"
    Beyond rendering the standard display templates, a GUI adapter plugin **may define its own
    extra bus event listeners**. This exposes additional, **optional** capabilities that skills can
    choose to use. Examples include **Mark 1 faceplate control**, **home screens**, and **custom QML**.
    These are opt-in. A skill works without them, but can adopt the extra functionality offered
    by whichever adapter(s) are installed.

    The router gives most `enclosure.eyes.*` and `enclosure.mouth.*` messages of the
    [Mark 1](mark1.md) to `on_status_event`. It does not give `enclosure.mouth.display_image`, the
    message of `mouth_display_png()`. No OVOS faceplate adapter exists.

## Entry point

Adapters are discovered via the `opm.gui_adapter` entry-point group:

```toml
[project.entry-points."opm.gui_adapter"]
"my-adapter" = "my_package:MyGUIPlugin"
```

The class extends `AbstractGUIPlugin` from `ovos_plugin_manager.templates.gui`.

## `AbstractGUIPlugin`

```python
# needs ovos-plugin-manager 3.3.0a1 or later
from ovos_plugin_manager.templates.gui import AbstractGUIPlugin

class MyGUIPlugin(AbstractGUIPlugin):
    def __init__(self, config: dict, bus=None):
        super().__init__(config, bus)
        # start your server / rendering pipeline here
```

### Template handlers

Override any of the following methods to render a template. Each receives `skill_id: str`
(the namespace), `data: dict` (current session data), and `session_id: str` (the routing
id, default `"default"`). All default to no-ops, so partial implementations are valid.
The table shows the main data keys. A key can be absent, so read it with `data.get()`. When a
handler raises an exception, the base class logs it and the page does not show.
[OVOS-GUI-1 §3.4](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md#34-catalogue) has the full
list.

| Method | Template | Key data keys |
|---|---|---|
| `handle_show_loading` | `SYSTEM_loading` | `label` |
| `handle_show_status` | `SYSTEM_status` | `label`, `success` |
| `handle_show_error` | `SYSTEM_error` | `label`, `detail` |
| `handle_show_text` | `SYSTEM_text` | `text`, `title` |
| `handle_show_image` | `SYSTEM_image` | `image`, `title`, `caption`, `fill` |
| `handle_show_animated_image` | `SYSTEM_animated_image` | same as image |
| `handle_show_list` | `SYSTEM_list` | `title`, `items` |
| `handle_show_grid` | `SYSTEM_grid` | `title`, `items` |
| `handle_show_table` | `SYSTEM_table` | `title`, `columns`, `rows` |
| `handle_show_html` | `SYSTEM_html` | `html` |
| `handle_show_url` | `SYSTEM_url` | `url` |
| `handle_show_audio_player` | `SYSTEM_audio_player` | `title`, `artist`, `album`, `image`, `playing`, `position`, `duration` |
| `handle_show_video_player` | `SYSTEM_video_player` | `uri`, `title`, `playing` |
| `handle_show_media_player` | `SYSTEM_media_player` | `ocp_title`, `ocp_artist`, `ocp_album`, `ocp_image`, `ocp_uri`, `ocp_position`, `ocp_duration`, `ocp_playback_state`, `ocp_playlist`, `ocp_search_results`, `ocp_playlist_position`. `show_media_player()` of `ovos-gui-api-client` sends these names. The spec names the same values with the prefix `media_` |
| `handle_show_clock` | `SYSTEM_clock` | none |
| `handle_show_timer` | `SYSTEM_timer` | `end_time`, `label`, `count_up` |
| `handle_show_weather` | `SYSTEM_weather` | `current_temp`, `min_temp`, `max_temp`, `condition`, `icon`, `location` |
| `handle_show_map` | `SYSTEM_map` | `latitude`, `longitude`, `zoom`, `label` |
| `handle_show_confirm` | `SYSTEM_confirm` | `question` |
| `handle_show_select` | `SYSTEM_select` | `prompt`, `items` |
| `handle_show_face` | `SYSTEM_face` | `sleeping` |
| `handle_show_idle` | `SYSTEM_idle` | none |

The base class, from `ovos-plugin-manager` 3.3.0a1, differs from the 22 templates of OVOS-GUI-1 in
two places:

- **`SYSTEM_input` has no handler.** The base class logs `unknown template 'SYSTEM_input'` and
  drops the request. A `handle_show_input` method in your adapter is not called. See
  [Supporting `SYSTEM_input`](#supporting-system_input).
- **`SYSTEM_idle` has a handler, but it is not in the spec.** The spec forbids a resting screen
  that an application supplies (§6.9). Use `on_idle` to show the resting display.

The Qt adapter also has methods for `SYSTEM_ocp_now_playing`, `SYSTEM_ocp_search` and
`SYSTEM_ocp_playlist`. These names are not in the spec or in the base class, so the router
cannot reach the methods. `SYSTEM_media_player` is the media template.

### Lifecycle hooks

```python
def on_namespace_activated(self, skill_id: str, session_id: str = "default") -> None:
    """Called when a namespace moves to the top of the display stack."""

def on_namespace_deactivated(self, skill_id: str, session_id: str = "default") -> None:
    """Called when a namespace is removed from the display stack."""

def on_idle(self, session_id: str = "default") -> None:
    """Called when the display stack of a session becomes empty."""

def on_session_update(self, skill_id: str, data: dict, session_id: str = "default") -> None:
    """Called whenever skill session data changes (e.g. gui['key'] = value)."""

def on_status_event(self, event_name: str, data: dict, session_id: str = "default") -> None:
    """Called for system status events (wakeword, utterance handled, etc.)."""
```

A data change does not call the template handler again. To redraw a page, use
`on_session_update`. The router calls it before the first page request too.

The router calls handlers and hooks one after the other, so a slow one delays all adapters. Do
not wait for a user, a network or a disk in them. Use a thread.

From `ovos-plugin-manager` 3.3.0a1, `on_idle` of the base class takes no `session_id`. The router
reads the signature of your method: it passes the `session_id` when your method accepts one.
Do not pass the `session_id` to `super().on_idle()`.

### Dispatch

A `gui.page.show` request holds a list of page names and the index of the active one. The router
calls one hook for each request. The first name selects the hook, and the hook gets the active
page:

- The first name starts with `SYSTEM_`: `dispatch_template(page, namespace, data, session_id)`.
- Any other first name: `on_legacy_page(namespace, page, data, session_id)`.

The base class maps each template name in
`dispatch_template` to the matching `handle_show_*` method. An adapter overrides only the
`handle_show_*` methods that it needs.

`on_legacy_page` is optional, and the base class does not have it. The router skips an adapter
that does not define it, so a custom `.qml` page shows nothing there.

When a hook also accepts `index` and `page_count`, the router passes the position of the active
page and the number of pages. When a hook does not, the router logs `takes no index or page_count`
once. That line is not an error.

### Supporting `SYSTEM_input`

Override `dispatch_template` and pass all other templates to the base class. The
`show_input_box()` method of a skill sends the older name `SYSTEM_InputBox`, with the prompt in
`title`. This adapter accepts both names:

```python
from ovos_plugin_manager.templates.gui import AbstractGUIPlugin

class InputGUIPlugin(AbstractGUIPlugin):
    def dispatch_template(self, template, skill_id, data, session_id="default"):
        if template in ("SYSTEM_input", "SYSTEM_InputBox"):
            print(data.get("prompt") or data.get("title", ""),
                  data.get("placeholder", ""), flush=True)
        else:
            super().dispatch_template(template, skill_id, data, session_id)
```

The data keys of `SYSTEM_input` are `prompt`, `placeholder` and `secret`. The spec returns the
answer of the user in a `gui.interaction` message
([OVOS-GUI-1 §7.2](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md#72-interaction-events)).

### Connection status

The `gui.status.request` bus message asks if a display is connected. The router
answers `true` when `any_client_connected()` of at least one adapter returns `True`. The method is
optional, and the base class does not have it. Without the method, an adapter counts as not
connected:

```python
def any_client_connected(self) -> bool:
    return len(self._my_connected_clients) > 0
```

## Built-in adapters

No adapter comes inside `ovos-gui`, and neither OVOS adapter is on PyPI.
`ovos-gui-plugin-ag-ui` requires `ovos-plugin-manager<3.0.0`. Thus it cannot be installed beside
`ovos-gui` 1.6.1a1 or later.

| Repo | Entry-point name | Class | Description |
|---|---|---|---|
| [`ovos-legacy-mycroft-gui-plugin`](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin) | `ovos-legacy-mycroft-gui` | `LegacyMycoftGuiPlugin` | Tornado WebSocket to Qt / mycroft-gui clients, also runs `HomescreenManager` |
| `ovos-gui-plugin-ag-ui` | `ovos-gui-plugin-ag-ui` | `AgUiGuiPlugin` | Sends the pages to browser frontends with the ag-ui protocol. The source is not public |

!!! warning "Alpha channel only"
    To use the Qt adapter, install the `dev` branch of its
    [source repository](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin) into the
    environment of `ovos-gui`.

    The `gui` extra of `ovos-gui` names the Qt adapter, which has no PyPI release. Thus
    `pip install -U --pre "ovos-gui[gui]"` installs `ovos-gui` 1.5.4a1, which has no router. Install
    `ovos-gui` without the extra.

The known limits of the Qt adapter are:

| Limit | Effect |
|---|---|
| It sends page addresses such as `SYSTEM:Text.qml`. The default branches of `mycroft-gui-qt5`, `mycroft-gui-qt6` and `ovos-shell` have no code for them | These clients cannot find the page |
| Its default branch, `master`, requires `ovos-plugin-manager<3.0.0` | That branch cannot be installed beside `ovos-gui` 1.6.1a1 or later |
| It has no `any_client_connected` method ([issue 11](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/issues/11)) | `gui.status.request` answers `false` with a client connected |
| It does not send `mycroft.session.delete` | A key that a skill removes with `null` stays on the client while the namespace stays on the stack |

The Qt adapter keeps one display stack for all its clients. A
[satellite](https://jarbashivemind.github.io/HiveMind-community-docs/) that shows skill pages
runs its own `ovos-gui`.

!!! note "The Qt adapter calls the routing key `site_id`"
    The methods of `ovos-legacy-mycroft-gui-plugin` take `site_id` where the base class takes
    `session_id`. The router passes the value by position, so the adapter gets the `session_id`.
    A Qt client selects its session with the `site_id` field of its `mycroft.gui.connected`
    message. The default is `"default"`. The adapter does not use that value as the session of
    the bus messages that it makes from client events, so `ovos-gui` applies them to the default
    session.

!!! note "`pyhtmx-gui-client` is a client, not an adapter"
    The [`pyhtmx-gui-client`](https://github.com/OpenVoiceOS/pyhtmx-gui-client) repo (not on PyPI, console script `pyhtmx-gui`)
    is **not** a GUI adapter plugin. It ships no `AbstractGUIPlugin` subclass and no
    `opm.gui_adapter` entry point. It is a standalone FastAPI/uvicorn GUI *client* whose
    `GUIClient` connects as a WebSocket client to the legacy `ovos-gui` protocol
    (`ws://localhost:18181/gui`, config keys `ovos-server-url` / `client-id`), similar to a
    mycroft-gui Qt client. It belongs to the legacy websocket-client path, not the adapter
    architecture described here.

## Writing a custom adapter

This adapter prints text and weather to the terminal of the GUI service. Put it in
`my_package/__init__.py`:

```python
from ovos_plugin_manager.templates.gui import AbstractGUIPlugin

class TerminalGUIPlugin(AbstractGUIPlugin):
    """Render OVOS GUI templates in the terminal."""

    def handle_show_text(self, skill_id, data, session_id="default"):
        print(data.get("title", ""), flush=True)
        print(data.get("text", ""), flush=True)

    def handle_show_weather(self, skill_id, data, session_id="default"):
        print(data.get("location", ""), data.get("current_temp", "?"),
              data.get("condition", ""), flush=True)

    def on_idle(self, session_id="default"):
        print("idle:", session_id, flush=True)
```

Register it in `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "my-terminal-gui"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.gui_adapter"]
"my-terminal-gui" = "my_package:TerminalGUIPlugin"

[tool.setuptools]
packages = ["my_package"]
```

### Running the adapter

The router that loads the adapter is in the alpha releases of `ovos-gui`.

!!! warning "Alpha channel only"
    Use a separate virtual environment. `ovos-gui` 1.6.x has no display server: on a device with
    a Qt screen, the screen needs the adapter `ovos-legacy-mycroft-gui-plugin` in the same
    environment (see [Built-in adapters](#built-in-adapters)).

    1. Install the alpha packages and your adapter:

        ```bash
        pip install -U --pre ovos-gui ovos-messagebus ovos-gui-api-client
        pip install -U --pre .
        ```

    2. Start the messagebus. Keep it running:

        ```bash
        ovos-messagebus
        ```

    3. In a second terminal, start the GUI service:

        ```bash
        ovos-gui-service
        ```

        The log must show `Loaded GUI adapter plugin: my-terminal-gui`. It also shows
        `GUI websocket started!`, but the service runs no WebSocket server.

    4. In a third terminal, save this script as `show.py` and run it with `python show.py`:

        ```python
        import time

        from ovos_bus_client import MessageBusClient
        from ovos_gui_api_client import GUIInterface

        bus = MessageBusClient()
        bus.run_in_thread()
        bus.connected_event.wait()

        gui = GUIInterface("my-test.skill", bus=bus)
        gui.show_text("Hello from OVOS", title="Greeting")
        time.sleep(2)
        gui.show_weather(current_temp=18, min_temp=12, max_temp=20,
                         condition="clear", location="Porto")
        time.sleep(2)
        gui.release()
        time.sleep(1)
        bus.close()
        ```

    The terminal of the GUI service prints these lines between its log lines:

    ```text
    Greeting
    Hello from OVOS
    Porto 18 clear
    idle: default
    ```

    After you change the adapter, install it again and restart the GUI service.

## Configuration

Each adapter gets the section `gui.adapters.<entry-point-name>` of [`mycroft.conf`](config.md) as
its `config` dict. Without that section, `config` is an empty dict. There is no key that enables
an adapter: the router loads every installed one.

This section gives the adapter of the example above a `config` of `{"colour": "green"}`:

```json
{
  "gui": {
    "adapters": {
      "my-terminal-gui": {
        "colour": "green"
      }
    }
  }
}
```

The Qt adapter reads its address from the top-level [`gui_websocket`](gui-service.md#configuration)
section, not from `gui.adapters`. The default is port `18181` and route `/gui`. The default host
comes from `ovos-config`: `127.0.0.1` from 2.3.8a2, and `0.0.0.0` in the stable 2.1.1. The
adapter ignores `ssl`. A client that does not report its Qt version counts as Qt 5. To change
that, set `default_qt_version` in the `gui` section and in `gui.adapters.ovos-legacy-mycroft-gui`.

## Multi-modal rendering

With two adapters installed (for example Qt and the terminal adapter above), every display event is dispatched
to both. The `gui` object here is the `GUIInterface` of `ovos-gui-api-client`:

```text
gui.show_weather(…)
       ↓
ovos-gui router, fanned out to every installed opm.gui_adapter plugin
       ├──→ LegacyMycoftGuiPlugin.handle_show_weather(…)   → Qt client
       └──→ TerminalGUIPlugin.handle_show_weather(…)       → terminal
```

Each adapter gets the event, one after the other. When a display hook of one adapter raises an
exception, the router or the base class logs it. The other adapters still get the event.

---
**Read next:** [Agents Overview](agents-overview.md)
**Related:** [GUI Protocol](gui-protocol.md) · [Home Screen](homescreen.md) · [Plugin Manager](plugin-manager.md) · [Screens on OVOS](gui-status.md) · [Skill GUI Support](skill-gui.md)
