# Configuration Management

<!-- agent-hint
covers: the config layer stack, the user config file, system constraints and the ovos-config CLI
source: OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/ovos-config:ovos_config/models.py, OpenVoiceOS/ovos-config:ovos_config/locations.py, OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-utils:ovos_utils/json_helper.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/service.py, OpenVoiceOS/ovos-stt-server-plugin:ovos_stt_plugin_server/__init__.py, OpenVoiceOS/ovos-tts-server-plugin:ovos_tts_plugin_server/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: config-internals.md
-->

!!! abstract "In a nutshell"
    You change OVOS's settings, such as your language, voice, and
    microphone. OVOS ships with a complete set of defaults you never touch. You write a
    small personal file listing only the things you want different. OVOS stacks your file
    on top of the defaults, so the rest stays as-is, like adding a sticky note over a
    printed form.

    The `ovos-config` command-line tool helps you view and edit those settings. For the
    full list of settings, see the [Configuration Reference](config-reference.md). For
    term definitions, see the [Glossary](glossary.md).

!!! warning "Alpha channel only"
    This page describes the prerelease `ovos-config`. The stable release 2.1.1 is different:

    - It has no `runtime.conf` layer, no `update_assistant_config()`, no
      `protected_keys.assistant` and no `ovos-config show -a`.
    - It keeps a remote layer (`~/.config/mycroft/web_cache.json`, shown by
      `ovos-config show -r`). The merge order is default, remote, distribution, system, XDG user
      files, patch.
    - It merges `/etc/xdg/mycroft/mycroft.conf` after `~/.config/mycroft/mycroft.conf`, so the
      `/etc/xdg` file wins.
    - It names the user file class `MycroftUserConfig`, not `UserConfig`.
    - A service watches only the configuration files that exist when it starts. After you create
      `mycroft.conf` for the first time, restart the services.
    - `autoconfigure` has no `termux` platform, and the default configuration has no
      stop-recording word.
    - `ovos-config telemetry` uses `https://metrics.tigregotico.pt/intents`.

`ovos-config` is the configuration layer for the entire OVOS ecosystem. It provides a layered, merged `Configuration` singleton that all OVOS components read from, plus XDG-aware path helpers, a CLI tool, and meta-config support for custom distributions.

For a detailed list of every available configuration option, see the **[Configuration Reference](config-reference.md)**.

---

## Where config lives (start here)

OVOS ships a complete default config bundled inside the `ovos-config` package
(`mycroft.conf`). You never edit that file. Instead, you create a small file at
**`~/.config/mycroft/mycroft.conf`** containing only the keys you want to change.
Everything you don't mention keeps its default.

At read time OVOS stacks several files on top of each other and merges them. The
file closest to *you* wins:

```text
bundled default  →  /usr/share/...  →  /etc/mycroft/...  →  runtime.conf  →  ~/.config/mycroft/mycroft.conf  →  runtime patch
     lowest priority  ─────────────────────────────────────────────────────────────────►  highest priority
```

**`runtime.conf`** (`~/.config/mycroft/runtime.conf`) is the file for the runtime changes that OVOS
makes, for example automatic location detection. A write to it does not change the file that you
edit by hand. Some components write to your file instead. Write to `runtime.conf` programmatically
with `update_assistant_config(config, bus)`.

