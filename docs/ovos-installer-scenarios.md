# The `ovos-installer` Wizard, Screen by Screen

<!-- agent-hint
covers: The screens of the ovos-installer TUI, in order, with their navigation keys, preselected answers and telemetry fields.
source: OpenVoiceOS/ovos-installer:tui/navigation.sh, OpenVoiceOS/ovos-installer:tui/dialogs.sh, OpenVoiceOS/ovos-installer:tui/main.sh, OpenVoiceOS/ovos-installer:utils/speech.sh, OpenVoiceOS/ovos-installer:utils/common.sh, OpenVoiceOS/ovos-installer:ansible/roles/ovos_telemetry/tasks/main.yml, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-installer.md
-->

!!! abstract "In a nutshell"
    Every screen the [`ovos-installer`](https://github.com/OpenVoiceOS/ovos-installer) TUI shows you is described below, in order, from
    language selection to the finish screen. Use it as a reference while the
    installer is running, or to see what a screen means before you get to it. For the
    commands that launch the installer, see [How to Install Open Voice OS](ovos-installer.md).

!!! tip "Scripting this instead?"
    A [scenario file](ovos-installer.md#non-interactive-scenario-install) can set most of
    these answers, so the installer runs with no prompts. Useful for fleets or CI.
    A scenario file has no key for the language or for overclocking. By default, a
    scripted install uses `en-us` and does not overclock. To install in another language,
    set `LOCALE` when you start the installer, for example
    `sudo env LOCALE=fr-fr sh installer.sh`.

---

## Navigation

- Use the arrow keys to move in a list.
- On a screen with one choice, press Enter to take the highlighted entry. The cursor starts on the preselected answer.
- On the feature checklist, press Space to set or clear a box. Then press Enter.
- Press Tab to move between the list and the buttons. Most screens have the buttons `Next` and `Back`.
- `Back` returns to the previous screen. In the Home Assistant and LLM questions, it returns to the feature checklist.
- To leave the installer, go back to the language screen and select `Exit`.

---

## Language Selection

The first screen lets you select your preferred language. It sets the installer's own text and
also the assistant's `lang` in the generated `mycroft.conf`, which also decides the speech plugins. See [Language Support](lang-support.md) for how the
assistant's language is actually chosen.

Setting the global `lang` key is enough on its own. STT, TTS, and plugins follow it
automatically. `ovos-config autoconfigure` can also swap in the recommended plugins and
voices for that language.

The list has Basque, Catalan, Dutch, English, French, Galician, German, Hindi, Italian,
Kabyle, Portuguese and Spanish. English is preselected. Use the arrow keys to move to
your language, then press Enter.

![Language selection screen with a list of installer languages, English preselected](https://gist.github.com/user-attachments/assets/61f9e089-1d54-49e9-8d4a-d5e1f6028ee2)

---

## Existing install *(if applicable)*

When the installer finds OVOS or HiveMind on the device, it asks about that install after
the language screen.

The first question is whether to uninstall. **No** is preselected. On a
`virtualenv` install, **Yes** removes the services and the configuration. On a `containers`
install, **Yes** does not remove the containers: use a scenario file, as
[Update or uninstall](ovos-installer.md#update-or-uninstall) shows. No other screen follows
**Yes**. Before you answer **Yes**,
make your own copy of `mycroft.conf` and of your skill settings. See
[Backup and Restore](backup-restore.md).

After **No**, the second question is whether to update. **Yes** is preselected. **No**
closes the installer, and OVOS stays as it is.

---

## Welcome

A greeting with `Next` and `Back` buttons.

---

## Environment Summary

An informational screen. No action needed. It reports what the installer auto-detected about the machine, including:

`OS`
:   distribution name and version (e.g. Debian, Ubuntu, macOS)

`Kernel`
:   kernel version string

`RPi`
:   detected board, or `N/A` on non-Pi hardware

`Python`
:   detected Python interpreter version

`AVX/SIMD`
:   whether the CPU supports AVX2/SIMD (affects which speech plugins are offered)

`Hardware`
:   detected hardware profile, such as a Mark II or DevKit signal

`Venv`
:   path of the installer's own temporary Python environment (`~/.venvs/ovos-installer`). The installer deletes it after a successful run. A `virtualenv` install puts OVOS in `~/.venvs/ovos`.

`Sound`
:   PulseAudio or PipeWire on Linux, CoreAudio on macOS, if detected

`Display`
:   X11, Wayland, Aqua (macOS), or `EGLFS` (used on Mark II/DevKit), if any

If the board looks like a Mycroft Mark II or DevKit (Raspberry Pi 4 plus the
matching audio/I²C hardware), a confirmation prompt asks you to verify that.
Some generic HATs expose the same signal without being real Mark II hardware.
This prompt comes before the environment summary, and **Yes** is preselected.
Answer **No** to continue as a generic Raspberry Pi. A Mark II or DevKit must run
Debian Trixie (13). On any other system the installer stops.

![Environment summary screen listing the detected OS, kernel, Raspberry Pi model, Python version, AVX/SIMD support, hardware type, virtualenv path, sound server, and display server, with a Next button to continue](https://gist.github.com/user-attachments/assets/1268a703-2007-4bc0-b153-36f33b782b20)

---

## Choose Installation Method

A list with up to two options:

`virtualenv`
:   Python virtual environment. Recommended for most users. Supported everywhere, including macOS.

`containers`
:   Docker or rootless Podman containers. The installer uses Podman when `docker` is only a Podman shim. It also uses Podman when Docker is absent and Podman is installed. Podman needs the `podman-docker` package and a compose provider (`docker-compose`). The installer does not install these packages. It stops and tells you what to install. It installs Docker Engine when neither runtime is present. **Not offered** on macOS, on 32-bit CPUs, on Raspberry Pi 3, or on Mark II/DevKit hardware. Those are locked to `virtualenv`.

Set `OVOS_INSTALLER_CONTAINER_RUNTIME` to `docker` or `podman` when you launch the installer to choose the runtime explicitly. The default `auto` selects the runtime as described above. The TUI has no screen for this variable. The install commands in this manual run the installer with `sudo`. The default `sudo` environment reset drops this variable, so pass it through `sudo env`, for example:

```shell
sudo env OVOS_INSTALLER_CONTAINER_RUNTIME=podman sh installer.sh
```

The installer refuses an explicit `docker` choice when the `docker` command is only a Podman shim. Use `podman` or `auto`, or remove the shim and install Docker Engine first.

Docker Engine runs the OVOS images as user ID 1000. If your user has a different ID, an install with audio (all profiles except `server`) runs but hears nothing. The installer prints only a warning. In that case, use rootless Podman. To stop the install instead, set `OVOS_INSTALLER_DOCKER_UID_STRICT=true` through `sudo env`.

On an existing install, the installer offers only the method that the install already uses.
It also offers only the channel and the profile that the wizard saved in an earlier run. An
install from a scenario file saves no channel and no profile, so the wizard does not limit
them after such an install. To change the method, or a saved channel or profile, uninstall
first.

![Installation method screen with a choice between containers and virtualenv, containers selected](https://gist.github.com/user-attachments/assets/e1b881fc-327d-4e1f-839b-396cffcd354c)

---

## Choose Channel

`testing`
:   Recommended for most users. Generally stable with more recent features, but may
    occasionally contain regressions. The `stable` channel
    pins an older snapshot (see [Release Channels](release-channels.md)).

`alpha`
:   Bleeding-edge/pre-release packages. **Required** (and the only option offered) on macOS and on Mark II/DevKit hardware.

![Release channel screen with a single available option, alpha, selected](https://gist.github.com/user-attachments/assets/f782cebe-c86b-4474-93d7-894b712e8fe7)

---

## Choose Profile

A list of installation profiles:

`ovos`
:   The classic, all-in-one experience. Voice pipeline, skills, and (optionally) GUI all run locally. It is the default, and the other sections use it as the base profile.

`satellite`
:   A microphone/speaker endpoint that talks to a separate OVOS core over the network. See [composable deployments](composable-deployments.md). It skips the feature-selection screen (no local skills/GUI/LLM/Home Assistant to configure), but adds four [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) connection prompts: host, port, access key, and password. The port prompt starts with `5678`.

    Before you install, run `hivemind-core add-client` on the HiveMind server. It prints the
    access key and the password.

    After the install, allow the satellite to send speech. On the server, run
    `hivemind-core list-clients` to find the Node ID. Then run
    `hivemind-core allow-msg recognizer_loop:utterance <node-id>` and
    `hivemind-core allow-msg ovos.utterance.handle <node-id>`. The server admits a satellite
    only on the exact topic that the satellite sends. See
    [HiveMind agents](hivemind-agents.md#quickstart-expose-an-ovos-install).

    !!! warning "Alpha channel only"
        A prerelease `hivemind-core` gives a client no permission when you add it. Until you
        allow the topic that the satellite sends, that server refuses everything that the
        satellite says.

`listener`
:   A HiveMind server (`hivemind-core listen`) that HiveMind satellites and bots connect
    to. The installer treats `listener` as a desktop profile, so it also runs OVOS's own
    local `ovos-dinkum-listener` service. The `satellite` profile is different: it runs a
    HiveMind satellite client instead and has no local OVOS core or listener at all. See
    [Composable Deployments](composable-deployments.md).

`server`
:   A headless core with no local audio hardware assumptions, meant to serve satellites. It also skips GUI/LLM/Home Assistant options.

![Profile selection screen with four options — ovos, satellite, listener, server — and ovos selected](https://gist.github.com/user-attachments/assets/0ff4279d-69fa-4ab8-b372-0fef263e6d7c)

---

## Feature Selection

A checklist (only shown for the `ovos`/`listener`/`server` profiles, not `satellite`):

`skills`
:   Install the default OVOS skills. **On** by default.

`extra-skills`
:   Install additional community skills beyond the default set. Off by default.

`gui`
:   Enable the OVOS GUI. Only offered on Mark II/DevKit hardware running Debian Trixie (the check is an exact match on Debian 13, so later Debian releases need an installer update). On those devices it defaults **on**. Not offered on the `server`/`satellite` profiles.

`homeassistant`
:   Enable [Home Assistant](home-assistant.md) integration. Prompts for a URL and access token. Only offered for the `ovos`/`listener` profiles with the `virtualenv` or `containers` method.

`llm`
:   Enable an LLM-backed fallback answer via the OVOS [Persona pipeline](persona-pipeline.md). Prompts for an OpenAI-compatible API URL, key and model. Then it prompts for the assistant style (a system prompt), the reply length (default 300 tokens), the creativity (temperature, default 0.2) and the focus (top_p, default 0.1). Same availability rule as `homeassistant`.

![Feature selection checklist with skills and gui both checked on](https://gist.github.com/user-attachments/assets/bdb65ba6-18d6-42fd-aff6-22fab0826870)

---

## Speech *(if applicable)*

This screen asks where OVOS processes speech:

`local`
:   Recognition and the voice run on this machine. The installer downloads the speech
    models, from hundreds of megabytes to a few gigabytes. If local recognition fails or
    returns no text, OVOS sends that recording to the public servers. If a local model cannot
    be set up, that part uses the public servers, and the installer tells you. This is not a
    fully offline mode.

`public`
:   Community servers process your recordings and the spoken replies over the internet.
    These volunteer-run servers are not a production service and can go offline at any time.

The screen preselects your saved answer from the last run of the installer. With no saved
answer, it preselects `local`, or `public` on a device that already has OVOS. The installer
shows this screen only when all of these are true:

- The channel is `alpha`.
- The profile has audio: any profile except `server` with `virtualenv`, or `ovos` or
  `listener` with `containers`.
- The machine is a 64-bit Linux on x86-64 or ARM64, or macOS on Apple Silicon, with a CPU
  that the installer detects as capable.
- The machine has at least 7680 MiB of memory. On a Raspberry Pi, only the Raspberry Pi 5
  family qualifies.

In all other cases the installer uses `public`. With the `containers` method, the
listener and audio containers keep the downloaded models in the `ovos_stt_models` and
`ovos_tts_models` volumes, so an image update does not download them again. See
[Docker deployment](docker-deployment.md#speech-on-the-device).

---

## Raspberry Pi Tuning *(if applicable)*

On Raspberry Pi boards only, a yes/no prompt offers system performance tweaks.
It's highly recommended to enable this on a Pi. On a new install, **Yes** is
preselected. If you answer **Yes**, a second screen asks whether to overclock, with
**No** preselected.

![Raspberry Pi tuning prompt with a yes/no choice, yes selected](https://gist.github.com/user-attachments/assets/91bb5f18-9c5a-49ef-a0fe-5b0e52b44ee9)

---

## Summary

Before the installation begins, the installer shows a summary of your choices: method,
channel, profile, skills, extra skills, Home Assistant, LLM, speech and tuning. The GUI
choice is not in this list. Select `Back` to change an answer. On a new install, the two
telemetry screens come after the summary. The installation starts after the last screen.

![Summary screen listing the chosen method, channel, profile, features and tuning](https://gist.github.com/user-attachments/assets/62a565f3-6871-4dfe-a441-c482199feac0)

---

## Anonymous Telemetry

!!! tip "If you're unsure, decline both"
    Declining both prompts changes nothing about how OVOS works. It only stops these two
    reports from being sent. There is no functional downside to declining.

    On both screens, **Yes** is preselected. To decline, move to **No** and press Enter.
    If you press Enter without a move, you accept the report.

The installer shows these screens only on a new install.
There are actually **two separate opt-in prompts** here, and they are easy to
mix up. See [Privacy & Security](privacy-security.md#install-time-telemetry-vs-ongoing-usage-telemetry)
for the full explanation. In short, the first ("Telemetry") is a one-time
install report. The second ("Usage Metrics") configures the *installed
assistant* to keep reporting intent-matching data afterwards. It is not
purely a "during setup only" choice.

![Telemetry opt-in prompt explaining what anonymous data collection covers, with a Yes/No choice to accept sharing it](https://gist.github.com/user-attachments/assets/b8015c41-370d-49d3-b783-996887cb421b)

### Install-time telemetry (`share_telemetry`)

This report is generated and sent **once**, right after installation
completes. Nothing else about this specific report is collected afterwards.
Below is the field list. Every one of these is always included in the report
whenever you opt in. None of them is something you type in yourself _(see the
[Ansible task](https://github.com/OpenVoiceOS/ovos-installer/blob/main/ansible/roles/ovos_telemetry/tasks/main.yml) that builds it)_.

In short: system and hardware facts, plus which components you chose during install. No
audio and no personal identifiers are in this report.

| Data                   | Description                                              |
| ---------------------- | -------------------------------------------------------- |
| `architecture`         | CPU architecture where OVOS was installed                |
| `channel`              | `testing` or `alpha` channel of OVOS                     |
| `container`            | OVOS installed into containers                           |
| `country`              | Country the machine appeared to be in, derived from a public-IP geolocation lookup (`ip-api.com`) performed by the installer. Not something you type in |
| `cpu_capable`          | Is the CPU supports AVX2 or SIMD instructions             |
| `display_server`       | `x11`, `wayland`, `aqua`, `eglfs` or `n/a`                |
| `extra_skills_feature` | Extra OVOS's skills enabled during the installation        |
| `gui_feature`          | GUI enabled during the installation                        |
| `hardware`             | First detected audio or I²C device (for example `tas5806`), the Mac model on macOS, or `n/a` |
| `homeassistant_feature`| Home Assistant feature enabled during the installation     |
| `installed_at`         | Date when OVOS has been installed                          |
| `llm_feature`          | LLM feature enabled during the installation                 |
| `os_kernel`            | Kernel version of the host where OVOS is running           |
| `os_name`              | OS name of the host where OVOS is running                  |
| `os_type`              | OS type of the host where OVOS is running                  |
| `os_version`           | OS version of the host where OVOS is running                |
| `profile`              | Which profile has been used during the OVOS installation    |
| `python_version`       | What Python version was running on the host                 |
| `raspberry_pi`         | The Raspberry Pi model, or `n/a`                            |
| `skills_feature`       | Default OVOS's skills enabled during the installation        |
| `sound_server`         | What PulseAudio or PipeWire used                             |
| `tuning_enabled`       | Whether the Raspberry Pi tuning feature was used              |
| `venv`                 | OVOS installed into a Python virtual environment              |
| `local_speech_capable` | Whether the machine passed the local-speech hardware check     |
| `stt_engine`           | `local` or `public`: where speech recognition runs             |
| `tts_engine`           | `local` or `public`: where the assistant's voice is made       |

### Ongoing usage telemetry (`share_usage_telemetry`)

Accepting this prompt adds an `open_data.intent_urls` entry pointing at a
community metrics endpoint to your installed `mycroft.conf`. That makes the
**running assistant** report intent-matching data on an ongoing
basis. It reports each voice command that the intent pipeline matches, not just during
setup. A command that nothing matches is not reported.

Each report contains the text of your request as the assistant transcribed it, the
matched intent (or a failure marker), the language and the values taken from the
request. Decline this prompt if the text of your requests must not leave the device.

!!! warning "Alpha channel only"
    A prerelease `ovos-core` also sends the intent pipeline and its own version in each
    report.

If you want data collection to stop once installation is over, decline this
prompt (declining the first, install-time prompt is not enough on its own).
The choice always remains yours, whether made here in the installer or later
by hand editing the `open_data` key in `mycroft.conf`.

---

## Sit Back and Relax

The installation begins. This can take some time. Take a short break while it runs.

The recording below shows a run of the wizard, from the start of `installer.sh` to the
end of the unattended install. It does not show the speech screen. For each screen, use
the descriptions above.

[![Terminal recording of an installer wizard run](https://asciinema.org/a/710286.svg)](https://asciinema.org/a/710286)

---

## Finish

When the install ends, the last screen shows example requests and the path of
`mycroft.conf`. On a `virtualenv` install on Linux in English, it also shows the command that
shows the service status. Where the install has the `ovos-tui` text client, the screen
shows its command. On a satellite, it shows the commands to run on the HiveMind server. A
scripted install does not show this screen.

---
**Read next:** [How to Install Open Voice OS](ovos-installer.md)
**Related:** [Privacy & Security](privacy-security.md) · [Non-interactive scenario install](ovos-installer.md#non-interactive-scenario-install) · [Composable Deployments](composable-deployments.md) · [HiveMind agents](hivemind-agents.md) · [Satellites](satellites.md) · [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/) · [ovos-installer on GitHub](https://github.com/OpenVoiceOS/ovos-installer) · [HiveMind-core](https://github.com/JarbasHiveMind/HiveMind-core) · [HiveMind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat)
