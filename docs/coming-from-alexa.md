# Coming From Alexa or Google Assistant?

<!-- agent-hint
covers: comparison with Alexa and Google Assistant for new users
source: OpenVoiceOS/ovos-installer:README.md, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/tasks/venv.yml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/virtualenv/skills-requirements.txt.j2, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/virtualenv/extra-skills-requirements.txt.j2, OpenVoiceOS/ovos-installer:tui/channels.sh, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-skill-alerts:__init__.py, OpenVoiceOS/ovos-skill-alerts:util/alert_manager.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-media-plugin-mass:docs/configuration.md, OpenVoiceOS/raspOVOS:build_raspOVOS_base_lite.sh
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-installer.md
-->

!!! abstract "In a nutshell"
    OVOS is a voice assistant you run yourself, not a product you buy off a shelf. So the
    on-ramp looks different from Alexa or Google Assistant. Here is an honest
    comparison: what's the same, what's missing, what setup looks like, and what works the
    moment you're done. Read it before you start.

## The short version

- There is **no retail OVOS device** you can buy and plug in. The closest equivalent is
  flashing the [RaspOVOS](install-raspovos.md) image onto a Raspberry Pi and its SD card. That
  is a half-hour, one-time setup, not an unbox-and-go experience. The stable RaspOVOS images do
  not get updates, so they are not the recommended path for a new setup. For a supported setup
  on a Raspberry Pi, install Raspberry Pi OS and run the [ovos-installer](ovos-installer.md).
  Read the [image status](install-raspovos.md) before you flash.
- There is **no companion phone app** for pairing or day-to-day control, the way the Alexa or
  Google Home apps work. You set up and configure OVOS over SSH in a terminal, or by editing a
  text file. See [Make It Yours](personalize.md). RaspOVOS images also serve a skill settings
  editor that you open in a browser (`http://<device-ip>:8000`). Some images also serve a
  configuration editor (port 9210). These web pages are not a companion app.
- There is **no generally usable on-screen visual assistant**. See
  [Screens on OVOS](gui-status.md) for the honest state of that. OVOS is voice-first. A
  screen, where present, is a bonus, not the primary interface.
- **Smart-home control isn't automatic.** Alexa and Google devices come with smart-home skills
  built in. OVOS needs a one-time Home Assistant setup. See
  [OVOS & Home Assistant](home-assistant.md).
- **"Skill" means something different here.** Both platforms use the word, but OVOS has no
  centralized skill store or certification process. You install skills directly, with
  `pip` or the OVOS installer, not through a marketplace.
- In exchange, you get an assistant that runs on hardware you choose and is not tied to one
  company's cloud. For the parts you choose to run locally, it doesn't have to send your voice
  anywhere at all. See [Privacy & Security](privacy-security.md) for exactly what a default
  install does and doesn't send over the network.

## What setup actually looks like

There's no pairing screen or phone app. You either:

1. Flash the [RaspOVOS](install-raspovos.md) image to an SD card and boot a Raspberry Pi with
   it. This is the closest thing to "unbox and go" that exists.
