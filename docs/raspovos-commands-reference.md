# RaspOVOS Commands Reference

<!-- agent-hint
covers: The helper commands, web editors and console scripts that the raspOVOS image provides.
source: OpenVoiceOS/raspOVOS:overlays/base_ovos/home/ovos/.bash_aliases, OpenVoiceOS/raspOVOS:overlays/base_ovos/usr/local/bin/ovos-help, OpenVoiceOS/raspOVOS:overlays/base_ovos/usr/local/bin/ovos-update, OpenVoiceOS/raspOVOS:overlays/base_ovos/usr/local/bin/ovos-support, OpenVoiceOS/raspOVOS:overlays/base_ovos/usr/local/bin/ovos-reset-brain, OpenVoiceOS/raspOVOS:overlays/base/usr/local/bin/ovos-audio-diagnostics, OpenVoiceOS/raspOVOS:overlays/base_ovos/home/ovos/.config/systemd/user/ovos-yaml-editor.service, OpenVoiceOS/raspOVOS:overlays/base_ovos/home/ovos/.config/systemd/user/ovos-skill-settings-ui.service, OpenVoiceOS/raspOVOS:build_raspOVOS_base_lite.sh, OpenVoiceOS/ovos-bus-client:ovos_bus_client/scripts.py, OpenVoiceOS/ovos-docs-viewer:ovos_docs_viewer/ovos_docs.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: cli-tools.md
-->

!!! abstract "In a nutshell"
    When you log in to a raspOVOS device, it prints a welcome banner listing its built-in helper commands. The banner mixes two kinds of command. Most are **raspOVOS-specific shell helpers**, aliases and small scripts baked into the image. Others are console scripts from OVOS and community packages, which you can also install on other systems. [CLI Tools](cli-tools.md) documents the scripts of the core packages. The lists below give the full reference. Run `ovos-help` on the device at any time to reprint the banner, which lists most of these commands. See the [Glossary](glossary.md) for unfamiliar terms.

---

## Helpful Commands

**Web interfaces:**

