# i2c Sound & Audio Setup
<!-- agent-hint
covers: i2c sound HAT detection, ALSA setup at boot, default soundcard selection and raspOVOS audio helpers
source: OpenVoiceOS/ovos-i2c-detection:ovos_i2c_detection/__init__.py, OpenVoiceOS/ovos-i2csound:ovos-i2csound, OpenVoiceOS/ovos-i2csound:install.sh, OpenVoiceOS/raspovos-audio-setup:ovos-audio-setup, OpenVoiceOS/raspovos-audio-setup:install.sh, OpenVoiceOS/raspovos-audio-setup:soundcard-autoconfigure, OpenVoiceOS/raspOVOS:build_raspOVOS_base_lite.sh, OpenVoiceOS/ovos-tools:.bash_aliases, OpenVoiceOS/ovos-installer:ansible/roles/ovos_hardware_mark2/defaults/main.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: mark2.md
-->

!!! abstract "In a nutshell"
    Many Raspberry Pi voice devices use an add-on **sound board (a "HAT")** for their microphones
    and speaker, such as the [Mark 2](mark2.md)'s SJ201 or a Respeaker. Before OVOS can hear or
    speak, that board has to be **detected**, given the **right driver**, and wired into the
    system's **audio config**. Small OVOS tools do that on the
    [raspOVOS](install-raspovos.md) image. The [ovos-installer](ovos-installer.md) handles the
    Mark 2 differently. See [Mark 2 Hardware](mark2.md) and the [Glossary](glossary.md) for terms.

Raspberry Pi sound HATs sit on the **i2c bus** and need three things before audio works. The
board must be **identified**, the correct **kernel driver / ALSA settings** applied, and the
system's **audio routing** (sound server, default device, volume) configured. OVOS splits this
across a few focused tools, used mainly by the [raspOVOS](install-raspovos.md) image.

!!! info "Two different hardware paths"
    These tools are the **raspOVOS image** path. The ansible
    [ovos-installer](ovos-installer.md) does **not** use them for the [Mark 2](mark2.md). It
    installs the SJ201 kernel driver from
    [`OpenVoiceOS/mycroft-sj201-dkms`](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) instead.
    Pick the path that matches how you installed OVOS.

---

## `ovos-i2c-detection`: identify the board

