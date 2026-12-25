# Utilities Skills

<!-- agent-hint
covers: The utility skills for volume, IP address, speed test, boot status, dictation, audio recording and shell commands.
source: OpenVoiceOS/ovos-skill-volume:__init__.py, OpenVoiceOS/ovos-skill-ip:__init__.py, OpenVoiceOS/ovos-skill-speedtest:__init__.py, OpenVoiceOS/ovos-skill-boot-finished:__init__.py, OpenVoiceOS/ovos-skill-dictation:__init__.py, OpenVoiceOS/ovos-skill-audio-recording:__init__.py, OpenVoiceOS/ovos-skill-cmd:ovos_skill_cmd/__init__.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/virtualenv/skills-requirements.txt.j2
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-examples.md
-->

!!! abstract "In a nutshell"
    These skills control system settings and voice-driven maintenance tasks: volume, network
    info, speed tests, boot status, dictation, audio recording, and shell commands.

## Utilities (System & Voice Control)

!!! note "Installer labels"
    The **Installer default** labels on this page apply to the `virtualenv` method of
    [`ovos-installer`](ovos-installer.md). With the `containers` method, the installer installs
    only two of the skills on this page: Volume, which has its own container, and Boot Finished,
    which is part of the `ovos-core` image.

### Volume

**Installer default (not on the server profile)**

Control the volume of OVOS with verbal commands.

**Usage examples:**

- unmute volume
- volume low
- mute audio
- set the volume level to low
- reset volume

- volume to high
- volume level low
- toggle audio
- low volume
- set volume to maximum
- set the volume to 50 percent
- turn up the volume (a step of 10 percent)
- turn down the volume (a step of 10 percent)
- what volume is it at

