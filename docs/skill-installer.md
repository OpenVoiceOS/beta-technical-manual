# Skill Installer (SkillsStore)

<!-- agent-hint
covers: Skill and Python package install and uninstall over the messagebus, with SkillsStore and ServiceInstaller.
source: OpenVoiceOS/ovos-core:ovos_core/skill_installer.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-utils:ovos_utils/skill_installer.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/service.py, OpenVoiceOS/OpenVoiceOS:constraints-stable.txt, OpenVoiceOS/ovos-installer:ansible/roles/ovos_config/templates/mycroft.conf.j2, OpenVoiceOS/raspOVOS:overlays/base_ovos/etc/mycroft/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-manager.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    This is the built-in part of OVOS that can add or remove [skills](skill-examples.md) (and other software packages) while the assistant is running. No terminal or restart is needed. Something asks "install this skill," and OVOS downloads and wires it in on the fly. The code default is off, for safety, but some install methods [turn it on](#configuration). See [Skill Manager](skill-manager.md) for how skills then get loaded, or the [Glossary](glossary.md) for terms.

**Module:** `ovos_core.skill_installer.SkillsStore`: [`ovos_core/skill_installer.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/skill_installer.py)

The `SkillsStore` is a built-in subsystem of `ovos-core` that provides runtime skill and package management via the [messagebus](bus-service.md).

**In plain terms:** other parts of the system (or you, over the bus) can ask OVOS to `pip install` a skill or library while it is running. No shell access or restart is needed. The `allow_pip` config flag guards it, and the code default is `false`.

`ovos-core` starts the installer. To run it as a separate process, start `python -m ovos_core --disable-installer` and then start `ovos-skill-installer`. The `ovos-core` command of the stable 2.1.1 ignores this flag. Without the flag, the two processes both answer each request. See [Command-line Tools](cli-tools.md) and [Composable Deployments](composable-deployments.md).

---

??? abstract "Technical Reference"

    - `SkillsStore.pip_install()`: [`ovos_core/skill_installer.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/skill_installer.py). Core logic for calling `pip` or `uv`.


    - `SkillsStore.handle_install_skill()`: [`ovos_core/skill_installer.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/skill_installer.py). Bus event handler for `ovos.skills.install`.


    - After a successful install, `ovos_core/skill_installer.py` re-imports `ovos_plugin_manager` (Python's `importlib.reload`) so the new entry points are picked up.
    
    ---
    

## Overview

The skill installer allows for dynamic installation and uninstallation of skills and other Python packages. It uses `uv pip` if `uv` is available on the system's `$PATH`; otherwise, it falls back to standard `pip`. With `pip`, the installer uses the Python interpreter of the service. With `uv`, the command names no interpreter, so `uv` selects the environment from the `VIRTUAL_ENV` variable or from a `.venv` directory. Set `VIRTUAL_ENV` for each service to the virtual environment of that service.

To prevent issues with concurrent package management, a named lock (`ovos_pip.lock`) is used during all install and uninstall operations.

!!! warning "Alpha channel only"
    Parts of this page need a prerelease of `ovos-core` (`pip install -U --pre ovos-core`).
    The stable release `ovos-core` 2.1.1 differs in these points:

    - `ovos.skills.uninstall` replies `.failed` with the error `not implemented`.
    - It does not read the `upgrade` key.
    - Its `.failed` replies have no `detail` field. A `pip` or `uv` failure gets no reply.
    - The skill URL check tests only the `https://github.com/` prefix.
    - It does not read `data.service_name`. It acts on each `ovos.pip.install` and `ovos.pip.uninstall` request.
    - It has fewer uninstall protection checks than this page describes.
    - `SkillManager` does not react to the `.complete` topics. Its 30-second scan finds a new skill.

## Configuration

The installer can be configured in `mycroft.conf`. It is **disabled unless `allow_pip` is `true`** — every install/uninstall handler bails out with a `DISABLED` error otherwise.

The code default is off. [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) (on x86_64, aarch64 and arm64, for each profile except `server`) and the [RaspOVOS](https://github.com/OpenVoiceOS/raspOVOS) images turn the installer on. They set `allow_pip: true` and `allow_alphas: true` in `mycroft.conf`. Set `allow_pip` to `false` if you do not want installs over the bus.

```json
{
  "skills": {
    "installer": {
      "allow_pip": true,
      "constraints": "https://raw.githubusercontent.com/OpenVoiceOS/OpenVoiceOS/refs/heads/main/constraints-testing.txt",
      "sounds": {
        "pip_error": "snd/error.mp3",
        "pip_success": "snd/acknowledge.mp3"
      }
    }
  }
}

```

Three more booleans in the same `skills.installer` section shape the pip call itself, all
default `false`: `upgrade` passes `--upgrade` so re-installing an already-installed package
actually updates it (without it, a repeat install is a silent no-op); `allow_alphas` permits pre-release versions; `break_system_packages` passes the
matching pip flag for externally-managed environments.

The `constraints` file limits the versions that the installer can select. The stable and testing
files of [OpenVoiceOS/OpenVoiceOS](https://github.com/OpenVoiceOS/OpenVoiceOS) give version
**ranges** (`>=x,<y`), not exact pins. The alpha file gives lower bounds only.

The packages that the file lists are also **protected**: `ovos.pip.uninstall` and
`ovos.skills.uninstall` refuse to remove a package named there. The constraints files of
OpenVoiceOS list many `ovos-skill-*` packages, so a bus request cannot remove one of them. To
remove such a skill, run `uv pip uninstall ovos-skill-alerts` (with the name of your skill) in
the environment of `ovos-core`. The `ovos-core` installer always protects six packages:
`ovos-core`, `ovos-utils`, `ovos-plugin-manager`, `ovos-config`, `ovos-bus-client` and
`ovos-workshop`. When it cannot read a complete protected list (the fetch fails, the text is not
a constraints file, the file includes another file, or it has no requirement line), it refuses
the uninstall.

!!! warning "Set the constraints file of your release channel"
    Without a `constraints` key, the installer uses `constraints-stable.txt`. ovos-installer and
    the RaspOVOS images set no `constraints` key. That file holds an old snapshot of the stack,
    for example `ovos-core` below 1.4
    ([OpenVoiceOS issue 27](https://github.com/OpenVoiceOS/OpenVoiceOS/issues/27)). On a system
    with newer packages, set `constraints` to the file of the channel that you installed from:
    `constraints-testing.txt`, or `constraints-alpha.txt` together with `allow_alphas: true`. See
    [Release Channels](release-channels.md).

!!! note "Uninstall protection is an accident guard, not a security control"
    The protected list stops a request from removing OVOS's own components by name. It is not a
    privilege boundary. Anything that can reach the [messagebus](bus-service.md) already has
    full control of the device, and `allow_pip: true` gives it package-management rights.
    Security comes from keeping the bus local and `allow_pip` off, not from this list.

!!! danger "Skills are not sandboxed — this installs and runs arbitrary code"
    There is no sandbox or permission model. Installing a skill through
    `SkillsStore` means `pip`/`uv install`ing a Python package and loading it.
    It runs with the same access as the rest of OVOS on the OVOS user account.
    The [messagebus](bus-service.md) has **no authentication**. Combined with that fact,
    turning `allow_pip` on while the bus is reachable by
    anyone untrusted is effectively a remote-code-execution switch: anyone who
    can reach the bus can request an install of code they control. See
    [Privacy & Security](privacy-security.md#skills-are-not-sandboxed) for the
    full picture before enabling this in production.

## Install/Uninstall Events

You can trigger installation and uninstallation by emitting messages on the messagebus. The **skill** events and the **pip** events take different payloads. Skills are installed from a single GitHub URL, while the generic pip events take a list of package specifiers.

### Skill installation

A skill is installed from a GitHub repo URL (it is validated and then installed as `git+<url>`):

```text
ovos.skills.install        data: {"url": "https://github.com/OpenVoiceOS/skill-foo"}
  → ovos.skills.install.complete  (success)
  → ovos.skills.install.failed    (error)

```

The URL check accepts a URL that starts with `https://github.com/`, names an owner and a repository, and points to a repository with `pyproject.toml`, `setup.cfg` or `setup.py` in its root. If GitHub cannot be reached, or answers with an error other than 404, such a URL passes the check.

### Skill uninstallation

Uninstall by package name. In the `skill` field, give the name of the installed Python package, for example `skill-foo`. Do not give the `skill_id`. The handler only replaces each `.` with `-`. For example, `ovos-skill-alerts.openvoiceos` becomes `ovos-skill-alerts-openvoiceos`, but the package is `ovos-skill-alerts`. The [protected list](#configuration) also applies to this request.

```text
ovos.skills.uninstall      data: {"skill": "skill-foo"}
  → ovos.skills.uninstall.complete
  → ovos.skills.uninstall.failed

```

### General pip management

```text
ovos.pip.install           data: {"packages": ["some-lib>=1.0"]}
ovos.pip.uninstall         data: {"packages": ["some-lib"]}

```

`ovos.pip.install` accepts package specifiers, such as `some-lib>=1.0`. `ovos.pip.uninstall` in `ovos-core` accepts bare package names only. It refuses the whole request if an entry has a version, extras, a URL, a path or an option.

!!! warning "Alpha channel only"
    The service name of the installer in `ovos-core` is `ovos_core`. To install into
    `ovos-core` only, send `{"packages": ["some-lib"], "service_name": "ovos_core"}`. The
    `ovos.skills.install` and `ovos.skills.uninstall` topics go only to `ovos-core`, and
    `ovos-core` does not read `service_name` on them.

    Services other than core can run their own `ServiceInstaller` (from
    [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils)), which listens on the broadcast
    topics above. To install into one service rather than all of them, name it in the payload: a
    request carrying `data.service_name` is acted on only by the service of that name, and a
    request without it reaches every installer
    ([OVOS-INSTALL-1](https://github.com/OpenVoiceOS/architecture/blob/dev/install-1.md) §2).
    That is how a package installs into the service that loads it. With `uv`, the environment of
    that service selects the target (see [Overview](#overview)).

    The suffixed `ovos.pip.install.<service_name>` / `ovos.pip.uninstall.<service_name>` pair
    addresses the same thing and is deprecated. A `ServiceInstaller` accepts those topics and logs
    a deprecation warning. `ovos-core` does not listen to them. Write `data.service_name` instead:
    a topic carries no target, which is what the payload is for.

    Four services run their own installer. Each one needs a prerelease of its package and
    `ovos-utils` 0.15.0a1 or later, for example
    `pip install -U --pre ovos-audio "ovos-utils>=0.15.0a1"`. With an older `ovos-utils`, the
    installer does not read `data.service_name` and acts on each request. The stable releases of
    the four services have no installer. The four services are:
    [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) (service name `ovos_audio`),
    [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener)
    (`ovos_dinkum_listener`), [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui)
    (`ovos_gui`), and [`ovos-PHAL`](https://github.com/OpenVoiceOS/ovos-PHAL) (service name
    `ovos_PHAL`, or `ovos_PHAL_admin` when running as [AdminPHAL](phal.md)).
    This matters when services run in separate venvs or containers, where a broadcast install
    into core's environment would not reach the target process.

    `ServiceInstaller` differs from `SkillsStore`. It does not read `upgrade`, and its
    `.failed` replies have no `detail` field. It protects the packages that the constraints file
    lists, but it does not add the six packages of `ovos-core`. A request without
    `data.service_name` gets one reply from each installer on the bus, and the reply data does
    not name the service. Do not treat the first reply as the result of the whole request.

## Post-Install Discovery

After a successful skill installation, the installer reloads the `ovos_plugin_manager` module, so it reads the new entry points. `SkillManager` listens for `ovos.skills.install.complete` and `ovos.pip.install.complete` and loads the new skill at once. Its 30-second scan is a backstop.

After an install, `SkillManager` also reloads the skills that the installer upgraded. After `ovos.skills.uninstall.complete` or `ovos.pip.uninstall.complete`, it unloads the skills that are no longer installed.

## InstallError Types

If a request fails, the installer replies on the `.failed` topic. The `error` field holds the
text of an `InstallError` member. There is one exception: if `pip` or `uv` fails during
`ovos.skills.uninstall`, `error` holds the output of the command. The replies of `ovos-core`
also have a `detail` field. It holds the end of the `pip` or `uv` output, and it is empty when
the command did not run.

| `InstallError` | `error` text | Meaning |
|---|---|---|
| `DISABLED` | `pip disabled in mycroft.conf` | The installer is disabled in the configuration. |
| `PIP_ERROR` | `error in pip subprocess` | `pip` or `uv` failed, or the installer stopped before it ran the command. It stops when it cannot access the constraints file, or when it refuses the uninstall. The service log gives the reason. |
| `BAD_URL` | `skill url validation failed` | A provided URL failed validation. |
| `NO_PKGS` | `no packages to install` | The package list was empty. |

---
**Read next:** [Speech Service](speech-service.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Skill Manager](skill-manager.md) · [Security & Trust Model](security-model.md) · [Skills Overview](skills-overview.md) · [Bus Events](bus-events.md) · [Release Channels](release-channels.md) · [Command-line Tools](cli-tools.md)
