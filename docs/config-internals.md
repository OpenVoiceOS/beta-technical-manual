# Configuration Internals

<!-- agent-hint
covers: Configuration class, patch overlay, configuration.* bus events, file watcher, LocalConf layer classes, environment variables, ovos-config package layout
source: OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/ovos-config:ovos_config/models.py, OpenVoiceOS/ovos-config:ovos_config/locations.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, OpenVoiceOS/ovos-config:pyproject.toml, OpenVoiceOS/ovos-utils:ovos_utils/json_helper.py, OpenVoiceOS/ovos-utils:ovos_utils/file_utils.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: config.md
-->

!!! abstract "In a nutshell"
    The sections below cover how `ovos-config` is built under the hood: the Python classes
    backing each config layer, the in-memory patch overlay, the bus events that keep
    processes in sync, environment-variable overrides, XDG path helpers, and the
    package layout. Most users never need this. If you only want to change a setting,
    see [Configuration Management](config.md). For the settings catalog, see the
    [Configuration Reference](config-reference.md).

!!! warning "Alpha channel only"
    This page describes the prerelease `ovos-config`. The stable release 2.1.1 has no
    `runtime.conf` layer and no `update_assistant_config()`. It names the layer classes
    `MycroftDefaultConfig`, `OvosDistributionConfig`, `MycroftSystemConfig` and
    `MycroftUserConfig`. It keeps a `Configuration.remote` layer. Its file watcher covers only
    files that exist when the watcher starts. The watch of a file that does not exist also needs
    the prerelease `ovos-utils` (0.13.9a1 or later). The stable `ovos-utils` 0.8.5 does not have
    it.

---

## Patch Mechanism

The `__patch` overlay is an in-memory dict merged on top of all file-backed layers. It is used for temporary overrides that should not be persisted to disk. Writing a key on the singleton goes into this patch:

```python
config = Configuration()
config["lang"] = "fr-fr"   # stored in the in-memory __patch layer
```

If the process called `Configuration.set_config_update_handlers(bus)`, a `config[key] = value`
write also emits `configuration.patch`. Every process with these handlers then applies the
value. `config.update(...)` changes only the local patch and emits nothing.