- `ovos-yaml-editor`: web editor for [OVOS configuration](config.md), at `http://<device-ip>:9210`.
- `ovos-skill-config-tool`: web editor for individual skill settings, at `http://<device-ip>:8000`. See [Skill settings web UI](skill-settings.md#web-based-settings-ui-community).

`ovos-skill-config-tool` starts at boot as the user service `ovos-skill-settings-ui.service`. `ovos-yaml-editor` starts at boot as `ovos-yaml-editor.service`, but some published images, for example the `offline` images, do not start it. If port 9210 does not answer, see [Make It Yours](personalize.md). Open the address in a browser. Log in with the user `ovos` and the password `ovos`.

!!! danger "Default password on your network"
    Both editors accept connections from your whole network. On a network that you do not trust, change the password. Set `EDITOR_PASSWORD` in `~/.config/systemd/user/ovos-yaml-editor.service`. Set `OVOS_CONFIG_PASSWORD` in `~/.config/systemd/user/ovos-skill-settings-ui.service`. Then run `systemctl --user daemon-reload` and `ovos-restart`.

**Talking to OVOS:**

- `ovos-config`: manage your local OVOS [configuration](config.md) files.
- `ovos-listen`: activate the microphone to listen for a command.
- `ovos-speak "<phrase>" [lang]`: have OVOS speak a phrase to the user. Put quotes around the phrase.
- `ovos-say-to "<phrase>" [lang]`: send an utterance to OVOS as if you had spoken it. Put quotes around the phrase.
- `ovos-simple-cli`: chat with your device from the terminal.
- `ovos-docs-viewer <set>`: read documentation in the terminal. The `<set>` argument is mandatory, for example `ovos-docs-viewer raspOVOS`. `ovos-docs-viewer --help` lists the sets. See [Docs Viewer](docs-viewer.md).
- `ovos-manual`: run `ovos-docs-viewer technical`. It opens the older [ovos-technical-manual](https://github.com/OpenVoiceOS/ovos-technical-manual), not this manual.
- `ovos-skills-info`: run `ovos-docs-viewer skills`.

**Managing packages:**

- `ovos-install`: install OVOS packages with the version constraints of the `alpha` channel (`constraints-alpha.txt`).
- `ovos-update`: routine, in-place update of the installed packages whose name contains `ovos-`.
  A package with a different name, such as some skills, is not updated. The command uses the
  release channel recorded in `/opt/ovos/tag`, or the channel that you give as the first
  argument. Run `ovos-restart` afterwards to load the updated code. It does not change the base
  image. Moving to a new raspOVOS release (a major image update) instead means reflashing a new
  image and restoring your `.config/mycroft` and `.local/share/mycroft` from a backup — see the
  repo's [update how-to](https://github.com/OpenVoiceOS/raspOVOS/blob/dev/docs/how-to/update.md)
  for the backup/restore commands.
- `ovos-force-reinstall`: last-resort repair. It reinstalls a fixed list of OVOS base packages
  and skill extras, with their dependencies. A package outside that set is not reinstalled. It
  uses `constraints-testing.txt`, not the channel in `/opt/ovos/tag`, so package versions can
  change. Run `ovos-update` afterwards to apply your channel to the `ovos-` packages.
- `ovos-freeze`: export installed OVOS packages to `requirements.txt`.
- `ovos-outdated`: list outdated OVOS/skill packages.
- `ovos-reset-brain`: reset the "OVOS brain" to a blank state. After you confirm, it uninstalls
  every package whose name contains `skill`. This includes all such skills and also the
  `ovos-skill-config-tool` web editor. Configuration files and pipeline plugins stay. To get the
  web editor back, run `ovos-install ovos-skill-config-tool`, then
  `systemctl --user restart ovos-skill-settings-ui`.

**Inspecting plugins:**

- `ls-skills`: list the `skill_id` of every installed skill.
- `ls-stt` / `ls-tts` / `ls-ww` / `ls-tx`: list installed [STT](stt-plugins.md) / [TTS](tts-plugins.md) / wake word / [translation](translation-plugins.md) plugins.

**Sound/audio:**

- `ovos-audio-diagnostics`: print the active sound server, sinks, and default output device.

**Logs and status:**

- `ologs`: follow the logs in real time — **except `bus.log`**, which the alias excludes
  (`tail -f ~/.local/state/mycroft/!(bus.log)`). The message bus on raspOVOS is a Rust build that
  writes no `bus.log` file. For its service output, run `journalctl --user -u ovos-messagebus -f`.
- `ovos-logs [COMMAND] --help`: a small tool to help navigate the logs.
- `ovos-status`: list the OVOS user services (`systemctl --user`). It does not show system services.
- `ovos-restart`: restart the OVOS user services (`systemctl --user restart ovos`). It does not
  restart system services. For the root PHAL service, run `sudo systemctl restart ovos-admin-phal`.
- `ovos-server-status`: check the live status of the public OVOS servers.

**Misc:**

- `ovos-commands`: usage examples for the installed skills.
- `ovos-support`: collect logs, configuration, skill settings and package versions into
  `troubleshooting_package.tar.gz`, and upload that file to [temp.sh](https://temp.sh).
- `ovos-help`: reprint the welcome banner.
- `ovos-logo`: print the raspOVOS logo.

!!! danger "`ovos-support` uploads to a public service"
    The script asks which categories to include. It does not ask again before the upload, and it does not remove secrets. Anyone who has the URL can read the file. Answer `no` for each category that you do not want to publish. The script does not empty the `troubleshooting_package` folder of an earlier run, so delete that folder first. See the raspOVOS [support bundle how-to](https://github.com/OpenVoiceOS/raspOVOS/blob/dev/docs/how-to/support-bundle.md) and [raspOVOS#131](https://github.com/OpenVoiceOS/raspOVOS/issues/131).

!!! note "Audio HAT setup on raspOVOS uses `ovos-i2csound`"
    On raspOVOS, an [i2c sound HAT](i2c-sound.md) (such as a Respeaker) is detected and
    configured at boot by the **`i2csound.service`** unit (script `/usr/libexec/ovos-i2csound`) shipped in the image, which writes the
    detected board to `/etc/OpenVoiceOS/i2c_platform`. The image does not include the files that the
    script needs to set up the Mark 2's SJ201 board (`xvf3510-flash`, `tas5806-init`, the SJ201 overlays).
    The [ovos-installer](ovos-installer.md) does **not** use `ovos-i2csound` (see
    [Mark 2 Hardware](mark2.md) for the installer's kernel-driver approach).

---

## Check Logs in Real-Time

- Use the `ologs` command to monitor logs live on your screen.
- If you're unsure whether the system has finished booting, check logs using this command.

**Source:** [raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) (aliases and helper scripts),
[ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client),
[ovos-config](https://github.com/OpenVoiceOS/ovos-config),
[ovos-utils](https://github.com/OpenVoiceOS/ovos-utils),
[ovos-docs-viewer](https://github.com/OpenVoiceOS/ovos-docs-viewer),
[ovos-yaml-editor](https://github.com/OpenVoiceOS/ovos-yaml-editor),
[ovos-skill-config-tool](https://github.com/OscillateLabsLLC/ovos-skill-config-tool).

---
**Read next:** [What can I say?](skill-examples.md) · [Fun stuff to try](showcase.md)
**Related:** [RaspOVOS](install-raspovos.md) · [RaspOVOS Troubleshooting](raspovos-troubleshooting.md) · [Command-line Tools](cli-tools.md) · [Configuration](config.md) · [Skill settings web UI](skill-settings.md#web-based-settings-ui-community) · [I2C sound](i2c-sound.md)
