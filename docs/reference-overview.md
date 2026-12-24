# Reference Overview

<!-- agent-hint
covers: reading order of the Reference tab
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-docs-viewer:ovos_docs_viewer/ovos_docs.py, TigreGotico/numtag:numtag/__init__.py, TigreGotico/chronologia:chronologia/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: index.md
-->

!!! abstract "In a nutshell"
    This tab is for looking up a specific fact: an event name, a CLI command, a repository, a parser library, or a hardware detail, without reading a tutorial. It also holds the pages contributors need: how to submit a change and how the CI workflows work.

## Start here

1. [OVOS Repository Index](ecosystem-index.md): the public repositories of the [OpenVoiceOS GitHub organization](https://github.com/OpenVoiceOS) and what each one does.
2. [Bus Events Reference](bus-events.md): the messagebus events skills and services send and listen for.
3. [Command-line Tools](cli-tools.md): the CLI commands installed with OVOS.
4. [Core Libraries](core-libraries.md): the shared libraries most components depend on.
5. [All Configuration Keys](config-all-keys.md): every key of the shipped `mycroft.conf` with its default, for pure key lookups.

## NLP Libraries (parsers)

Standalone text-parsing libraries used across OVOS, each usable on its own outside a running assistant.

- [Language Names](lang-parser.md), [Numbers](number-parser.md), [Dates & Time](date-parser.md).
- [Colors](color-parser.md), [Quebra Frases](quebra-frases.md) (sentence splitting).

To read or speak numbers, call the [numtag](https://github.com/TigreGotico/numtag) library. To read dates, times and durations from text, call the [chronologia](https://github.com/TigreGotico/chronologia) library. The [Numbers](number-parser.md) and [Dates & Time](date-parser.md) pages describe the OVOS wrapper libraries, `ovos-number-parser` and `ovos-date-parser`.

!!! warning "Alpha channel only"
    `numtag` has only prereleases: install it with `pip install -U --pre numtag`. The prereleases of `ovos-number-parser` use `numtag`, and the prereleases of `ovos-date-parser` use `chronologia`. Their stable releases do not.

## Hardware

Building or wiring a physical device: general integration guidance, sound hardware setup, and the two reference Mycroft devices.

- [Hardware Integrators](hardware-integrators.md): building a physical device on OVOS.
- [i2c Sound & Audio Setup](i2c-sound.md): wiring up sound hardware.
- [Mark 1](mark1.md) and [Mark 2](mark2.md): the reference Mycroft hardware.

## Tools

Standalone utilities: a terminal viewer for OVOS documentation, and a web UI for editing skill settings.

- [ovos-docs-viewer](docs-viewer.md) ([GitHub](https://github.com/OpenVoiceOS/ovos-docs-viewer)): reads OVOS documentation in the terminal and caches it on the first run. Its `technical` key opens the [ovos-technical-manual](https://github.com/OpenVoiceOS/ovos-technical-manual), not this manual.
- [ovos-skill-config-tool](skill-settings.md#web-based-settings-ui-community) ([GitHub](https://github.com/OscillateLabsLLC/ovos-skill-config-tool)): a community web UI for editing skill settings.

!!! warning "Alpha channel only"
    Install `ovos-docs-viewer` with `pip install -U --pre ovos-docs-viewer`. The stable release 0.0.1 stops with an error on the first launch.

## Contributing & Project Infra

For maintainers and contributors: how to get a change merged, and how the [gh-automations](https://github.com/OpenVoiceOS/gh-automations) CI workflows are structured.

- [Development Environment](dev-environment.md): build, run, and debug a core repo from a source checkout.
- [Contributing](contributing.md): how to get a change merged.
- **gh-automations**: [Overview](gh-automations-overview.md), [Release Flow](gh-automations-release.md), [Workflows](gh-automations-workflows.md), [Release Workflows](gh-automations-release-workflows.md), [PR Check Workflows](gh-automations-pr-workflows.md), [Quality Workflows](gh-automations-quality-workflows.md).

## Project Info

Background on the project itself: its history, archived repos, and its license.

- [Timeline](timeline.md), [Deprecated & Archived Repos](deprecated-repos.md), [License](license.md).

Looking for how a concept works rather than a lookup table? That's the Concepts tab.

---
**Read next:** [OVOS Repository Index](ecosystem-index.md)
**Related:** [Concepts Overview](concepts-overview.md) · [Skill Development Overview](skills-overview.md) · [Production Overview](production-overview.md)
