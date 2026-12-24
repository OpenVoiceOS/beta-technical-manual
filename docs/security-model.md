# Security & Trust Model

<!-- agent-hint
covers: the trust boundary, bus access, skill isolation and AdminPHAL
source: OpenVoiceOS/ovos-messagebus:ovos_messagebus/__main__.py, OpenVoiceOS/ovos-core:ovos_core/skill_installer.py, OpenVoiceOS/ovos-utils:ovos_utils/skill_installer.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/admin.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/service.py, OpenVoiceOS/ovos-PHAL-plugin-system:ovos_PHAL_plugin_system/__init__.py, JarbasHiveMind/HiveMind-core:hivemind_core/config.py, JarbasHiveMind/HiveMind-core:hivemind_core/policy.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: privacy-security.md
-->

!!! abstract "In a nutshell"
    OVOS trusts everything running on the same device. The [messagebus](bus-service.md) has
    no login, skills run as plain Python code with no sandbox, and some hardware plugins run
    as root. None of this is a flaw to patch. It is the design: a local assistant that trusts
    its own machine the way any other local service does. The boundary you must not cross is
    the network. [HiveMind](hivemind-agents.md) is the supported way to reach OVOS from
    another device. The sections below describe the trust boundary once. For the operational
    checklist (what to lock down, what to check), see [Privacy & Security](privacy-security.md).

---

## The trust boundary is the device, not the process

