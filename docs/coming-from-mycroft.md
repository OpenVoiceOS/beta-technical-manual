# Coming from Mycroft

<!-- agent-hint
covers: what stays the same and what changes for a Mycroft user
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-installer:ansible/roles/ovos_hardware_mark2/README.md, OpenVoiceOS/raspOVOS:overlays/base_ovos/usr/libexec/ovos-i2csound, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: migrating-from-mycroft.md
-->

!!! abstract "In a nutshell"
    You had a Mycroft device or a `mycroft-core` install and you want to know what daily
    use looks like on OVOS. Short answer: the same habits work. The wake word is still
    "Hey Mycroft" by default, skills still answer the same phrases, and dialog files and
    intents behave the way you remember. What changed is everything behind the scenes:
    there is no cloud account. New to the words here? See the
    [Glossary](glossary.md).

This guide is for people who *use* a voice assistant. If you wrote Mycroft skills and want
to port them, read [Migrating from Mycroft](migrating-from-mycroft.md) instead.

## What stays the same

- The default wake word is still "Hey Mycroft". You can change it, but you do not have to.
- Skills, intents, and dialog files use the same model. Community skills you remember, such as
  [weather](https://github.com/OpenVoiceOS/ovos-skill-weather) and
  [timers](https://github.com/OpenVoiceOS/ovos-skill-alerts), exist as OVOS skills. Music and
  radio come from [media provider plugins](ocp-pipeline.md#mediaprovider-plugins), not from
  skills. See [Music & Radio](skill-examples-media.md).
- The configuration file is still called `mycroft.conf`. See
  [Configuration Management](config.md) for its location. See the
  [Configuration Reference](config-reference.md#1-core-settings) for units, time format and
  date format.

!!! warning "Alpha channel only"
    Media provider plugins need a prerelease of the OCP pipeline, the part of OVOS that
    handles "play" requests. A default install does not include a provider: install each one
    that you want. On a stable or testing install, music and radio need the older skills that
    these plugins replace.

## What is different for you

- **No account, no pairing.** There is no `home.mycroft.ai` and no pairing code on first
  boot. The device works out of the box.
- **Settings live on the device.** Anything you changed on the Mycroft web
  dashboard is a local setting. Most everyday changes work by voice or through a
  small config edit. Start with [Make it yours](personalize.md).
- **Speech services are yours to pick.** Speech-to-Text (STT) and Text-to-Speech (TTS) come
  from swappable plugins. The default configuration uses public servers that the community
  runs. With this default, your voice audio and the text to speak leave the device. You can
  run speech on the device or on your own server instead. See
  [Choosing Plugins](choosing-plugins.md) and [Privacy & Security](privacy-security.md).
- **Old Mycroft hardware can keep working.** This applies to a Raspberry Pi that ran Picroft,
  to a [Mark 1](mark1.md) and to a [Mark II](mark2.md). Install 64-bit Raspberry Pi OS, then
  run [ovos-installer](ovos-installer.md). A Mark II needs Debian Trixie (13), so use the
  Raspberry Pi OS release that is based on it: on a Mark II with a different release, the
  installer stops. On a Mark II, select the `virtualenv` method. The installer installs the
  Mark II audio driver. The [RaspOVOS image](install-raspovos.md) does not include this
  driver, and its stable images receive no updates. Mark II support is best-effort.
- **Skill installation changed.** There is no Mycroft Marketplace. Skills install like
  Python packages. See [Skill Installer](skill-installer.md).

---

**Read next:** [Install with ovos-installer](ovos-installer.md) · [Make it yours](personalize.md)
**Related:** [RaspOVOS image](install-raspovos.md) · [Fun stuff to try](showcase.md) · [It's not behaving](everyday-help.md) · [Migrating from Mycroft](migrating-from-mycroft.md)
