# How to Install Open Voice OS with the `ovos-installer`

<!-- agent-hint
covers: The web wizard, the ovos-installer TUI and scenario installs, updates and uninstalls, post-install tuning and installer troubleshooting.
source: OpenVoiceOS/ovos-installer:installer.sh, OpenVoiceOS/ovos-installer:setup.sh, OpenVoiceOS/ovos-installer:utils/scenario.sh, OpenVoiceOS/ovos-installer:utils/common.sh, OpenVoiceOS/ovos-installer:ansible/roles/ovos_config/tasks/install.yml, OpenVoiceOS/ovos-config:ovos_config/__main__.py, JarbasHiveMind/hivemind-core:hivemind_core/scripts.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-installer-scenarios.md
-->

This is the quick-start guide for installing Open Voice OS (OVOS) using the official [`ovos-installer`](https://github.com/OpenVoiceOS/ovos-installer). This guide covers **Raspberry Pi** and **desktop/server** Linux environments. The steps are mostly the same on a headless Raspberry Pi and on a laptop. Only the way you connect to the device differs.

!!! abstract "In a nutshell"
    This is the guided way to get OVOS onto your machine. You run a single command. Then a
    menu-driven wizard walks you through a few choices (your language, where to install,
    which features you want) and does the rest for you.

    It works the same on a Raspberry Pi or a Linux laptop, and it is the recommended way to
    install. It needs no programming. To script a fleet instead, see the
    [non-interactive scenario install](#non-interactive-scenario-install), which skips the
    wizard entirely. See the [Glossary](glossary.md) for unfamiliar terms.

```mermaid
flowchart TD
    A[Choosing how to install OVOS] --> B{Raspberry Pi?}
    B -- yes, want flash-and-boot --> C[raspOVOS image<br/>stable images unmaintained: check status first]
    B -- yes, existing Raspberry Pi OS --> D[ovos-installer]
    B -- no, other Linux/macOS --> D
    A --> E{Scripting a fleet or CI?}
    E -- yes --> F[ovos-installer non-interactive<br/>scenario.yaml]
    E -- no --> D
```

*Diagram:* The decision starts at choosing how to install OVOS and ends at the ovos-installer, raspOVOS image, or non-interactive scenario install, branching on whether the target is a Raspberry Pi or a fleet/CI scripting scenario.

!!! note "Before you start"
    **What a default install sends over the network.** A default OVOS install talks to public,
    community-run servers for speech-to-text and text-to-speech unless you change it. The
    installer also asks you to opt into two separate telemetry reports along the way. See
    [Privacy & Security](privacy-security.md) for exactly what that means, and the
    [telemetry section](ovos-installer-scenarios.md#anonymous-telemetry) for what each prompt does and covers. If
    you're unsure about either prompt, declining is always safe. Nothing else about the install
    depends on them.

    **Looking for a no-terminal option?** The **[raspOVOS](install-raspovos.md)** image is the
    flash-and-boot alternative: no terminal, no SSH. Its **stable** images get
    no updates, so check status before choosing it. The DEV builds on its
    [releases page](https://github.com/OpenVoiceOS/raspOVOS/releases) are work in
    progress toward a refreshed image. The build workflow publishes a DEV build only after
    automated smoke tests, but the older DEV builds on that page did not have these tests. No
    DEV build gets the hardware checklist. This installer is the supported route, and the
    recommended path on the Pi and everywhere else.

    **This runs in a terminal, not an app.** There's no phone app. You type commands into a
    terminal, usually over SSH into a headless device. The [web setup wizard](#set-up-from-the-web-wizard)
    prepares the command for you, but you still paste it into the device's terminal. If you've
    never used SSH before, budget some extra time to get comfortable with it, or consider the
    [raspOVOS](install-raspovos.md) image (see its status note above) which boots into a working
    assistant with no SSH step.

    **Exotic hardware.** Some hardware (like ReSpeaker microphones or certain audio HATs) may
    require extra configuration. The installer aims for wide compatibility, but specialized
    setups might need some manual intervention.

---

## Set up from the web wizard

[start.openvoiceos.org](https://start.openvoiceos.org/) is a web page
([source](https://github.com/OpenVoiceOS/ovos-start)) that prepares the
installer for you. Use it from any browser, for example on your laptop.

1. Open [start.openvoiceos.org](https://start.openvoiceos.org/).
2. Choose your language, your device and your preferences.
3. Follow the preparation steps for your device.
4. Copy the install command that the wizard gives you, and paste it into the device's terminal.
5. Keep the wizard open. It shows the installation progress, then helps you check your speaker
   and microphone.

The wizard makes these choices for you:

- It installs from the **alpha** channel. It does not offer a channel choice.
- On a Raspberry Pi, a Mark 1, a Mark II or a DevKit, it turns on
  [Raspberry Pi tuning](ovos-installer-scenarios.md#raspberry-pi-tuning-if-applicable).
- It asks whether to send the one-time install statistics (`share_telemetry`). The switch
  starts on, and you can turn it off before you continue. Ongoing usage telemetry
  (`share_usage_telemetry`) stays off.

The wizard does not show every installer option. To choose a channel or another option it does
not offer, run the installer yourself as the next section shows. To change your setup or to
reinstall, open the wizard again.

---

## Step-by-step Installation

### 1. Connect to Your Device *(if remote)*

If you're installing on a headless device (like a Raspberry Pi), you first need its IP address
or hostname. Try `raspberrypi.local` (the default mDNS hostname on a fresh Raspberry Pi OS
install), or look up the device's IP in your router's connected-devices list if that doesn't
resolve.

This step needs SSH already enabled on the device, and a username and password you set when
you wrote the operating system to the card. Raspberry Pi Imager sets all three in its
settings panel before writing. If SSH is off, attach a keyboard and monitor to the device
instead and work at its own terminal.

Then connect via SSH:

```bash
ssh -l your-username <your-device-ip-or-raspberrypi.local>

```

---

### 2. Update Package Metadata

Make sure your package manager is up to date:

```bash
sudo apt update

```

---

### 3. Install Prerequisites

Install `git` and `curl`. These are required to run the installer:

```bash
sudo apt install -y git curl

```

The installer needs `git`, `curl`, `sudo`, and Bash 4 or later. The `apt` commands above are
for Debian, Ubuntu, Raspberry Pi OS and their derivatives. On Fedora, the Enterprise Linux
family, openSUSE or Arch, use your package manager. See
[supported systems](https://github.com/OpenVoiceOS/ovos-installer/blob/main/docs/supported-systems.md).

!!! warning "Alpha channel only"
    On macOS, the installer supports only the `virtualenv` method and the `alpha` channel.
    macOS needs Apple Silicon and macOS 15 or later. It also needs
    [Homebrew](https://brew.sh/), Bash from Homebrew (`brew install bash`), the Xcode Command
    Line Tools (`xcode-select --install`), and microphone permission for your terminal. In a
    scenario file, set `raspberry_pi_tuning: false`. See
    [the installer on macOS](https://github.com/OpenVoiceOS/ovos-installer/blob/main/docs/macos.md).

---

### 4. Run the OVOS Installer

Start the installation:

This is the official `ovos-installer` script, straight from the project's `main` branch. You
can read it yourself first at
[raw.githubusercontent.com/OpenVoiceOS/ovos-installer/main/installer.sh](https://raw.githubusercontent.com/OpenVoiceOS/ovos-installer/main/installer.sh)
before running it. Two ways to run it are shown below. **Do one or the other, not both.
They install the same thing.**

`installer.sh` is a small bootstrap script. It deletes any `~/ovos-installer` folder that is
there, and clones the `main` branch of `ovos-installer` into that folder. Then it runs
`setup.sh` from the clone as root. To review the code that runs, read the
[repository](https://github.com/OpenVoiceOS/ovos-installer) too, not only `installer.sh`.
To read the bootstrap script before it runs, download it first:

```bash
curl -fsSL https://raw.githubusercontent.com/OpenVoiceOS/ovos-installer/main/installer.sh -o installer.sh
less installer.sh
sudo sh installer.sh
```

!!! warning "Piping straight to root, without reading it first"
    The one-liner below runs as **root**. Both methods run whatever the `main` branch of
    `ovos-installer` holds at that moment: it is not pinned to a release. Only the download
    method lets you read the bootstrap script first.

    ```bash
    sudo sh -c "$(curl -fsSL https://raw.githubusercontent.com/OpenVoiceOS/ovos-installer/main/installer.sh)"
    ```

![Terminal running the installer script: an ASCII-art OVOS logo above a progress log showing OS detection, AVX/SIMD and Raspberry Pi checks, Python virtualenv setup, and Ansible requirement installation all marked done](https://gist.github.com/user-attachments/assets/8a87fd01-2570-419b-8154-159b2d5801cb)


---

## What Happens Next?

Once you run the script, the installer will:

- Perform system checks


- Install dependencies (Python, Ansible, etc.)


- Launch a **text-based user interface (TUI)** to guide you through the setup

This can take anywhere from **5 to 20 minutes**, depending on your hardware, internet speed, and storage performance. The installer screens follow.

---

## The Installer Wizard

The wizard asks for your language, then shows a welcome screen and a summary of your system.
It then asks for the installation method, the [release channel](release-channels.md) and the
profile. Then come feature selection (or HiveMind connection settings for a satellite),
speech engine, Raspberry Pi tuning, a summary, and two telemetry prompts, before it starts
installing. Some screens appear only when they apply to your device and choices. When OVOS is
already installed, the wizard first asks whether to uninstall or update it. For a
screen-by-screen walkthrough of each of those prompts, with
screenshots, see [The `ovos-installer` Wizard, Screen by Screen](ovos-installer-scenarios.md).

!!! tip "Scripting this instead?"
    A [scenario file](#non-interactive-scenario-install) gives the main wizard answers up
    front, so the installer shows no wizard screen. It has no key for the language, for
    overclocking, or for the Home Assistant address and token. Useful for fleets or CI.

---

## Installation Complete!

OVOS is installed and ready to use. Try saying things like:

- "What's the weather?"


- "What time is it?"


- "Set a timer for 5 minutes."

The joke skill is one of the extra skills. To use "Tell me a joke", turn on `extra-skills` in
the installer.

![Final "installation has been successfully completed" screen with example wake-word commands to try and the path to the installed mycroft.conf](https://gist.github.com/user-attachments/assets/acbc71ed-46aa-4084-8f4c-82c6a2a19d49)

!!! tip "Say the wake word first"
    OVOS only starts listening after it hears its wake word (`hey mycroft` by
    default). Say **"Hey Mycroft"** and wait for the listening sound/prompt
    before speaking your request. A bare "What's the weather?" with no wake
    word first won't be heard. See [Wake-word plugins](wake-word-plugins.md)
    if you want to change it.

### Install more packages later

On a `virtualenv` install, the installer writes a `pip.conf` file into the virtual environment.
It points pip at a copy of the constraints file of your release channel. Every run of that
environment's pip uses it, with no activation and no extra flag:

```bash
~/.venvs/ovos/bin/pip install ovos-skill-application-launcher
```

pip then installs versions that match the channel the device was installed from. Without the
constraints, pip can install an older release of a skill that downgrades `ovos-workshop` or
`ovos-bus-client` under a running `ovos-core`, which then stops working.

At the end of a `virtualenv` install, the installer runs `uv pip check`. If two installed
packages disagree about their dependencies, the installer prints a warning that starts with
"Some installed packages disagree about their dependencies." and names each package. The
install still finishes. Report the warning when you ask for help, because a package that cannot
import the version it was given can make a skill or a pipeline plugin disappear with no log
line.

---

## Post-install tuning

The installer picks sensible defaults, but the best speech plugins vary by language and hardware. After the initial install, review the selected plugins and run `ovos-config autoconfigure --help` to see the language-aware reconfiguration options. Note that the default STT/TTS plugins talk to public community-run servers rather than running locally, unless you chose `local` on the [Speech](ovos-installer-scenarios.md#speech-if-applicable) screen. See [Privacy & Security](privacy-security.md#network-surface-of-a-default-install) for exactly what that means and how to switch to an offline or self-hosted plugin.

The recording below shows this step: the operator runs `ovos-config autoconfigure` in a
terminal. The command needs a language, for example
`ovos-config autoconfigure -l en-us --online --female`. It does not ask for confirmation. It
writes the speech settings into `~/.config/mycroft/mycroft.conf` at once and prints the
result. It does not install plugins. If it reports a missing plugin, install it in the OVOS
virtualenv, then restart OVOS. See [`ovos-config`](config.md#autoconfigure) for all options.

[![Terminal recording of the ovos-config autoconfigure run described above](https://asciinema.org/a/710295.svg)](https://asciinema.org/a/710295)

!!! warning "A second run of the installer rewrites mycroft.conf"
    When you run the installer again, for example to update, it generates `mycroft.conf`
    again. Most of your own changes are lost, including the result of
    `ovos-config autoconfigure`. The installer keeps a few values, such as the `logs` section
    of a `virtualenv` install. On a `local` speech install, it selects the speech plugins and
    models again, and it can replace or remove your `stt` and `tts` sections. An update also
    removes the `open_data` entry of usage telemetry. The installer saves a timestamped backup
    copy next to the file. Before you update, back up `~/.config/mycroft/mycroft.conf`
    (`~/ovos/config/mycroft.conf` for a `containers` install). Then copy your settings back.


---

## Update or uninstall

Run the installer again on the same device. It detects the install and first asks whether to
uninstall. To update, answer **No**, then answer **Yes** to the update question. To uninstall a
`virtualenv` install, answer **Yes** to the first question. To uninstall a `containers` install,
use a [scenario file](#non-interactive-scenario-install) with `uninstall: true` and
`method: containers`, such as
[`scenario-uninstall.yml`](https://github.com/OpenVoiceOS/ovos-installer/blob/main/scenarios/scenario-uninstall.yml).
The **Yes** answer on the uninstall screen does not remove the containers.

You can also pass the uninstall option to the downloaded script:

```bash
sudo sh installer.sh --uninstall
```

The installer then preselects **Yes** on the uninstall screen. With this option, the installer
cannot update. If you answer **No** to the uninstall question and **Yes** to the update question,
it shows the other screens and then removes OVOS. To keep the install, answer **No** to both
questions, or leave the installer from the language screen.

The uninstall deletes your configuration. Do not rely on the installer to keep a copy. Before
you uninstall, copy the folders that you want to keep to a safe place:

- `virtualenv` install: `~/.config/mycroft`, `~/.config/ovos_persona` and
  `~/.local/share/mycroft`. With the `listener` or `server` profile, also copy
  `~/.config/hivemind-core` (the `hivemind-core` configuration), `~/.local/share/hivemind-core`
  (its client database) and `~/.config/hivemind` (its identity keys, which the satellites
  trust). With the `satellite` profile, also copy `~/.config/hivemind`, which holds the identity,
  the access key and the password of the satellite.
- `containers` install: `~/ovos`, and `~/hivemind` if it exists.

See [Backup and Restore](backup-restore.md).

An update rewrites `mycroft.conf`, so back up your own settings first. If
`~/.config/ovos-installer/scenario.yaml` exists, the installer follows that file and does not
ask whether to uninstall or update. With `--uninstall`, it uninstalls even when the file says
`uninstall: false`.

---

## Non-interactive (scenario) install

For scripting or fleet deployment, the installer can run without the TUI by reading a
scenario file from `~/.config/ovos-installer/scenario.yaml`. Example (Docker
containers on a Raspberry Pi with default skills):

```yaml
---
uninstall: false
method: containers       # or "virtualenv"
channel: testing         # or "alpha"
profile: ovos
features:
  skills: true
  extra_skills: false
raspberry_pi_tuning: true
share_telemetry: false        # one-time install report, see Privacy & Security
share_usage_telemetry: false  # ongoing intent-matching reports, kept separate on purpose
```

Key options:

| Key | Meaning |
| --- | --- |
| `uninstall` | `true` to uninstall instead of install |
| `method` | `containers` (Docker or rootless Podman) or `virtualenv` (Python virtual environment) |
| `channel` | Release channel: `testing` or `alpha`. See [Release channels](release-channels.md) for what each one gives you |
| `profile` | `ovos`, `satellite`, `listener`, or `server` |
| `features.*` | `skills`, `extra_skills`, `llm`, `homeassistant`, or `gui`. `gui` applies only to a `virtualenv` install on a Mark II or DevKit with Debian Trixie |
| `hardware` | Optional. `generic`, `mark2`, or `devkit`. A scenario install does not use the automatic Mark II or DevKit detection. It sets up that hardware when this key, or a choice that an earlier interactive run saved, names it. `mark2` and `devkit` apply only on a Raspberry Pi 4. See [Mark 2 Hardware](mark2.md) |
| `raspberry_pi_tuning` | Enable Raspberry Pi performance tuning. A scenario install shows no overclock prompt and, by default, does not overclock. On a Pi, a `virtualenv` install with tuning uses system units |
| `share_telemetry` | One-time install report, sent once when the install finishes ([details](ovos-installer-scenarios.md#anonymous-telemetry)) |
| `share_usage_telemetry` | Configures the *installed, running* assistant to keep reporting intent-matching data afterwards. Not a one-time report ([details](ovos-installer-scenarios.md#anonymous-telemetry)) |
| `speech_engine` | Optional. `public` (the default) uses the community servers. `local` runs speech on the device, with the public servers as a fallback. See [Speech](ovos-installer-scenarios.md#speech-if-applicable) for the requirements |

All of `uninstall`, `method`, `channel`, `profile`, `features`, `raspberry_pi_tuning`,
`share_telemetry`, and `share_usage_telemetry` are **required**. The installer
refuses an incomplete scenario file. It also stops on a key that it does not know.

Ready-made example scenarios live in the
[`scenarios/`](https://github.com/OpenVoiceOS/ovos-installer/tree/main/scenarios)
directory of the repository.

> 💡 **LLM and Home Assistant features.** Setting `features.llm: true` enables the OVOS
> Persona LLM fallback and requires the `llm.api_url`, `llm.key`, and `llm.model` keys
> (an OpenAI-compatible endpoint). `llm.persona` (the system prompt) is optional: the
> installer has a default prompt for spoken answers. The keys `llm.max_tokens`,
> `llm.temperature`, and `llm.top_p` are also optional. The LLM feature works only with the
> `ovos` and `listener` profiles.
>
> A Home Assistant feature also exists, but it has no `homeassistant.*` scenario keys. Set
> `features.homeassistant: true` and export `HOMEASSISTANT_URL` and
> `HOMEASSISTANT_API_KEY`. Then tell `sudo` to keep them, because `sudo` drops exported
> variables by default:
>
> ```bash
> export HOMEASSISTANT_URL=http://homeassistant.local:8123
> read -rs HOMEASSISTANT_API_KEY && export HOMEASSISTANT_API_KEY
> sudo --preserve-env=HOMEASSISTANT_URL,HOMEASSISTANT_API_KEY sh installer.sh
> ```
>
> The Home Assistant feature applies to the `ovos` and `listener` profiles. If either
> variable is empty, the installer skips the Home Assistant skill and shows no error.

> 💡 **Satellite profile.** Deploying `profile: satellite` non-interactively requires a
> `hivemind:` block giving the connection details of the
> [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) server it pairs with:
> `hivemind.host`, `hivemind.port`, `hivemind.key`, and `hivemind.password`:
>
> ```yaml
> profile: satellite
> hivemind:
>   host: 192.168.100.50
>   port: 5678
>   key: 95b774f1e85c2ea8e8a80ac2c5d09c6b
>   password: 255203b3c8a7e59de1d60441a55d4f48
> features:
>   skills: false
>   extra_skills: false
> ```
>
> `hivemind.host` is the address of the machine that runs the HiveMind server
> (`hivemind-core`). Before you install the satellite, run `hivemind-core add-client` on that
> machine. Use the printed Access Key as `hivemind.key` and the Password as
> `hivemind.password`. Then allow the satellite to send speech, with the printed Node ID:
>
> ```bash
> hivemind-core allow-msg recognizer_loop:utterance <node-id>
> hivemind-core allow-msg ovos.utterance.handle <node-id>
> ```
>
> If the server does not allow the topic that the satellite sends, the satellite connects and
> the server refuses all that it says. See [HiveMind agents](hivemind-agents.md) and
> [Composable Deployments](composable-deployments.md).

---

## Troubleshooting

> Something went wrong?

The installer writes its log to `/var/log/ovos-installer.log`, and the Ansible stage writes
`/var/log/ovos-ansible.log`. If an install or an update fails, the logs stay on the device.
A failed uninstall can leave no log, because the uninstall deletes both files.
When you start the installer yourself, it asks before it uploads the log to
[paste.uoi.io](https://paste.uoi.io). When you start it with the command from the
[web wizard](#set-up-from-the-web-wizard), it uploads the log without a question. Before that
automatic upload, it removes known keys and passwords, but paths and device details can stay in
the log. A log that is too large for the automatic upload stays on the device. Share the link
on **[OVOS Chat on Matrix](https://matrix.to/#/!XFpdtmgyCoPDxOMPpH:matrix.org?via=matrix.org)**
so the community can help you.

OVOS is a community-driven project, maintained by volunteers. Feedback, bug reports, and patience are welcome. Report installer bugs in the [ovos-installer issue tracker](https://github.com/OpenVoiceOS/ovos-installer/issues).

!!! tip "Check the install without reading logs"
    Check the services before you read the logs. The command depends on your install:

    - `virtualenv` install on Linux: `systemctl --user list-units 'ovos*' 'hivemind*'`
    - `virtualenv` install on a Raspberry Pi with Raspberry Pi tuning:
      `sudo systemctl list-units 'ovos*' 'hivemind*'`. These installs use system units, and
      the `--user` command does not list them.
    - `containers` install: `docker ps -a` (or `podman ps -a`)
    - macOS: `ovos list`, in a terminal that you open after the install

    On a Linux `virtualenv` install with the `ovos` or `listener` profile,
    `ovos-phal-admin.service` is always a system unit. Check it with
    `systemctl status ovos-phal-admin.service`.

    `ovos.service` is a oneshot meta unit: it reads `active (exited)` even when a child
    service failed. It passes stop and restart to the child units (`PartOf=ovos.service`), but
    not their health. A healthy service unit reads `active running`. A `failed` or
    `activating` unit means something is wrong. See
    [Managing OVOS](https://github.com/OpenVoiceOS/ovos-installer/blob/main/docs/services.md)
    for the commands and
    [Production Operations](production-operations.md#knowing-when-the-assistant-is-actually-ready)
    for the readiness pattern.

---

**Read next:** [Make it yours](personalize.md) · [RaspOVOS image](install-raspovos.md)
**Related:** [Manual & Advanced Install](release-channels.md) · [It's not behaving](everyday-help.md) · [Troubleshooting & Debugging](troubleshooting.md) · [Installer on macOS](https://github.com/OpenVoiceOS/ovos-installer/blob/main/docs/macos.md)
