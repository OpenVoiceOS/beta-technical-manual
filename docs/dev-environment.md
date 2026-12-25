# Development Environment

<!-- agent-hint
covers: fork and editable install of ovos-core, its extras, the core console scripts, skill hot reload, debuggers, service logging and tests
source: OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-utils:ovos_utils/log.py, OpenVoiceOS/ovos-utils:ovos_utils/log_parser.py, OpenVoiceOS/ovos-messagebus:pyproject.toml, OpenVoiceOS/ovos-dinkum-listener:pyproject.toml, OpenVoiceOS/ovos-audio:pyproject.toml, OpenVoiceOS/ovos-gui:pyproject.toml, OpenVoiceOS/ovos-PHAL:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: contributing.md
-->

!!! abstract "In a nutshell"
    Fix a bug in `ovos-core` or another core repository with this workflow:
    clone the repo, install it editable in an isolated environment, run the service
    you change against the rest of an installed stack, reload a skill while you edit
    it, attach a debugger, and run the repo's own test suite. For the day-to-day
    commands OVOS ships once installed, see [Command-line Tools](cli-tools.md). For the
    release pipeline a change goes through after it leaves your machine, see
    [Contributing](contributing.md).

## Clone and install editable

Fork the repo you want to fix on GitHub first. You need the fork to push your branch, since
only maintainers can push to [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) itself.
The worked examples below all use `ovos-core`. For any other repo, substitute its name in the
clone URL, extras, and console scripts. The pattern is identical, but check that repo's own
`pyproject.toml` for its exact extras (some use `tests` instead of `test`).
Then clone your fork and create an isolated virtual environment for it. `uv` is faster than
plain `venv`/`pip` and works the same way:

```bash
git clone https://github.com/<your-user>/ovos-core.git
cd ovos-core
git remote add upstream https://github.com/OpenVoiceOS/ovos-core.git
uv venv --python 3.11 .venv
source .venv/bin/activate
uv pip install -U --pre -e .
```

`ovos-core` needs Python 3.11 or later. Its `dev` branch depends on prerelease versions of
OVOS libraries, such as `ovos-bus-client`. For this reason, the commands that install
`ovos-core` and the OVOS services allow prereleases.

An editable install (`-e .`) links the package to your checkout, so a change to a `.py` file
in the repo takes effect the next time that module is imported, without reinstalling.

`ovos-core`'s [`pyproject.toml`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/pyproject.toml)
declares these optional-dependency groups (`[project.optional-dependencies]`):

