# Alerts & Time Skills
<!-- agent-hint
covers: the alerts, date and time, and naptime skills, with usage phrases and install lines
source: OpenVoiceOS/ovos-skill-alerts:__init__.py, OpenVoiceOS/ovos-skill-alerts:docs/bus-api.md, OpenVoiceOS/ovos-skill-date-time:__init__.py, OpenVoiceOS/ovos-skill-naptime:__init__.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-examples.md
-->

!!! abstract "In a nutshell"
    These skills cover alarms, timers, reminders, the current date and time, and putting the
    assistant to sleep.

## Alerts (Timers, Reminders & Alarms)

**Installer default**

A skill to manage alarms, timers, reminders, events and todos, with optional CalDAV sync for
reminders, events, and todos (alarms and timers never sync). Handy if you want a hands-free
alarm clock, kitchen timer, or todo list that survives a reboot and can sync with an
external calendar.

**Usage examples:**

- What are my upcoming reminders?
- Cancel all reminders.
- When is my next alarm?
- Schedule an appointment for tennis on friday at 2 PM.
- Which alert did I miss?

- remind me to take out the trash every Thursday and Sunday at 7 PM.
- Start a timer for 30 minutes.
- Did I miss anything?
- Set an alarm for 8 AM.
- Set a daily alarm for 8 AM.

Remove the Mycroft alarm, reminder and timer skills before you install this skill, because their intents collide with it.

Other skills can list alerts over the bus with `ovos.alerts.get_alerts`. The answer arrives on `ovos.alerts.get_alerts.response`. The fields and answers are in the skill's [bus API page](https://github.com/OpenVoiceOS/ovos-skill-alerts/blob/dev/docs/bus-api.md).

!!! warning "Alpha channel only"
    Other skills can also create and cancel alerts with `ovos.alerts.create` and `ovos.alerts.cancel`. Each message gets its answer on `<message>.response`. The skill refuses to create an alert whose time is in the past, unless the alert repeats. Install a prerelease for these two messages: `pip install -U --pre "ovos-skill-alerts>=0.13.5a1"`.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-alerts](https://github.com/OpenVoiceOS/ovos-skill-alerts) · `pip install ovos-skill-alerts` · Maturity: Mature

-------

## Date & Time

**Installer default**

Get the current time, date, or information about specific calendar days.

**Usage examples:**

- What time is it?
- Tell me the day of the week
- What day was July 4th 2020?
- What's the date?
- What's the time

- How many days until July 4th
- What time is it in Paris?

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-date-time](https://github.com/OpenVoiceOS/ovos-skill-date-time) · `pip install ovos-skill-date-time` · Maturity: Mature

-------

## Naptime (Snooze the Assistant)

**Installer default** (not on the `server` profile)

Put the assistant to sleep when you don't want to be disturbed. While it sleeps, the wake word does
not start a command. To wake it by voice, say the wake word, then say "wake up" within 10 seconds. The
[Speech Service](speech-service.md#listening-state-machine) page describes sleep mode.

Set `mute` to `true` in the skill settings to also mute the audio while the assistant sleeps.

**Usage examples:**

- Nap time
- Hey Mycroft, wake up
- Go to sleep

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-naptime](https://github.com/OpenVoiceOS/ovos-skill-naptime) · `pip install ovos-skill-naptime` · Maturity: Mature

---

**Read next:** [Skill Examples](skill-examples.md)
**Related:** [Utilities](skill-examples-utilities.md) · [Your First Skill](first-skill.md) · [It's not behaving](everyday-help.md)
