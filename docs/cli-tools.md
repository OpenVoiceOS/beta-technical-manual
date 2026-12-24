# Command-line Tools
<!-- agent-hint
covers: The console commands of the OVOS packages and companion tools: what each does, which package ships it, and which take --help.
source: OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/scripts.py, OpenVoiceOS/ovos-utils:ovos_utils/log_parser.py, OpenVoiceOS/ovos-busmon:ovos_busmon/service.py, OscillateLabsLLC/ovos-skill-config-tool:ovos_skill_config/main.py, OpenVoiceOS/ovoscope:ovoscope/cli.py, OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-messagebus:pyproject.toml, OpenVoiceOS/ovos-dinkum-listener:pyproject.toml, OpenVoiceOS/ovos-audio:pyproject.toml, OpenVoiceOS/ovos-gui:pyproject.toml, OpenVoiceOS/ovos-PHAL:pyproject.toml, OpenVoiceOS/ovos-media:ovos_media/__main__.py, OpenVoiceOS/ovos-ocp-audio-plugin:pyproject.toml
generated: partly. tools/gen_reference.py writes each section that has an auto-generated comment
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: config.md
-->

!!! abstract "In a nutshell"
    Installing OVOS also installs a handful of **terminal commands**: small programs you run from
    a shell to configure the assistant, poke a running system ("say this", "listen now"), read the
    logs, or launch the individual services by hand. Below is a catalog of the ones from the core
    OVOS packages and some companion tools: what each does, and which package ships it.
    The [RaspOVOS image](install-raspovos.md) adds its own extra convenience commands on top. See
    the [Glossary](glossary.md) for unfamiliar terms.

Each command below is a console-script entry point, so it is on your `PATH` when its package is
installed. `ovos-busmon`, `ovoscope` and the community package `ovos-skill-config-tool` are not
part of a standard OVOS install. Install each one separately.

`ovos-config`, `ovos-logs` and `ovoscope` take `--help`, which gives the list of options for your
version. The service commands and web UIs ignore arguments, so `--help` starts the program.

!!! warning "Alpha channel only"
    In the prerelease channel, `ovos-core` and the four `ovos-bus-client` commands also take
    `--help` (`pip install -U --pre ovos-core ovos-bus-client`).

---

## Configuration: `ovos-config`

Shipped by **[`ovos-config`](config.md)**. Inspect and edit the layered
[configuration](config.md) without hand-editing JSON.

