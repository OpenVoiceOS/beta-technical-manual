# Concepts Overview

<!-- agent-hint
covers: reading order of the Concepts tab
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:pyproject.toml, OpenVoiceOS/ovos-test-harness:README.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: architecture-overview.md
-->

!!! abstract "In a nutshell"
    This tab explains how OpenVoiceOS is built: the processes, the shared message bus that connects them, and the rules each part must follow. It is for developers, integrators, and curious users who want the architecture, not just the install steps. For hands-on install and setup, see the Get Started tab.

This tab is for anyone who wants to understand how OpenVoiceOS is built, not just use it: developers, integrators, and curious users.

## Start here

1. [High-level Overview](architecture-overview.md): the whole system as a team of small independent parts talking over a shared channel.
2. [The Life of an Utterance](life-of-an-utterance.md): follow one spoken sentence from microphone to answer.
3. [MessageBus Service](bus-service.md): the shared channel every other part talks over.
4. [Security & Trust Model](security-model.md): what OVOS assumes about the device it runs on.

## Working with the bus

These go deeper than the service page, for when you are debugging traffic
rather than learning the model.

- [Bus Restart & Reconnect](bus-reconnect.md): what happens to a client when the bus goes away.
- [Bus Namespace Migration](bus-namespace-migration.md): the legacy and spec topic names, and which to emit.
- [Bus Recipes](bus-recipes.md): worked examples of common message exchanges.
- [Bus Bridges](bus-bridge.md): connecting the bus to an external channel, such as a [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite, a chat gateway or another deployment.
- [Scheduled Events](scheduler-service.md): asking for something to happen later.
- [dig_for_message](dig-for-message.md): how a handler finds the message it is answering, and why the wrong one is a common bug.

## Specs and quality

OVOS components follow written specs, and OVOS has tooling to check code against them. Start with the specs themselves, then the tooling, then the badge scale used to mark how mature each part is.

- [Formal Specifications](architecture-specs.md): component contracts written down, not just implemented.
- [Specification Tooling](spec-tooling.md): tools that check code against those contracts.
- [ovos-spec-tools](spec-tools-lib.md) ([repository](https://github.com/OpenVoiceOS/ovos-spec-tools)): the library those tools are built on.
- [ovos-test-harness](spec-test-harness.md) ([repository](https://github.com/OpenVoiceOS/ovos-test-harness)): the test suite that checks a running OVOS stack against the specs.
- [Maturity Scale](maturity.md): how to read the maturity badges used throughout this manual.

## System pieces

Two cross-cutting pieces don't fit under a single service: how plugins get discovered, and how to run OVOS as a library instead of a full assistant.

- [Composable Deployments](composable-deployments.md): using OVOS as a library instead of the full assistant.

Plugin discovery and the list of plugin types live in the Plugins tab with the
rest of the ecosystem. Start at [How Plugins Load](plugin-manager.md).

## Configuration

Start with the overview to learn where config files live and how they layer, then use the reference and locations pages as lookup tables.

- [Overview](config.md): how settings are changed and where they live.
- [Internals](config-internals.md): how the layers are merged, for when the result surprises you.
- [Reference](config-reference.md): lookup table of settings and defaults.
- [All Configuration Keys](config-all-keys.md): every key OVOS ships, generated from the shipped file.
- [Locations](locations-ref.md): the folders OVOS reads and writes.

## ovos-core Internals

[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) is the process that owns skills and intent matching. Its parts:

- [Overview](core.md), [Skill Manager](skill-manager.md), [Intent Service](intent-service.md), [Skill Installer](skill-installer.md).

## Sibling Services

Speech, audio, GUI and PHAL run as their own processes on the bus, separate from `ovos-core`. By default, media playback runs inside the audio service. The opt-in `ovos-media` daemon moves it to its own process. Some pages in this section cover one part of a service. The OCP pipeline plugin is an exception: it runs inside `ovos-core`, as part of the intent pipeline. Start with the page for the part of the system that you want to study.

!!! warning "Alpha channel only"
    `ovos-media` has prereleases only. Install it with `pip install -U --pre ovos-media`.

- [Speech Service](speech-service.md), [Audio Service](audio-service.md), [Media Service](ovos-media.md).
- A first task with the media service: [Play a local file with ovos-media](ovos-media-story.md).
- Media internals: [OCP Pipeline Plugin](ovos-media-pipeline.md), [MPRIS Integration](ovos-media-mpris.md), [Legacy Compatibility](ovos-media-compat.md).
- [Screens on OVOS](gui-status.md), [GUI Service (legacy)](gui-service.md).
- [PHAL](phal.md) for hardware access, and [Writing PHAL Plugins](phal-authoring.md).

Digging into how intents get matched? That's the Pipeline tab. Building a skill? That's the Skills tab.

---
**Read next:** [High-level Overview](architecture-overview.md)
**Related:** [Pipeline Overview & Reference](pipelines-overview.md) · [Skill Development Overview](skills-overview.md) · [Reference Overview](reference-overview.md)
