# Scheduled Events

<!-- agent-hint
covers: the scheduler's request fields, bus topics, timing forms, misfire policy, restart behavior and ownership rules
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/service.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/schedules.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/validation.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/store.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/legacy.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/scheduler.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/architecture:scheduler-1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: recipe-reminder-persistence.md
-->

!!! abstract "In a nutshell"
    A skill that wants something to happen later, a timer, an alarm, a
    recurring reminder, does not keep its own clock. It asks the scheduler
    to fire an event at a wall-clock instant, and goes on with its life. The
    scheduler remembers the request on disk, fires the event even if the
    device rebooted in between, and tells the owner when it missed one. From
    a skill, this is `self.schedule_event` and friends. See [Scheduling
    Events](ovos-skill.md#scheduling-events) for that API. The sections below
    describe what the scheduler itself guarantees underneath it.

!!! warning "Alpha channel only"
    This page describes the scheduler of
    [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client)
    `>=2.12.5a1`. The skill methods use it with `ovos-workshop>=9.6.4a1`.
    These are prereleases. The stable `ovos-core` requires
    `ovos-bus-client<2.0.0`, which has the older `mycroft.scheduler.*`
    scheduler without these guarantees. See
    [Release channels](release-channels.md).

??? info "📐 Formal specification"
    **[OVOS-SCHEDULER-1 — Scheduled Events](https://github.com/OpenVoiceOS/architecture/blob/dev/scheduler-1.md)** is prescriptive: where the shipped scheduler differs from it, the implementation is wrong. See also the [spec index](architecture-specs.md).

The scheduler is one service on the bus. Any component, a skill, a plugin,
a remote participant relayed through a [bridge](bus-bridge.md), asks it to
fire a named event at a future instant and gets that event back on the bus
when the time comes. The component does not need to stay running in the
meantime: the scheduler tracks due dates on its own and survives the
requester's restart, and its own.

[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) runs the scheduler
by default. `python -m ovos_core --disable-event-scheduler` turns it off. The `ovos-core` command of
the stable 2.1.1 ignores this flag.

## Identity and naming

A schedule belongs to the component that created it, identified by the
`skill_id` the request message carried, not by any field in the request
body. Two components can each use the id `"morning"` without colliding,
because a schedule's true identity is the pair (`skill_id`, `id`).

The event a schedule fires must be named `<skill_id>.<name>`, the owner's
own namespace plus a name it picks. An `ovos.scheduler.schedule` request
cannot name an event outside the namespace of the `skill_id` that the
request states. This is scoping, not authentication: the bus does not
verify that `skill_id`. `ovos-bus-client` also serves the older
`mycroft.scheduler.*` topics until version 3.0.0. The namespace and
ownership rules on this page do not apply to those topics. From a skill,
the namespace is invisible:
`self.schedule_event(handler, when, name="tick")` composes the qualified
event name for you.

## Timing forms

A schedule expresses its due date in exactly one of four shapes:

- **`at`** — an absolute instant.
- **`in`** — a delay from the moment the request is accepted, measured
  against a monotonic clock, so a wall-clock step never makes it fire
  early while the scheduler keeps running. A backward step that is longer
  than the delay makes it fire late, after a time about equal to the step.
- **`every`** — a fixed period between occurrences, anchored to a start
  instant that does not shift when one occurrence fires late. A component
  that re-creates the same recurring schedule on every one of its own
  restarts keeps the original phase instead of re-anchoring each time, as
  long as it omits the anchor on the re-creation. The skill method
  `self.schedule_repeating_event` always sends a start instant. When its
  `when` argument is `None` or a number of seconds, a call after a restart
  moves the phase.
- **`local`** — a wall-clock time and set of weekdays evaluated in a
  named time zone, the shape an alarm or a daily reminder wants. A
  daylight-saving transition that skips or repeats a wall-clock instant
  is resolved deterministically: the first instant after a gap, the first
  of two instants during a repeat.

## Request fields

A request puts these fields in the message `data`. The owner comes from
`context["skill_id"]`. Give exactly one of `at`, `in`, `every` and `local`.

| Field | Value |
|---|---|
| `id` | required string |
| `event` | required, `<skill_id>.<name>`, with no `:` in `<name>` |
| `at` | RFC 3339 instant with a UTC offset |
| `in` | `{"seconds": n}` |
| `every` | `{"seconds": n, "start": instant}`; `start` is optional |
| `local` | `{"time": "HH:MM[:SS]", "zone": "Europe/Lisbon", "days": ["mon"]}`; without `days`, every day |
| `data` | object, at most 16384 bytes as compact UTF-8 JSON |
| `until`, `count` | limits for `every` and `local` only; `count` is an integer of 1 or more |
| `misfire` | `late` (default), `skip` or `all` |
| `grace_s` | seconds, default 60 |
| `ephemeral` | boolean, default `false` |

## Bus topics

| Topic | Payload |
|---|---|
| `ovos.scheduler.schedule`, `ovos.scheduler.cancel`, `ovos.scheduler.get`, `ovos.scheduler.list` | Requests. Each gets one answer on `<topic>.response` with `ok`. When `ok` is `false`, the answer has `error` and `reason`. |
| `ovos.scheduler.ready` | `schedules`, `missed` (count of schedules with an occurrence to replay), `clock` (`synchronized` or `unsynchronized`) |
| `ovos.scheduler.missed` | `id`, `skill_id`, `missed`, `fired_late`, `truncated`, `next` |

A fired event carries `message.context["scheduler"]` with `id`,
`skill_id`, `due`, `fired` and `remaining`.

The error codes are `invalid_record`, `bad_instant`, `bad_recurrence`,
`bad_event`, `payload_too_large`, `skill_id_mismatch` and `internal`.

## What gets replayed

A schedule's `context`, everything routing-related about the request that
created it, is captured at creation and stored untouched. When the
schedule fires, that context rides the fired event exactly as it was
given, with one field added describing the occurrence itself: the
schedule's id, its owning `skill_id`, when it was due, when it actually
fired, and how many occurrences remain. This is what lets an alarm set from a remote device ring
back on that same device: the scheduler never has to understand routing,
it only has to hand back what it was given.

A fired event is ordinary bus traffic once it lands. It carries the
session the request named, but firing it makes no claim that session
still exists anywhere. A consumer that does not recognize the session
treats it like any other message naming an unknown one.

## Misfire policy

An occurrence the scheduler does not fire within a grace period after its
due instant, sixty seconds by default, is a **misfire**, whether the
scheduler was down or just running late. Each schedule sets the grace
period with `grace_s`, and picks one of three policies with `misfire`:

- **`late`** (the default) — fire the most recent missed occurrence once,
  dropping any earlier ones the same schedule missed. One pass covers at
  most 10,000 occurrences, so a longer backlog can give one late fire in
  each pass.
- **`skip`** — drop every missed occurrence without firing any of them.
- **`all`** — fire every missed occurrence, oldest first, at most 10,000
  in one pass. The rest follow in later passes. OVOS-SCHEDULER-1 does not
  define this value.

With each policy, the scheduler announces the missed occurrences on
`ovos.scheduler.missed` before it fires any of them late. An owner can
then tell an on-time fire, a late fire and a dropped occurrence apart. At
start, the report covers the occurrences that came due, including one
still inside its grace period. `fired_late` names only the late fires.
`missed` and `fired_late` each hold at most 100 instants, oldest first.
`truncated` is `true` when one of them had more.

## Restart behavior

Every accepted schedule is written to disk before the scheduler
acknowledges it, except one explicitly marked **ephemeral** — a schedule
that the scheduler holds in memory only, such as a conversation keep-alive
timer. A scheduler restart discards ephemeral schedules and nothing else:
every persisted schedule is reloaded, its due date recomputed against the
current time, and any occurrence it missed while the scheduler was down is
handled under its misfire policy when the scheduler starts. The schedules
are in `schedule.json` in the XDG state directory, by default
`~/.local/state/mycroft/schedule.json`.

A device without a battery-backed clock can start with a time earlier than
the newest past time in that file. The scheduler then accepts and stores
requests, but fires nothing. It starts to fire when the clock passes that
time, or when a `system.clock.synced` message arrives. An `every` schedule
created or sent again during that wait gets its start instant set again, one
period after the wait ends. A stored `every` schedule that is sent again
during the wait thus loses its original phase.

A component does not have to re-create a schedule to keep its record. It
must subscribe its handler again after its own restart. In a skill, call
`self.schedule_event` or `self.schedule_repeating_event` again with the
same name in `initialize()`.

`ovos-core` starts the scheduler before it loads its skills. A missed
occurrence can thus fire before the skill listens, and the scheduler then
deletes a one-shot schedule. Keep your own record of each due time, and
create the schedule again from that record. See
[A reminder skill](recipe-reminder-persistence.md).

Sending the same schedule request twice, same owner, same id, has the
same effect as sending it once: the second request replaces the first
rather than adding a duplicate. This makes "re-create my schedules every
time I start" a safe pattern for a stored schedule. Three cases differ. An
`every` or `local` request sent again during the clock wait described above
drops the occurrences that the stored schedule missed, without a report, and
an `every` schedule also loses its phase. A second `in` request starts the
delay again. A request that repeats a deleted schedule creates it again: a
past `at` instant fires a second time under the `late` policy, and a
recurring schedule with a spent `count` starts with the full `count`. For a
schedule that `until` ended, a `local` request, or an `every` request
without `start`, is refused (`bad_recurrence`).

## Ownership

A component can only read, replace, or cancel a schedule whose owning
`skill_id` matches its own. Two components using the same schedule name
never collide, because the id is scoped to the owner, and one component
can never accidentally reach into another's schedule by guessing its
name.

A request that carries no `skill_id` in its context is refused outright
(`invalid_record`), before the scheduler even looks at the id it named. A
request naming an event outside its own `<skill_id>.` namespace is refused
the same way (`bad_event`). Cancelling or reading a schedule that
belongs to a different `skill_id` is refused as `skill_id_mismatch`. An id
that does not exist for any owner is not an error: a cancel answers
`ok: true` with `existed: false`, and a get answers `ok: true` with
`existed: false` and `record` and `state` set to `null`. A list names
no schedule: it returns only the caller's own schedules. Any request that
states `*` itself as its `skill_id` is refused as `skill_id_mismatch`.
An administrative `skill_id` that the
deployment grants `*` (the `scheduler.admins` list in the configuration)
may list and cancel the schedules of every component. That grant does
not let it create a schedule or read one back for another component.

A schedule outlives the process that created it by default. A component
that stops and does not want its pending schedules to fire in its absence
must cancel them. The `ephemeral` flag does not do this: the scheduler
holds an ephemeral schedule and fires it while the scheduler runs.

A fire with nobody listening is not an error. The scheduler deletes a
one-shot schedule after it fires or drops the occurrence. It also deletes
a recurring schedule that has no occurrence left. The owner cannot read a
deleted schedule back. A recurring schedule with occurrences left stays,
and its state holds `last_fired` and `missed`. An owner that must know
whether a one-shot ran keeps its own record.

---
**Related:** [Scheduling Events](ovos-skill.md#scheduling-events) · [A reminder skill](recipe-reminder-persistence.md) · [Bus Service](bus-service.md) · [Bus Bridges](bus-bridge.md) · [Sessions](session.md)