| Command | What it does |
|---|---|
| `ovos-config show` | Print the merged configuration as a table. |
| `ovos-config get -k <key>` | Read the value(s) at a key or key path (e.g. `-k /tts/module`). A loose key name lists every match. Each part of a path matches as a substring, so `/tts/module` also matches `tts.fallback_module`. |
| `ovos-config set -k <key> -v <value>` | Change a key that exists in the merged configuration, and write it to the user file. `set` cannot add a key. When more than one key matches, the command asks which one to change, also with `-v`. Omit `-v` to be prompted for the value. See [Configuration](config.md#config-layer-stack) for the file it writes. |
| `ovos-config autoconfigure -l <lang>` | Write default settings for a language to your user configuration. `--lang`/`-l` is required. **The command replaces the `tts` and `stt` sections of the user file, also without `--male` or `--female`.** It sets `lang` and merges the settings for that language, for example units, date and time formats and hotwords. `--platform`/`-p` also merges the settings for a device (`rpi3`/`rpi4`/`rpi5`/`linux`/`mac`). Select `--online`/`-on`, `--offline`/`-off`, or `--hybrid`/`-hy` (offline TTS + online STT: the default when none is given). Add `--male`/`-m` or `--female`/`-f` to select the TTS voice. `--gpu`/`-g` selects GPU plugin variants (offline only, not on Raspberry Pi). Back up the user file first if you changed it by hand. |
| `ovos-config telemetry --enable` / `--disable` | Opt in or out of intent telemetry. When it is on, `ovos-core` sends the text of each request that a pipeline matches to each address in `open_data.intent_urls`. It also sends the intent name, the language and the match data. See [Privacy & Security](privacy-security.md). |

!!! warning "Alpha channel only"
    `--platform termux` is in the `ovos-config` prerelease (`pip install -U --pre ovos-config`). A
    stable `ovos-config` rejects that value.

`ovos-config autoconfigure --help` is the recommended first stop after an install to set
language-appropriate defaults. See the full generated
[`ovos-config --help` output](#command-help-output-generated) below.

---

## Talking to a running OVOS: `ovos-bus-client`

Shipped by **[`ovos-bus-client`](core-libraries.md#ovos-bus-client)**. These emit messages to a *running*
OVOS over the [messagebus](bus-service.md). They help with testing, scripting, and debugging.

| Command | What it does |
|---|---|
| `ovos-listen` | Trigger the microphone to start listening, as if the wake word had fired. |
| `ovos-speak "<phrase>"` | Make OVOS speak a phrase out loud. |
| `ovos-say-to "<phrase>"` | Inject an utterance into the pipeline as if the user had said it. |
| `ovos-simple-cli` | Type requests to the assistant from the terminal. Each line is sent as an utterance. The command does not print the replies. The assistant speaks them, and [`ovos-busmon`](troubleshooting-bus.md) shows them. Type `:exit` to quit. |

`ovos-speak`, `ovos-say-to` and `ovos-simple-cli` accept a language tag as an optional last
argument, for example `ovos-say-to "que horas são" pt-PT`. Without it, they use `lang` from the
configuration.

!!! warning "Alpha channel only"
    The `--help` option of the four `ovos-bus-client` commands is in the prerelease
    (`pip install -U --pre ovos-bus-client`). A stable install reads `--help` as the phrase or the
    language, and `ovos-listen --help` starts the microphone.

---

## Reading the logs: `ovos-logs`

Shipped by **[`ovos-utils`](core-libraries.md#ovos-utils)**. A helper for slicing and filtering the OVOS
[log files](troubleshooting.md#where-the-logs-live) without wrestling with `grep`/`tail`.

| Command | What it does |
|---|---|
| `ovos-logs slice` | Extract a time-bounded slice across the logs (`--start` / `--until`). |
| `ovos-logs list` | List messages filtered by level (`--error`, `--warning`, `--exception`, `--debug`). The command accepts `--start` and `--until`, but they do not filter the list. Use `ovos-logs slice` to select by time. |
| `ovos-logs show -l <log>` | Print one named log (e.g. `skills`, `bus`, `audio`). |
| `ovos-logs reduce` | Reduce the logs to a given `--size` (bytes), or remove the entries before a `--date`, to reclaim space. **With neither option it empties all the log files.** Use `-l <log>` to limit it to the logs that you name. |

See the full generated [`ovos-logs --help` output](#command-help-output-generated) below.

---

## Watching the bus: `ovos-busmon`

Shipped by **[`ovos-busmon`](https://github.com/OpenVoiceOS/ovos-busmon)**. A small web app that
connects to the [messagebus](bus-service.md) and streams every message live to a browser tab, in
one filterable, searchable timeline.

| Command | What it does |
|---|---|
| `ovos-busmon` | Start the web UI (default `http://127.0.0.1:8005`), connecting outward to a messagebus at `localhost:8181`. |

See [Watching the Bus: `ovos-busmon`](troubleshooting-bus.md)
for installation, configuration variables, security notes, and a walkthrough.

---

## Configuring skill settings from a browser: `ovos-skill-config-tool`

A community-built web UI, **[OVOS Skill Config Tool](https://github.com/OscillateLabsLLC/ovos-skill-config-tool)**,
for editing installed skills' settings without hand-editing `settings.json`.

| Command | What it does |
|---|---|
| `ovos-skill-config-tool` | Start the web UI. By default it listens on all network interfaces (`0.0.0.0:8000`) with the login `ovos` / `ovos`. Set `OVOS_CONFIG_USERNAME` and `OVOS_CONFIG_PASSWORD` to change the login. Set `CONFIG_HOST=127.0.0.1` to accept only local connections. |

See [Skill Settings → Web-Based Settings UI](skill-settings.md#web-based-settings-ui-community)
for installation and credential configuration.

---

## Testing skills offline: `ovoscope`

Shipped by **[`ovoscope`](https://github.com/OpenVoiceOS/ovoscope)**. Runs an in-process, mocked
assistant that loads real skills and the real intent-matching engines without audio hardware, so a
bug can be captured once and replayed instead of re-triggered on real hardware.

| Command | What it does |
|---|---|
| `ovoscope record --utterance <text> --output <file>` | Capture a fixture, optionally `--live` from a running OVOS instance. |
| `ovoscope run <fixture>` | Replay a fixture and exit non-zero on failure. |
| `ovoscope diff <a> <b>` | Compare two fixture files. |

`ovoscope` also has `validate`, `coverage` and `bus-coverage`. The
[CLI reference](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/cli.md) describes the
subcommands.

!!! warning "Alpha channel only"
    The `golden`, `generate` and `known-misroutes` subcommands are in the `ovoscope` prerelease
    (`pip install -U --pre ovoscope`). A stable `ovoscope` does not have them.

See the [ovoscope guide](ovoscope-overview.md) for the full workflow, including `End2EndTest` for
writing an assertion once a fixture is captured.

---

!!! note "HiveMind CLI tools"
    HiveMind has its own CLI tools: `hivemind-core` (package
    [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core)) and `hivemind-client`
    (package [`hivemind-bus-client`](https://github.com/JarbasHiveMind/hivemind-websocket-client)).
    See [HiveMind Agents](hivemind-agents.md) and the
    [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/).

---

## Running the services by hand

Each core OVOS service is normally started by your service manager (systemd, the
[ovos-installer](ovos-installer.md), or Docker). Every one also has a console script, so you
can launch it directly. This is useful for debugging or minimal/headless setups. For running a
service from an editable checkout of its own repo while fixing a bug in it, see
[Development Environment](dev-environment.md).

| Command | Service | Package |
|---|---|---|
| `ovos-core` | The skills service ([ovos-core](core.md)) | [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) |
| `ovos-messagebus` | The [messagebus](bus-service.md) server | [`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus) |
| `ovos-dinkum-listener` | The [speech/listener service](speech-service.md) | [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) |
| `ovos-audio` | The [audio service](audio-service.md): TTS and sound playback (and the legacy media audioservice) | [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) |
| `ovos_PHAL` | The [PHAL service](phal.md): hardware plugins | [`ovos-PHAL`](https://github.com/OpenVoiceOS/ovos-PHAL) |
| `ovos_PHAL_admin` | The [PHAL](phal.md) service for plugins that need root | [`ovos-PHAL`](https://github.com/OpenVoiceOS/ovos-PHAL) |
| `ovos-gui-service` | The [GUI service](gui-service.md) | [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) |
| `ovos-gui-debug-tui` | A terminal viewer for GUI state, for debugging | [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) |
| `ovos-intent-service` | The [intent service](intent-service.md), run standalone | [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) |
| `ovos-skill-installer` | The [skill installer](skill-installer.md), run standalone | [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) |
| `ovos-ocp-standalone` | The [OCP media player](ocp-audio-plugin.md#standalone-mode), run standalone | [`ovos-plugin-common-play`](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin) |

The commands `ovos-intent-service` and `ovos-skill-installer`, and the options below, need `ovos-core`
2.1.0 or higher. The stable [constraints file](release-channels.md) installs `ovos-core` 1.3, which
does not have them.

`ovos-core` starts its own intent service and skill installer. Before you run
`ovos-intent-service` or `ovos-skill-installer` as a separate process, start the skills service
with `python -m ovos_core --disable-intent-service` or `python -m ovos_core --disable-installer`.
`python -m ovos_core` also accepts `--disable-file-watcher`, `--disable-skill-api` and
`--disable-event-scheduler`.

!!! warning "Alpha channel only"
    The `ovos-core` command reads these options in the prerelease (`pip install -U --pre ovos-core`).
    A stable `ovos-core` command ignores them and starts every part.

!!! warning "Alpha channel only"
    `ovos-media` starts the [ovos-media](ovos-media.md) playback service (opt-in). The package
    [`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) publishes prerelease versions only
    (`pip install -U --pre ovos-media`) and is not part of a standard OVOS install. The command
    takes `--help`.

---

## Related Pages

- [ovos-config](config.md): the configuration system the `ovos-config` CLI edits.
- [ovos-bus-client Overview](core-libraries.md#ovos-bus-client): the library behind the `ovos-*` bus commands.
- [Where the logs live](troubleshooting.md#where-the-logs-live): the log files that `ovos-logs` reads.
- [ovos-docs-viewer](docs-viewer.md): the in-terminal documentation browser.
- [RaspOVOS helper commands](raspovos-commands-reference.md#helpful-commands): extra CLIs added by the RaspOVOS image.

---

## Command Help Output (Generated)

<!-- BEGIN GENERATED: cli-help-output -->
<!-- This section is auto-generated by tools/gen_reference.py from the upstream source of truth. Do not hand-edit. Re-run the script instead. -->
??? example "`ovos-config --help`"

    ```text
    Usage: ovos-config [OPTIONS] COMMAND [ARGS]...                                 
                                                                                    
                                                                                    
     Small helper tool to quickly show, get or set config values                    
     `ovos-config [COMMAND] --help` for further information about the specific      
     command ARGUMENTS                                                              
                                                                                    
    ╭─ Options ────────────────────────────────────────────────────────────────────╮
    │ --help  Show this message and exit.                                          │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ Show configuration tables (Joined/User/System/Assistant) ───────────────────╮
    │ show    By ommiting a specific configuration a joined configuration table is │
    │         shown. (which is the one ultimately gets loaded by ovos)             │
    │         Based on this consideration you can further trim the table by        │
    │         section.                                                             │
    │         If the sections are unknown you may want to list them.               │
    │         Examples:                                                            │
    │         ovos-config show                                    # shows all the  │
    │         configuration values in a table format                               │
    │         ovos-config show -s -l                              # shows the      │
    │         sections of the system configuration                                 │
    │         ovos-config show -u --section base                  # shows only the │
    │         base (ie. top level) values of the user configuration                │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ Get specific key(s) ────────────────────────────────────────────────────────╮
    │ get    Search for config keys in the (joined) configuration                  │
    │        Meant to either loosely search for keys resp. parts thereof or        │
    │        specific dictionary paths (form: `/path/to/key`)                      │
    │        The loose search will output a list of found keys - if there are      │
    │        multiple - that match the query (full or in part)                     │
    │        The strict search performs a query to a specific path and will only   │
    │        output the value. (usefull for shell scripting)                       │
    │        Examples:                                                             │
    │        ovos-config get -k lang                              # get all lang   │
    │        key values across the configuration                                   │
    │        ovos-config get -k /tts/module                       # get the key at │
    │        the position specified                                                │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ Setting user values ────────────────────────────────────────────────────────╮
    │ set      Sets a config key in the user configuration                         │
    │          Loosely searches a config key and if multiple are found asks which  │
    │          key and value should be written.                                    │
    │          The user may pass a value to bypass prompting.                      │
    │          Examples:                                                           │
    │          ovos-config set -k gui                              # lists all     │
    │          config keys containing "gui" (either as endpoint or in path),       │
    │                                                              # let the user  │
    │          choose the specific key and asks for the value                      │
    │          ovos-config set -k blacklisted_skills -v myskill    # Adds          │
    │          "myskill" as an blacklisted skill                                   │
    │                                                              # Since this is │
    │          a pretty specific key and a value is passed, the user won't be      │
    │          prompted                                                            │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ Commands ───────────────────────────────────────────────────────────────────╮
    │ autoconfigure  Automatically configures the language, STT, and TTS settings  │
    │                based on user input.                                          │
    │ telemetry      Enable intent telemetry upload for the opendata initiative.   │
    │                OpenData can be seen live at https://metrics.openvoiceos.pt   │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ```

??? example "`ovos-logs --help`"

    ```text
    Usage: ovos-logs [OPTIONS] COMMAND [ARGS]...                                   
                                                                                    
      Small helper tool to quickly navigate the logs, create slices and quickview   
     errors                                                                         
     ovos-logs [COMMAND] --help for further information about the specific command  
     ARGUMENTS                                                                      
                                                                                    
    ╭─ Options ────────────────────────────────────────────────────────────────────╮
    │ --help  Show this message and exit.                                          │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ Slice logs by time ─────────────────────────────────────────────────────────╮
    │ slice    Optionally define start (-s) and the time until (-u) the slice      │
    │          should be limited to.                                               │
    │          Different logs can be included using the -l option. If not          │
    │          specified, all logs will be included.                               │
    │          Optionally the directory where the logs are stored (-p) and the     │
    │          file where the slices should be dumped (-f) can be specified.       │
    │                                                                              │
    │          ▌ Examples:                                                         │
    │          ▌ ovos-logs slice                                            #      │
    │          ▌ Slice all logs from service start up until now                    │
    │          ▌ ovos-logs slice -s 01-12-2023 -u '01-12-2023 17:00:20'     #      │
    │          ▌ Slice all logs from the start of december the first until         │
    │          ▌ 17:00:20                                                          │
    │          ▌ ovos-logs slice -l bus -l skills -f ~/myslice.log          #      │
    │          ▌ Slice skills.log and bus.log from service start up until now      │
    │          ▌ and dump it to the file ~/myslice.log                             │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ List logs by severity ──────────────────────────────────────────────────────╮
    │ list    Log level has to be specified.                                       │
    │         Optionally define start (-s) and the time until (-u) the slice       │
    │         should be limited to.                                                │
    │         Different logs can be included using the -l option. If not           │
    │         specified, all logs will be included.                                │
    │         Optionally the directory where the logs are stored (-p) and the file │
    │         where the slices should be dumped (-f) can be specified.             │
    │                                                                              │
    │         ▌ Examples:                                                          │
    │         ▌ ovos-logs list -x                                           #      │
    │         ▌ List all exceptions from service start up until now                │
    │         ▌ ovos-logs list -e -w -s 01-12-2023 -u '01-12-2023 17:00:20' #      │
    │         ▌ List all errors and warnings from the start of december the        │
    │         ▌ first until 17:00:20                                               │
    │         ▌ ovos-logs list -x -l bus -l skills -f                       #      │
    │         ▌ List all exceptions from skills.log and bus.log and dump it to     │
    │         ▌ the file ~/list_xxx_xxx.log                                        │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ Downsize logs ──────────────────────────────────────────────────────────────╮
    │ reduce  Reduce logs to a given size (in bytes) or remove entries before a    │
    │         given date.                                                          │
    │         Different logs can be included using the -l option. If not           │
    │         specified, all logs will be included.                                │
    │         Optionally the directory where the logs are stored (-p) can be       │
    │         specified.                                                           │
    │                                                                              │
    │         ▌ Examples:                                                          │
    │         ▌ ovos-logs reduce                                            #      │
    │         ▌ Reduce all logs to 0 bytes                                         │
    │         ▌ ovos-logs reduce -s 1000000                                 #      │
    │         ▌ Reduce all logs to ~1MB (latest logs)                              │
    │         ▌ ovos-logs reduce -d "1-12-2023 17:00"                       #      │
    │         ▌ Reduce all logs to entries after the specified date/time           │
    │         ▌ ovos-logs reduce -s 1000000 -l skills -l bus                #      │
    │         ▌ Reduce skills.log and bus.log to ~1MB (latest logs)                │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ╭─ Show logs (using less) ─────────────────────────────────────────────────────╮
    │ show    A service log has to be specified (-l).                              │
    │         Optionally the directory where the logs are stored (-p) can be       │
    │         specified.                                                           │
    │                                                                              │
    │         ▌ Examples:                                                          │
    │         ▌ ovos-logs show -l skills                                    #      │
    │         ▌ Display skills.log                                                 │
    │         ▌ ovos-logs show -l debug -p ~/custom_path/                   #      │
    │         ▌ Display debug.log from a custom path                               │
    ╰──────────────────────────────────────────────────────────────────────────────╯
    ```
<!-- END GENERATED -->

!!! note "What `ovos-config telemetry` writes"
    `--enable` adds one address to `open_data.intent_urls` in the user configuration. `--disable`
    removes that address. A stable `ovos-config` uses `https://metrics.tigregotico.pt/intents`.
    See [Privacy & Security](privacy-security.md).

!!! warning "Alpha channel only"
    The `ovos-config` prerelease uses `https://metrics.openvoiceos.pt/intents`. It also removes
    `https://metrics.tigregotico.pt/intents`, a dead endpoint, from the list. A prerelease
    `ovos-core` also sends the pipeline and the core version.

---

*Source code: [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config), [OpenVoiceOS/ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client), and [OpenVoiceOS/ovos-utils](https://github.com/OpenVoiceOS/ovos-utils).*

---
**Read next:** [Core Libraries](core-libraries.md)
**Related:** [ovos-docs-viewer](docs-viewer.md) · [i2c Sound & Audio Setup](i2c-sound.md) · [Troubleshooting & Debugging](troubleshooting.md) · [Contributing](contributing.md)
