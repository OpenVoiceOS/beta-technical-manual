# Locations

<!-- agent-hint
covers: ovos-config path constants, XDG path helpers, path environment variables, config file formats
source: OpenVoiceOS/ovos-config:ovos_config/locations.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, OpenVoiceOS/ovos-config:ovos_config/models.py, OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/ovos-utils:ovos_utils/xdg_utils.py, OpenVoiceOS/ovos-utils:ovos_utils/json_helper.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: config-internals.md
-->

!!! abstract "In a nutshell"
    Like any program, OVOS keeps its settings files in specific folders on your computer. This
    developer reference lists where those folders are and the rules OVOS follows to find them.
    You need it only when you troubleshoot where a setting lives, or write code that reads
    configuration. See the [Glossary](glossary.md).

!!! warning "Alpha channel only"
    This page describes the prerelease `ovos-config`. The stable release 2.1.1 has no
    `runtime.conf` layer. It merges `web_cache.json` as a config layer. It merges
    `/etc/xdg/mycroft/mycroft.conf` after your `~/.config` file, so the `/etc/xdg` file wins.

**Module:** `ovos_config.locations`

Path constants and XDG path helpers used by the rest of `ovos-config` to locate configuration files.

---

## Path Constants

`OVOS_CONFIG_BASE_FOLDER` (default: `"mycroft"`) sets the folder name in every default path
below, except `DEFAULT_CONFIG`. Other variables replace a whole path. See
[Environment Variable Influence](#environment-variable-influence).

OVOS computes these constants, and the layer paths of `Configuration`, when `ovos_config` is
imported. Set the environment variables before the process starts. The path helper functions
read the variables at each call.

| Constant | Default Path | Description |
|---|---|---|
| `DEFAULT_CONFIG` | `<package>/mycroft.conf` | Bundled default config (read-only) |
| `DISTRIBUTION_CONFIG` | `/usr/share/mycroft/mycroft.conf` | Distribution-level override (env: `OVOS_DISTRIBUTION_CONFIG`) |
| `SYSTEM_CONFIG` | `/etc/mycroft/mycroft.conf` | System-level config (env: `MYCROFT_SYSTEM_CONFIG`) |
| `USER_CONFIG` | `~/.config/mycroft/mycroft.conf` | XDG user config (primary editable) |
| `ASSISTANT_CONFIG` | `~/.config/mycroft/runtime.conf` | OVOS's own runtime-write layer, merged below the user layer (the user config overrides it) |
| `WEB_CONFIG_CACHE` | `~/.config/mycroft/web_cache.json` | **Deprecated, not a config layer** (env: `MYCROFT_WEB_CACHE`). If the file exists, `AssistantConfig` copies into `runtime.conf` the keys that `runtime.conf` does not have. It then renames the file with a `.migrated` suffix. A file that is not valid JSON stays in place |

In addition to `USER_CONFIG`, every XDG config dir is scanned, so a system-wide
`/etc/xdg/mycroft/mycroft.conf` is also merged at the user layer, below your `~/.config`
file. See [Configuration: Config Layer Stack](config.md#config-layer-stack).

File formats are JSON (`.json` or `.conf`) or YAML (`.yml` or `.yaml`). In a JSON file, a
comment must be on its own line and must start with `//` or `#`. A comment after a value, or a
`/* */` comment, causes a parse error, and OVOS does not load the file.

---

## XDG Path Helpers

These return the canonical XDG-compliant paths for config, data, and cache directories.
Each `*_save_path()` helper takes an optional `folder` argument that replaces the base folder
name.

### `get_xdg_config_save_path()`

```python
from ovos_config.locations import get_xdg_config_save_path

path = get_xdg_config_save_path()

# e.g. "/home/user/.config/mycroft"

```

Returns the XDG config save directory for the current base folder. At import time the module
creates the directory of `USER_CONFIG`. The `*_save_path()` helpers only build the path
string.

### `get_xdg_data_save_path()`

```python
from ovos_config.locations import get_xdg_data_save_path

path = get_xdg_data_save_path()

# e.g. "/home/user/.local/share/mycroft"

```

Returns the XDG data save directory (path string only).

### `get_xdg_cache_save_path()`

```python
from ovos_config.locations import get_xdg_cache_save_path

path = get_xdg_cache_save_path()

# e.g. "/home/user/.cache/mycroft"

```

Returns the XDG cache save directory (path string only).

### `find_user_config()`

```python
from ovos_config.locations import find_user_config

path = find_user_config()

```

Returns the path to the user config file, `$XDG_CONFIG_HOME/<base>/<file>`. In these paths,
`<base>` is the base folder and `<file>` is the config filename. The function returns this path
also when the file does not exist.

The code has a fallback to the legacy pre-XDG file `~/.mycroft/mycroft.conf`. The fallback does
not work, because the code does not expand `~`. Thus the function does not find that file in
your home directory. Move an old `~/.mycroft/mycroft.conf` to `~/.config/mycroft/mycroft.conf`.

### List helpers

```python
from ovos_config.locations import get_xdg_config_dirs, get_xdg_data_dirs, get_xdg_config_locations

get_xdg_config_dirs()       # XDG_CONFIG_DIRS folders, then the XDG_CONFIG_HOME folder
get_xdg_data_dirs()         # XDG_DATA_DIRS folders
get_xdg_config_locations()  # XDG config files in merge order; the last one wins
```

`get_xdg_config_dirs()` and `get_xdg_data_dirs()` also take the optional `folder` argument.

### `get_config_locations()`

```python
from ovos_config.locations import get_config_locations

paths = get_config_locations()

# returns a list of well-known config paths (not the load list, see below)

```

Returns a list of well-known config paths. Treat it as a rough guide, not as the load list:

- `~/.mycroft/mycroft.conf` is in the list, but OVOS does not load it. The entry is the literal
  string with `~`. Expand it with `os.path.expanduser()` before you use it.
- `/etc/xdg/mycroft/mycroft.conf` is **not** in the list, but it is loaded — merged just
  before the user config, so the user's own file wins over it.
- The deprecated web-cache path sits fourth in this list, after default, distribution, and
  system. `load_all_configs()` does not merge it at all. There is no remote-config layer.
- The function ignores `OVOS_DISTRIBUTION_CONFIG`, `MYCROFT_SYSTEM_CONFIG` and
  `MYCROFT_WEB_CACHE`. It builds `/usr/share/<base>/<file>`, `/etc/<base>/<file>` and the
  web-cache path itself. It does use `OVOS_DEFAULT_CONFIG`.

To see what is actually in play, print `get_xdg_config_locations()` together with the layer
paths on `Configuration`.

---

## Environment Variable Influence

| Environment Variable | Effect |
|---|---|
| `OVOS_CONFIG_BASE_FOLDER` | Replaces `"mycroft"` as the folder name in the config, data and cache paths |
| `OVOS_CONFIG_FILENAME` | Replaces `"mycroft.conf"` as the config filename |
| `OVOS_DEFAULT_CONFIG` | Absolute path to the bundled default config |
| `OVOS_DISTRIBUTION_CONFIG` | Absolute path to the distribution config |
| `MYCROFT_SYSTEM_CONFIG` | Absolute path to the system config |
| `MYCROFT_WEB_CACHE` | Absolute path to the legacy remote-config cache file |

The four absolute-path variables replace a whole path, so they are not affected by
`OVOS_CONFIG_BASE_FOLDER` or `OVOS_CONFIG_FILENAME`. The bundled default config does not use
the base folder at all: it resolves from `OVOS_DEFAULT_CONFIG` or the installed package
directory.

OVOS also follows the XDG base-directory variables. OVOS ignores a relative path in one of them.

| Environment Variable | Default | Moves |
|---|---|---|
| `XDG_CONFIG_HOME` | `~/.config` | `USER_CONFIG`, `ASSISTANT_CONFIG`, the default web-cache path |
| `XDG_CONFIG_DIRS` | `/etc/xdg` | The system-wide XDG config files |
| `XDG_DATA_HOME` | `~/.local/share` | `get_xdg_data_save_path()` |
| `XDG_DATA_DIRS` | `/usr/local/share/:/usr/share/` | `get_xdg_data_dirs()` |
| `XDG_CACHE_HOME` | `~/.cache` | `get_xdg_cache_save_path()` |

See
[Configuration Internals: Environment Variable Overrides](config-internals.md#environment-variable-overrides)
for the setter functions and the time when OVOS reads these variables.

---

*Source code: [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config).*

---
**Read next:** [ovos-core Overview](core.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Configuration Overview](config.md) · [Configuration Reference](config-reference.md) · [Composable Deployments](composable-deployments.md) · [Backup and Restore](backup-restore.md)