| Extra | What it installs |
|---|---|
| `mycroft` | The rest of a runnable stack: `ovos_PHAL[extras]`, [`ovos-audio[extras]`](https://github.com/OpenVoiceOS/ovos-audio), `ovos-gui`, [`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus), [`ovos-dinkum-listener[extras]`](https://github.com/OpenVoiceOS/ovos-dinkum-listener). |
| `plugins` | Pipeline and utterance plugins (Adapt, Padatious, Padacioso, M2V, Common Query, OCP, persona, translation, utterance normalizer, and others). |
| `skills-essential` / `skills-extra` | Default skills bundles. |
| `skills-audio` / `skills-desktop` / `skills-internet` / `skills-gui` / `skills-media` | Skills for one kind of device or service. |
| `skills-en` / `skills-ca` / `skills-pt` / `skills-gl` | Skills for one language. |
| `test` | `pytest` and the fixtures the repo's own test suite needs (see [Running tests](#running-tests)). |

Install the combination you need. To hack on `ovos-core` itself with a full local stack:

```bash
uv pip install -U --pre -e ".[mycroft,plugins,skills-essential]"
```

Other core repos follow the same pattern but define their own extras. `ovos-dinkum-listener`
(the listener service) declares `extras` (STT/VAD/microphone/wake-word plugins), a Linux-only
`linux` extra (ALSA), and a `tests` extra. `ovos-audio` declares `extras` and `test`.
`ovos-messagebus` declares `ssl`, `webrockets`, `benchmark`, and `test`. Check the repo's own
`pyproject.toml` for the exact extra name and its dependency versions before assuming it
matches another repo.

## Running the services from a checkout

Every core service is a console script defined under `[project.scripts]` in its own
`pyproject.toml`:

| Repo | Console script | Entry point |
|---|---|---|
| `ovos-core` | `ovos-core` | `ovos_core.__main__:cli` |
| `ovos-core` | `ovos-intent-service` | `ovos_core.intent_services.service:launch_standalone` |
| `ovos-core` | `ovos-skill-installer` | `ovos_core.skill_installer:launch_standalone` |
| `ovos-messagebus` | `ovos-messagebus` | `ovos_messagebus.__main__:main` |
| `ovos-dinkum-listener` | `ovos-dinkum-listener` | `ovos_dinkum_listener.__main__:main` |
| `ovos-audio` | `ovos-audio` | `ovos_audio.__main__:main` |

`ovos-core` runs the intent service and the skill installer in its own process. To debug one
of them alone, start `python -m ovos_core --disable-intent-service` or `python -m ovos_core --disable-installer`.
Then start `ovos-intent-service` or `ovos-skill-installer`.

When one of these is installed editable in your active virtual environment, running its
console script runs your checkout's code, not a package from PyPI.

The normal boot order is: messagebus first (everything else connects to it), then the other
services in any order, since they wait for the bus and for each other over bus messages:

```bash
ovos-messagebus &
ovos-dinkum-listener &
ovos-audio &
ovos-core &
```

The `mycroft` extra also installs [PHAL](phal.md) and the [GUI service](gui-service.md). Start
them with `ovos_PHAL` and `ovos-gui-service` when your change needs them.

To hack on just one piece, install only that repo editable. Install the other services from
PyPI with prereleases allowed. An `ovos-core` checkout needs `ovos-bus-client` 2.11.13a1 or
later. A service release that needs `ovos-bus-client` below 2.0.0 does not install beside it.

For example, to debug a skill loading problem, install `ovos-core` editable. Then install the
other three services:

```bash
uv pip install -U --pre ovos-messagebus "ovos-audio[extras]" "ovos-dinkum-listener[extras]"
```

For a different component, name the other services in the command, `ovos-core` included. You
can also install the other services in a separate virtual environment. Give all services the
same [configuration](config.md). Its `websocket` section sets the address of the
[messagebus](bus-service.md).

## Hot-reloading a skill while you edit it

How reload behaves depends on how the skill is loaded, per `ovos_workshop/skill_launcher.py`
in the [`ovos-workshop`](https://github.com/OpenVoiceOS/OVOS-workshop) repo:

- **Skills loaded as installed plugins** (the normal path inside a running `ovos-core`,
  driven by `SkillManager._load_new_skills` in `ovos_core/skill_manager.py`) use
  `PluginSkillLoader`, whose `_load()` does **not** start a file watcher. Editing the skill's
  source while `ovos-core` is running does not reload it, because Python has already imported
  the module. Restart `ovos-core` to pick up the change. Restarting is fast, and `ovos-core` reloads
  every plugin skill on the next startup scan.
- **A single skill run standalone** with the `ovos-skill-launcher` console script (from
  `ovos-workshop`, entry point `ovos_workshop.skill_launcher:_launch_script`) does get real
  hot reload. When you pass a skill directory explicitly, it uses the base `SkillLoader`,
  which starts a recursive `FileWatcher` (`ovos_utils.file_utils.FileWatcher`) on the skill
  directory and calls `reload()` on any file change:

  ```bash
  ovos-skill-launcher my-skill.example ./path/to/my-skill
  ```

  This connects to whatever `ovos-messagebus` is already running, waits for `ovos-core` to
  report ready, and loads the skill under its own container. Editing and saving a file under
  that directory triggers `_handle_filechange`, which reloads the skill in place, as long as
  the skill instance has `self.reload_skill` left at its default of `True`
  (`ovos_workshop/skills/ovos.py`). This is the workflow to use while actively iterating on a
  single skill's code.

  If the same skill id is also installed as a plugin, `ovos-core` keeps that copy loaded. Both
  copies then handle the skill's intents, and the plugin copy runs the code that `ovos-core`
  imported. Before you start the launcher, run `uv pip uninstall <package>` and restart
  `ovos-core`. Do not use `skills.blacklisted_skills` for this. The launcher reads the same
  list and does not load a blacklisted skill.

- `ovos-core`'s own `SkillManager` also runs a `FileWatcher`, but only over each skill's
  **settings** files (`_init_filewatcher` in `ovos_core/skill_manager.py`), not its source. It
  does not give code hot reload.

## Attaching a debugger

Every service's `main()` runs in the foreground when you call its console script directly
(none of them daemonize), so `pdb` and `debugpy` both work without extra setup:

```bash
python -m pdb -c continue $(command -v ovos-core)
```

For `debugpy`, install it in the same virtual environment. Then start the service under it and
attach from your editor:

```bash
uv pip install debugpy
python -m debugpy --listen 5678 --wait-for-client $(command -v ovos-core)
```

To see what a service is doing without stepping through code, raise its log level. Per
`ovos_utils/log.py` in [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils), log configuration lives under a `logging` section in
[configuration](config.md):

```json
{
    "logging": {
        "log_level": "DEBUG",
        "skills": {
            "log_level": "DEBUG"
        }
    }
}
```

A per-service block (`bus`, `skills`, `audio`, `voice`, and so on) overrides the default
`log_level` just for that service. A service that `init_service_logger` starts watches the
configuration file, and it applies a changed `logging` section without a restart.
`LOG.set_level()` sets a level by hand in the running process.

The `OVOS_DEFAULT_LOG_LEVEL` and `OVOS_DEFAULT_LOG_NAME` environment variables set the
logger's defaults before the configuration is loaded. A service that calls
`init_service_logger` replaces both. It uses its service name, and the `log_level` of its own
block. Without such a block, it uses the `log_level` of the `logging` section. Without a
`logging` section, it uses the top-level `log_level` of the configuration. When the place that
it reads has no `log_level`, the level is `INFO`. To change the level of such a service, set
`log_level` in the configuration.

Once a service is emitting the log level you want, read it back with
[`ovos-logs`](cli-tools.md#reading-the-logs-ovos-logs) (shipped by `ovos-utils`):

```bash
ovos-logs show -l skills
ovos-logs list --debug
```

## Running tests

Install the repo's `test` extra (check the exact name, since some repos use `tests`, see above) and
run `pytest`:

```bash
uv pip install -U --pre -e ".[test]"
pytest
```

Test layout is consistent across the core repos: a top-level `test/` directory (not `tests/`)
with a `unittests/` subdirectory, and `end2end/` for repos that ship end-to-end suites
(`ovos-core`, `ovos-audio`, `ovos-gui`, `ovos-workshop`). `ovos-dinkum-listener` configures `[tool.pytest.ini_options]` in
its own `pyproject.toml`. Check that section if `pytest` does not pick up its tests
automatically. [`ovoscope`](https://github.com/OpenVoiceOS/ovoscope) (in the test extras of `ovos-core`, `ovos-audio`, `ovos-workshop` and `ovos-dinkum-listener`) is the same in-process
end-to-end tool used for skill and plugin testing. See [Test Your Skill](testing-your-skill.md)
for how it works.

---
**Read next:** [Contributing](contributing.md)
**Related:** [CLI Tools](cli-tools.md) · [Architecture Overview](architecture-overview.md) · [Messagebus Service](bus-service.md) · [Speech Service](speech-service.md) · [Audio Service](audio-service.md) · [Skill Manager](skill-manager.md) · [Test Your Skill](testing-your-skill.md) · [ovoscope](ovoscope-overview.md)
