# Privacy & Security

<!-- agent-hint
covers: network traffic of a default install, offline setup, telemetry, local captures and logs, the bus trust boundary, the skill installer and plaintext secrets
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-installer:ansible/roles/ovos_config/templates/mycroft.conf.j2, OpenVoiceOS/ovos-installer:ansible/roles/ovos_config/tasks/install.yml, OpenVoiceOS/ovos-installer:utils/speech.sh, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/skill_installer.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-PHAL-plugin-system:ovos_PHAL_plugin_system/__init__.py, OpenVoiceOS/ovos-PHAL-plugin-ipgeo:ovos_phal_plugin_ipgeo/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: security-model.md
-->

!!! abstract "In a nutshell"
    OVOS is designed to run locally and without a cloud account, but a **default
    install still talks to the network** for speech recognition and speech
    synthesis unless you change the plugins, and the [messagebus](bus-service.md)
    that skills use to talk to each other has **no authentication**. Anything
    that can reach it, or any skill you install, has full control of the
    assistant. The sections below list what a stock install sends over
    the network, who you're trusting when you install a skill, and how to
    lock things down. See the [Glossary](glossary.md) for unfamiliar terms.

The scope is the **`ovos` profile installed by the [`ovos-installer`](ovos-installer.md)
with its bundled defaults**, the most common path. The installer's code is in the
[ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) repository. Anything below can be
changed by picking different plugins or a different [profile](composable-deployments.md),
so where behavior depends on a choice you made, the text says so instead of
guessing.

None of this is unusual for a local-only Linux service. The trust model below is the same
one any local daemon or dev server has. It mostly starts to matter once you expose a port
to a network you don't control, or install a skill whose source you haven't vetted.

---

## Network surface of a default install

