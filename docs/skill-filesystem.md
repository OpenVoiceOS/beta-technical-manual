# Filesystem Access

<!-- agent-hint
covers: the per-skill storage directory of FileSystemAccess and self.file_system, its path and migration, the cache directory helper and root_dir
source: OpenVoiceOS/ovos-workshop:ovos_workshop/filesystem.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-config:ovos_config/locations.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, OpenVoiceOS/ovos-utils:ovos_utils/file_utils.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-settings.md
-->

!!! abstract "In a nutshell"
    Sometimes a skill needs to save a file and read it back later: a high-score list, a downloaded image, a cache. OVOS gives every skill its own folder for this, so the files of one skill stay apart from the files of another. The sections below show how to open, read, and write files in that folder. For saving small preference values instead, see [Skill Settings](skill-settings.md). For term definitions, see the [Glossary](glossary.md).

`FileSystemAccess` gives each skill its own XDG-compliant directory for persistent file storage. A relative filename without `..` stays in that directory. The class also moves a directory from a legacy Mycroft path.

**Source:** `ovos_workshop/filesystem.py`

---

## Storage Path

Files for a skill are stored under:

```text
$XDG_DATA_HOME/<base_folder>/filesystem/skills/<skill_id>/

```

`<base_folder>` defaults to `mycroft` (see [Skill Settings](skill-settings.md#storage-location) for the environment variable that changes it). On most Linux installs this resolves to `~/.local/share/mycroft/filesystem/skills/<skill_id>/`. The exact base is determined by `get_xdg_data_save_path()` from [`ovos-config`](https://github.com/OpenVoiceOS/ovos-config). The directory is created automatically if it does not exist. (`self.file_system` is constructed as `FileSystemAccess("skills/" + skill_id)`; a `FileSystemAccess` built directly with a bare name maps to `filesystem/<name>/` without the `skills/` segment.)

To keep a copy of these files, see [Backup and Restore](backup-restore.md).

---

## Migration from Legacy Paths

If a directory exists at the legacy dotfile location (`~/.<base_folder>/skills/<skill_id>`, e.g. `~/.mycroft/skills/<skill_id>`) but the XDG path does not exist, the directory is automatically **moved** to the XDG path. A deprecation warning is logged during migration.

---

## `self.file_system` Property

Every `OVOSSkill` (and `OVOSAbstractApplication`) exposes `self.file_system`, a `FileSystemAccess` instance pre-configured with the skill's `skill_id`. You do not need to construct `FileSystemAccess` manually.

`self.file_system` needs the `skill_id`. You can use it in `initialize()` and in later methods. In `__init__`, use it only after `super().__init__(*args, **kwargs)`, which passes the `skill_id` to the base class. An earlier access raises an exception.

```python

# Inside a skill method:
with self.file_system.open("data.json", "w") as f:
    import json
    json.dump({"key": "value"}, f)

```

---

## API

### `open(filename, mode)`

Open a file in the skill's storage directory. The method joins `filename` to `self.file_system.path` with `os.path.join`, then calls `open()`.

It does not check the result. An absolute `filename`, or a `filename` with `..`, can reach a file outside the directory. Pass a relative name. Check any text from a user before you use it in a filename.

| Parameter | Description |
|---|---|
| `filename` | Filename relative to the skill's storage directory |
| `mode` | File open mode (`"r"`, `"w"`, `"rb"`, `"a"`, etc.) |

The method accepts only `filename` and `mode`. A text file gets the default encoding of `open()`, which depends on the Python version and the system locale. To set the encoding, use the built-in function:

```python
from os.path import join

path = join(self.file_system.path, "data.json")
with open(path, "w", encoding="utf-8") as f:
    f.write('{"city": "São Paulo"}')
```

### `exists(filename)`

Check whether a file or a directory exists in the skill's storage directory. Returns `True` or `False`.

### `path`

`self.file_system.path` is the absolute path to the skill's storage directory. Use `open()` and `exists()` rather than accessing files directly by path when possible.

---

## Persistent Files

For a complete skill that keeps a cache in this directory, see [Calling an external API safely](recipe-safe-api-call.md).

```python
def write_line_to_file(self, file_name, line):
    """Write a single line to a file in the skill's persistent filesystem."""
    with self.file_system.open(file_name, "w") as my_file:
        my_file.write(line)

def read_file(self, file_name):
    """Read the contents of a file in the skill's persistent filesystem."""
    with self.file_system.open(file_name, "r") as my_file:
        return my_file.read()

```

Check existence before reading:

```python
file_name = "example.txt"
if self.file_system.exists(file_name):
    content = self.read_file(file_name)

```

---

## Subdirectories

`file_system.open()` does not create subdirectories automatically. Create them manually using `os.mkdir`:

```python
from os import mkdir
from os.path import join

def initialize(self):
    cache_dir = "cache"
    if not self.file_system.exists(cache_dir):
        mkdir(join(self.file_system.path, cache_dir))
    with self.file_system.open(join(cache_dir, "example.txt"), "w") as f:
        f.write("cached content")

```

---

## Temporary Cache

For data that can be discarded and regenerated, use the `get_cache_directory()` helper from [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils):

```python
from os.path import join
from ovos_utils.file_utils import get_cache_directory

def initialize(self):
    cache_dir = get_cache_directory("MySkill")
    self.cache_file = join(cache_dir, "myfile.txt")

```

The cache directory may reside on a RAM disk and can be cleared at any time. Always handle the case where cached files are absent.

---

## Skill Root Directory

```python
self.root_dir

```

The absolute path of the folder that holds the skill's Python module. For a skill installed with pip, this folder is in `site-packages` (e.g. `.venv/lib/python3.12/site-packages/my_skill/`). Skills must not modify files inside `root_dir`. Keep data in `self.file_system`.

`ovos-skill-launcher <skill_id> <path>` loads a skill from a directory and watches that directory. A file that is written there reloads the skill, unless the skill sets `self.reload_skill = False`. A skill that `ovos-core` loads as an installed package has no such watcher. An upgrade or a reinstall of that package can replace its files.

---

## Full Example

```python
import json
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class HighScoreSkill(OVOSSkill):
    """Skill that persists a high score to disk."""

    SCORES_FILE = "highscores.json"

    def initialize(self):
        self._scores = self._load_scores()

    def _load_scores(self) -> dict:
        if not self.file_system.exists(self.SCORES_FILE):
            return {}
        with self.file_system.open(self.SCORES_FILE, "r") as f:
            return json.load(f)

    def _save_scores(self):
        with self.file_system.open(self.SCORES_FILE, "w") as f:
            json.dump(self._scores, f, indent=2)

    @intent_handler("get_high_score.intent")
    def handle_get_score(self, message):
        player = message.data.get("player", "anonymous")
        score = self._scores.get(player, 0)
        self.speak(f"{player} has a high score of {score}.")

    @intent_handler("set_high_score.intent")
    def handle_set_score(self, message):
        player = message.data.get("player", "anonymous")
        score = int(message.data.get("score", 0))
        self._scores[player] = max(self._scores.get(player, 0), score)
        self._save_scores()
        self.speak(f"High score updated for {player}.")

```

---

## Using `FileSystemAccess` Outside a Skill

```python
from ovos_workshop.filesystem import FileSystemAccess

fs = FileSystemAccess("my-app.author")

# Files stored at $XDG_DATA_HOME/<base_folder>/filesystem/my-app.author/
# (e.g. ~/.local/share/mycroft/filesystem/my-app.author/ by default)

if not fs.exists("config.json"):
    with fs.open("config.json", "w") as f:
        import json
        json.dump({"initialized": True}, f)

```

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Testing Your Skill](testing-your-skill.md)
**Related:** [Resource Files](resource-files.md) · [settingsmeta.json](skill-settings-meta.md) · [Skill Settings](skill-settings.md) · [Locations](locations-ref.md)
