# OVOS Release Channels & Installation Options
<!-- agent-hint
covers: Install methods, release channels, ovos-core extras, offline installs and the runtime skill installer constraints.
source: OpenVoiceOS/ovos-releases:constraints-stable.txt, OpenVoiceOS/ovos-releases:constraints-testing.txt, OpenVoiceOS/ovos-releases:constraints-alpha.txt, OpenVoiceOS/ovos-releases:docs/release-channels.md, OpenVoiceOS/ovos-releases:docs/distro-packaging.md, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-core:ovos_core/skill_installer.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-busmon:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: release-rollback.md
-->

!!! abstract "In a nutshell"
    OVOS is built from many small swappable pieces. You can install them in different ways, and you pick how new (or how stable) your version is. A "release channel" is like choosing between a tested, stable edition or an early-preview edition with the newest features but more rough edges. Most people should ignore the details and just use the guided [`ovos-installer`](ovos-installer.md). The manual steps here are for tinkerers who want precise control (see the [Glossary](glossary.md) for terms).

!!! tip "Just want it working? Use the installer."
    Most people should install OVOS with the **[`ovos-installer`](ovos-installer.md)**, a guided
    wizard that handles everything. The manual `pip` commands and version bounds below are for
    people who want fine-grained control (custom/headless setups). Terms:
    **extras** = optional add-on bundles you list in brackets, e.g. `ovos-core[mycroft]`.
    **constraints file** = a version "filter" that bounds which package versions may be installed.
    **headless** = a device with no monitor/keyboard (e.g. a Raspberry Pi you SSH into).

Open Voice OS (OVOS) is a **modular voice assistant platform** that lets you install only the components you need. You might build a lightweight voice interface or a full-featured smart assistant. Either way, OVOS gives you flexibility through modular packages and optional feature sets called **extras**.

---

## Installation Methods

Depending on your experience level and goals, you can choose one of the following methods:

### 1. [The `ovos-installer`](ovos-installer.md) (Recommended)
The easiest way for most users. A guided TUI (Text User Interface) script that handles dependencies, environment setup, and service configuration for you. Its source is the [ovos-installer repository](https://github.com/OpenVoiceOS/ovos-installer).

### 2. [raspOVOS](install-raspovos.md): pre-built Raspberry Pi image
A pre-built flash-and-boot image for the Raspberry Pi. The stable images do not receive
updates. The DEV images are for developers. CI runs automated image checks on them, but no
check on Pi hardware. Read the
[raspOVOS status warning](install-raspovos.md) and check the
[raspOVOS repository](https://github.com/OpenVoiceOS/raspOVOS) before you choose this
path. The installer above is the recommended route on the Pi.

### 3. Manual Installation (Advanced)
Install individual components via `pip` or `uv`. Best for developers or custom integration (e.g., headless nodes, Docker containers).

---

## Checking what you have installed

Before touching anything, find out what's actually on the machine:

```bash
uv pip show ovos-core               # version, location, and dependencies of one package
uv pip list | grep ovos             # every installed ovos-* package and its version
```

Run these commands with the virtual environment active.

`uv pip show` also lists a package's declared `Requires:`, which is a quick way to check
whether a dependency bump you're considering is even compatible with what else is
installed. `ovos-core` has no `--version` flag, so read its version with `uv pip show ovos-core`.
Do not run `ovos-core --version`. On stable and testing releases it ignores the flag and
starts a skills service.

## Before you upgrade: see what changed

Before upgrading, check the **source of truth** for what changed in the version you
move to:

- Each repository's **GitHub Releases** page (e.g.
  [ovos-core/releases](https://github.com/OpenVoiceOS/ovos-core/releases)). Swap
  `ovos-core` for the package you're upgrading.
- Its `CHANGELOG.md`, where the repository keeps one (generated from conventional
  commits — see [Semantic Versioning](https://semver.org/)).

For the upgrade procedure, see [Updating From Older OVOS](updating-from-older-ovos.md) and
[Staged Upgrades and Rollback](staged-upgrades.md). If you maintain a skill or a plugin, see
[Writing Version-Compatible Skills and Plugins](version-compat-guide.md).

## Rolling back an upgrade

Freezing a known-good package set before an upgrade, rolling the whole stack back if it
misbehaves, and pinning or rolling back just one regressed package instead of the whole
environment: see [Rolling Back an OVOS Upgrade](release-rollback.md).

---

## Choosing a Release Channel

OVOS follows [**semantic versioning**](https://semver.org/) (SemVer) with a **rolling release model**. It supports three release channels: **stable**, **testing**, and **alpha**. Pick the right balance between newer features and system reliability.

These channels are managed via the [constraints files](https://pip.pypa.io/en/stable/user_guide/#constraints-files) hosted in the [ovos-releases](https://github.com/OpenVoiceOS/ovos-releases) repository. **If unsure, choose Testing.** It gets bug fixes and new features without the instability of Alpha.

Each channel below installs into a virtual environment, which `uv` requires and does not create for you. Make one and activate it first, then run the command for the channel you chose:

```bash
uv venv
source .venv/bin/activate
```

### 1. Stable Channel (Production-Ready)

- ✅ Bug fixes only
- 🚫 No new features or breaking changes
- ✅ Recommended for production or everyday use

!!! note "\"Production-ready\" means package-version stability, not a hardened default"
    This channel guarantees the *package versions* are stable and tested. It says nothing
    about the default plugin configuration. Out of the box, that config still ships cloud
    STT/TTS/translation and an unauthenticated bus. See
    [Privacy & Security](privacy-security.md) for the actual network surface and how to
    harden it.

!!! warning "Stable pins an older snapshot than Testing"
    `constraints-stable.txt` pins an older, unmaintained snapshot of the stack.
    `constraints-testing.txt` tracks newer versions. Check
    [the constraints files themselves](https://github.com/OpenVoiceOS/ovos-releases) for the
    exact pins. Use **Testing** as the recommended channel for most distros and users. This
    matches the guidance in [ovos-releases](https://github.com/OpenVoiceOS/ovos-releases).

!!! warning "Stable needs `setuptools<82`"
    The stable channel installs `ovos-plugin-manager` 0.9, which imports `pkg_resources`.
    `setuptools` 82 and later do not contain `pkg_resources`, and the constraints file does
    not bound `setuptools`. Keep `"setuptools<82"` in each stable-channel install command.

```bash
uv pip install "ovos-core[mycroft]" "setuptools<82" -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-stable.txt
```

### 2. Testing Channel (Feature Updates)

- ✅ Bug fixes and new features
- ⚠️ Not as thoroughly tested as stable
- 🧪 Best for early adopters or development environments

```bash
uv pip install "ovos-core[mycroft]" -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-testing.txt
```

### 3. Alpha Channel (Bleeding Edge)

- 🔬 Experimental features
- ⚠️ May include breaking changes
- 🧪 Not suitable for production use

The alpha channel is the prerelease channel. It differs from the stable and testing
channels in two things: its constraints file, `constraints-alpha.txt`, in the same
[ovos-releases](https://github.com/OpenVoiceOS/ovos-releases) repository, and the
prerelease flag, which lets `pip`/`uv` resolve a prerelease at all. The two warnings below
name that flag and tell you what it does to the rest of the resolution. Read both before you use this channel.

!!! warning "`--pre` is not scoped to OVOS"
    `--pre` tells `pip`/`uv` to allow pre-release versions of **every** dependency it
    resolves, not just the `ovos-*` packages. A transitive dependency you didn't expect
    can also jump to a pre-release. Use a dedicated virtual environment for alpha testing.

    `--pre` alone does not upgrade an installed package that already satisfies the command.
    To upgrade the packages that the command names, add `-U`.

!!! warning "Omitting `--pre` silently downgrades transitive dependencies"
    The reverse trap is worse. Without `--pre`, `pip` and `uv` can select a pre-release only
    for a requirement or a constraint whose version bound names one, or when no stable
    version satisfies the bounds. Every other dependency, **transitive** ones included,
    resolves to a stable release, with no warning at install time. After any alpha
    install, verify what you actually got, not what you asked for: run
    `uv pip list | grep ovos` and check the key libraries carry the expected alpha suffix.

!!! warning "Alpha channel only"
    The constraints file pins alpha versions, so this command belongs to the
    prerelease channel and to no other.

    The latest alpha releases of `ovos-core` need Python 3.11 or later. On Python 3.10 this
    command fails, because the constraints file sets a minimum version of `ovos-audio` that
    also needs Python 3.11. Make the environment with `uv venv --python 3.11`.

    ```bash
    uv pip install "ovos-core[mycroft]" --pre -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-alpha.txt
    ```

---

The examples below use `constraints-stable.txt`. To follow the recommendation to use Testing,
replace that file name with `constraints-testing.txt`.

!!! example "A minimal lab-ready manual install, start to finish"
    Everything below assumes a Python virtual environment is already active and gets you from
    nothing to a talking assistant on one machine, no installer wizard involved:

    ```bash
    # 1. Install the core services, the intent pipeline and a few skills
    #    (mycroft alone gives you the services but no skills. On testing and alpha the only
    #    matcher that it adds to the built-in stop, converse and fallback matchers is
    #    Padacioso, which the default pipeline does not use, so keep plugins and
    #    skills-essential)
    uv pip install "ovos-core[mycroft,plugins,skills-essential]" "setuptools<82" \
        -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-stable.txt

    # 2. Launch each service (one terminal/tmux pane each, or use the systemd units
    #    in Production Operations for anything long-lived)
    ovos-messagebus &
    ovos_PHAL &
    ovos-dinkum-listener &
    ovos-audio &
    ovos-core &

    # 3. Watch the bus to confirm that the services talk to each other.
    #    ovos-busmon needs a prerelease ovos-bus-client, so it gets its own environment.
    #    Install it from a clone, because the PyPI package has no web files.
    git clone https://github.com/OpenVoiceOS/ovos-busmon
    cd ovos-busmon
    python3 -m venv .venv
    .venv/bin/pip install -e .
    .venv/bin/ovos-busmon
    ```

    Open `http://127.0.0.1:8005` in a browser on the same machine. A plain
    `pip install ovos-busmon` does not include the web files
    ([ovos-busmon#65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)). See
    [Watching the Bus: `ovos-busmon`](troubleshooting-bus.md) and the
    [ovos-busmon repository](https://github.com/OpenVoiceOS/ovos-busmon).

    Say "Hey Mycroft, what time is it" once everything above has settled. If you get a spoken
    answer, the install is working end to end. See
    [Production Operations](production-operations.md#keep-services-running-systemd-units) to
    turn these into supervised systemd services instead of foreground processes.

---

## OVOS From Scratch: Custom Installation

Rather than using a full distro, you can manually pick which components to install:

- [`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus): internal messaging between services
- [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core): skill handling
- [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio): text-to-speech ([TTS](tts-plugins.md)), audio playback
- [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener): wake word, voice activation
- [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui): GUI integration. The [GUI](gui-service.md) stack that it serves is legacy, so you can omit this on most setups. See [Screens on OVOS](gui-status.md)
- [`ovos-PHAL`](https://github.com/OpenVoiceOS/ovos-PHAL): hardware abstraction layer

Media playback (music, podcasts, video) is a separate concern from the components above.
By default it is handled by a bundled backend inside `ovos-audio`
(`enable_old_audioservice: true`). See [ovos-media](ovos-media.md) for the
standalone player and how to opt into it.

This is useful if you build a [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite or a **headless device**, where you might not need audio output or a GUI.

---

## What Are OVOS Extras?

OVOS uses Python extras (e.g., `[mycroft]`) to let you install predefined groups of components based on your use case.

| Extra Name           | Purpose                                                                 |
|----------------------|-------------------------------------------------------------------------|
| `mycroft`            | Core services for full voice assistant experience                      |
| `plugins`            | Transformer plugins. On testing and alpha releases, also intent pipeline plugins. On alpha releases, also the [Padatious](padatious-pipeline.md) intent pipeline |
| `lgpl`               | Stable and testing releases only: the [Padatious](padatious-pipeline.md) intent pipeline |
| `skills-essential`   | Must-have skills (for example alerts, date and time, personal questions) |
| `skills-audio`       | Audio I/O-based skills                                                  |
| `skills-gui`         | GUI-dependent skills                                                    |
| `skills-internet`    | Skills that require an internet connection                             |
| `skills-media`       | [OCP](ocp-pipeline.md) (OpenVoiceOS [Common Play](ocp-pipeline.md)) media playback skills                    |
| `skills-desktop`     | Desktop environment integrations                                       |
| `skills-extra`       | More optional skills, for example jokes, Wordnet and camera            |
| `skills-ca`, `skills-pt`, `skills-gl`, `skills-en` | Skills for one language. The stable releases have no `skills-gl` |

The extras of the development branch are in the
[ovos-core `pyproject.toml`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/pyproject.toml).
The stable and testing releases have a different set, as the table shows.

Extras and a release channel are independent choices. Combine them in one command by
adding both the bracketed extras and a `-c` constraints file:

### Full Installation Example

```bash
uv pip install "ovos-core[mycroft,plugins,skills-essential,skills-audio,skills-gui,skills-internet,skills-media,skills-desktop]" "setuptools<82" \
    -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-stable.txt
```

### Minimal Installation Example

```bash
uv pip install "ovos-core[mycroft,plugins,skills-essential]" "setuptools<82" \
    -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-stable.txt
```


---

## Offline and mirrored installs

Every `-c https://...` command above fetches the constraints file over HTTPS at install
time. On an isolated or bandwidth-constrained network, keep local copies instead.

**1. Use a local constraints file.** Download the channel file once on a connected machine, copy
it across, and point `-c` at the path:

```bash
uv pip install "ovos-core[mycroft]" "setuptools<82" -c /srv/ovos/constraints-stable.txt
```

**2. Install from a local wheelhouse.** Populate a directory of wheels on a connected machine,
then install with the index disabled. `pip wheel` collects or builds a wheel for each package,
for the machine that runs it. Some dependencies publish no wheel, so `pip download` would
also save source archives. Use a connected machine with the same operating system, CPU
architecture and Python version as the isolated machine.

```bash
# connected machine (uv has no wheel subcommand, use pip here)
pip wheel "ovos-core[mycroft]" "setuptools<82" -c constraints-stable.txt -w ./wheels
# isolated machine
uv pip install --no-index --find-links ./wheels "ovos-core[mycroft]" "setuptools<82"
```

**3. Point the runtime skill installer at a local constraints file.** Set
`skills.installer.constraints` in `mycroft.conf` to a filesystem path so it does not try to
fetch the channel file on every operation:

```json
{
  "skills": {
    "installer": {
      "allow_pip": true,
      "constraints": "/srv/ovos/constraints-stable.txt"
    }
  }
}
```

!!! warning "Set the runtime installer to your channel"
    The runtime skill installer is off until `skills.installer.allow_pip` is `true`. It uses
    `constraints-stable.txt` unless you set `skills.installer.constraints`, whichever channel
    you installed from. On testing or alpha, set `constraints` to the file of your channel.
    On alpha, also set `allow_alphas` to `true`.

!!! note "The runtime skill installer still needs GitHub"
    A skill install over the bus installs a `git+https://github.com/...` URL, so the device
    must reach `github.com`. A local constraints file removes the need for
    `raw.githubusercontent.com`. On a network without `github.com`, install skills as
    ordinary packages from your wheelhouse instead. See [Skill Installer](skill-installer.md).

---

## Technical Notes

- OVOS is **fully modularized**, with each major service in its own repository, so you install only what you need.
- All packages follow [Semantic Versioning (SemVer)](https://semver.org/), so you can rely on versioning to understand stability and compatibility.
- Constraints files hosted in [ovos-releases](https://github.com/OpenVoiceOS/ovos-releases) bound the system versions across the channels. Formal codename releases do not exist. Named releases are announced in [ovos-releases#5](https://github.com/OpenVoiceOS/ovos-releases/issues/5).
- Once **codename releases** begin, packagers should pin to the versioned (tagged) constraints file URL rather than the `main` branch. This way a package doesn't silently pick up constraint changes after its QA cycle is done.

!!! note "Channel constraints are ranges, not exact pins"
    No entry in the published channel constraints files is an exact `==` pin. The entries in
    the stable and testing files are compatible **ranges** (`>=x,<y`). The one exception is
    `ovos-classifiers<0.1.0` in the stable file, which has only an upper bound. Each entry in
    the alpha file is a floor only (`>=x`), with no upper bound. A channel therefore guarantees mutually compatible
    versions, not identical ones: installing the same channel on two machines, or on the same
    machine a month apart, can resolve to different versions.

    For a genuinely reproducible build, resolve once and install from your own frozen output:

    ```bash
    uv pip install "ovos-core[mycroft]" "setuptools<82" -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-stable.txt
    uv pip freeze > my-constraints.txt
    # every later install, on every machine:
    uv pip install "ovos-core[mycroft]" "setuptools<82" -c my-constraints.txt
    ```

## ⚠️ Tips & Caveats

- The alpha channel can install a pre-release of any dependency, not only of the OVOS ones. Use it with caution.
- You can mix and match extras based on your hardware or use case, e.g., omit GUI skills on a headless server.
- A constraints file only bounds packages it lists. Anything absent resolves freely. If you need an exact, repeatable set of versions, install from your own `uv pip freeze` output rather than from a channel file.
- After installing you need to launch the individual ovos services, either manually or by creating a systemd service

---

**Read next:** [Make it yours](personalize.md)
**Related:** [Rolling Back an OVOS Upgrade](release-rollback.md) · [OVOS Releases repo](https://github.com/OpenVoiceOS/ovos-releases) · [Constraints files explanation (pip docs)](https://pip.pypa.io/en/stable/user_guide/#constraints-files) · [Semantic Versioning](https://semver.org/) · [ovos-installer](ovos-installer.md)

