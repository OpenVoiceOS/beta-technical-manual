# Start Here

<!-- agent-hint
covers: Entry page for new users: install routes, supported systems, next steps and help links.
source: OpenVoiceOS/ovos-installer:README.md, OpenVoiceOS/ovos-installer:docs/supported-systems.md, OpenVoiceOS/ovos-installer:tui/channels.sh, OpenVoiceOS/ovos-installer:tui/methods.sh, OpenVoiceOS/raspOVOS:README.md, OpenVoiceOS/raspOVOS:docs/dev/ci-tiers.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-installer.md
-->

!!! abstract "In a nutshell"
    This tab is for anyone new to OpenVoiceOS. It covers picking an install route, getting the assistant running, and fixing the first problems you hit. It is not for developers who want to understand the internals or build a skill; see the Concepts and Skills tabs for that.

This tab is for anyone new to OpenVoiceOS: picking hardware, installing, and getting the assistant talking back.

## Start here

Pick one of the two install routes below, then move on to the three pages that follow. They cover changing the wake word and voice, trying example projects, and finding out which skills you can talk to.

First, pick your install route:

- **[Install with ovos-installer](ovos-installer.md)** (recommended): the guided path for most hardware, including an existing Raspberry Pi OS setup. The web wizard at [start.openvoiceos.org](https://start.openvoiceos.org) asks for your language, device and preferences, and gives you the install command. Source: [OpenVoiceOS/ovos-installer](https://github.com/OpenVoiceOS/ovos-installer).
- **[RaspOVOS image](install-raspovos.md)** (alternative): a flash-and-boot SD card image for a spare Raspberry Pi. Its **stable** images get no updates. The DEV builds on the [releases page](https://github.com/OpenVoiceOS/raspOVOS/releases) are for developers. CI runs automated image checks on them, but no check on Pi hardware, so check status first. The installer is the supported route. Source: [OpenVoiceOS/raspOVOS](https://github.com/OpenVoiceOS/raspOVOS).

The installer is tested on common Linux distributions (Raspberry Pi OS included), WSL2, and macOS 15 or later on Apple Silicon. See the [supported systems](https://github.com/OpenVoiceOS/ovos-installer/blob/main/docs/supported-systems.md). To choose a Raspberry Pi model, see [Prepare your hardware](install-raspovos.md#step-1-prepare-your-hardware).

Once the assistant is installed:

1. [Make it yours](personalize.md): change the wake word, voice, and language once the assistant is running.
2. [Fun stuff to try](showcase.md): a tour of things to build once the basics work.
3. [What can I say? (Skills)](skill-examples.md): a catalog of skills with example phrases. It shows which skills the installer adds by default.

## More install options

If neither of the two routes above fits, install by hand.

- **Manual & Advanced Install**: [Release channels](release-channels.md): for tinkerers who want to install the packages by hand, for example from the stable channel. The installer offers the testing and alpha channels. On macOS, the Mark II and the DevKit, it offers only the alpha channel.
- **Containers**: [Running OVOS in Containers](docker-deployment.md): the [ovos-docker](https://github.com/OpenVoiceOS/ovos-docker) images and compose files. The installer can also install with containers on supported hardware.

## Coming from somewhere else

If you already used a different assistant, start with the page that matches it. It maps old habits and terms onto their OVOS equivalent.

- [Coming from Mycroft](coming-from-mycroft.md): what carries over if you had a Mycroft device.
- [Coming from Alexa](coming-from-alexa.md): what to expect if you're used to a commercial assistant.
- [Accessibility](accessibility.md): using OVOS by voice without sight or a screen, and where support is limited, for example for Deaf and Hard-of-Hearing users.

## Help & Troubleshooting

Something not working? Start with the quick-fix page. Move to the decision tree only if the quick fixes do not solve it.

- [It's not behaving](everyday-help.md): quick fixes for common problems. Most of them need no terminal.
- [Troubleshooting & Debugging](troubleshooting.md): a deeper decision tree for tracking down why a command failed.
- [RaspOVOS Troubleshooting](raspovos-troubleshooting.md): fixes specific to the Raspberry Pi image: power, sound, wake word, STT.

Want to understand how OVOS works internally rather than just use it? That's the Concepts tab. Ready to build a skill of your own? That's the Skills tab.

---
**Read next:** [Install with ovos-installer](ovos-installer.md)
**Related:** [Concepts Overview](concepts-overview.md) · [Skill Development Overview](skills-overview.md) · [Reference Overview](reference-overview.md)
