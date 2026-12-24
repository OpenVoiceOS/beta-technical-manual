# OVOS Shell
<!-- agent-hint
covers: The ovos-shell Qt5 application: layout, QML components, bus messages, OvosTheme settings, color schemes, companion plugins and build.
source: OpenVoiceOS/ovos-shell:application/qml/main.qml, OpenVoiceOS/ovos-shell:application/qml/panel/SlidingPanel.qml, OpenVoiceOS/ovos-shell:lib/configuration.cpp, OpenVoiceOS/ovos-shell:theme/ovostheme.cpp, OpenVoiceOS/ovos-shell:CMakeLists.txt, OpenVoiceOS/mycroft-gui-qt5:import/mycroftcontroller.cpp, OpenVoiceOS/mycroft-gui-qt5:import/abstractskillview.cpp, OpenVoiceOS/ovos-gui:ovos_gui/service.py, OpenVoiceOS/ovos-gui-plugin-shell-companion:ovos_gui_plugin_shell_companion/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gui-status.md
-->

!!! abstract "In a nutshell"
    `ovos-shell` is the old on-screen interface for OVOS. It is the full-screen app that draws the assistant's face, status, settings panel, and skill screens on devices with a display (like the Mark 2). It is the *legacy* GUI: deprecated, effectively broken, and replaced by a ground-up rework in development. Use this reference to maintain existing Mark 2 devices. See the [Glossary](glossary.md) for unfamiliar terms.

!!! danger "Maturity: Deprecated ⚠️ ⬤◯◯◯◯ — see [Screens on OVOS](gui-status.md) for the full picture"
    This component's repository is archived and unmaintained. See the
    [Maturity Scale](maturity.md) and the notes below for what replaces it.
    `ovos-shell` is part of the legacy stack. There is no generally usable OVOS GUI,
    and a replacement is in development.

