# Mycroft Mark 1 Hardware
<!-- agent-hint
covers: How skills and tools control the Mark 1 faceplate: EnclosureAPI, ovos-mark1-utils, the enclosure bus topics and the control panel page.
source: OpenVoiceOS/ovos-mark1-utils:ovos_mark1/__init__.py, OpenVoiceOS/ovos-mark1-utils:ovos_mark1/eyes/__init__.py, OpenVoiceOS/ovos-mark1-utils:ovos_mark1/faceplate/__init__.py, OpenVoiceOS/ovos-gui-api-client:ovos_gui_api_client/enclosure.py, OpenVoiceOS/ovos-PHAL-plugin-mk1:ovos_PHAL_plugin_mk1/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/phal.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-control-panel:docs/mark1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: phal.md
-->

!!! abstract "In a nutshell"
    The **Mark 1** was the original Mycroft smart speaker, recognizable by its little face: a grid of LEDs that forms a scrolling "mouth" and two colored "eyes". This developer page explains how OVOS lets skills control that faceplate: showing text or images on the mouth, and changing the eyes' color, blinking, and animations. It covers both a simple high-level interface and a lower-level library for fine-grained, pixel-by-pixel effects. See the [Glossary](glossary.md) for unfamiliar terms.

The **Mycroft Mark 1** was the first official hardware for Mycroft AI. It features a distinctive faceplate with a 32x8 LED "mouth" and two RGB LED "eyes". OpenVoiceOS supports the Mark 1 hardware with both a high-level `EnclosureAPI` for common tasks and a low-level `ovos-mark1-utils` library for fine-grained control.

---

## Enclosure API

The `EnclosureAPI` is an abstraction over the "body" of the device. It provides a standard way for skills to interact with hardware features like displays and LEDs without needing to know the low-level details of the hardware transport.

```python
from ovos_gui_api_client import EnclosureAPI

api = EnclosureAPI(bus)

```

`EnclosureAPI` is part of [ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client)
(`pip install ovos-gui-api-client`).
In a standard [`OVOSSkill`](ovos-skill.md), the `EnclosureAPI` is available as `self.enclosure`.

The API sends messagebus messages, and a plugin on the device must receive them. For the
Mark 1, that is the [PHAL](phal.md) plugin
[ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1). Without the
plugin, nothing appears on the faceplate.

!!! warning "Alpha channel only"
    The stable release of `ovos-PHAL-plugin-mk1` does not load with `ovos-utils` 0.8.5,
    because it imports the module `ovos_utils.signal`, which that version does not have.
    Install the prerelease of the plugin on the device:

    ```bash
    pip install -U --pre ovos-PHAL-plugin-mk1
    ```

    To change the serial port, set `port` under `PHAL` > `ovos-phal-mk1` in `mycroft.conf`.
    The default is `/dev/ttyAMA0`. To load the plugin on hardware that it does not detect,
    set `enabled` to `true` in the same block.

### Drawing to the Mouth Display

The mouth display is a grid of 32x8 pixels. You can send text, which will scroll if it's too long, or draw custom images.

**Displaying Text:**

```python
self.enclosure.mouth_text('The meaning of life, the universe and everything is 42')

```

**Displaying Images (Code):**
Images are encoded as a string. The first character is the width (`B` is 1 pixel, `C` is 2).
The second character is the height (`I` is 8 pixels). Each next character, `A` to `P`, holds
4 pixels. In an image of 8 rows, these are the top half or the bottom half of one column.
The example below is a blank block, 7 pixels wide and 8 pixels high.

```python
self.enclosure.mouth_display(img_code="HIAAAAAAAAAAAAAA", refresh="false")

```

!!! warning "Pass the clear flag as a string"
    `ovos-PHAL-plugin-mk1` fails with `AttributeError` when the clear flag is a boolean, and
    the default is a boolean. The image does not appear. Pass `"true"` or `"false"`: use
    `refresh` for `mouth_display()`, and `clear` for the `display()` method of grids, icons
    and animations.

**Displaying Images (PNG):**
`mouth_display_png()` sends `enclosure.mouth.display_image`. `ovos-PHAL-plugin-mk1` does not
subscribe to this message, so nothing appears on the faceplate. To draw a picture, use
`mouth_display()` or a `FaceplateGrid`.

---

## Mark 1 Utilities (`ovos-mark1-utils`)

