# What Can I Say? Default Skills Overview

<!-- agent-hint
covers: A catalog of ready-made skills and media providers, how to add them, and which of them ovos-installer installs.
source: OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/virtualenv/skills-requirements.txt.j2, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/virtualenv/extra-skills-requirements.txt.j2, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/pip.conf.j2, OpenVoiceOS/ovos-installer:ansible/roles/ovos_installer/defaults/main.yml, OpenVoiceOS/ovos-docker:compose/docker-compose.skills.yml, OpenVoiceOS/ovos-docker:compose/docker-compose.skills-extra.yml, OpenVoiceOS/raspOVOS:overlays/base_ovos/home/ovos/.bash_aliases, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skills-overview.md
-->

!!! abstract "In a nutshell"
    A "skill" is an add-on that teaches your assistant to do one thing: tell the weather, set an
    alarm, flip a coin, answer trivia. Below is an index of ready-made skills and media providers
    you can add to OVOS, grouped by what they're for. Most entries link to a subpage with real
    example phrases and install steps. The others link to their repository. Some come pre-loaded
    depending on how you set OVOS up, others you add yourself. See
    [Your First Skill](first-skill.md) if you want to build your own, or the
    [Glossary](glossary.md) for terms.

A non-exhaustive list of skills available for OpenVoiceOS. Whether a given skill is already on your
assistant depends on how you installed it. See the legend below. The
[Ecosystem Index](ecosystem-index.md) lists the public OpenVoiceOS repositories.

The Weather skill and most skills on the Alerts & Time, Fun & Trivia and Utilities subpages show a
**Maturity** rating from repository health. See the [Maturity Scale](maturity.md).