| What | Default behavior | Offline? |
| --- | --- | --- |
| Speech-to-text (STT) | `ovos-stt-plugin-server`, which by default talks to a **public whisper server** run by the OVOS community | **No**, your voice audio leaves the device |
| Text-to-speech (TTS) | `ovos-tts-plugin-server`, which by default talks to a **public TTS server** run by the OVOS community. The voice depends on the language and the install method. For Portuguese (`pt-pt`), a `containers` install selects `ovos-tts-plugin-edge-tts` instead, a plugin for the online speech service of Microsoft Edge | **No**, the text you want spoken leaves the device |
| Translation / language detection | `language.translation_module` defaults to `ovos-translate-plugin-server` and `language.detection_module` to `ovos-lang-detector-plugin-server`, both pointed at **public servers** run by the OVOS community. The declared fallbacks are `ovos-google-translate-plugin` / `ovos-google-lang-detector-plugin` | **No**. Text to be translated or language-detected leaves the device. Self-host [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server) and point the plugins at it, or pick an offline plugin |
| LLM / persona agent engines | No LLM is the default answerer. A stock install does include the persona pipeline and the `Remote Llama` demo persona of [`ovos-openai-plugin`](openai-plugin.md). If you call that persona by name, your words go to a public server (`llama.smartgic.io`). A persona or [LLM transformer](llm-transformers.md) that you configure sends the text to the provider that it points at | Depends on the plugin. Set `"ignore_plugin_personas": true` under `intents.persona` to leave out the demo persona. See [personas](personas.md) and [OpenAI plugin](openai-plugin.md) |
| Wake word | The wake word plugin that the `hotwords` section of `mycroft.conf` names, with a chain of fallback plugins. All of them run fully on-device | **Yes**, once the model file is downloaded on first run |
| Sample upload | Off: `open_data.ww_urls` and `open_data.stt_urls` are not set. See [Wake-word and STT sample capture](#wake-word-and-stt-sample-capture) | **Yes**, nothing is sent until you add a URL |
| Connectivity checks | `network_tests` polls `https://api.ipify.org` (`https://ifconfig.me/ip` on a Mark II or DevKit), `1.1.1.1`, `8.8.8.8`, `http://nmcheck.gnome.org/check_network_status.txt` and `https://checkonline.home-assistant.io/online.txt` to decide whether the device is online and behind a captive portal | **No**, but every URL is a config key. Point `network_tests` at your own infrastructure |
| Internet skills | The installer's default skill set on a `virtualenv` install includes weather, DuckDuckGo, Wolfram Alpha, Wikipedia, wikiHow, IP address and speed test skills. A `containers` install includes weather, DuckDuckGo and Wikipedia. A general question goes to the installed knowledge skills, which query their online services | **No**, the text of your question leaves the device. Uninstall the skills that you do not want |
| Location lookup | `ovos-phal-plugin-ipgeo` gets your public IP address from the `network_tests.ip_url` service: `api.ipify.org`, or `ifconfig.me` on a Mark II or DevKit. It sends that address to `http://ip-api.com` (plain HTTP) to detect your location, when no detected location is stored | **No**. Disable it with `"PHAL": {"ovos-phal-plugin-ipgeo": {"enabled": false}}` |
| Backend / pairing | OVOS is **backendless** by default. There is no backend key in the shipped `mycroft.conf` at all, nothing is paired, and no account exists unless you add one yourself | **Yes** |
| Remote config | No remote service pushes settings into your `mycroft.conf` | **Yes** |
| Update checks | The installer does **not** automatically contact a server. You re-run it manually to check for a newer release | **Yes** |
| Install-time telemetry | One-time, opt-in, see below | Depends on your answer |
| Ongoing usage telemetry | Opt-in, continues to run after install, see below | Depends on your answer |

On the `alpha` channel, the installer shows a
[Speech screen](ovos-installer-scenarios.md#speech-if-applicable) on a capable machine: 64-bit,
with a CPU that the installer detects as capable and at least 7680 MiB of memory. Among
Raspberry Pi boards, only the Pi 5 family qualifies. A new install preselects `local`, so speech
recognition and synthesis run on the device. If local recognition
fails or returns no text, that recording goes to the public servers. A part whose local model
cannot be set up also stays on the public servers. The default `testing` channel uses the public
servers.

!!! warning "Default STT, TTS and translation send your voice and words to a public server"
    On the default `testing` channel, speech recognition, speech synthesis **and** translation /
    language detection are all configured against **public servers operated by
    the OVOS community**, not services running on your device. The one exception is speech
    synthesis on a Portuguese `containers` install, which is configured for the online service of
    Microsoft Edge. If you care about
    audio or text never leaving the machine, switch to an offline plugin. See
    [STT plugins](stt-plugins.md) and [TTS plugins](tts-plugins.md) for the
    offline options (for example `onnx-asr`-based STT or `ovos-tts-plugin-phoonnx`, from the
    [phoonnx](https://github.com/TigreGotico/phoonnx) package, running locally), or point the server plugins at a server you run yourself
    (see [`stt-server`](stt-server.md) / [`tts-server`](tts-server.md)). The same
    applies to `language.translation_module` and `language.detection_module`:
    either self-host a [translate server](translate-server.md) and configure the
    plugins against it, or choose an offline
    [translation plugin](translation-plugins.md).

--8<-- "snippets/community-servers.md"

### A fully offline stack

The plugin catalog pages list the offline alternatives, but assembling all of them into one
working config means cross-referencing several separate pages. Here they are combined
into a single `~/.config/mycroft/mycroft.conf`: offline STT, TTS, VAD, wake word, and
translation/language-detection, all running on-device. It covers speech and language only.
Skills that query online services, the location lookup and the connectivity checks still use
the network.

```jsonc
// ~/.config/mycroft/mycroft.conf: fully offline stack
{
  "stt": {
    "module": "ovos-stt-plugin-onnx-asr"
  },
  "tts": {
    "module": "ovos-tts-plugin-phoonnx"
  },
  "listener": {
    "wake_word": "hey_mycroft",
    "VAD": {
      "module": "ovos-vad-plugin-silero"
    }
  },
  "hotwords": {
    "hey_mycroft": {
      "module": "ovos-ww-plugin-precise-onnx",
      "model": "https://github.com/OpenVoiceOS/precise-lite-models/raw/master/wakewords/en/hey_mycroft.onnx"
    }
  },
  "language": {
    "translation_module": "ovos-translate-plugin-nllb",
    "detection_module": "ovos-lang-detector-fasttext-plugin"
  }
}
```

Install the six plugins first — note the one naming trap: the TTS module
`ovos-tts-plugin-phoonnx` ships in the pip package **`phoonnx`**, not under its
module name (every other entry's pip name matches its module name). The STT plugin needs
its `[cpu]` extra for the ONNX runtime, and `phoonnx` needs its `[espeak]` extra for eSpeak
voices. The NLLB-200 model weights are
[CC-BY-NC-4.0](https://creativecommons.org/licenses/by-nc/4.0/), for non-commercial use only.

The fastText plugin needs a C++ compiler, because `pip` builds `fasttext` from source. On Debian and
Ubuntu, install the build tools with `sudo apt install build-essential python3-dev`.

On a `virtualenv` install from the `alpha` channel, install them into the OVOS environment (see
[Install more packages later](ovos-installer.md#install-more-packages-later)):

```bash
~/.venvs/ovos/bin/pip install -U --pre "phoonnx[espeak]" "ovos-stt-plugin-onnx-asr[cpu]" \
            ovos-vad-plugin-silero ovos-ww-plugin-precise-onnx \
            ovos-translate-plugin-nllb ovos-lang-detector-fasttext-plugin "numpy<2"
```

Use Python 3.11 or 3.12. The fastText detector
[fails with NumPy 2](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin/issues/33),
so the command pins `numpy<2`.

!!! warning "Alpha channel only"
    The `[cpu]` extra exists from `ovos-stt-plugin-onnx-asr` 1.0.0a1. The pip of a `testing`
    channel install holds this plugin below 1.0.0, so there the command installs a version
    that has no `[cpu]` extra. The `[espeak]` extra of `phoonnx` is also in prereleases only:
    stable `phoonnx` 1.3.3 does not have it.

!!! warning "'Offline' means no network at inference time — first run still downloads models"
    `ovos-stt-plugin-onnx-asr`, `phoonnx`, the NLLB translation plugin, and the fastText
    language detector all fetch their model weights from the network **once, on first
    use**, then cache them locally — the same first-run pattern as the wake-word model.
    Provision the device online first (trigger each plugin once), and only then take it
    fully offline; a first run on an airgapped machine fails or hangs instead of working.

!!! warning "A new run of the installer writes `mycroft.conf` again"
    The installer builds the file from its template. Your network, privacy and security
    settings in the file are replaced, `allow_pip: false` included. Only the logging settings,
    the homescreen skill id (`gui.idle_display_skill`), and the `stt` and `tts` sections of an
    install with `local` speech, can stay. The installer keeps a backup copy next to the file.
    After each run, apply your settings again and check them.

The configuration above has no LLM or persona settings, because no LLM answers your questions
by default. See [LLM transformers](llm-transformers.md) and [personas](personas.md).
If you do want one, it's still possible to keep the whole stack offline: point it at a
**local** model (for example one served by `llama.cpp` on the same machine) instead of a
cloud provider, so the query and conversation text never leave the device.

!!! tip "depends on selected profile"
    A `server` or `satellite` install ([composable deployments](composable-deployments.md))
    changes which of these components even run on this particular device. The
    table above describes the all-in-one `ovos` profile.

### Point a device at your own LAN servers

If you run your own [STT server](stt-server.md) and [TTS server](tts-server.md) on a
machine on your local network (say `192.168.1.50`), keep speech and translation traffic off
the public internet without giving up the server model. All the companion plugins go in the same
`~/.config/mycroft/mycroft.conf`, but note the client-side config keys differ: the STT
plugin uses `urls` (a list), the TTS plugin uses `host`.

```jsonc
// ~/.config/mycroft/mycroft.conf: LAN speech backend at 192.168.1.50
{
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["http://192.168.1.50:8080/stt"]
    }
  },
  "tts": {
    "module": "ovos-tts-plugin-server",
    "ovos-tts-plugin-server": {
      "host": "http://192.168.1.50:9666"
    }
  },
  "language": {
    "ovos-translate-plugin-server": {"host": "http://192.168.1.50:9686"},
    "ovos-lang-detector-plugin-server": {"host": "http://192.168.1.50:9686"}
  }
}
```

The `language` block needs a [translate server](translate-server.md) on the same machine, with
a translation engine and a language detection engine. Without the block, translation and
language detection still use the public servers.

After saving the file, restart the client. On raspOVOS, use `ovos-restart`. On a Linux
`virtualenv` install, use `systemctl --user restart ovos.service`, or
`sudo systemctl restart ovos.service` on a Raspberry Pi with the installer's tuning. The server
plugins log the server URL of a successful request only at `DEBUG` level. To confirm where the
requests go, set `"log_level": "DEBUG"` in
`mycroft.conf`, restart, speak one command and search the voice and audio logs for
`192.168.1.50`. Then set the level back to `INFO`. See
[satellites: thin clients + a shared speech backend](satellites.md#thin-clients-a-shared-speech-backend)
for the server-side Docker Compose setup.

---

## Install-time telemetry vs. ongoing usage telemetry

The installer asks two separate yes/no questions, and they are easy to
conflate because both are about "sharing anonymous data." They are not the
same thing:

- **Install-time telemetry** (`share_telemetry`) is a **one-time** report sent
  when the installer finishes: things like CPU architecture, OS, the chosen
  channel/profile, and which features were enabled. It is sent once, during
  installation, to a metrics endpoint run by the community, and nothing about
  this is ongoing. See the field table on the
  [installer page](ovos-installer-scenarios.md#anonymous-telemetry) for the exact list.
- **Ongoing usage telemetry** (`share_usage_telemetry`) is different. Saying
  yes here adds an `open_data.intent_urls` entry to your installed
  `mycroft.conf`. The **running assistant** then sends a report to
  `https://metrics.openvoiceos.pt/intents` for each command that the intent pipeline
  matches, for as long as the entry stays in the file. Each report contains **the text of
  what you said**, the matched intent and its data, and the language. The collected data is
  published on the [Open Data portal](https://metrics.openvoiceos.pt). If you want telemetry to
  really stop after installation, decline both prompts, or set both
  `share_telemetry: false` and `share_usage_telemetry: false` if you use a
  [scenario file](ovos-installer.md#non-interactive-scenario-install).

!!! warning "Alpha channel only"
    A prerelease `ovos-core` also sends the intent pipeline and the `ovos-core` version in each
    report. The stable release sends neither.

In the interactive installer, both screens preselect **yes**. Select **no** on each screen to
decline. A scenario file sends nothing unless it sets a value to `true`, and the example
scenarios in the installer repository set both to `true`. A run on an existing install does not
show these screens and sends no install report. That run also writes `mycroft.conf` without the
`open_data` entry.

The `country` field of the install-time report does not come from any setting you type in. If
you accept install-time telemetry, the installer finds your country with a request to
`http://ip-api.com/json`, which sends your IP address over plain HTTP. Each install run also sends
a request to the same address to detect your timezone, even if you decline telemetry.

---

## Wake-word and STT sample capture

[`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) can capture the audio samples it hears — wake-word
detections and transcribed utterances — to **local disk**, gated by the
`listener.record_wake_words` and `listener.save_utterances` config keys (both
off by default).

!!! warning "Alpha channel only"
    The prerelease listener has an opt-in upload (`ovos_dinkum_listener/opendata.py`). It sends
    each wake-word sample to every URL in `open_data.ww_urls`, and each utterance's audio and
    transcript to every URL in `open_data.stt_urls`, for example an
    [ovos-opendata-server](https://github.com/OpenVoiceOS/ovos-opendata-server) instance. It
    sends `open_data.api_key` as the `X-API-Key` header when set. The upload does not depend on
    the two local-capture keys. The shipped configuration has no `ww_urls` or `stt_urls`, so
    nothing is uploaded until you add a URL. The stable listener has no upload.

---

## What is written to disk

Separate from what goes over the network, the listener can write captured audio to
local storage. The relevant paths sit under the listener's `save_path`, which defaults
to `~/.local/share/mycroft/listener/`.

| Path | Written when | Config key |
| --- | --- | --- |
| `<save_path>/wake_words/` | Only if `listener.record_wake_words` is enabled | `listener.record_wake_words` (off by default) |
| `<save_path>/utterances/` | Only if `listener.save_utterances` is enabled | `listener.save_utterances` (off by default) |
| `<save_path>/recordings/` | Whenever a recording session runs | none, always written |

There is no "export all my data" command. To export or erase your data by hand, copy or delete
these directories of a `virtualenv` install:

- `~/.local/share/mycroft/` (listener captures, skill files)
- `~/.local/state/mycroft/` (logs, which contain the text of your commands)
- `~/.local/state/mycroft-persistent/` and `~/.local/state/mycroft-persistent-log-backups/`
  (copies of the logs, on a Raspberry Pi with the installer's tuning)
- `~/.config/mycroft/` (configuration and skill settings)
- `~/.config/ovos_persona/` (persona files, which can contain API keys)
- `~/.cache/mycroft/` (cache)

The systemd journal also holds the service logs. A `containers` install keeps the
configuration under `~/ovos/config/`, the data directory under `~/ovos/share/` and temporary
files under `~/ovos/tmp/`. Listener captures, caches and models are in container volumes.

[`ovos-PHAL-plugin-system`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system) answers the
bus message `system.factory.reset`. It deletes the cache, data, log and `mycroft.conf` files
of the account that runs the plugin, then asks for a reboot. It does not delete skill
settings. On a `virtualenv` install, the plugin runs as root but uses your configuration and
cache directories. It deletes your `mycroft.conf` and cache, and the data and log directories
of root. Delete your own data and logs by hand. Nothing separates the data of one household
member from the data of another.

Because `record_wake_words` and `save_utterances` are off by default, a stock install does
**not** save the **audio** of wake-word detections or spoken commands. It does save the
**text**. At the default `INFO` level, `ovos-core` logs each utterance and `ovos-audio` logs
each spoken reply. A `virtualenv` install writes these logs to `~/.local/state/mycroft/` and
to the systemd journal. A `containers` install writes them to the container logs. Treat the
logs as private data.

A **recording session**, the dictation-style listener state a skill enters to capture a
block of audio rather than the normal wake-word-then-command flow, is different. It
writes the captured audio as a `.wav` plus a JSON sidecar of its metadata into
`<save_path>/recordings/`, and this does not depend on the two keys above. Nothing prunes
that directory, so the files stay until you remove them. On shared or multi-user devices,
audit and clear it as part of your routine, and set restrictive permissions on `save_path`.

---

## The messagebus is a trust boundary, not a security boundary

Everything inside OVOS (skills, plugins, the voice pipeline) talks over the
local [messagebus](bus-service.md). A `containers` install runs the Python server
[ovos-messagebus](https://github.com/OpenVoiceOS/ovos-messagebus). A `virtualenv` install runs
[ovos-rust-messagebus](https://github.com/OscillateLabsLLC/ovos-rust-messagebus). See
[the security model](security-model.md) for the full trust model.

!!! danger "The bus has no authentication and no encryption"
    Any process that can open a WebSocket connection to the bus (port 8181) has
    full control of the assistant. It can trigger any skill, read everything
    crossing the bus, and, through plugins that expose subprocess or file
    access, potentially run arbitrary code.

    !!! warning "Alpha channel only"
        The prerelease Python `ovos-messagebus` serves `wss://` when `websocket.ssl` is `true`. TLS
        encrypts the connection. It does not add authentication. The stable release has no TLS.
        The Rust server of a `virtualenv` install has no TLS and ignores this setting.

    The bus binds to `127.0.0.1` in the `ovos-config` defaults and in a
    `virtualenv` install. A `containers` install binds it to `0.0.0.0`, so every
    host on your network can reach it. To restrict it, run the installer with
    `OVOS_INSTALLER_MESSAGEBUS_HOST=127.0.0.1` each time, or block port 8181
    with a firewall.

    This is not limited to skill behavior. The `ovos-installer` enables
    `ovos-PHAL-plugin-system` as an [AdminPHAL](phal.md#security-model) plugin,
    which runs as root (in a privileged container on a `containers` install).
    The plugin accepts unauthenticated bus messages that reboot, shut down or
    factory-reset the system, or turn on the SSH service. On a `virtualenv`
    install, these act on your machine. An exposed bus is a root-privileged
    attack surface, not just an assistant-control one.

    Never bind the bus to `0.0.0.0` or port-forward it to the internet. For
    remote access (satellites, phones, other rooms) use
    [HiveMind](hivemind-agents.md) instead
    ([HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)),
    which adds authentication and encryption on top of the same bus protocol.

## Skills are not sandboxed

There is no sandbox, permission model, or capability system for skills.
**Installing a skill means running arbitrary Python code as the OVOS user**,
with the same filesystem and network access as the rest of the assistant.
This is exactly like installing a Python package from PyPI or `pip install`ing
something from GitHub, because that is literally the mechanism (see
[Skill Installer](skill-installer.md)). Only install skills whose source you
trust, the same way you'd vet any other code you run.

### `allow_pip` + the unauthenticated bus is a remote-code-execution chain

The `skills.installer.allow_pip` config key guards the
[Skill Installer](skill-installer.md#configuration). The `ovos-config` defaults leave it off,
but the `ovos-installer` writes `allow_pip: true` into `mycroft.conf` on x86-64 and ARM64
machines, for every profile except `server`. To turn it off, set `skills.installer.allow_pip`
to `false` in `mycroft.conf` and restart OVOS. Do this again after each new run of the installer.

With `allow_pip` on **and** a bus that someone untrusted can reach (bound to `0.0.0.0`,
exposed through port-forwarding, or reachable on a shared/untrusted network), you have a
remote-code-execution chain. Anyone who can speak to the bus can send `ovos.skills.install`
with a `https://github.com/` repository URL, or `ovos.pip.install` with any package list, and
OVOS installs it. Treat `allow_pip: true` as equivalent to giving bus access root-equivalent
power over the device, and only combine it with a bus that is kept strictly local.

---

## `mycroft.conf` can contain plaintext secrets

Credentials for cloud integrations are stored **as plaintext**. There is no secrets manager or
encryption layer. `mycroft.conf` is not the only file that holds them. Protect all of these:

- `~/.config/mycroft/mycroft.conf`: an
  [`ovos-opendata-server`](https://github.com/OpenVoiceOS/ovos-opendata-server)
  `open_data.api_key` and the plugin credentials that you add (see
  [Configuration Management](config.md#file-locations))
- `~/.config/ovos_persona/*.json`: LLM API keys (`key`), including the
  `ovos-installer-llm.json` file that the installer writes
- `~/.config/mycroft/skills/*/settings.json`: skill tokens, including the Home Assistant
  access token that the installer writes
- your installer scenario file, if it contains `llm.key`

A `containers` install keeps the configuration under `~/ovos/config/`.

!!! warning "Treat these files like credentials files"
    - Keep restrictive file permissions on them (for example
      `chmod 600 ~/.config/mycroft/mycroft.conf`) if the account is shared with anyone else.
    - **Don't sync them as part of your dotfiles** to a public repository. A
      search of public repositories for API keys and tokens is exactly how
      these things leak. If you version-control your dotfiles, exclude these
      files (or template them and inject secrets from an untracked source) instead
      of committing them directly.
    - Anyone with read access to the device's filesystem can read these values. A bus client
      that can install packages (see `allow_pip` above) can run code that reads them too.

---

## Summary checklist

- [ ] Decide whether public STT/TTS servers are acceptable for your use case.
      switch to offline or self-hosted plugins if not ([STT plugins](stt-plugins.md),
      [TTS plugins](tts-plugins.md)).
- [ ] Keep the messagebus bound to `127.0.0.1`. Never expose port `8181`
      directly to the internet ([Bus Service](bus-service.md)).
- [ ] On a `containers` install, set the bus host to `127.0.0.1`. The installer's default for
      containers is `0.0.0.0`.
- [ ] Set `gui_websocket.host` to `127.0.0.1` in your `mycroft.conf`. The stable `ovos-config`
      release ships `0.0.0.0`. Widen it only behind a VPN or an authenticating proxy. That
      socket carries the same authority as the bus ([GUI Service](gui-service.md)).
- [ ] Point `network_tests` at your own infrastructure if the default connectivity
      probes are not acceptable.
- [ ] Audit and clear `~/.local/share/mycroft/listener/recordings/` on shared
      devices. Nothing prunes it.
- [ ] Set `allow_pip` to `false` unless you specifically need runtime skill
      installation (the installer turns it on), and never combine it with a non-local bus
      ([Skill Installer](skill-installer.md)).
- [ ] Only install skills whose source you trust. There is no sandbox.
- [ ] Protect the file permissions of `mycroft.conf`, persona files and skill settings, and
      keep them out of shared dotfile repositories.
- [ ] Decide independently on install-time telemetry and ongoing usage
      telemetry. They are separate opt-ins ([installer telemetry](ovos-installer-scenarios.md#anonymous-telemetry)).
- [ ] For remote/multi-room setups, use [HiveMind](hivemind-agents.md) instead
      of exposing the bus directly.

Found an actual vulnerability rather than a documentation gap? Do not put the details in a
public issue. If the Security tab of the affected repository on
[github.com/OpenVoiceOS](https://github.com/OpenVoiceOS) has a **Report a vulnerability**
button, use it to report privately. If it has no button, open an issue that only asks a
maintainer for a private contact.

---
**Read next:** [STT Server](stt-server.md)
**Related:** [Production Operations](production-operations.md) · [Server Compatibility Layers](server-compat-layers.md) · [HiveMind](hivemind-agents.md) · [MessageBus Service](bus-service.md)
