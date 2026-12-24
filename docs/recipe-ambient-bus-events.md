# Ambient behavior from bus events: react to listening state and time of day

<!-- agent-hint
covers: a skill that reacts to listener and audio bus events
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/message.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-audio:ovos_audio/playback.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/recipe-ambient-bus-events.md
see: skill-cookbook.md
-->

!!! abstract "In a nutshell"
    You build an `OVOSSkill` (from [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop)) that reacts to bus events instead of utterances, using `add_event` on `ovos.listener.record.*` / `ovos.audio.output.*` events plus a repeating scheduled check.

!!! warning "Alpha channel only"
    The `ovos.listener.record.*`, `ovos.audio.output.*` and `ovos.mic.listen` topics need prerelease packages: `pip install -U --pre ovos-dinkum-listener ovos-audio ovos-bus-client ovos-workshop`. The stable listener and the stable `ovos-audio` use only the older names, such as `recognizer_loop:record_begin` and `mycroft.mic.listen`. On a stable install, the `ovos.*` subscriptions of this recipe get no events. Subscribe to the `recognizer_loop:*` names listed below instead. See [Release Channels](release-channels.md).

**When you'd want this:** a skill needs to do something not triggered by an utterance at all. Examples include dimming a light while the device is actively listening, or changing its greeting depending on whether it's morning or night. The listening and speaking changes come from bus events that other services already emit. The time of day comes from a check that the skill schedules itself.

```python
import datetime

from ovos_bus_client.message import Message
from ovos_workshop.skills import OVOSSkill


class AmbientMoodSkill(OVOSSkill):
    def initialize(self):
        # the listener (ovos-dinkum-listener) emits these for command
        # recordings, independent of any skill or intent
        self.add_event("ovos.listener.record.started", self.handle_listening_start)
        self.add_event("ovos.listener.record.ended", self.handle_listening_end)
        # ovos-audio emits these when queued playback starts and when the queue is empty
        self.add_event("ovos.audio.output.started", self.handle_speaking_start)
        self.add_event("ovos.audio.output.ended", self.handle_speaking_end)

        # check the time of day once now, and again every 15 minutes
        self._update_time_of_day()
        self.schedule_repeating_event(self._update_time_of_day, None, 15 * 60,
                                       name="mood_time_check")

    def handle_listening_start(self, message):
        self._set_mood("listening")

    def handle_listening_end(self, message):
        self._set_mood("idle")

    def handle_speaking_start(self, message):
        self._set_mood("speaking")

    def handle_speaking_end(self, message):
        self._set_mood("idle")

    def _update_time_of_day(self, message=None):
        hour = datetime.datetime.now().hour
        self.is_daytime = 7 <= hour < 20

    def _set_mood(self, mood):
        self.bus.emit(Message("ovos.ambient_mood.changed",
                               {"mood": mood, "daytime": self.is_daytime}))
```

### Moving parts

- [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) emits `ovos.listener.record.started` / `ovos.listener.record.ended` for a command recording. A wake word starts a recording. An `ovos.mic.listen` request also starts one, for example after a `get_response` question. See [Speech Service](speech-service.md).
- The two record events are not always a pair. In continuous listening mode, speech can start a recording, and then only `ended` is emitted. The follow-up commands of hybrid mode do the same. In sleep mode, a wake word emits `started`. No `ended` follows if the listener does not hear the wake-up word, and the example mood then stays at `listening`.
- `ovos.audio.output.started` / `.ended` bracket the device speaking and are emitted by [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio). The two record topics and the two audio topics also travel under pre-spec names: `recognizer_loop:record_begin`, `recognizer_loop:record_end`, `recognizer_loop:audio_output_start`, `recognizer_loop:audio_output_end`. Older subscribers keep working, but new skills subscribe to the spec names shown here. Both pairs fire regardless of which skill (if any) is involved. There is also `recognizer_loop:wakeword`, emitted when a wake word that starts listening is detected, slightly before recording begins.
- `self.add_event(msg_type, handler)` subscribes for the lifetime of the skill (auto-removed on shutdown). This is the general-purpose alternative to a decorator-based intent handler, for any bus event that isn't an utterance.
- `schedule_repeating_event(handler, when, frequency, name=...)` with `when=None` starts the first run after one `frequency` interval. Pass a `datetime` for `when` instead if the first run needs to happen at a specific moment.
- This skill emits its own `ovos.ambient_mood.changed` event rather than reaching into a light/hardware plugin directly, keeping it decoupled from whatever actually consumes the mood (a PHAL plugin, another skill, a GUI). See [Bus recipes](bus-recipes.md) for the emit API and [Session Aware Skills](session.md) for the session that a bus message carries.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Bus Events Reference](bus-events.md) · [Speech Service](speech-service.md) · [Scheduling Events](ovos-skill.md#scheduling-events) · [Bus Service](bus-service.md) · [Converse Pipeline](converse-pipeline.md) · [Reminder with restart persistence](recipe-reminder-persistence.md)