[ovos-shell](https://github.com/OpenVoiceOS/ovos-shell) is the **legacy Qt5/[Kirigami](qt5-gui.md)
shell application** for OVOS on embedded and desktop devices (Mark 2, Raspberry Pi with
touchscreen, laptop). It wraps the [`mycroft-gui-qt5`](https://github.com/OpenVoiceOS/mycroft-gui-qt5) library (`Mycroft 1.0` [QML](qt5-gui.md) module)
inside a full-screen, frameless Kirigami application window.

It is distinct from the standalone `mycroft-gui-qt5` developer app. `ovos-shell` provides
the production UI chrome (status indicator, sliding quick-settings panel, notifications,
OSD, splash screen, pairing/OAuth loaders, and shutdown dialog), while it delegates all skill
rendering to `Mycroft.SkillView`. A homescreen skill supplies the idle screen itself
(see [Home Screen](homescreen.md)), not the shell.

> **Voice First.** The visual interface is always secondary to the voice interface.
> All interactions should be completable with voice alone. Touchscreen controls supplement
> but never replace voice.

---

## Architecture

```bash
ovos-shell/
├── application/             ← Main executable (ovos-shell binary)
│   ├── main.cpp             ← QApplication entry point
│   ├── plugins/             ← EnvironmentSummary, ResetOperations
│   ├── qml/                 ← Shell QML
│   │   ├── main.qml             ← Root window (Kirigami.AbstractApplicationWindow)
│   │   ├── panel/               ← Sliding quick-settings panel (+ quicksettings/)
│   │   ├── osd/                 ← On-screen display (volume, etc.)
│   │   ├── StatusIndicator.qml, ListenerAnimation.qml
│   │   ├── SplashScreen.qml, ShutdownOptions.qml, ServiceWatcher.qml
│   │   ├── NotificationsSystem.qml, NotificationPop*.qml
│   │   ├── OAuthLoader.qml, OAuthQrCodeLoader.qml, PairingArea.qml
│   │   └── Keyboard.qml, FactoryResetUI.qml, KdeConnect.qml
├── lib/                     ← OVOSPlugin 1.0 QML module (Configuration, PlacesModel)
├── theme/                   ← OVOS Kirigami theme plugin (KF5 ≥ 5.91)
├── theme-legacy/            ← OVOS Kirigami theme plugin (KF5 < 5.91)
└── schemes/                 ← Colour scheme files

```

### Dependencies

| Dependency | Role |
|---|---|
| `mycroft-gui-qt5` | `Mycroft 1.0` QML module: `SkillView`, `MycroftController`, base delegates and QML components |
| extra-cmake-modules (ECM ≥ 1.6) | Build system |
| Qt5 (≥ 5.12) | Core, Quick, Qml, Network, WebView, Widgets, DBus |
| KF5 Kirigami2 | Application window, theme, layouts |
| KF5 DBusAddons | Linked by the `ovos-shell` executable, which registers no D-Bus service |
| KF5 Config / ConfigWidgets | Settings persistence |
| KF5 I18n, GuiAddons, CoreAddons, IconThemes | Required by CMake (KF5 ≥ 5.50) |
| `QtGraphicalEffects` QML module | Visual effects at run time |
| `QtWebEngine` QML module | OAuth window at run time |
| Qt Virtual Keyboard QML module | On-screen keyboard at run time |
| KDE Connect QML module (`org.kde.kdeconnect`) | Device pairing through KDE Connect |

`ovos-shell` does not bundle skill-page QML itself. The `Mycroft.SkillView` runtime from
`mycroft-gui-qt5` loads each page URL that it receives. `ovos-gui` ships the `SYSTEM_*` pages
and sends their resolved URLs.

---

## Component Responsibilities

### `main.qml`

- Root `Kirigami.AbstractApplicationWindow`: full screen, frameless


- Sends `mycroft.gui_service.is_alive` and `mycroft.skills.is_alive` every 30 seconds, and when
  `Mycroft.MycroftController.status` changes. A splash screen stays up until the GUI service
  answers that it is alive.


- Embeds `Mycroft.SkillView` for skill rendering


- Hosts `StatusIndicator`, `ListenerAnimation`, `SlidingPanel`, notification popups, OSD


- When the skill stack is empty, the shell shows a plain background image. A homescreen skill
  draws the actual idle screen, rendered through `Mycroft.SkillView`:

```qml
Image {
    source: "background.png"
    fillMode: Image.PreserveAspectFit
    anchors.fill: parent
    opacity: !mainView.currentItem && serviceWatcher.guiServiceAlive
}

```

### `Mycroft.SkillView` (from `mycroft-gui-qt5`)

- Displays the active namespace stack


- Loads QML pages from the resolved `url` paths `ovos-gui` sends. It does not look up a page by
  `namespace` and `page` name, so a page whose `url` does not load is not shown.


- Manages namespace transitions and animations

### `SlidingPanel` / `QuickSettings`

- Pull-down panel: swipe down on the screen to open it, and swipe up to close it


- Brightness and volume sliders, and buttons for Homescreen, Wireless, Rotation, Mic Mute,
  Settings, Reboot Services and Shutdown


- **Reboot Services** sends `system.mycroft.service.restart` to restart the OVOS services. The
  **Shutdown** button opens a dialog that can shut down or restart the device.


- Gets device state from the messagebus. It sends `mycroft.volume.get` when it opens, and
  `mycroft.mic.get_status` after you press the mute button. It reads brightness from
  `phal.brightness.control.get.response` and `phal.brightness.control.auto.dim.update`.

### `StatusIndicator` / `ListenerAnimation`

- `StatusIndicator` reacts to `ovos.wifi.setup.started` / `ovos.wifi.setup.completed` /
  `ovos.shell.status.ok` to show pairing/Wi-Fi setup and general status.


- `ListenerAnimation` drives the listening animation, reacting to
  `recognizer_loop:wakeword` (show) and `mycroft.mic.listen` (show). The QML also
  has cases for `recognizer_loop:record_end` (hide) and `mycroft.speech.recognition.unknown`
  (hide). The shell reads these messages directly from the core messagebus.
  `ovos-dinkum-listener` emits `recognizer_loop:record_end`, so the animation hides when the
  microphone closes. `ovos-dinkum-listener` does not emit
  `mycroft.speech.recognition.unknown`.
  [`mycroft-classic-listener`](https://github.com/OpenVoiceOS/mycroft-classic-listener) does.

!!! warning "Alpha channel only"
    The prerelease `ovos-dinkum-listener` emits `ovos.listener.record.ended`.
    [`ovos-bus-client`](bus-namespace-migration.md) also sends the legacy
    `recognizer_loop:record_end`, so the animation hides when the microphone closes. The shell
    does not receive that legacy message when the listener sets `websocket.emit_legacy` or
    `websocket.wire_legacy_twins` to `false`.

---

## Bus messages

| The shell handles | Data keys | Effect |
|---|---|---|
| `ovos.shell.exec.factory.reset` | `script` | runs the reset script |
| `ovos.shell.oauth.start.authentication` | `url`, `needs_credentials`, `skill_id`, `app_id` | opens the OAuth window |
| `ovos.shell.oauth.display.qr.code` | `skill_id`, `app_id`, `qr` | shows a QR code |
| `ovos.display.screenshot.get` | `folderpath` | saves a screenshot and sends `ovos.display.screenshot.get.response` (`result`) |
| `ovos.shell.get.menuLabels.status` | none | sends `ovos.shell.get.menuLabels.status.response` (`enabled`) |
| `ovos.shell.set.menuLabels` | `enabled` | stores the value and sends the same response |
| `mycroft.volume.display` | `percent` | shows the volume on-screen display |
| `ovos.notification.notification_data` | `notification` | stores the notification |
| `ovos.notification.show` | none | shows the stored notification |
| `ovos.notification.controlled.type.show` | `notification` | shows or updates a controlled notification |
| `ovos.notification.controlled.type.remove` | none | removes the controlled notification |

The panel, the dialogs and the notification popups send these messages:

- `mycroft.volume.get`, `mycroft.volume.set`, `mycroft.volume.mute`, `mycroft.volume.unmute`
- `mycroft.mic.mute`, `mycroft.mic.unmute`, `mycroft.mic.get_status`
- `phal.brightness.control.sync`
- `system.display.homescreen`, `mycroft.device.settings`, `ovos.phal.wifi.plugin.user.activated`
- `system.mycroft.service.restart`, `system.shutdown`, `system.reboot`
- `ovos.shell.oauth.authentication.forward`, `ovos.shell.oauth.register.credentials`
- `ovos.notification.api.pop.clear`, `ovos.notification.api.pop.clear.delete`, and the `action`
  message that a notification names

---

## Homescreen (Idle Screen)

The shell does not draw the idle screen itself. When the namespace stack is empty it shows
a plain background image. A skill (default `ovos-skill-homescreen.openvoiceos`, from the
[ovos-skill-homescreen](https://github.com/OpenVoiceOS/ovos-skill-homescreen) repository)
provides the actual homescreen, and its resting-screen page renders through
`Mycroft.SkillView`. Skills register idle screens with `@resting_screen_handler`. See
[Home Screen](homescreen.md) for the configuration and the resting-screen API.

!!! warning "Alpha channel only"
    The GUI rework (specified by the
    [OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md) spec)
    moves homescreen data coordination into a `HomescreenManager` inside
    `ovos-legacy-mycroft-gui-plugin`, which subscribes to datetime, weather, wallpaper,
    notification, app, example, connectivity, and widget sources and re-emits them as
    `homescreen.data.*` / `homescreen.widget.*` bus messages for a client to render.
    `ovos-legacy-mycroft-gui-plugin` has no PyPI release, so `pip install` does not get it,
    with or without `--pre`. No released shell uses it, and the shell itself contains no
    `homescreen/` QML on `master`. The resting-screen skill API (`@resting_screen_handler`,
    `idle_display_skill`) remains the supported mechanism on released OVOS. A Qt6 client
    successor is in development.

---

## Configuration

### Theme / Color (`OvosTheme` KConfig)

The `OVOSPlugin.Configuration` QML singleton reads and writes `~/.config/OvosTheme`
(standard KConfig format).

!!! tip "Start here"
    Most users only ever touch the `[ColorScheme]` group (`primaryColor`, `secondaryColor`,
    `textColor`, and `themeStyle`) either directly in this file or through the theme settings of
    the companion plugin. The `[SelectedScheme]` keys are managed automatically and rarely need
    to be edited by hand.

```ini
[ColorScheme]
primaryColor=#313131
secondaryColor=#F70D1A
textColor=#F1F1F1
themeStyle=dark

[SelectedScheme]
name=default
path=default

```

| Group | Key | Default | Description |
|---|---|---|---|
| `ColorScheme` | `primaryColor` | `#313131` | Primary UI background color |
| `ColorScheme` | `secondaryColor` | `#F70D1A` | Accent color (OVOS red) |
| `ColorScheme` | `textColor` | `#F1F1F1` | Primary text color |
| `ColorScheme` | `themeStyle` | `dark` | Kirigami theme style: `dark` or `light` |
| `SelectedScheme` | `name` | `default` | Display name of the active color scheme |
| `SelectedScheme` | `path` | `default` | Filesystem path to the active scheme's `.json` file |

The quick-settings panel has no color control. You select or create a scheme in the settings
pages of
[`ovos-gui-plugin-shell-companion`](https://github.com/OpenVoiceOS/ovos-gui-plugin-shell-companion),
which the **Settings** button opens. A selected scheme writes its name and file path to
`SelectedScheme`. When QML code sets one color or the theme style through
`OVOSPlugin.Configuration`, `SelectedScheme` is set to `name=custom`, `path=custom`.

With `themeStyle=light`, the shell theme swaps `primaryColor` and `textColor`.
`/etc/xdg/OvosTheme` holds system-wide values.

The shell stores its own settings in `~/.config/OpenVoiceOS/OvosShell.conf`:

| Key | Default | Description |
|---|---|---|
| `rotation` | `NORMAL` | Screen rotation: `NORMAL`, `CW`, `CCW` or `UD` |
| `fakeBrightness` | `1.0` | Brightness from `0` to `1`. A black overlay with the opacity `(1 - fakeBrightness) * 0.85` dims the screen |
| `menuLabels` | `false` | Value that `ovos.shell.set.menuLabels` stores |

### Color Scheme Files

The scheme list holds the `.json` files from all of these directories. A file in one directory
does not replace a file with the same name in another:

1. `/usr/local/share/OVOS/ColorSchemes/*.json`


2. `/usr/share/OVOS/ColorSchemes/*.json`


3. `$XDG_DATA_HOME/OVOS/ColorSchemes/` (typically `~/.local/share/OVOS/ColorSchemes/`)

Minimum required keys:

```json
{
  "name": "My Scheme",
  "primaryColor": "#FF1a1a2e",
  "secondaryColor": "#FFe94560",
  "textColor": "#FFffffff"
}

```

Write colors as `#RRGGBB` or `#AARRGGBB`. The alpha prefix is optional (`FF` is fully opaque).

`updateSchemeList()` reads the three directories and emits `schemeListChanged()`. The scheme page
of the companion plugin calls it on the QML singleton each time the page opens, and then calls
`getSchemeList()`. Thus the next time the page opens, it shows a scheme file that you added while
the shell runs. The connection timer in `main.qml` also calls `updateSchemeList()` when it fires,
and that timer runs only while the messagebus connection is not open. `getSchemeList()` itself
calls `updateSchemeList()` on a second `Configuration` object, not on the QML singleton, so QML
code must call `updateSchemeList()` first to get an added file into the list. The shell does not
watch the directories for added or removed files.

The `Configuration` QML singleton (`OVOSPlugin.Configuration`) is implemented in
`lib/configuration.cpp`. It exposes `primaryColor`, `secondaryColor`, `textColor` and
`themeStyle` to QML as read/write properties.

---

## GUI Screenshots

Display settings panel:

![Animated demo of the ovos-shell display settings panel](https://github.com/OpenVoiceOS/ovos_assets/raw/master/Images/shell_settings.gif)

Color theme editor:

![Animated demo of the ovos-shell color theme editor](https://github.com/OpenVoiceOS/ovos_assets/raw/master/Images/shell_theme.gif)

The GIFs are in the [OpenVoiceOS/ovos_assets](https://github.com/OpenVoiceOS/ovos_assets) repository.

---

## Companion Plugins

To enable full functionality, configure `ovos-gui-plugin-shell-companion` in
`mycroft.conf`. This plugin integrates with [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) to provide:

- Color scheme manager


- Notification widgets


- Configuration provider (settings UI)


- Brightness control (night mode, etc.)

`ovos-gui` versions below 1.6 load this plugin from the `gui.extension` key. On a device that
runs `ovos-shell`, install a version below 1.6:

```bash
pip install "ovos-gui<1.6" ovos-gui-plugin-shell-companion
```

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later do not load GUI extensions and do not read `gui.extension`.
    `ovos-gui` 1.3.4 and `ovos-gui-plugin-shell-companion` 1.0.6 require `ovos-bus-client`
    below 2.0. On an alpha install, the command above can downgrade `ovos-bus-client`.

```json
{
  "gui": {
    "extension": "ovos-gui-plugin-shell-companion"
  }
}

```

`ovos-shell` is tightly coupled to [PHAL](phal.md). The following PHAL plugins
should also be installed for a fully functional shell:

- [`ovos-PHAL-plugin-network-manager`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager)


- [`ovos-PHAL-plugin-alsa`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa)


- [`ovos-PHAL-plugin-system`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system)

!!! note "Some companion repos are archived"
    `ovos-gui-plugin-shell-companion`, `ovos-PHAL-plugin-gui-network-client`, and
    `ovos-PHAL-plugin-wifi-setup` are **archived** repositories. They may still work on an
    existing Mark 2 install, but treat them as unmaintained rather than as an install
    recommendation for new setups.

---

## Building

```bash
mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=/usr
make -j$(nproc)
sudo make install

```

The `Mycroft 1.0` QML module (from `mycroft-gui-qt5`) must be installed before you start
`ovos-shell`.

---

## Qt Version Policy

This repository targets **Qt5** and imports the `Mycroft 1.0` QML module of `mycroft-gui-qt5`
at run time. Do not introduce Qt6-only API into this repository. A
[`mycroft-gui-qt6`](https://github.com/OpenVoiceOS/mycroft-gui-qt6) client is developed as its own
project (see the [GUI Adapter Plugins](gui-adapters.md) rework) rather than as a fork of
`ovos-shell` itself.

---
**Read next:** [Qt5 GUI](qt5-gui.md)
**Related:** [GUI Protocol](gui-protocol.md) · [GUI Service](gui-service.md) · [Home Screen](homescreen.md) · [Mark 2](mark2.md) · [ovos-installer](ovos-installer.md)
