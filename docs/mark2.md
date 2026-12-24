# Mycroft Mark 2 Hardware

<!-- agent-hint
covers: how ovos-installer and raspOVOS set up the Mark 2 and its SJ201 audio board
source: OpenVoiceOS/ovos-installer:ansible/roles/ovos_hardware_mark2/tasks/driver.yml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_config/templates/mycroft.conf.j2, OpenVoiceOS/ovos-installer:utils/common.sh, OpenVoiceOS/mycroft-sj201-dkms:driver/install.sh, OpenVoiceOS/raspOVOS:overlays/base_ovos/usr/libexec/ovos-i2csound
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: i2c-sound.md
-->

!!! tip "Looking for a device to buy or flash?"
    Don't start here. The Mark 2 is discontinued, best-effort legacy hardware with rough edges.
    See [raspOVOS](install-raspovos.md) for the turnkey image that's the closest thing to a
    ready-to-buy-and-flash OVOS device.

!!! abstract "In a nutshell"
    The **Mark 2** is Mycroft's second smart-speaker: a Raspberry Pi 4 with a touchscreen and a
    custom audio board (the **SJ201** HAT). Unlike the faceplate-only [Mark 1](mark1.md), it runs
    the *complete* OVOS software stack plus a graphical shell. Getting its hardware working takes
    a custom kernel driver, a firmware (EEPROM) update, and board-specific tweaks. This makes the
    Mark 2 a **best-effort, not-actively-maintained legacy platform**, even more so than the
    [Mark 1](mark1.md). There are also **two slightly different boards** (an early "dev kit" and
    the retail unit) that need slightly different setup. The sections below cover the OVOS way to set
    it up (via the [ovos-installer](ovos-installer.md)), the kernel driver involved, and the one
    thing you must **not** do: mix in Neon packages (see the warning below). The installer sets up
    audio, fan control, the touchscreen, the hardware buttons and the LED ring on both boards.
    New to the terms here? See the [Glossary](glossary.md).

The **Mycroft Mark 2** is built around a **Raspberry Pi 4** carrying the **SJ201** HAT. This is an
audio board with a far-field microphone array (an XMOS VocalFusion DSP), a TAS5806 speaker
amplifier, an LED ring, a fan, and hardware buttons, behind a rectangular IPS touchscreen.

!!! note "Hardware support was left in rough shape"
    Mycroft's hardware bring-up for the Mark 2 was incomplete and poorly documented. Making the
    SJ201 work needs a **custom out-of-tree kernel driver**, **device-tree overlays** and a
    **bootloader/EEPROM firmware update**. The kernel driver also initializes the amplifier. None
    of this is standard Raspberry Pi practice. OVOS has reconstructed a working path, but expect
    rough edges and treat everything below as best-effort.

---

## Two boards: dev kit vs retail Mark II

There are **two SJ201 revisions**, and they need slightly different setup:

| | **Dev kit** (early backers) | **Retail Mark II** |
|---|---|---|
| SJ201 board | revision 6 | revision 10 |
| Tell-tale | exposes an `attiny1614` micro-controller on the i2c bus | no `attiny1614` |
| Fan control | the [SJ201 kernel driver](#the-sj201-kernel-driver-mycroft-sj201-dkms) sets the fan speed from the CPU temperature, so no plugin is necessary | PWM fan handled by a device-tree overlay |
| LED ring | SJ201 kernel driver (see the LED note below) | the same |

Do not install
[`ovos-PHAL-plugin-mk2-v6-fan-control`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk2-v6-fan-control)
(PyPI name `ovos-PHAL-plugin-mk2-fan-control`) on a dev kit. The plugin is archived, and the
installer removes it.

The [ovos-installer](ovos-installer.md) tells them apart automatically by probing the i2c bus: a
Raspberry Pi 4 with the `tas5806` amplifier present is treated as the "Mark 2 family", and if an
`attiny1614` is *also* present it is treated as the **dev kit**.

In an interactive install, the installer asks you to confirm the board, unless it has a saved
choice. In an unattended install with a
[scenario file](ovos-installer.md#non-interactive-scenario-install), set `hardware: mark2` or
`hardware: devkit`. Without this key and without a saved choice, the installer does not do the
Mark 2 setup.

---

## Support status — best-effort legacy

When Mycroft AI shut down, **Neon AI** officially took over the Mark 2: they continued selling
the devices and publish their own Mark 2 software (see [Neon's hardware
packages](#neon-mark-2-packages-official-but-separate) below). OVOS still runs on the Mark 2 but
treats it as a **best-effort, not actively maintained legacy platform**.

!!! danger "Do not install Neon packages on an OVOS system (and vice-versa)"
    Neon is **downstream of OVOS** and runs on a **completely different release cycle**. Neon
    packages **pin older versions of OVOS packages**. If you install Neon's Mark 2 packages on
    top of an OVOS install, `pip` will happily **downgrade your OVOS packages** to satisfy those
    pins, leaving you in a broken, half-downgraded, non-functional state that is very hard to
    untangle.

    Pick **one** stack and stay on it. The OVOS path is the [ovos-installer](ovos-installer.md),
    which pulls in **no** Neon packages. If you want Neon's Mark 2 software instead, use their
    image/packages on their own and don't mix OVOS packages into it.

---

## How OVOS runs on the Mark 2

Unlike the [Mark 1](mark1.md), the Mark 2 has a real display, so it runs the **graphical**
OVOS experience:

- The standard [core services](architecture-overview.md) run exactly as on any other device.
  There is no Mark 2 fork of `ovos-core`.
- The screen is driven by the [GUI service](gui-service.md) feeding the
  **[`ovos-shell`](ovos-shell.md)** Qt5/[Kirigami](qt5-gui.md) application. With the GUI on,
  the [ovos-installer](ovos-installer.md) builds `ovos-shell` on a Mark 2.

    !!! warning "Alpha channel only"
        With `ovos-gui` 1.6.0a1 or later, this screen uses the [adapter](gui-adapters.md)
        `ovos-legacy-mycroft-gui-plugin`. The installer does not install this adapter. See
        [A Mark 2 on the alpha channel](gui-status.md#a-mark-2-on-the-alpha-channel).

- The microphone is read through the
  [**`ovos-microphone-plugin-sounddevice`**](https://github.com/OpenVoiceOS/ovos-microphone-plugin-sounddevice)
  [microphone plugin](mic-plugins.md), *not* an ALSA/i2c helper. On the retail Mark II, the
  installer also sets its block size and latency for the SJ201.

---

## What the ovos-installer does for the Mark 2

When the [ovos-installer](ovos-installer.md) detects Mark 2 hardware it applies a dedicated
`ovos_hardware_mark2` role.

On a Mark 2, the installer requires **Debian Trixie (13)** and stops on any other release. It
sets the [release channel](release-channels.md) to `alpha`. Use the installer's **`virtualenv`**
method: the container method is not supported there. The installer does these steps. The
`ovos_config` role does step 6, and the `ovos_hardware_mark2` role does the others:

1. **Installs the SJ201 kernel driver.** It installs the kernel headers, DKMS and the device tree
   compiler. It downloads the XVF3510 firmware to `/lib/firmware/sj201` and enables the UART.
   It builds the modules and overlays of
   [`mycroft-sj201-dkms`](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) at a pinned commit.
   DKMS builds the modules again after a kernel update. A newer kernel without headers gets no
   driver: boot that kernel, then run the installer again. On an existing install, the installer
   removes `VocalFusionDriver` and `sj201.service` after it installs this driver. On the retail
   Mark II, it adds the PWM fan overlay from
   [`VocalFusionDriver`](https://github.com/OpenVoiceOS/VocalFusionDriver).
2. **Updates the bootloader firmware.** It sets the Raspberry Pi EEPROM release channel and runs
   an EEPROM update (a reboot may be required).
3. **Needs no init service for the board.** The kernel driver boots the XVF3510. It drives the
   TAS5806 amplifier, the buttons and the LED ring, and on the dev kit the fan. The installer adds
   the OVOS user to the `gpio` group, which can write to the LED files.
4. **Sets up the touchscreen.** It adds the `rpi-backlight` overlay and switches the display
   driver overlay (`vc4-kms-v3d` → `vc4-fkms-v3d`) for the Mark 2 panel.
5. **Configures audio routing** via a Mark 2 WirePlumber/PipeWire profile.
6. **Writes a tuned [`mycroft.conf`](config.md)**: the `sounddevice` microphone plugin, the
   [legacy OCP audio](ocp-audio-plugin.md) playback path and the button key map (below). On the
   retail Mark II, it also sets the microphone block size and latency. With Raspberry Pi tuning
   on, the retail Mark II also gets its own wake word settings.
7. **Changes system behavior.** On the retail Mark II, it sets `dtparam=audio=off`, which turns
   off the on-board audio of the Raspberry Pi. With the GUI on, it installs a boot splash and
   `ovos-gui-watchdog.service`. By default, the watchdog restarts
   [`ovos-shell`](https://github.com/OpenVoiceOS/ovos-shell) when the shell holds more RAM and
   swap than 30% of the RAM.

[`ovos-PHAL-plugin-hotkeys`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-hotkeys) reads the
buttons. The installer maps them in the `PHAL` section of `mycroft.conf`:

| Key code | Bus message |
|---|---|
| 582 | `mycroft.mic.listen` |
| 248 | `mycroft.mic.mute` on press, `mycroft.mic.unmute` on release |
| 115 | `mycroft.volume.increase` |
| 114 | `mycroft.volume.decrease` |

!!! warning "Alpha channel only"
    The kernel driver reports the mute slide switch as switch code 14, not as key 248.
    `ovos-PHAL-plugin-hotkeys` 0.2.0a1 and later apply the key 248 messages to that switch too.

!!! warning "`ovos-i2csound` is *not* used by the installer"
    A common misconception: the [ovos-installer](ovos-installer.md) does **not** use
    [`ovos-i2csound`](https://github.com/OpenVoiceOS/ovos-i2csound) or any other
    [raspOVOS](i2c-sound.md) helper script. `ovos-i2csound` belongs to the raspOVOS image. The
    installer's Mark 2 audio comes from the
    [`mycroft-sj201-dkms`](#the-sj201-kernel-driver-mycroft-sj201-dkms) kernel driver.

!!! info "LED ring"
    The [`mycroft-sj201-dkms`](#the-sj201-kernel-driver-mycroft-sj201-dkms) kernel driver drives
    the 12-LED ring on the dev kit and on the retail Mark II.

    !!! warning "Alpha channel only"
        The installer also installs the `ovos-phal-plugin-sj201-leds` [PHAL](phal.md) plugin. It
        shows the OVOS state on the ring: listening, thinking, speaking, muted and a volume meter.

    The kernel driver owns the ring, so do not install a second LED plugin, such as Neon's
    [`neon-phal-plugin-linear_led`](https://github.com/NeonGeckoCom/neon-phal-plugin-linear_led).

---

## The SJ201 kernel driver: `mycroft-sj201-dkms`

[`OpenVoiceOS/mycroft-sj201-dkms`](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) is the DKMS
kernel driver for the whole SJ201 board. It boots the XVF3510 microphone processor. It drives the
TAS5806 amplifier, the buttons, the 12-LED ring and, on the dev kit, the fan. The retail Mark II
uses the `sj201-rev10` and `sj201-leds` overlays. The dev kit uses the `sj201-rev6` overlay. The
[ovos-installer](ovos-installer.md) installs this driver on every Mark 2 setup.

!!! warning "Alpha channel only"
    The same repository has the `ovos-phal-plugin-sj201-leds` plugin.

## The OVOS kernel driver: `VocalFusionDriver`

[`OpenVoiceOS/VocalFusionDriver`](https://github.com/OpenVoiceOS/VocalFusionDriver) is a separate
out-of-tree Linux **kernel driver and device-tree overlays** for the SJ201 HAT. The installer does
not build it. The installer takes only the PWM fan overlay for the retail Mark II from it. Do not
load `VocalFusionDriver` together with `mycroft-sj201-dkms`: two drivers for the XVF3510 make the
audio fail.

`VocalFusionDriver` builds a
`vocalfusion-soundcard.ko` module that wires up the SJ201's **XMOS VocalFusion** DSP microphone
over I2S (configuring the master clock on a GPIO, plus reset/power lines), and ships the
device-tree overlays for the soundcard, the hardware **buttons**, and the **PWM fan**, with
both standard and Raspberry Pi 5 variants. The overlays are shared across SJ-201 **Rev6 and
Rev10** (the `rev10` in the PWM-fan overlay filename is just a name. That overlay also targets
Rev6&10). So there is no rev-specific driver code. The module does not initialize the TAS5806
**amplifier**.

It is community-maintained, adapted from earlier community XMOS-loader code.

---

## The raspOVOS image path

[`ovos-installer`](ovos-installer.md) is one way to get OVOS onto a device. The other is
**[raspOVOS](install-raspovos.md)**, a ready-made Raspberry Pi OS image
([`OpenVoiceOS/raspOVOS`](https://github.com/OpenVoiceOS/raspOVOS)) with OVOS layered on top.

The two paths set the SJ201 up **differently**. The installer installs the
[`mycroft-sj201-dkms`](#the-sj201-kernel-driver-mycroft-sj201-dkms) kernel driver (above). The
raspOVOS image runs `ovos-i2csound`, which detects the SJ201 board. The image build does not
install the SJ201 overlay files, the XVF3510 flash tool or the amplifier init tool that the script
needs. So the image does not set up Mark 2 audio
([raspOVOS#3](https://github.com/OpenVoiceOS/raspOVOS/issues/3)). Use the
[ovos-installer](ovos-installer.md) for a Mark 2. See
**[i2c Sound & Audio Setup](i2c-sound.md)** for the raspOVOS tools.

!!! note "`ovos-i2csound` belongs to the raspOVOS image, not the installer"
    `ovos-i2csound` is **not** invoked by the ansible [ovos-installer](ovos-installer.md), which
    uses the [`mycroft-sj201-dkms`](#the-sj201-kernel-driver-mycroft-sj201-dkms) kernel driver for
    the Mark 2 instead. Don't expect `ovos-i2csound` on an installer-provisioned system.

---

## Neon Mark 2 packages (official, but separate)

Because Neon AI is the platform's official maintainer, they publish their own Mark 2 hardware
packages. These are **Neon-maintained and downstream of OVOS**. They are useful to know about,
but see the [downgrade warning](#support-status-best-effort-legacy) before installing any of
them on an OVOS system.

| Neon package | Purpose |
|---|---|
| `sj201-interface` ([repo](https://github.com/NeonGeckoCom/sj201-interface)) | Python library + `sj201` CLI for the board itself — detect revision (`get-revision` → 6 or 10), reset the LED ring, set fan speed, init the TI/TAS5806 amplifier, patch `config.txt`. Derived from Mycroft's `mark-ii-hardware-testing`. |
| `neon-phal-plugin-linear_led` ([repo](https://github.com/NeonGeckoCom/neon-phal-plugin-linear_led)) | PHAL plugin driving the LED ring (listening/sleeping/muted/error animations). |
| `neon-phal-plugin-fan` ([repo](https://github.com/NeonGeckoCom/neon-phal-plugin-fan)) | CPU-temperature-based fan control. |
| `neon-phal-plugin-switches` ([repo](https://github.com/NeonGeckoCom/neon-phal-plugin-switches)) | Reads the SJ201 hardware buttons (volume up/down, action, mute). |

---

## Buildroot: where OVOS originated

[`OpenVoiceOS/ovos-buildroot`](https://github.com/OpenVoiceOS/ovos-buildroot) is the original
**Buildroot-based** embedded Linux distribution that first brought `ovos-core` to devices like
the Raspberry Pi and the Mark 2. It is the project where OpenVoiceOS itself began (drawing on
Mycroft AI, HassOS and SkiffOS). It builds the SJ201 audio stack from its own Buildroot packages
for the VocalFusion/XVF3510 driver, baked into the image at build time.

It is a **legacy / dormant** project: it is not formally archived, but it has no
releases and little activity. A fresh install uses the
[ovos-installer](ovos-installer.md) or the [raspOVOS](#the-raspovos-image-path)
images instead. It is the ancestor of the Mark 2 audio packaging.

---

---

*Source code: [OpenVoiceOS/ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) (`ovos_hardware_mark2` role), [OpenVoiceOS/mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) and [OpenVoiceOS/VocalFusionDriver](https://github.com/OpenVoiceOS/VocalFusionDriver) (retail fan overlay).*

---
**Read next:** [Contributing](contributing.md)
**Related:** [Mark 1 Hardware](mark1.md) · [i2c Sound & Audio Setup](i2c-sound.md) · [PHAL](phal.md) · [OCP Audio Plugin](ocp-audio-plugin.md)
