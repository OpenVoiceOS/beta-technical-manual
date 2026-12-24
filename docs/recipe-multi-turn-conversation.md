# Continuous conversation: multi-turn dialog with `converse` and `get_response`
<!-- agent-hint
covers: a multi-turn dialog recipe with get_response, ConversationalSkill, can_converse, converse and the converse timeout.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-skill-parrot:__init__.py, OpenVoiceOS/ovos-skill-alerts:__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: recipe-validated-get-response.md
-->

!!! abstract "In a nutshell"
    You build a `ConversationalSkill` that runs a multi-step exchange, combining `get_response` for a linear form with `converse` for open-ended back-and-forth.

!!! warning "Testing multi-turn flows over the bus"
    When you drive this recipe from a test or script, send each follow-up utterance with the
    session from the reply of the previous turn
    (`session = Session.deserialize(reply.context["session"])`). The orchestrator keeps no state
    for a named session between utterances. A `Session` that you serialized before turn 1 does not
    contain the activation. See [Testing Your Skill](testing-your-skill.md#multi-turn-tests-with-a-named-session-the-test-owns-the-session-not-the-server).

**When you'd want this:** the interaction needs more than one exchange. Booking a table means asking for a time, a party size, and a name in sequence, or reacting to whatever the user says next without them repeating the skill's name.

There are two complementary tools for this:

- `self.get_response(...)`: call it *from inside an intent handler* to ask one question and block until an answer (or timeout) comes back. Best for a short, linear form.
- `ConversationalSkill` (from [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop)): override `can_converse(message)` and `converse(message)`. While your skill is "active", `can_converse` sees each utterance that reaches the converse stage, before the intent matchers. An utterance that answers a pending `get_response` does not go to `can_converse`. `converse` receives an utterance only when `can_converse` returns `True` and no skill higher in the active list claims it. Best for an open-ended back-and-forth.

```python
from ovos_bus_client.session import SessionManager
from ovos_workshop.skills.converse import ConversationalSkill
from ovos_workshop.decorators import intent_handler


class TableBookingSkill(ConversationalSkill):
    def initialize(self):
        self._pending_bookings = {}  # session_id -> booking

    @intent_handler("book_table.intent")
    def handle_book_table(self, message):
        party_size = self.get_response("ask_party_size")
        if party_size is None:
            self.speak_dialog("booking_cancelled")
            return
        time_str = self.get_response("ask_time")
        if time_str is None:
            self.speak_dialog("booking_cancelled")
            return

        booking = {"size": party_size, "time": time_str}
        self._pending_bookings[SessionManager.get(message).session_id] = booking
        # stay "active" so can_converse() sees the next thing the user says,
        # even without the skill's name
        self.activate()
        self.speak_dialog("confirm_booking", booking)

    def can_converse(self, message):
        if SessionManager.get(message).session_id not in self._pending_bookings:
            return False  # not our turn, let normal intent matching happen
        utterance = message.data.get("utterances", [""])[0]
        # answer True only for an utterance that converse() handles
        return self.voc_match(utterance, "yes") or self.voc_match(utterance, "no")

    def converse(self, message):
        booking = self._pending_bookings.pop(SessionManager.get(message).session_id)
        utterance = message.data.get("utterances", [""])[0]
        if self.voc_match(utterance, "yes"):
            self.speak_dialog("booking_confirmed", booking)
        else:
            self.speak_dialog("booking_cancelled")
        return True
```

One skill instance serves all sessions. Keep the state per `session_id`. See [Session](session.md).

### Moving parts

- `get_response(dialog="", data=None, validator=None, on_fail=None, num_retries=-1)` speaks `dialog` (rendered with `data`), then waits for a reply. It returns the utterance string, or `None` if the user didn't answer / said "cancel". `validator` can reject and re-ask (e.g. requiring a number).
- `num_retries` counts only consecutive silent answers. An answer that fails validation causes a reprompt and sets the counter to zero. There is no total time limit. A user who gives wrong answers is asked again until one of these events occurs:
    - An answer passes the validator.
    - The user says "cancel".
    - A stop or a `mycroft.skills.abort_question` message arrives for the session.
    - The user gives no answer the permitted number of times in a row (one time when `num_retries` is `0`; for `-1`, see the warning below).
- Each wait for an answer lasts `skills.get_response_timeout` seconds (default `20`). The start or the end of a recording restarts this timer. See [Validated slot collection](recipe-validated-get-response.md) for an example.
- `converse()` only runs while the skill is **active**: the skill handled an intent, a `converse` turn or a `get_response` answer, or called `self.activate()` as shown above, inside the converse timeout. [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) reads only the skill ID from the activate request. The time that a skill stays active comes from the `skills.converse.timeout` config key (default `300` seconds) and its per-skill override `skills.converse.skill_timeouts`. A non-empty `intents.ovos-converse-pipeline-plugin` config section replaces `skills.converse`. A skill must subclass `ConversationalSkill` (not plain `OVOSSkill`) to be dispatched. The decision is in `can_converse`: `True` claims the utterance, `False` lets normal pipeline processing continue. ovos-core does not read the return value of `converse()`. See [Converse](converse.md) and the [Converse Pipeline](converse-pipeline.md) for how a skill enters and leaves the active list.
- `self.voc_match(utterance, "yes")` checks against `locale/en-us/vocab/yes.voc`. The sample also needs `no.voc`. `ovos-workshop` ships no `yes.voc` or `no.voc`, so your skill must include both files in each language. Without the file, `voc_match` returns `False`. See [Skill Design Guidelines](skill-design-guidelines.md) for vocab file conventions.
- [Context](context.md) (`self.set_context()`) is the lighter-weight alternative when you only need to bias which of *your own* intents can match next, rather than intercepting raw utterances. `@intent_handler` also takes declarative `requires_context=`/`excludes_context=` kwargs that gate directly on these entries, an alternative to the Adapt `.require()` path (see [Conversational Context](context.md)).

!!! warning "Alpha channel only"
    With `num_retries=-1`, the prerelease of `ovos-workshop` stops the question after two silent
    answers. In the stable `ovos-workshop`, silence never stops the question with `-1`. In the
    prerelease, a global stop (`ovos.stop`) also makes `get_response()` return `None`. In the
    stable `ovos-workshop`, it does not. After a global stop there, if the `stop()` and `stop_session()` methods of the
    skill return `False`, the question continues. If one of them returns `True`, the skill stops
    its wait for an answer, but `get_response()` does not return. The `requires_context` and
    `excludes_context` kwargs also need prerelease packages (see
    [Conversational Context](context.md)). When more than one active skill claims an utterance,
    the prerelease of `ovos-core` selects the skill that is higher in the active list. The stable
    `ovos-core` selects the skill that answers first.

!!! tip "Full production example"
    [`ovos-skill-parrot`](https://github.com/OpenVoiceOS/ovos-skill-parrot) is a small `ConversationalSkill` with an explicit `can_converse`/`converse` pair. It keeps its state per `session_id`. [`ovos-skill-alerts`](https://github.com/OpenVoiceOS/ovos-skill-alerts) shows the same tools used for real work. Its intent handlers call `get_response` to collect an alert's details across several turns. Its `converse` only dismisses or snoozes an alert that is ringing.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Get User Response](prompts.md#2-request-extra-information-with-get_response) · [Converse](converse.md) · [Converse Pipeline](converse-pipeline.md) · [Session](session.md) · [Validated slot collection](recipe-validated-get-response.md)
