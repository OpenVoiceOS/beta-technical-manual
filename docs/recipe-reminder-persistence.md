# A reminder skill: scheduled events across a restart

<!-- agent-hint
covers: a reminder skill on scheduled events that survive a restart
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/scheduler.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/service.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-skill-alerts:util/alert_manager.py, TigreGotico/numtag:numtag/tagger.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: scheduler-service.md
-->

!!! abstract "In a nutshell"
    You build a reminder skill on `OVOSSkill` where each reminder is a single
    scheduled event. A SCHEDULER-1 scheduler keeps the event on disk across a
    device restart. The skill keeps a list of its pending reminders. In
    `initialize()` it calls `schedule_event` again for each one, to subscribe its
    handler. It removes a reminder from the list when it fires or is canceled.

**When you'd want this:** the user says "remind me in 10 minutes to check the
oven", and the reminder must still fire even if the device rebooted in the
meantime.

`self.schedule_event` sends the request to the
[scheduler](scheduler-service.md). A SCHEDULER-1 scheduler writes the schedule
to disk when it accepts the request. On startup, it reloads every pending
schedule, recomputes what is still due, and fires anything it missed while it
was down. This persistence across restarts needs a SCHEDULER-1 scheduler. The skill uses SCHEDULER-1 when
the scheduler client is installed and a SCHEDULER-1 scheduler answers on the
bus. Otherwise it uses the older `mycroft.scheduler.*` topics. A SCHEDULER-1 scheduler keeps the schedule across a restart, but the
restarted skill has no handler subscribed for it. The skill must call `schedule_event` again
with the same name in `initialize()`. A request with the same name replaces the stored one,
so this does not make duplicates. The skill also tracks its own reminders to answer "what's
still pending" and "cancel this one".

!!! warning "Alpha channel only"
    Only prereleases of `ovos-bus-client` have the SCHEDULER-1 scheduler and
    its client, and only prereleases of `ovos-workshop` use them. There,
    `schedule_event` puts the request on a queue, a background thread sends it,
    and the call returns at once. A stable install has the older scheduler, and
    `schedule_event` sends the request itself. That scheduler writes its events
    to disk only when it shuts down.
    A request that repeats a name adds a second event there. The settings file
    holds each reminder, and `initialize()` sends it again. Thus a reminder also
    survives a power loss there. See [Release Channels](release-channels.md).

```python
import datetime
from numtag import tag_numbers
from ovos_utils.time import now_local
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class ReminderSkill(OVOSSkill):
    def initialize(self):
        # re-subscribe the handler for each reminder that survived a restart
        for name, item in self.settings.get("pending_reminders", {}).items():
            when = datetime.datetime.fromisoformat(item["when"])
            self.schedule_event(self.handle_reminder_due, when,
                                data={"text": item["text"], "name": name},
                                name=name, context=item["context"])

    @intent_handler("set_reminder.intent")
    def handle_set_reminder(self, message):
        numbers = tag_numbers(message.data.get("minutes", "5"), self.lang)
        minutes = numbers[0].number if numbers else 5
        text = message.data.get("task", "your reminder")
        when = now_local() + datetime.timedelta(minutes=minutes)
        name = f"reminder_{when.timestamp():.0f}"

        self.schedule_event(self.handle_reminder_due, when,
                            data={"text": text, "name": name},
                            name=name, context=message.context)

        pending = self.settings.get("pending_reminders", {})
        pending[name] = {"when": when.isoformat(), "text": text,
                         "context": message.context}
        self.settings["pending_reminders"] = pending
        self.settings.store()

        self.speak_dialog("reminder_set", {"minutes": minutes})

    def handle_reminder_due(self, message):
        # self.play_audio(self.find_resource("chime.mp3", "snd")) would play a
        # sound file instead of/before speaking — see self.play_audio
        self.speak_dialog("reminder_due", {"text": message.data["text"]})
        pending = self.settings.get("pending_reminders", {})
        pending.pop(message.data["name"], None)
        self.settings["pending_reminders"] = pending
        self.settings.store()

    @intent_handler("cancel_reminder.intent")
    def handle_cancel_reminder(self, message):
        pending = self.settings.get("pending_reminders", {})
        # cancel every reminder we know about; a real skill would
        # let the user pick one by name/time instead
        for name in list(pending):
            self.cancel_scheduled_event(name)
            pending.pop(name)
        self.settings["pending_reminders"] = pending
        self.settings.store()
        self.speak_dialog("reminders_cleared")
```