For more advanced control, such as pixel-by-pixel eye manipulation or complex faceplate
animations, use the [ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils)
library (import name `ovos_mark1`, `pip install ovos-mark1-utils`). It interacts with the
faceplate over the [messagebus](bus-service.md) (see the
[enclosure protocol](https://github.com/OpenVoiceOS/ovos-ui-enclosure-protocol/blob/dev/docs/enclosure-protocol.md))
and offers three layers:

- **`Mark1EnclosureAPI`**: the high-level enclosure API (mouth text, mouth animations, eye
  color, system reset). It subclasses the `EnclosureAPI` of `ovos-bus-client` and
  adds no methods. `self.enclosure` in a skill is a plain `EnclosureAPI`, not this class.
  Both send the same `enclosure.*` messages.
- **`Eyes`**: fine-grained eye control (color, brightness, blink, spins).
- **`FaceplateGrid` / `BlackScreen`**: pixel-level drawing on the 32×8 mouth display, plus
  ready-made icons and animations.

```python
from ovos_mark1 import Mark1EnclosureAPI
from ovos_bus_client.util import get_mycroft_bus

bus = get_mycroft_bus()
enclosure = Mark1EnclosureAPI(bus)
enclosure.mouth_text("hello")
enclosure.eyes_color(255, 0, 0)   # red eyes
```

### Animating the Eyes

The `ovos_mark1.eyes` module imports `lingua_franca`, but the `ovos-mark1-utils` package
does not install it
([ovos-mark1-utils#20](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/20)).
Install `ovos-lingua-franca` too, or the import fails with `ModuleNotFoundError`:

```bash
pip install ovos-mark1-utils ovos-lingua-franca
```

`Eyes` reads the eye colors from the faceplate when you create it. If nothing answers,
`Eyes()` raises `TimeoutError`.

!!! warning "Alpha channel only"
    The stable release of `ovos-PHAL-plugin-mk1` does not answer the eye color request, so
    `Eyes()` raises `TimeoutError`. Install the prerelease of the plugin on the device:

    ```bash
    pip install -U --pre ovos-PHAL-plugin-mk1
    ```

```python
from lingua_franca.util.colors import Color
from ovos_mark1.eyes import Eyes
from ovos_bus_client.util import get_mycroft_bus

bus = get_mycroft_bus()
eyes = Eyes(bus)
eyes.change_color(Color.from_hex("#0000ff"))  # blue
eyes.on(); eyes.off()                         # raw on / off
```

Give `change_color` a `Color` object. A color name such as `"blue"` raises `AttributeError`
([ovos-mark1-utils#21](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/21)).

`blink()` and the `hue_spin` / `saturation_spin` / `luminance_spin` animations each run an
unconditional `while True:` loop with no return — call them in their own thread (or as a
skill's background task), never inline in a sequential script, since they never hand
control back. The `Eyes` API also exposes `set_hue` and `set_brightness(level)` (level
`1`-`30`, bigger is brighter).

### Faceplate Icons

You can define icons using a simple string grid:

Each icon is 32 columns wide by 8 rows tall. In a `BlackScreen` subclass, a space is a lit
pixel and `X` is unlit when you call `display()` with the default `invert=True`. The art
below lights the music note.

```python
from ovos_mark1.faceplate import BlackScreen


class MusicIcon(BlackScreen):
    str_grid = """
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
XXXXXXXXXXXXXX     XXXXXXXXXXXXX
XXXXXXXXXXXXXX     XXXXXXXXXXXXX
XXXXXXXXXXXXXX XXX XXXXXXXXXXXXX
XXXXXXXXXXXXXX XXX XXXXXXXXXXXXX
XXXXXXXXXXXXX  XX  XXXXXXXXXXXXX
XXXXXXXXXXXX   X   XXXXXXXXXXXXX
XXXXXXXXXXXXX XXX XXXXXXXXXXXXXX
"""


icon = MusicIcon()  # connects to the bus via get_mycroft_bus() if none is passed
icon.display(clear="true")  # push the grid to the Mark 1 faceplate over the bus
```

### Faceplate Animations

The library includes base classes for creating dynamic animations, such as cellular automata or particle systems.

```python
from ovos_mark1.faceplate.cellular_automaton import Rule110
from ovos_bus_client.util import get_mycroft_bus
from time import sleep

bus = get_mycroft_bus()
a = Rule110(bus=bus)

for grid in a:
    grid.display(invert=False, clear="true")
    sleep(0.5)

```

---

*Source code: [OpenVoiceOS/ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils).*

!!! note "Bus topics"
    The faceplate commands use the `enclosure.*` bus topics. `ovos-PHAL-plugin-mk1`
    subscribes to the eye, mouth and system commands, but not to
    `enclosure.mouth.display_image`. See the
    [enclosure protocol](https://github.com/OpenVoiceOS/ovos-ui-enclosure-protocol/blob/dev/docs/enclosure-protocol.md)
    for each topic and its data.

---

## Faceplate page in the control panel

!!! warning "Alpha channel only"
    The [OVOS Control Panel](https://github.com/OpenVoiceOS/ovos-control-panel) and its
    Mark 1 extension are published only as prereleases.

    Where `ovos-PHAL-plugin-mk1` is installed, the panel shows a Mark 1 faceplate page with
    these controls:

    - Eyes: on, off, blink, narrow, spin and reset.
    - Eye color: blue, green, red or white.
    - Eye brightness: dim, medium or bright.
    - Mouth: scroll a text, or reset the display.
    - System: mute, unmute, blink and reset.

    The drawing editors, the animations, the preview in the browser and the firmware update
    are in a panel extension,
    [ovos-control-panel-mark1](https://github.com/andlo/ovos-control-panel-mark1). Install it
    where the control panel runs, then restart the panel. Its page replaces the plain page.

    ```bash
    pip install -U --pre ovos-control-panel-mark1
    ```

---
**Read next:** [Mark 2 Hardware](mark2.md)
**Related:** [i2c Sound & Audio Setup](i2c-sound.md) · [Hardware Integrators](hardware-integrators.md) · [PHAL](phal.md)