The system constraints apply to the patch. `system.protected_keys.user` removes the listed
keys from it, and `system.disable_user_config` drops the whole patch. See
[Protected Keys and System Restrictions](config.md#protected-keys-and-system-restrictions).

An instance of `Configuration` is a `dict` that refreshes on `config[key]`, iteration,
`keys()`, `values()` and `items()`. `config.get(key)` does not refresh it. On an instance that
you keep, use `config[key]`, or call `Configuration()` again before `get()`.

`Configuration.patch(message)` writes each top-level key of `message.data["config"]` into the
patch. A second patch of the same section replaces the earlier patch of that section.
`Configuration.patch_clear(message)` empties the whole patch and ignores the message data.
Both are `@staticmethod`s that take a bus `Message`, not a plain dict. In practice the bus
handlers below call them.

---

## Bus Integration

`Configuration.set_config_update_handlers(bus)` registers the following listeners:

| Bus Event | Handler | Action |
|---|---|---|
| `configuration.updated` | `Configuration.updated` | Reload the default, distribution, system, assistant, and XDG layers |
| `configuration.patch` | `Configuration.patch` | Apply `data["config"]` as an in-memory patch |
| `configuration.patch.clear` | `Configuration.patch_clear` | Clear the in-memory patch |
| `configuration.cache.clear` | `Configuration.clear_cache` | Drop the memoized merged config stack, then reload every layer in the same process. It sends no bus message |

A limit of `configuration.patch.clear`: a patched value inside a section (for example
`tts.module`) can stay in the merged configuration after the clear. Restart the process to get
the file value back. See
[ovos-config#363](https://github.com/OpenVoiceOS/ovos-config/issues/363).

`configuration.updated` reloads **every** layer: `reload()` re-reads the default,
distribution, system, assistant, and XDG files whose modification time changed. A script can
change or add a value in a layer file and then emit this event. The change applies without a
wait for the file watcher.

A reload does not remove keys. It sets each top-level key that the file contains. A top-level
key that you delete from the file stays in memory until the process restarts. A deleted file
also keeps its keys. A deleted nested key can stay too, because the merge writes into the
layers ([ovos-config#363](https://github.com/OpenVoiceOS/ovos-config/issues/363)).

`Configuration.set_config_watcher(callback=None)` uses the
[`ovos-utils`](core-libraries.md#ovos-utils) `FileWatcher` (watchdog) to monitor config files
on disk. It reloads a watched file when the file is written and closed.
`set_config_update_handlers(bus)` starts it. The optional `callback` takes no arguments. It
runs after a watched file changes the loaded values. `configuration.updated` and
`configuration.patch` do not call it.

Some tools save a file as a temporary file and then rename it over the config file. Such a save
raises no reload, so emit `configuration.updated` after it. The watcher does not work on macOS
([ovos-config#120](https://github.com/OpenVoiceOS/ovos-config/issues/120)).

The watcher covers the distribution, system, assistant and all XDG paths, including files that
do not exist yet. It does not watch the bundled default config. A file that does not exist is
watched only if its parent directory exists when the watcher starts. `~/.config/mycroft`
always exists, because importing `ovos_config.locations` creates it.

---

## Config Models

Each layer is a `LocalConf` instance, a file-backed `dict` subclass.

**Module:** `ovos_config.models`

| Class | Path | Notes |
|---|---|---|
| `LocalConf` | any path | Base class; supports JSON and YAML |
| `ReadOnlyConfig` | any path | Item assignment, `merge()` and `store()` raise `PermissionError` (unless `allow_overwrite=True`). Other `dict` methods such as `update()` and `pop()` are not blocked |
| `DefaultConfig` | bundled `mycroft.conf` | `ReadOnlyConfig` |
| `DistributionConfig` | `/usr/share/mycroft/mycroft.conf` | `ReadOnlyConfig` |
| `SystemConfig` | `/etc/mycroft/mycroft.conf` | `ReadOnlyConfig` |
| `AssistantConfig` | `~/.config/mycroft/runtime.conf` | OVOS's own runtime-write layer (`LocalConf`) |
| `UserConfig` | `~/.config/mycroft/mycroft.conf` | Primary user layer (`LocalConf`) |

`MycroftDefaultConfig`/`OvosDistributionConfig`/`MycroftSystemConfig`/`MycroftUserConfig` are
deprecated aliases of the classes above, kept for backward compatibility and slated for removal.
`MycroftXDGConfig` is a deprecated alias of `UserConfig`. `RemoteConf` (the legacy backend /
paired-server cache) is deprecated without replacement — constructing it emits a
`DeprecationWarning`, and `Configuration` does not instantiate it.

```python
from ovos_config.models import LocalConf, UserConfig

# Direct access to a layer
user = UserConfig()
user.merge({"tts": {"module": "ovos-tts-plugin-phoonnx"}})   # keeps the other tts settings
user.store()   # write to disk
```

`store()` rewrites the whole file, so comments in the file are lost.

### `LocalConf` Key Methods

| Method | Description |
|---|---|
| `load_local(path=None)` | Read `path` (or `self.path`) and set each top-level key from the file on self. It does not deep-merge and does not remove keys |
| `store(path=None)` | Write current contents to disk |
| `merge(conf)` | Deep-merge another dict into self |
| `reload()` | Re-read from disk if the file changed since last load |

`LocalConf` uses a single shared class-level `NamedLock("ovos_config")` to coordinate concurrent reads and writes across all instances.

### Merge Semantics

- Scalar values: higher-priority layer wins


- Dict values: recursively merged


- List values: higher-priority layer replaces (no deduplication)

---

## Accessing Individual Layers

The individual layers are class attributes on `Configuration` (not per-instance):

```python
Configuration.default       # DefaultConfig
Configuration.distribution  # DistributionConfig
Configuration.system        # SystemConfig
Configuration.assistant     # AssistantConfig — OVOS's own runtime-write layer
Configuration.xdg_configs   # list[LocalConf] — the user/XDG layer(s)
```

Do not use a nested value of a layer object to find where a value comes from. The merge writes
higher-layer values into the sections of lower layer objects
([ovos-config#363](https://github.com/OpenVoiceOS/ovos-config/issues/363)). To read one file
alone, load it with `LocalConf(path)` from `ovos_config.models`.

There is no `Configuration.remote`: `ovos-config` has no Mycroft Home / `mycroft.ai` backend
layer. Accessing `Configuration.remote` raises `AttributeError`, both from the class and from an instance.
`RemoteConf` stays importable as a deprecated class that warns on construction.

There is no `.user` attribute. The editable user config is the **last** entry in
`Configuration.xdg_configs`. The list runs from lowest to highest precedence — system-wide
XDG dirs such as `/etc/xdg/mycroft/mycroft.conf` first, then `$XDG_CONFIG_HOME` — and the
merge runs left to right, so the last entry wins: the user's own file. See [Config Layer
Stack](config.md#config-layer-stack). To write the user file directly, use `UserConfig()`
(see Config Models above).

To persist a runtime change and notify other processes, call
`update_assistant_config(config, bus)` from `ovos_config.config`, which writes `runtime.conf`.
The emitted patch overrides all files in the processes that receive it, subject to the system
constraints on the patch. After a restart, a value for the same key in the user's
`mycroft.conf` wins. Keys listed in `system.protected_keys.assistant` are not written.
`update_mycroft_config()` is deprecated, and it emits `configuration.patch` only when you pass
`bus=`.

---

## Environment Variable Overrides

**Modules:** `ovos_config.meta` reads `OVOS_CONFIG_BASE_FOLDER`, `OVOS_CONFIG_FILENAME` and
`OVOS_DEFAULT_CONFIG`. `ovos_config.locations` reads the other three variables.

| Variable | Default | Effect |
|---|---|---|
| `OVOS_CONFIG_BASE_FOLDER` | `"mycroft"` | XDG subdirectory name for all config/data/cache paths |
| `OVOS_CONFIG_FILENAME` | `"mycroft.conf"` | Config filename of the distribution, system and XDG layers |
| `OVOS_DEFAULT_CONFIG` | package `mycroft.conf` | Path to the bundled default config |
| `OVOS_DISTRIBUTION_CONFIG` | `/usr/share/<base>/<filename>` | Full path of the distribution config |
| `MYCROFT_SYSTEM_CONFIG` | `/etc/<base>/<filename>` | Full path of the system config |
| `MYCROFT_WEB_CACHE` | `~/.config/<base>/web_cache.json` | Full path of the legacy cache file that `AssistantConfig` migrates into `runtime.conf` |

In this table, `<base>` is the base folder and `<filename>` is the config filename.

The framework reads these when `ovos_config.config` is first imported: the `Configuration`
singleton resolves its layer paths (`default`, `distribution`, `system`, `assistant`, `xdg_configs`) as
class attributes at that moment, and nothing later rebuilds them — `Configuration.reset()`
and `reload()` re-read the existing file paths, they do not recompute the path list.

Python setters exist (`set_xdg_base`, `set_config_filename`, `set_default_config` in
`ovos_config.meta`), but they only affect code that later calls the dynamic path helpers
(`get_xdg_config_save_path()`, `find_user_config()`, `get_xdg_config_dirs()`). They cannot
redirect the `Configuration` singleton itself: importing `ovos_config.meta` executes the
package `__init__`, which imports `ovos_config.config` first, so by the time a setter is
even importable the singleton's paths are already frozen. **To change where
`Configuration` looks, set the environment variables before the first import of
`ovos_config`. The usual way is to set them in the environment that starts the process**:

```bash
export OVOS_CONFIG_BASE_FOLDER=my_distro          # ~/.config/my_distro/
export OVOS_CONFIG_FILENAME=mycroft.conf          # filename inside the XDG dir
export OVOS_DEFAULT_CONFIG=/opt/my_distro/default.conf
```

### Distribution Overrides

Distributions can change the default XDG base folder or config filename by setting environment variables:

- `OVOS_CONFIG_BASE_FOLDER`: changes `~/.config/mycroft/` to `~/.config/custom/` (default: `mycroft`).


- `OVOS_CONFIG_FILENAME`: changes `mycroft.conf` to `custom.json` (default: `mycroft.conf`).


- `OVOS_DEFAULT_CONFIG`: provides a full path to a custom default configuration file.

---

## XDG Path Helpers

**Module:** `ovos_config.locations`. Helper functions such as `get_xdg_config_save_path()`
and `find_user_config()` compute the paths above. See [Locations](locations-ref.md) for the
full reference and usage examples.

---

## Package Layout

```text
ovos_config/
├── config.py       # Configuration singleton
├── models.py       # LocalConf, ReadOnlyConfig, layer classes
├── locations.py    # XDG path helpers and constants
├── meta.py         # Env var overrides (XDG base, filename, default config)
├── locale.py       # Language/timezone helpers
├── utils.py        # init_module_config(), deprecated FileWatcher re-exports
└── __main__.py     # ovos-config CLI (show / get / set / telemetry / autoconfigure)
```

---

## Entry Points

`ovos-config` registers no plugin entry points of its own. Packages such as `ovos-core`,
`ovos-bus-client` and `ovos-messagebus` use it as a library dependency.

The CLI is registered in `pyproject.toml`:

```toml
[project.scripts]
ovos-config = "ovos_config.__main__:config"
```

For the commands and their options, see the [CLI Reference](config.md#cli-reference).

---

*Source code: [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config).*

---
**Read next:** [Configuration Management](config.md)
**Related:** [Configuration Reference](config-reference.md) · [Locations](locations-ref.md) · [All Configuration Keys](config-all-keys.md)