The slot value is the matched text, which can be a number word.
[`numtag`](https://github.com/TigreGotico/numtag) reads it. Add `numtag` to the
requirements of the skill.

!!! warning "Alpha channel only"
    PyPI has only prereleases of `numtag`. Install it with `pip install -U --pre numtag`.

The skill needs the files that follow. See [Resource Files](resource-files.md)
for the folder layout, and [Padatious Intents](intents-padatious.md) for the
`.intent` template format.

`locale/en-us/intent/set_reminder.intent`:

```text
remind me in {minutes} minutes
remind me in {minutes} minutes to {task}
```

`locale/en-us/intent/cancel_reminder.intent`:

```text
cancel my reminders
delete all my reminders
```

`locale/en-us/dialog/reminder_set.dialog`:

```text
I'll remind you in {minutes} minutes
```

`locale/en-us/dialog/reminder_due.dialog`:

```text
Reminder: {text}
```

`locale/en-us/dialog/reminders_cleared.dialog`:

```text
I cleared your reminders
```

### Why the skill still keeps `pending_reminders`

The scheduler owns the timer. The skill still owns the user-facing list of
what it promised. `pending_reminders` in [settings](skill-settings.md) tells
`handle_cancel_reminder` which schedule names to cancel. `initialize()` reads it
to subscribe each handler again. A listing or status intent can read it too.

The SCHEDULER-1 scheduler restores the schedule itself, but only a subscribed
handler receives the event.
[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) starts the scheduler
before it loads the skills. Thus, if the device was off past the due time, the
scheduler can fire the missed occurrence while no handler is subscribed. Then it
deletes the one-shot schedule.

The reminder still arrives, because `initialize()` calls `schedule_event` again
with the stored due time. That time is in the past, so the scheduler fires the
new schedule immediately (see the
[misfire policy](scheduler-service.md#misfire-policy)). `handle_reminder_due`
then removes the reminder from `pending_reminders`. Always send the stored time,
and do not skip a reminder that is past due.

### Moving parts

- `self.schedule_event(handler, when, data=None, name=None, context=None)`: `when` accepts a
  `datetime.datetime` (absolute) or an `int`/`float` (seconds from now). Use an
  aware datetime, such as one from `ovos_utils.time.now_local()`, or seconds.
  The skill reads a naive datetime in the configured timezone, not in the
  system timezone. `name` is
  the handle you cancel or update by later. Full signature and semantics: [Scheduling Events](ovos-skill.md#scheduling-events).
- The scheduler fires the event with `context`. On a SCHEDULER-1 scheduler, a request with the same name replaces the stored context. Thus, keep the context of the first request and send it again. A call from `initialize()` without it loses the session of the [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite that asked for the reminder. A stable `ovos-workshop` ignores the `context` argument of a call from `initialize()`. There, a reminder that only `initialize()` sends fires without that session.
- `self.cancel_scheduled_event(name)` / `self.update_scheduled_event(name, data)`: manage an existing timer by name. `update_scheduled_event` has no effect with a stable `ovos-bus-client`: its message does not reach the scheduler.
- For a recurring alarm (not a one-shot reminder), use `self.schedule_repeating_event(handler, when, frequency, name=...)` instead. Same page.
- `self.settings` is a `JsonStorage` (dict-like) backed by `settings.json`. `self.settings.store()` writes it to disk immediately. See [Skill Settings](skill-settings.md) for the storage location and lifecycle.
- Source: `OVOSSkill` is in [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop). The scheduler and its client are in [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client).

!!! tip "Full production example"
    [`ovos-skill-alerts`](https://github.com/OpenVoiceOS/ovos-skill-alerts) implements this pattern for real alarms and timers, including recurring (weekday) alarms via `schedule_repeating_event`.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Scheduling Events](ovos-skill.md#scheduling-events) · [Scheduled Events](scheduler-service.md) · [Skill Settings](skill-settings.md) · [`ovos-skill-alerts`](https://github.com/OpenVoiceOS/ovos-skill-alerts)