With `bus`, the call also emits `configuration.patch`. Each process that listens keeps the
value in its in-memory patch, which is above your `mycroft.conf`. In that process the value
overrides your file until a `configuration.patch.clear` message or a restart. The message empties
the patch, but a patched value inside a section can stay in the merged configuration after it. See
[Configuration Internals](config-internals.md#bus-integration). Without `bus`, your file keeps its
priority.

It is not the file you edit. See the [Config Layer Stack](#config-layer-stack) below.

!!! note "No remote configuration"
    OVOS has no Mycroft Home / `home.mycroft.ai` backend layer. `RemoteConf`,
    `disable_remote_config` and `protected_keys.remote` have no effect. `Configuration.remote` raises
    `AttributeError`; `RemoteConf` stays importable only as a deprecated, warn-on-construction
    class.

To switch to a German voice, you only need:

```json
{
  "lang": "de-DE"
}
```

dropped into `~/.config/mycroft/mycroft.conf`. Dicts are deep-merged, so this leaves
every other setting untouched. This is enough for Speech-to-Text (STT), Text-to-Speech (TTS)
and the other language-aware plugins that have no `lang`, `voice` or `model` of their own. A
plugin section that names a `voice` or a `model` keeps it when `lang` changes.
`ovos-config autoconfigure` writes these keys, so run it again for the other language, or remove
the keys. The default Vosk
fallbacks for the wake word, the wake-up word and the stop-recording word set
`"lang": "en-US"`, so they do not change. See
[Change the Wake Word](change-wake-word-without-training.md).

A per-plugin `lang` setting only overrides that default for one plugin (for example, a Vosk
wake word in another language). It does not change the language of a TTS request, which comes
from the session. `ovos-config autoconfigure` (below) is a
convenience that also swaps in the recommended plugins and voices for a language. It is
not required to switch languages when no plugin section names a voice or a model. See
[Language Support](lang-support.md) for the full picture.

---

## Config Layer Stack

Layers are merged in this order. Later layers override earlier ones:

```text
DefaultConfig      (bundled mycroft.conf — do not edit; a package update replaces it)
DistributionConfig (/usr/share/mycroft/mycroft.conf — read-only to OVOS itself; admins edit the file)
SystemConfig       (/etc/mycroft/mycroft.conf — read-only to OVOS itself; admins edit the file)
AssistantConfig    (~/.config/mycroft/runtime.conf — OVOS's own runtime-write layer)
xdg user configs   (~/.config/mycroft/mycroft.conf and other XDG dirs)
__patch            (in-memory overlay applied last)

```

```mermaid
flowchart TD
    A["DefaultConfig<br/>bundled default"] --> C["DistributionConfig<br/>/usr/share/mycroft/..."]
    C --> D["SystemConfig<br/>/etc/mycroft/..."]
    D --> R["AssistantConfig<br/>runtime.conf"]
    R --> E["xdg user configs<br/>~/.config/mycroft/..."]
    E --> F["__patch<br/>in-memory overlay"]
    F --> W["Wins: highest<br/>priority"]
```

*Diagram:* The merge order starts at the bundled default config and ends at the in-memory patch, which wins as the highest priority over distribution, system, assistant, and user layers.

The XDG user layer is actually a list of configs, one per XDG config dir.

The layers merge left to right, so the last one wins. `$XDG_CONFIG_HOME`
(`~/.config/mycroft/mycroft.conf`) is last, and therefore overrides a system-wide
`/etc/xdg/mycroft/mycroft.conf`, as the XDG base-directory spec requires.

!!! tip "Check the merge order on a device"
    Print the XDG config paths in merge order:

    ```bash
    python3 -c "from ovos_config.locations import get_xdg_config_locations as f; print(f())"
    ```

    The last path printed is the one that wins.

All layers except the in-memory patch are `LocalConf` dictionaries backed by a file. Only the user
config (`~/.config/mycroft/mycroft.conf`) should be edited by users. The **`AssistantConfig`**
layer (`runtime.conf`) is where OVOS persists runtime changes that go through
`update_assistant_config()`, kept separate from the user's own file. Some components write to the
user file with the deprecated `update_mycroft_config()`. For example, `ovos-PHAL-plugin-system`
writes `lang` there when it receives a request to change the language.

> The merge order in `load_all_configs()` is: default → distribution → system → assistant →
> xdg user configs → in-memory patch. The user/XDG layers are skipped when `disable_user_config`
> is set.

---

## Usage

```python
from ovos_config import Configuration

config = Configuration()
lang = config["lang"]                         # read a value
tts_module = config["tts"]["module"]          # nested access

# Persist a change to the user config file on disk (~/.config/mycroft/mycroft.conf)
from ovos_config.models import UserConfig
user = UserConfig()
user.merge({"lang": "de-DE"})
user.store()

# Or write the assistant layer (runtime.conf)
from ovos_config.config import update_assistant_config
update_assistant_config({"lang": "de-DE"})  # pass bus=<MessageBusClient> to also emit configuration.patch

```

Because `Configuration` is a singleton, all instances share the same merged view. The framework calls `Configuration.load_all_configs()` automatically on first access.

---

## File Locations

Config files stack from a bundled default up through distribution, system, and XDG user
layers. The `OVOS_CONFIG_BASE_FOLDER` environment variable (default: `"mycroft"`) sets the folder
name in the default path of every layer file except the bundled default.
See [Locations](locations-ref.md) for the full path-constant table and file-format details.

!!! warning "Secrets and permissions"
    Anything you add here, such as an LLM API key, a Home Assistant token, or a custom
    server credential, is stored as **plaintext**, with no encryption or
    secrets manager. Restrict the file's permissions (`chmod 600`) on shared
    machines, and don't commit it to a public dotfiles repository. See
    [Privacy & Security](privacy-security.md#mycroftconf-can-contain-plaintext-secrets)
    for the full guidance.

---

## Usage Guide

**1. Create or edit your user config:**

```bash
mkdir -p ~/.config/mycroft
nano ~/.config/mycroft/mycroft.conf

```

Add only the keys you want to override. Everything else falls back to defaults.

!!! warning "A syntax error disables the whole file"
    If the file is not valid JSON, OVOS writes `Error loading configuration` to the log. A
    service that starts with that file ignores every key in it. Correct the file before you run
    `ovos-config set`, `telemetry` or `autoconfigure`. These commands save over the file, and
    the old content is lost.

**2. Override via environment variables (optional):**

```bash
export OVOS_CONFIG_BASE_FOLDER="myfolder"
export OVOS_CONFIG_FILENAME="myconfig.yaml"

```

**3. Use the CLI:**

```bash
ovos-config show                        # full merged config
ovos-config get -k lang                 # find all keys containing "lang"
ovos-config get -k /tts/module          # shows /tts/module and /tts/fallback_module
ovos-config set -k /tts/module -v ovos-tts-plugin-phoonnx   # asks which key: select /tts/module
# if the key is a secret (llm.key, tokens), afterward: chmod 600 ~/.config/mycroft/mycroft.conf

```

See the **Secrets and permissions** warning above. `ovos-config set` does not restrict the file's permissions itself.

`ovos-config set` writes to `~/.config/mycroft/mycroft.conf` (the User layer), and
`ovos-config show -u`/`show -a` read the User/Assistant layers respectively.

`ovos-config set`, `telemetry`, `autoconfigure` and `LocalConf.store()` rewrite the whole
file. All comments in the file are removed.

**Restart and verify**

`ovos-config set` writes the change to disk. The services watch the configuration files.
`ovos-audio` reloads the text-to-speech engine without a restart. `ovos-dinkum-listener`
reloads speech-to-text and wake words without a restart. After a change in the `listener`
section, which includes the microphone and voice activity detection, restart
`ovos-dinkum-listener`. Its reload does not read `listener.microphone`. It uses
`ovos-microphone-plugin-alsa` until the restart. Other settings can need a restart.

On the stable and testing channels, a change of `tts.module` alone needs a restart when
neither plugin has a settings block. A running service also keeps a top-level key that you
delete from a file, until you restart it. A deleted nested key, such as the `voice` of a plugin, can
stay too. Restart the services after you delete a key.

To restart all services on [raspOVOS](install-raspovos.md) or on another systemd install:

```bash
# raspOVOS
ovos-restart

# ovos-installer, virtualenv method on Linux
systemctl --user restart ovos.service

# ovos-installer, virtualenv method with Raspberry Pi tuning (system units)
sudo systemctl restart ovos.service
```

Then make sure that the new value is in use. For an STT or TTS server change,
[set `log_level` to `DEBUG`](troubleshooting.md#turning-up-log-detail). Read the log of
`ovos-dinkum-listener` for STT, or of `ovos-audio` for TTS. The STT plugin logs
`chosen url ...` and the TTS plugin logs `Chosen TTS server ...`. See
[STT server](stt-server.md#companion-plugin) and
[TTS server](tts-server-deployment.md#companion-plugin) for the plugin-side config keys.

---

## Protected Keys and System Restrictions

The system config (`/etc/mycroft/mycroft.conf`) can enforce constraints:

| Key in system config | Effect |
|---|---|
| `protected_keys` | Dict of `{"user": [...], "assistant": [...]}`. OVOS removes the `user` keys from the user files, the distribution file and the runtime patch before the merge. It removes the `assistant` keys from `runtime.conf`. |
| `disable_user_config` | If `true`, every layer except `default`, `system`, and `assistant` is ignored — see the warning below |

The **assistant** layer (`runtime.conf`) has its own protection
list (`protected_keys.assistant`). It is not a "user" layer for merge
purposes, so `disable_user_config` does **not** drop it.

!!! danger "`disable_user_config` drops more than the user layer"
    The merge filter treats every layer whose path is neither the bundled default, the
    system config, nor the assistant config as a user layer. That includes the
    **distribution** layer (`/usr/share/mycroft/mycroft.conf`) and the in-memory **patch**
    that `configuration.patch` bus messages write to.

    So an OEM that ships a distribution config and then locks the device with
    `disable_user_config` erases its own settings and silences every runtime config update
    that goes through the patch layer. The device falls back to stock defaults, with no
    error and no log line. For example, with `lang` set to
    `pt-PT` in the distribution layer, turning the flag on returns `en-US`.

    To lock a device, put the values in `/etc/mycroft/mycroft.conf` (the system layer), which
    the filter keeps.

These constraints are read from the `system` section of the distribution config, then the
system config, then the **bundled default** — which does ship a `system` block, so on a stock
install the constraints in force come from the default layer. A `system` section in a user
config is ignored. Nested keys use `:` as the separator (for example, `"listener:sample_rate"`).

OVOS uses only one `system` section: the first one that is not empty, in the order
distribution, system, default. It does not merge the sections. If
`/usr/share/mycroft/mycroft.conf` has a `system` section, OVOS ignores the one in
`/etc/mycroft/mycroft.conf`.

Example: stop users from rebinding the messagebus host. Put it in the `system` section of
`/etc/mycroft/mycroft.conf`, on a device whose distribution file has no `system` section:

```json
{
  "system": {
    "protected_keys": {
      "user": ["gui_websocket:host", "websocket:host"]
    }
  }
}

```

> Admin [PHAL](phal.md) is a service that runs as root. It reads the merged configuration with
> the environment of its service, so the install decides whether it reads your
> `~/.config/mycroft/mycroft.conf`. Put the `PHAL.admin` settings in
> `/etc/mycroft/mycroft.conf`.

---

## Internals: Patch Mechanism, Config Models, Env Overrides

The in-memory patch overlay, the `LocalConf`/`ReadOnlyConfig` class hierarchy backing
each layer, the bus events that keep processes in sync, environment-variable overrides,
and XDG path helpers are covered on the
**[Configuration Internals](config-internals.md)** page. Most users never need this.

---

## CLI Reference

**Entry point:** `ovos-config` | **Module:** `ovos_config.__main__`

### `show`

```bash
ovos-config show                        # full merged config
ovos-config show -u --section tts       # user config, tts section only
ovos-config show -s -l                  # list sections of system config
ovos-config show -u --section base      # user config, top-level scalar keys

```

The help text of `show` gives the priority as `user > assistant > system > default`. The
merge also has the distribution layer, between `default` and `system`. `show` with no flag
displays the merged result. There is no flag for the distribution layer alone.

### `get`

```bash
ovos-config get -k lang                 # find all keys containing "lang"
ovos-config get -k /tts/module          # shows /tts/module and /tts/fallback_module

```

### `set`

```bash
ovos-config set -k /tts/module -v ovos-tts-plugin-phoonnx   # asks which key: select /tts/module
ovos-config set -k blacklisted_skills -v my-bad-skill   # append to the list in your user file
ovos-config set -k lang                 # interactive: choose key and enter value

```

A key path is not an exact match. Each part of the path matches any key that contains it,
without regard to case. `/tts/module` also matches `/tts/fallback_module`, and `/stt/module`
also matches `/stt/fallback_module`. When more than one key matches, `set` shows a table and
asks which key to change, also when you give `-v`. In a script, edit `mycroft.conf` directly.

`set` changes only a key that exists in the merged configuration. When no key matches, it
prints `No key that fits the query`. To add a key, for example an option of a plugin, edit
`mycroft.conf`.

`set` casts the value to the type of the existing value. For a list, `set` appends to the list
in your `mycroft.conf`. If your file does not have that list, `set` writes a list that contains
only the new item, and that list replaces the default list. The default `blacklisted_skills`
list contains `skill-ovos-stop.openvoiceos`. To keep that entry, add it first with the same
command.

### `autoconfigure`

Automatically configure language, [STT](stt-plugins.md), and [TTS](tts-plugins.md) from a language code:

```bash
ovos-config autoconfigure -l en-us --offline --female
ovos-config autoconfigure -l de-de --online --male

```

| Option | Description |
|---|---|
| `-l, --lang LANG` | BCP-47 language code (required) |
| `-hy, --hybrid` | Offline TTS + online STT (default when neither `--online` nor `--offline` is given) |
| `-on, --online` | Online STT and TTS |
| `-off, --offline` | Offline STT and TTS |
| `-p, --platform` | Optimize the config for a device: `rpi3`, `rpi4`, `rpi5`, `linux`, `mac`, or `termux` |
| `-g, --gpu` | Configure plugins for a GPU. It selects `--offline`. |
| `-m, --male` / `-f, --female` | Default voice gender (if neither is given, TTS configuration is skipped) |

`--male`/`--female` is enforced as a mutually exclusive pair — passing both is a usage error. Passing both `--online` and `--offline` is **not** an error. The command selects the hybrid profile and succeeds, so a provisioning script that passes both gets online STT with no warning. The only sign is the `online_stt` path in a `Merged config:` line and the printed `stt` section.
`--gpu` cannot be combined with `--online`/`--hybrid` or a Raspberry Pi platform.

!!! warning "`autoconfigure` overwrites settings"
    The command replaces the whole `tts` and `stt` sections of your `mycroft.conf`, also when
    you give neither `--male` nor `--female`. It also writes `lang` and the values of the
    language and platform profiles. Examples are the units, the date and time formats, and the
    wake-up and stop-recording words. Copy your file before you run it.

    The command does not install plugins. It prints a warning for each selected STT or TTS
    plugin that is not installed. This check needs `ovos-plugin-manager`. If there is no
    profile for a part of your language, the command prints an error for that part and saves
    the rest.

### `telemetry`

```bash
ovos-config telemetry --enable    # opt in to intent telemetry upload
ovos-config telemetry --disable   # opt out

```

`--enable` adds `https://metrics.openvoiceos.pt/intents` to `open_data.intent_urls` in your
`mycroft.conf`, and `--disable` removes it. See
[Privacy & Security](privacy-security.md#install-time-telemetry-vs-ongoing-usage-telemetry).

---

## Tips

- As a user, edit `~/.config/mycroft/mycroft.conf`. Administrators use
  `/etc/mycroft/mycroft.conf` for device-wide values. Do not edit the bundled default file: a
  package update replaces it.


- A JSON configuration file can contain comments on their own lines, which start with `//`
  or `#`. A comment after a value, a `/* */` comment or a trailing comma makes the file invalid.


- `get_config_locations()` is a rough guide, not the load list. It includes the legacy
  `~/.mycroft/mycroft.conf`, which is never loaded. It also includes the old web cache file, which
  is not a config layer. If that file exists, OVOS copies into `runtime.conf` the keys that
  `runtime.conf` does not have. It omits
  `/etc/xdg/mycroft/mycroft.conf`, which is loaded. It ignores `OVOS_DISTRIBUTION_CONFIG` and
  `MYCROFT_SYSTEM_CONFIG`. To see what is loaded, print `get_xdg_config_locations()` and the
  layer paths on `Configuration`.


- Use `disable_user_config` with caution. It silently skips the distribution layer and
  in-memory runtime patches too, not only the user layer. The assistant layer
  (`runtime.conf`) is exempt.


- For the package layout, entry points, and other internals, see
  [Configuration Internals](config-internals.md).

---

## Related Pages

- [Bus Service](bus-service.md) — `websocket` config section


- [Bus Client](core-libraries.md#ovos-bus-client) — `websocket` and `session` config sections


- [ovos-core](core.md) — `skills`, `intents`, `utterance_transformers` config sections


- [Configuration Internals](config-internals.md) — patch mechanism, config models, env overrides, package layout


- [CLI Tools](cli-tools.md) — `ovos-config` and the other commands

---

*Source code: [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config).*

---
**Read next:** [Configuration Reference](config-reference.md) · [Configuration Internals](config-internals.md)
**Related:** [Bus Service](bus-service.md) · [ovos-core Overview](core.md) · [Composable Deployments](composable-deployments.md)
