# Production Overview

<!-- agent-hint
covers: reading order of the Production tab
source: OpenVoiceOS/ovos-stt-http-server:ovos_stt_http_server/__init__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/__init__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__init__.py, JarbasHiveMind/HiveMind-core:hivemind_core/protocol.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: production-operations.md
-->

!!! abstract "In a nutshell"
    This tab is for anyone running OVOS beyond a single test device: fleets of devices, self-hosted servers, and deployments that must stay current across upgrades. It is not for a first install on one device; see the Get Started tab for that.

This tab is for anyone running OVOS beyond a single test device: fleets, servers, and long-lived deployments.

## Start here

1. [Production Operations](production-operations.md): run OVOS under systemd, check that it is ready, find the logs, and set one configuration for many devices.
2. [Privacy & Security](privacy-security.md): what data OVOS handles and how to lock a deployment down.
3. [Self-hosting Servers](stt-server.md): run your own STT, TTS, or translation backend instead of a third party's.
4. [Remote Agents with HiveMind](hivemind-agents.md): connect satellites and remote clients to OVOS through [hivemind-core](https://github.com/JarbasHiveMind/hivemind-core), over an authenticated, encrypted link. See the [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/) for HiveMind itself.

## Run and secure a deployment

- [Production Hardening](production-hardening.md): the port, default bind and authentication of the main network services.
- [Satellites](satellites.md): one server and several small devices that listen and speak.
- [Running OVOS in Containers](docker-deployment.md): one container image for each service.
- [Observability](observability.md): the bus monitor, logs and alerts.

## The upgrade trio

Keeping a production deployment current means reading these together:

- [Updating from Older OVOS](updating-from-older-ovos.md): what changed between versions, with four audience pages.
  Deployers go straight to [For Device & Fleet Operators](updating-deployers.md). The others:
  [Skill Maintainers](updating-skills.md), [Plugin Maintainers](updating-plugins.md),
  [Remote Bus Clients](updating-remote-clients.md).
- [Staged Upgrades and Rollback](staged-upgrades.md): upgrade one device or a fleet, and roll back.
- [Backup and Restore](backup-restore.md): save the configuration, data and state files before you upgrade.

## Self-hosting Servers

Run your own STT, TTS, or translation backend instead of depending on a third party. Each server has its own page.

- [STT Server](stt-server.md) ([ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server))
- [TTS Server](tts-server.md) ([ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server))
- [Translate Server](translate-server.md) ([ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server))
- [Server Compatibility Layers](server-compat-layers.md): the vendor APIs that each server accepts.
  A client written for OpenAI, Google, DeepL, ElevenLabs or another service can use your own server.
- [Public Server Stack](public-server-stack.md): how the community speech and translation servers are built.
- [TTS Server Deployment](tts-server-deployment.md): the client plugin and the Docker setup for a TTS server.

!!! warning "Alpha channel only"
    The vendor APIs of the STT and translation servers are in prereleases only. Install them with
    `pip install -U --pre ovos-stt-http-server` and `pip install -U --pre ovos-translate-server`.
    The stable TTS server has its vendor APIs.

## Home Assistant

You can join OVOS and Home Assistant in three ways:

- A skill on OVOS controls your Home Assistant devices.
- Wyoming-protocol bridges let Home Assistant use OVOS engines.
- Community add-ons run OVOS inside Home Assistant OS.

Read these pages:

- [Overview](home-assistant.md): the three ways to join the two systems.
- [Wyoming Bridges](wyoming-bridges.md): using OVOS engines as Wyoming-protocol services for HA.
- [Wyoming Wake-word Bridge](wyoming-wakeword-bridge.md): use an OVOS wake-word plugin from Home Assistant.

## Music Assistant

- [Music Assistant](music-assistant.md): search and play media on a Music Assistant server by voice, or stream from it to an OVOS device.

!!! warning "Alpha channel only"
    The packages that search and play media on a Music Assistant server are in prereleases only.
    Install them with `pip install -U --pre ovos-media-provider-mass ovos-media-plugin-mass` on an
    OVOS stack from the alpha channel.

New to OVOS and just want it working on one device? That's the Get Started tab. Building the agent that runs on your fleet? That's the Agents tab.

---
**Read next:** [Production Operations](production-operations.md)
**Related:** [Get Started](start-here.md) · [Agents Overview](agents-overview.md) · [Reference Overview](reference-overview.md)