[`OpenVoiceOS/ovos-i2c-detection`](https://github.com/OpenVoiceOS/ovos-i2c-detection) is a small
Python library that probes the i2c bus and answers "what board is this?" Install it with
`pip install ovos-i2c-detection ovos-utils`. The library imports `ovos-utils`, so name both
packages. The library runs the `i2cdetect` command from `i2c-tools`. It has checks such as:

- `is_sj201_v6`: Mycroft SJ201 **dev kit** board (revision 6)
- `is_sj201_v10`: SJ201 **production** board (revision 10)
- `is_texas_tas5806`: the TAS5806 amplifier (used to confirm an SJ201 v10)
- `is_wm8960`: WM8960-based HATs such as the ReSpeaker 2-mic and the Adafruit 2-mic (i2c `0x1a`)
- `is_adafruit_amp`: the Adafruit audio amplifier board (i2c `0x4b`)
- `is_respeaker_4mic` / `is_respeaker_6mic`: ReSpeaker 4-mic and 6-mic arrays (i2c `0x3b` / `0x35`)
- `is_hifiberry_dac_pro`: HiFiBerry DAC+/DAC Pro (i2c `0x4d`)
- `is_mark_1`: the [Mark 1](mark1.md). This check also uses the serial port.

!!! warning "Alpha channel only"
    The stable package does not have `is_hifiberry_dac_pro`. To get this check, run
    `pip install -U --pre ovos-i2c-detection ovos-utils`.

Import a check, for example `from ovos_i2c_detection import is_sj201_v6`. [PHAL](phal.md) plugins
use the library. The Mark 1 plugin calls `is_mark_1`. The Mark 2 dev kit fan plugin calls
`is_sj201_v6`. The tools below do not use this library. `ovos-i2csound` probes the i2c bus itself.

## `ovos-i2csound`: detect and configure at boot

[`OpenVoiceOS/ovos-i2csound`](https://github.com/OpenVoiceOS/ovos-i2csound) is a shell script
plus a systemd service (`i2csound.service`) that runs at boot. It **auto-detects the attached
i2c sound HAT and configures ALSA** for it. It writes the detected board name to
**`/etc/OpenVoiceOS/i2c_platform`**, a marker other components read to know what hardware they
are on. An absent file means that the script found no supported card or did not run. It supports
the Mark 1, the ReSpeaker HATs, the SJ201, the HiFiBerry DAC+ Pro and other boards. It is the
piece that "makes the microphone and speaker exist" on a raspOVOS image.

A DKMS driver can already drive the Mark 1, the ReSpeaker 2-mic or the SJ201. Then the script
adds no overlay and runs no mixer command for that board. It still writes the board name to the
marker file. See
[Boards with a DKMS driver](https://github.com/OpenVoiceOS/ovos-i2csound#boards-with-a-dkms-driver).

!!! warning "SJ201 needs more files"
    Without a DKMS driver, the script loads device-tree overlays for the SJ201. It also runs
    `/usr/libexec/xvf3510-flash` and `/usr/bin/tas5806-init`. `install.sh` does not install these
    files, and the raspOVOS image does not include them. Without them the script cannot set up
    the SJ201 audio. For a Mark 2, use the [ovos-installer](ovos-installer.md), which installs a
    kernel driver for the board. See [Mark 2 Hardware](mark2.md).

A [raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) image includes its own copy of the script
in `/usr/libexec/ovos-i2csound`. The copy can be older than the `ovos-i2csound` repository. For
example, it does not detect HiFiBerry boards and does not check for DKMS drivers.

On another apt-based system, install the script one time and reboot:

```bash
git clone https://github.com/OpenVoiceOS/ovos-i2csound
cd ovos-i2csound
sudo ./install.sh
sudo reboot
```

The script asks for confirmation. `sudo ./install.sh --auto` runs without the question.

!!! tip "You should see"
    `install.sh` finishes by printing:

    ```text
    Installation complete. Please reboot your system to apply changes.
    ```

    After the reboot, confirm detection worked by reading the marker file it writes:

    ```bash
    cat /etc/OpenVoiceOS/i2c_platform
    ```

    A supported board's name (e.g. `SJ201V6`) means detection succeeded. If the file does not
    exist, `ovos-i2csound` did not find a supported sound card, or it did not run. The service
    needs `/dev/i2c-1`, and `install.sh` does not enable the i2c bus. If that device is missing,
    set `dtparam=i2c_arm=on` in the `config.txt` of the Raspberry Pi and reboot.

## `raspovos-audio-setup`: manage the audio configuration

[`OpenVoiceOS/raspovos-audio-setup`](https://github.com/OpenVoiceOS/raspovos-audio-setup) is the
ongoing **audio-configuration** layer (scripts and systemd services) that sits above detection.
Where `ovos-i2csound` brings the card up, `raspovos-audio-setup` keeps audio working as things
change:

- Set the default soundcard, combine audio sinks, and manage USB-soundcard volume.
- Survive hardware changes, such as plugging in a USB soundcard live or moving the SD card to
  different hardware.
- Expose more complex setups, such as echo cancellation, in a friendlier way.
- Work across `alsa`, `pipewire`, or `pulseaudio`, and even on non-OVOS Raspberry Pi images.
  Combined sinks and echo cancellation need PipeWire or PulseAudio.

The single entry point of this repository is **`ovos-audio-setup`**. It is an interactive menu
(installed to `/usr/local/bin`) to pick the default soundcard, enable or disable the automation,
and revert changes. It is also scriptable. `ovos-audio-setup <choice>` runs a menu option
directly.

!!! warning "Not in the raspOVOS image"
    The raspOVOS image does not include `ovos-audio-setup`, `combine-sinks` or `usb-autovolume`.
    It includes its own copy of `soundcard-autoconfigure`, which runs at boot. It also includes
    `ovos-audio-diagnostics`. To use the menu, install the repository.

To install it on a Debian-based system:

```bash
git clone https://github.com/OpenVoiceOS/raspovos-audio-setup.git
cd raspovos-audio-setup
sudo bash install.sh
```

`install.sh` copies the tools to `/usr/local/bin` and `/usr/libexec`. It also copies the systemd
units. Then it starts the menu.

You do not run the other scripts (`soundcard-autoconfigure`, `combine-sinks`, `usb-autovolume`)
by hand. On raspOVOS, `soundcard-autoconfigure` already runs at boot. On other systems, the
automation is off after this install until you enable it in the menu:

- Option 2 runs `soundcard-autoconfigure` at boot.
- Option 3 switches to a new soundcard when you connect it. With PipeWire or PulseAudio, the
  sound server does the switch. With ALSA only, a udev rule runs `soundcard-autoconfigure`.
- Option 4 adds a udev rule that runs `usb-autovolume` when you connect a USB soundcard.
- Option 5 runs `combine-sinks` at boot and on USB sound events. Options 2 and 5 exclude each
  other.

With PipeWire, option 3 and option 6 (echo cancellation) copy a file from
`/usr/share/ovos/pipewire/`. `install.sh` does not put the files there. Before you use these
options, copy the files from the repository folder:

```bash
sudo mkdir -p /usr/share/ovos/pipewire
sudo cp switch-on-connect.conf echo-cancel.conf /usr/share/ovos/pipewire/
```

When picking the default output, `soundcard-autoconfigure` follows a **fixed priority order**:

1. the `ovos-i2csound` hint in `/etc/OpenVoiceOS/i2c_platform` (the marker described above), if it
   names a known platform
2. **USB** soundcard
3. user-installed **HAT**
4. onboard **headphones** (`bcm2835`, not present on Pi 5)
5. **HDMI** (`vc4-hdmi`), as a last resort

!!! tip "Debugging no-audio devices"
    When a device has no sound, first read the detection log with
    `journalctl -u i2csound.service`. Then read the logs that the audio scripts write to `/tmp`:

    - `/tmp/autosoundcard.log`: soundcard autoconfiguration
    - `/tmp/autovolume-usb.log`: USB volume udev events
    - `/tmp/autosink.log`: combined sink creation

!!! note "Alpha"
    `raspovos-audio-setup` is an alpha-stage project. It is useful, but not stable.

## `ovos-tools`: raspOVOS shell helpers

[`OpenVoiceOS/ovos-tools`](https://github.com/OpenVoiceOS/ovos-tools) is a set of helper bash
utilities used by [raspOVOS](install-raspovos.md) and usable on other Linux systems. It
holds helpers from the image's [command set](raspovos-commands-reference.md#helpful-commands),
for example `ovos-support`, `ovos-update`, the `ls-*` commands and the log and service aliases.

---

*Source code: [OpenVoiceOS/ovos-i2csound](https://github.com/OpenVoiceOS/ovos-i2csound), [OpenVoiceOS/ovos-i2c-detection](https://github.com/OpenVoiceOS/ovos-i2c-detection), [OpenVoiceOS/raspovos-audio-setup](https://github.com/OpenVoiceOS/raspovos-audio-setup).*

---
**Read next:** [Mark 1 Hardware](mark1.md)
**Related:** [Mark 2 Hardware](mark2.md) · [raspOVOS image](install-raspovos.md) · [Audio troubleshooting](troubleshooting-audio.md) · [raspOVOS troubleshooting](raspovos-troubleshooting.md) · [PHAL](phal.md) · [Hardware Integrators](hardware-integrators.md)