OVOS is built from several separate processes
([`ovos-core`](https://github.com/OpenVoiceOS/ovos-core),
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio),
[`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui),
[`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener),
[`ovos-PHAL`](https://github.com/OpenVoiceOS/ovos-PHAL)) that all talk to each other over one
shared [messagebus](bus-service.md)
([`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus)).
Inside a single device, none of these processes distrust each
other, and none of them distrust the skills and plugins running inside `ovos-core`. That is a
deliberate simplification: a local assistant does not need internal authentication any more
than a shell script needs to authenticate itself to the next shell script in a pipeline. The
trust boundary is the device as a whole, not any one process on it.

That simplification has three consequences worth naming plainly.

## The bus has no authentication

```mermaid
flowchart TD
    subgraph Device["Device (trusted, localhost)"]
        Bus["messagebus\n127.0.0.1:8181\nno login, no encryption by default"]
        Core[ovos-core / skills]
        Audio[ovos-audio]
        GUI[ovos-gui]
        Listener[ovos-dinkum-listener]
        PHAL[ovos-PHAL]
        AdminPHAL["AdminPHAL\n(root, opt-in)"]
        Core <--> Bus
        Audio <--> Bus
        GUI <--> Bus
        Listener <--> Bus
        PHAL <--> Bus
        AdminPHAL <--> Bus
    end
    Satellite[HiveMind satellite] -- "authenticated, encrypted" --> HMCore[hivemind-core]
    HMCore -. "only bridge to the bus" .-> Bus
```

*Diagram:* The flow starts at a HiveMind satellite and ends at the device messagebus, and hivemind-core branches as the only authenticated, encrypted bridge into the trusted device components.

The [messagebus](bus-service.md) is a pure fan-out WebSocket broker. Any client that opens a
connection to it, by default `127.0.0.1:8181`, can emit and receive every message on the bus,
with no login. There is no per-client identity and no permission check. The connection is not
encrypted by default.

!!! warning "Alpha channel only"
    With `websocket.ssl: true`, the prerelease
    [messagebus](bus-service.md#configuration) serves `wss://`. TLS encrypts the connection,
    but it adds no login. The stable `ovos-messagebus` ignores this key.

A client that can reach the bus can trigger any skill, read everything crossing the bus, and
drive any plugin that exposes subprocess or file access. This is documented in full on
[Bus Service: Security](bus-service.md#configuration) and
[Privacy & Security: the messagebus is a trust boundary, not a security boundary](privacy-security.md#the-messagebus-is-a-trust-boundary-not-a-security-boundary).

Because of this, keeping the bus bound to `127.0.0.1` (the default in `ovos-config`) is not one
hardening tip among many. It is the thing that makes every other assumption below hold. A
`containers` install by [`ovos-installer`](ovos-installer.md) binds the bus to `0.0.0.0`, which is
every interface. Set `OVOS_INSTALLER_MESSAGEBUS_HOST=127.0.0.1` for that install to keep the bus
local.

## Skills are not sandboxed

There is no sandbox, permission model, or capability system for skills. Installing a skill
means running arbitrary Python code as the OVOS user, with the same filesystem and network
access as the rest of the assistant. This is exactly the same trust decision as
`pip install`ing a package from PyPI or GitHub, because that is literally the installation
mechanism (see [Skill Installer](skill-installer.md)). A skill is not a plugin sandboxed
behind a permission prompt the way a phone app is. It is code that runs with the same rights
as OVOS itself. The converse and fallback controls in [Permissions](permissions.md) select which
skills take a turn. They are not a sandbox.

The [Skill Installer](skill-installer.md) can even do this at runtime, over the bus
(`ovos.skills.install`), but only when `skills.installer.allow_pip` is explicitly turned on.
Combining `allow_pip: true` with a bus reachable by anyone untrusted is a remote-code-execution
chain: whoever can speak to the bus can ask OVOS to `pip install` and load code they control.
See [Skill Installer: Configuration](skill-installer.md#configuration) for the guard.

The code default is off. [`ovos-installer`](ovos-installer.md) (on x86_64, aarch64 and arm64, for
every profile except `server`) and the RaspOVOS images turn it on with `allow_pip: true` and
`allow_alphas: true`. Set `allow_pip` to `false` if you do not want installs over the bus.

The flag opens more than skill installs. `ovos-core` also accepts `ovos.pip.install` with a
list of pip requirements. See
[Skill Installer: General pip management](skill-installer.md#general-pip-management).

!!! warning "Alpha channel only"
    `ovos-audio`, `ovos-dinkum-listener`, `ovos-gui` and `ovos-PHAL` (AdminPHAL included) also
    run an installer that accepts `ovos.pip.install`. Each installer runs pip or uv from its
    own service process. A request without `data.service_name` reaches all of them. The root
    AdminPHAL process runs pip or uv as root when `allow_pip` is true in the configuration
    that it reads.

## AdminPHAL runs as root

Most hardware access in OVOS goes through [PHAL](phal.md) plugins running as the ordinary
OVOS user. A separate class, **AdminPHAL** plugins, exists for hardware that genuinely needs
elevated privilege: I²C, SPI, GPIO, system power management, thermal control. AdminPHAL
plugins are disabled unless explicitly turned on with `"enabled": true` in
`PHAL.admin` config, which stops an installed-but-unconfigured admin plugin from running by
accident. [`ovos-installer`](ovos-installer.md) and the RaspOVOS images write that setting for
`ovos-PHAL-plugin-system`. On the RaspOVOS images, and on a Linux `virtualenv` install with the
`ovos` or `listener` profile, the plugin runs as an AdminPHAL plugin without a change by the
user.

[`ovos-PHAL-plugin-system`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system) is also an
ordinary PHAL plugin. The `ovos-PHAL` service loads it as the OVOS user by default. It does not
load it when `PHAL.admin` names the plugin, or when
`PHAL.ovos-PHAL-plugin-system.enabled` is `false`. As an ordinary plugin it also handles
`system.reboot`, `system.shutdown` and `system.factory.reset`. A factory reset does not need
root to delete user data, logs and configuration.

!!! warning "Opt-in, but once enabled, bus access is root access"
    AdminPHAL is opt-in (`"enabled": true`), but once enabled, an AdminPHAL plugin receives
    the same unauthenticated bus client as every other service, with no separate credential
    check. A plugin like `ovos-PHAL-plugin-system` exposes reboot, shutdown and factory-reset
    over the bus. If the bus is reachable, anyone who can emit bus messages can trigger those
    actions with root privilege. This is a stronger consequence of the bus's lack of
    authentication than "skills aren't sandboxed": it is root-equivalent remote control, not
    just assistant control.

See [PHAL: Security model](phal.md#security-model) for the full mechanism.

## HiveMind is the sanctioned way out

Everything above holds because OVOS assumes the device it runs on is itself trusted, and that
nothing untrusted can reach the bus. That assumption breaks the moment you want to reach the
assistant from somewhere else: a phone, another room, a satellite device, a remote client. The
supported way to do that is [HiveMind](hivemind-agents.md), not widening the bus itself.

A [HiveMind satellite](satellites.md) (for example
[`hivemind-mic-satellite`](https://github.com/JarbasHiveMind/hivemind-mic-satellite)) talks to
[`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core) over HiveMind's own
authenticated, encrypted protocol, not the raw messagebus. `hivemind-core` is
the only thing that needs to sit on a network boundary; the bus behind it stays local. This is
what makes it safe to run a satellite from a network you don't otherwise fully control, and
it is why binding the bus itself to `0.0.0.0`, or port-forwarding it, is never the right way
to add remote access. See [Composable Deployments](composable-deployments.md) for how a
satellite fits into a wider OVOS topology, and [Remote Agents with HiveMind](hivemind-agents.md)
for the protocol itself. The
[HiveMind community docs](https://jarbashivemind.github.io/HiveMind-community-docs/) describe
the protocol, the satellites and the server.

By default, `hivemind-core` listens on all interfaces, port 5678. Each client has its own
access key and password. The server accepts a bus message from a client only when the message
type is on the whitelist of that client. `hivemind-core allow-msg` adds a type to that
whitelist.

---

## Where to go next

The sections above explain the shape of the trust boundary and why it exists. They do not
repeat the operational hardening steps. For those, including the network surface of a default
install, what gets written to disk, and a concrete checklist, see
[Privacy & Security](privacy-security.md).

For the operational checklist, ports, binds, and firewall rules, see
[Production Hardening: Network hardening](production-hardening.md#network-hardening).

---
**Read next:** [Plugin Manager](plugin-manager.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Privacy & Security](privacy-security.md) · [PHAL](phal.md) · [Skill Installer](skill-installer.md) · [Remote Agents with HiveMind](hivemind-agents.md)