2. Run the [ovos-installer](ovos-installer.md) against an existing Linux install (Raspberry Pi
   OS or a regular desktop or laptop). This is a guided, menu-driven wizard, but you run it from
   a terminal, typically over SSH if the device is headless. The web wizard at
   [start.openvoiceos.org](https://start.openvoiceos.org/) prepares the install command in
   your browser and shows the progress. You still paste the command into the device's
   terminal. See [Set up from the web wizard](ovos-installer.md#set-up-from-the-web-wizard).

!!! warning "Alpha channel only"
    The installer also runs on a Mac with Apple Silicon and macOS 15 or later. On a Mac, it
    offers only the `alpha` release channel, which installs prereleases. See the
    [macOS notes](https://github.com/OpenVoiceOS/ovos-installer/blob/main/docs/macos.md).

If you've never used SSH before, budget extra time for that step. The RaspOVOS image needs no
SSH, but read its [status](install-raspovos.md) first.

## What works on day one

The default wake word is "Hey Mycroft". Say it, then your request.

Once installed, these work immediately with no extra setup. They roughly match what you'd
expect from Alexa or Google Assistant out of the box:

- Timers, alarms, and reminders
- Weather
- General knowledge questions (via DuckDuckGo, Wikipedia, and similar)
- Small talk

Internet radio and jokes are not in the default skill set of the
[ovos-installer](ovos-installer.md). For jokes, turn on the `extra-skills` feature in the
installer. See [Dad Jokes](skill-examples-fun.md#dad-jokes). For internet radio, see
[Music & Radio](skill-examples-media.md).

!!! warning "Alpha channel only"
    [Music & Radio](skill-examples-media.md) plays radio through media provider plugins. They
    need a prerelease of the OCP pipeline, the part of OVOS that handles "play ..." requests.
    The `alpha` channel of the installer has that prerelease. On the default `testing` channel,
    the `extra-skills` feature of a `virtualenv` install adds radio skills instead. Those skills
    are deprecated.

See [What can I say?](skill-examples.md) for the full, browsable list. See
[Screens on OVOS](gui-status.md) if you're wondering about visual responses on a device
with a screen.

## What needs extra setup

- **Smart-home control** (lights, thermostats, scenes) needs a Home Assistant instance and a
  one-time skill setup. See [OVOS & Home Assistant](home-assistant.md).
- **A different wake word or voice** needs an edit to a config file, not a voice command or an
  app toggle. See [Make It Yours](personalize.md). The installer asks for your language during
  setup. To change it later, edit the config file. See
  [Change your language](personalize.md#change-your-language).
- **Playing your own music library or a streaming service** needs an additional plugin. See
  [Music & Radio](skill-examples-media.md).

## What you won't be able to move across

Some Echo habits have no equivalent. It is better to know that before you unplug anything.

- **Synchronized multi-room audio.** Speaker groups that play the same thing in step across
  rooms are not part of OVOS itself. Each full install is independent. With
  [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/),
  [satellites](satellites.md) in other rooms can share one assistant on a server. This does not
  synchronize their playback. Synchronized playback needs a system-level solution such as
  [Snapcast](https://github.com/badaix/snapcast), which neither OVOS nor the
  [RaspOVOS](install-raspovos.md) image ships. You wire it up yourself, and it is not driven by
  voice.
- **Shopping and to-do lists.** [ovos-skill-alerts](skill-examples-alerts-time.md) manages
  to-dos and named lists by voice. Say "create a shopping list". The skill asks for the items,
  and you say them one at a time. Later, say "add items to the shopping list". The lists stay
  on the device unless you connect a CalDAV server, for example Nextcloud with the Tasks app.
  Then a phone app that reads CalDAV tasks can show them. Connect the server before you create
  the list. See the
  [CalDAV settings](https://github.com/OpenVoiceOS/ovos-skill-alerts/blob/dev/docs/settings.md).
  There is no OVOS list app.
- **Voice shopping, calling, and messaging.** OVOS has no purchasing, no drop-in, no
  announcements between devices, and no calls.
- **A phone app.** There is no app. You edit a config file, or use the web editors that
  RaspOVOS images serve. [Make It Yours](personalize.md) walks through the edits you are most
  likely to want.

Everything in this list is something you can build. OVOS is a toolkit, and skills are Python.
None of it arrives working the way it does on an Echo.

!!! warning "Alpha channel only"
    For music in other rooms, OVOS has plugins for
    [Music Assistant](https://music-assistant.io/). They search its library and play on one of
    its players by voice. These plugins are prereleases. See
    [OVOS & Music Assistant](music-assistant.md).

---

**Read next:** [Install with ovos-installer](ovos-installer.md) · [RaspOVOS](install-raspovos.md)
**Related:** [OVOS & Home Assistant](home-assistant.md) · [What can I say?](skill-examples.md) · [Privacy & Security](privacy-security.md) · [Screens on OVOS](gui-status.md)

*Source code: [OpenVoiceOS/ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) · [OpenVoiceOS/raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) · [OpenVoiceOS/ovos-skill-alerts](https://github.com/OpenVoiceOS/ovos-skill-alerts)*