The skill sends `mycroft.volume.*` bus messages. A PHAL volume plugin on the device applies them.
On Linux, one such plugin is
[ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) (see [PHAL](phal.md)).

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-volume](https://github.com/OpenVoiceOS/ovos-skill-volume) · `pip install ovos-skill-volume` · Maturity: Stable

### IP Address

**Installer default**

Network connection information.

**Usage examples:**

- What's my IP address?
- What's my network address?
- Tell me my network address
- Tell me my IP address
- What are the last digits of my IP address?

!!! note "\"What network are you connected to?\" asks something else"
    That phrase gets the WiFi network **name**, not the IP address. On a wired connection, the
    skill says that the connection is wired.

!!! warning "Alpha channel only"
    From `ovos-skill-ip` 0.9.1a1, the skill asks [PHAL](phal.md) on the device that heard you for
    the network data. That device needs
    [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager)
    1.4.0a1 or newer and the `nmcli` command. Without an answer, the skill says that network
    information is unavailable. Install the two packages with
    `pip install -U --pre ovos-skill-ip ovos-PHAL-plugin-network-manager`.

    With a [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite, allow
    the response on the server:
    `hivemind-core allow-msg ovos.phal.nm.get.info.response <node_id>`.

    The prerelease also answers these requests:

    - What is my public IP address? The machine that runs the skill asks `api.ipify.org`.
    - How strong is my WiFi signal?

    The stable release reads the network interfaces of the machine that runs the skill. It answers
    the network name question only when `iwlist` is installed on that machine.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-ip](https://github.com/OpenVoiceOS/ovos-skill-ip) · `pip install ovos-skill-ip` · Maturity: Stable

### Speedtest

**Installer default**

Runs an internet bandwidth test using speedtest.net.

**Usage examples:**

- run a speed test

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-speedtest](https://github.com/OpenVoiceOS/ovos-skill-speedtest) · `pip install ovos-skill-speedtest` · Maturity: Stable

### Boot Finished

**Installer default (not on the server profile)**

Tells you when startup finishes. By default, the skill waits for `ovos-core` (`skills`) and for
the installed skills. It does not wait for the listener, audio or GUI services unless you name them
in the `ready_settings` setting of the skill. When the checks pass, the skill emits the
`mycroft.ready` bus event, plays a sound and speaks a short confirmation. See
[choosing what "ready" means](production-operations.md#headless-devices-choosing-what-ready-means).

This is useful on headless devices where you cannot otherwise tell that startup is complete.

!!! warning "Alpha channel only"
    The default list of `ovos-skill-boot-finished` 0.9.5a1 and later does not have the skills in
    `skills.blacklisted_skills`.

**Usage examples:**

- Disable ready notifications.
- Is the system ready?
- Enable ready notifications.

"Disable ready notifications" turns off only the spoken message (`speak_ready`). To turn off the
sound also, set `ready_sound` to `false` in the `settings.json` of the skill. Both settings default
to `true`. See [Skill Settings](skill-settings.md).

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-boot-finished](https://github.com/OpenVoiceOS/ovos-skill-boot-finished) · `pip install ovos-skill-boot-finished` · Maturity: Stable

### Dictation

**Installer default (not on the server profile)**

Continuously transcribes user speech to a text file while enabled.

**Usage examples:**

- start dictation
- stop dictation

The skill works with
[ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener). While dictation is on,
you speak without the wake word. When dictation ends, the skill writes the text to
`~/Documents/dictations/<name>.txt` on the machine that runs the skill. `<name>` is the title that
you give ("start dictation named shopping list") or a numeric timestamp.

!!! warning "Stop words end the dictation"
    In English, a sentence that contains the word `abort`, `disengage`, `off`, `offline` or `stop`
    ends the dictation. The skill does not write that sentence to the file.

    `end dictation` contains none of these words. During a dictation, the skill adds it to the text
    and the dictation continues.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-dictation](https://github.com/OpenVoiceOS/ovos-skill-dictation) · `pip install ovos-skill-dictation` · Maturity: Stable

### Audio Recording

**Installer default (not on the server profile)**

Record audio to a file by voice.

**Usage examples:**

- new recording named {name}
- start recording
- start a recording called {name}
- start a new audio recording called {name}
- begin recording

The skill needs
[ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) (see
[Speech Service](speech-service.md)). During a recording, the wake word and speech-to-text are off,
so the assistant does not process a spoken command. The recording ends when one of these occurs:

- There is no speech for `listener.recording_mode_max_silence_seconds` (default 30).
- The recording reaches the `max_recording_seconds` setting of the skill (default 240).
- A `mycroft.stop` or `recognizer_loop:record_stop` message arrives on the bus.
- The listener detects a stop hotword.

The listener writes `<name>.wav` to `~/.local/share/mycroft/listener/recordings/`, or to
`recordings/` below `listener.save_path`. The file is on the machine that runs the listener.
`<name>` is the title that you give, or the date and time of the start.

!!! warning "Alpha channel only"
    From `ovos-config` 3.8.0a1, the default configuration has a `stop_recording` hotword. The
    listener uses it as the stop hotword (`listener.stop_word`). In English, say "stop recording"
    or "end recording". The hotword needs `ovos-dinkum-listener` 0.11.0a1 or newer, and the
    `ovos-ww-plugin-wakeforge` or `ovos-ww-plugin-vosk` plugin. Install with
    `pip install -U --pre ovos-config ovos-dinkum-listener ovos-ww-plugin-wakeforge`. The stable
    configuration sets no stop hotword.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-audio-recording](https://github.com/OpenVoiceOS/ovos-skill-audio-recording) · `pip install ovos-skill-audio-recording` · Maturity: Stable

### Commands

**Manual install only**

Allows you to execute shell scripts and system commands via voice. Useful for headless boxes
where you want a voice shortcut to a maintenance script instead of SSHing in.

**Usage examples:**

- run script ___
- launch command ___

The blank is a phrase you define yourself. Map each phrase to a script or command under `alias` in
the `settings.json` of the skill (see [Skill Settings](skill-settings.md)):

```json
{
  "alias": {
    "generate report": "/home/ovos/scripts/generate_report.sh"
  }
}
```

With this alias, "run script generate report" runs the mapped command. When the `shell` setting
is `true` (the default), each command runs through a shell.

!!! danger "No confirmation"
    A command runs immediately, without a confirmation step. Map only commands that are safe to run
    by mistake.

!!! warning "Alpha channel only"
    From `ovos-skill-cmd` 0.3.2a2, a phrase with no alias also reaches the skill. The skill says
    that it does not know a script with that name, and runs nothing. The prerelease also lists the
    configured names when you say "which scripts can you run". The stable release matches only the
    configured aliases. Install the prerelease with `pip install -U --pre ovos-skill-cmd`.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-cmd](https://github.com/OpenVoiceOS/ovos-skill-cmd) · `pip install ovos-skill-cmd` · Maturity: Stable

---

**Read next:** [Skill Examples](skill-examples.md)
**Related:** [Alerts & Time](skill-examples-alerts-time.md) · [It's not behaving](everyday-help.md) · [Your First Skill](first-skill.md)