!!! tip "How to get a skill"
    Many of these ship with the skill selection of [`ovos-installer`](ovos-installer.md)
    ([source](https://github.com/OpenVoiceOS/ovos-installer)). Each subpage gives the repository
    link and the install command. To add a skill yourself, use the command for your system. Then
    restart [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core). It scans for installed skills
    automatically.

    - `ovos-installer`, `virtualenv` method: `~/.venvs/ovos/bin/pip install <package>`. This `pip`
      applies the constraints of your [release channel](release-channels.md).
    - [RaspOVOS](https://github.com/OpenVoiceOS/raspOVOS): `ovos-install <package>`. This helper
      applies the alpha constraints file.
    - A virtual environment that you made: activate it, then run `pip install <package>`.
    - Containers: a `pip install` on the host does not reach the containers. See
      [Running OVOS in Containers](docker-deployment.md).

    To build your own, follow [Your First Skill](first-skill.md).

    **Availability legend:**

    - **Installer default**: installed automatically when the `ovos-installer`'s `skills`
      feature is on (the default).
    - **Installer optional**: installed only if you also enable the installer's
      `extra-skills` feature.
    - **Manual install only**: not offered by the installer at all. Add it yourself with
      `ovos-install` (on RaspOVOS) or `pip install` (otherwise).

    The legend applies to the `virtualenv` install method. A `containers` install takes its skills
    from two `ovos-docker` compose files:
    [`docker-compose.skills.yml`](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.skills.yml)
    for the `skills` feature, and
    [`docker-compose.skills-extra.yml`](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.skills-extra.yml)
    for the `extra-skills` feature. For example, Parrot, WikiHow, Wolfie and Randomness are extra
    skills there. Boot Finished is part of the `ovos-core` image. Naptime, IP Address, Speedtest,
    Spelling, Dictation, Audio Recording, Count and System Diagnostics have no container.

---

## [Alerts & Time](skill-examples-alerts-time.md)

| Skill | What it does |
| --- | --- |
| [Alerts](skill-examples-alerts-time.md#alerts-timers-reminders-alarms) | Alarms, timers, reminders, events, todos, with optional CalDAV sync. |
| [Date & Time](skill-examples-alerts-time.md#date-time) | Current time, date, and calendar-day facts. |
| [Naptime](skill-examples-alerts-time.md#naptime-snooze-the-assistant) | Puts the assistant to sleep until you say the wake word, then "wake up". |

## Weather

**Installer default**

Get weather conditions, forecasts, expected precipitation and more! You can also ask for other
cities around the world. Current conditions and weather forecasts come from OpenMeteo.

**Usage examples:**

- What's the temperature in Paris tomorrow in Celsius?
- When will it rain next?
- What's the high temperature tomorrow
- Is it going to snow in Baltimore?
- what is the weather like?

- How windy is it?
- What is the weather this weekend?
- What is the weather in Houston?
- Will it be cold on Tuesday
- What's the temperature?

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-weather](https://github.com/OpenVoiceOS/ovos-skill-weather) · `pip install ovos-skill-weather` · Maturity: Mature

-------

## Smart Home

Controlling actual smart-home devices (lights, plugs, thermostats, scenes) isn't built into OVOS
itself. It is a separate skill,
[`skill-homeassistant`](https://github.com/OscillateLabsLLC/skill-homeassistant), that talks to
[Home Assistant](https://www.home-assistant.io/). OscillateLabs maintains it. The `homeassistant`
feature of `ovos-installer` installs it when you give your Home Assistant URL and access token.
See [OVOS & Home Assistant](home-assistant.md) for the full setup in both directions
(OVOS controlling HA devices, and HA using OVOS's own speech engines), including install steps
and usage examples.

-------

## [Music & Radio](skill-examples-media.md)

These entries are [MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins), not skills. The
installer does not install them.

!!! warning "Alpha channel only"
    The [OCP pipeline](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) loads MediaProvider
    plugins from `ovos-ocp-pipeline-plugin` 1.3.0a1, which is a prerelease. Use the alpha
    [release channel](release-channels.md). On the `stable` and `testing` channels, an installed
    provider is not called.

| Provider | What it does |
| --- | --- |
| [PyRadios](skill-examples-media.md#pyradios) | Plays stations from the Radio Browser API directory. |
| [SomaFM](skill-examples-media.md#somafm) | Plays commercial-free internet radio from SomaFM. |
| [News](skill-examples-media.md#news) | Plays news streams from around the globe. |
| [Local Media](skill-examples-media.md#local-media) | Browses and plays audio/video files from local folders. |

## [Fun & Trivia](skill-examples-fun.md)

| Skill | What it does |
| --- | --- |
| [Dad Jokes](skill-examples-fun.md#dad-jokes) | Tells dad jokes. |
| [Parrot](skill-examples-fun.md#parrot) | Repeats back whatever you say. |
| [Confucius Quotes](skill-examples-fun.md#confucius-quotes) | Quotes from Confucius. |
| [Today in History](skill-examples-fun.md#today-in-history) | Historical events for any calendar day. |
| [Number Facts](skill-examples-fun.md#number-facts) | Trivia facts about numbers. |
| [Movie Master](skill-examples-fun.md#movie-master) | Movie, actor, and production info. |
| [ISS Location](skill-examples-fun.md#iss-location) | Tracks the International Space Station. |
| [DuckDuckGo](skill-examples-fun.md#duckduckgo) | Answers questions via DuckDuckGo. |
| [Wikipedia](skill-examples-fun.md#wikipedia) | Answers questions via Wikipedia. |
| [WikiHow](skill-examples-fun.md#wikihow) | How-to instructions for nearly everything. |
| [Wolfie (Wolfram Alpha)](skill-examples-fun.md#wolfie-wolfram-alpha) | General-knowledge and math questions. |
| [Wordnet](skill-examples-fun.md#wordnet) | Dictionary-like word lookups. |
| [Spelling](skill-examples-fun.md#spelling) | Spells words and phrases aloud. |
| [Personal](skill-examples-fun.md#personal) | The assistant talks about its own "birth" and community. |
| [Hello World](skill-examples-fun.md#hello-world) | Example skill for skill authors to study. |
| [Randomness](https://github.com/OpenVoiceOS/ovos-skill-randomness) | Flips a coin, rolls dice, picks a number. Say "flip a coin". **Installer default** |
| [Count](https://github.com/OpenVoiceOS/ovos-skill-count) | Counts aloud. Say "count to 10". **Installer default** |

## [Utilities](skill-examples-utilities.md)

| Skill | What it does |
| --- | --- |
| [Volume](skill-examples-utilities.md#volume) | Controls OVOS volume by voice. |
| [IP Address](skill-examples-utilities.md#ip-address) | Reports network connection info. |
| [Speedtest](skill-examples-utilities.md#speedtest) | Runs an internet bandwidth test. |
| [Boot Finished](skill-examples-utilities.md#boot-finished) | Announces when startup finishes. By default, it waits for `ovos-core` and the installed skills. |
| [Dictation](skill-examples-utilities.md#dictation) | Transcribes speech to a text file. |
| [Audio Recording](skill-examples-utilities.md#audio-recording) | Records audio to a file by voice. |
| [Commands](skill-examples-utilities.md#commands) | Runs shell scripts and system commands by voice. |
| [System Diagnostics](https://github.com/OpenVoiceOS/ovos-skill-diagnostics) | Reports CPU load, memory use and languages. Say "what is your CPU usage". **Installer default** |

The [`ovos-skill-fallback-unknown`](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown)
skill (**Installer default**) answers when no other skill understands you.

---

**Read next:** [Skill Development Overview](skills-overview.md)
**Related:** [Fun stuff to try](showcase.md) · [Your First Skill](first-skill.md) · [It's not behaving](everyday-help.md) · [Skill Dev F.A.Q.](skill-dev-faq.md)
