# Collecting structured input: `get_response` with a validator

<!-- agent-hint
covers: A skill recipe that collects one validated value with get_response, validator, on_fail and num_retries.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-skill-mark1-ctrl:__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: prompts.md
-->

!!! abstract "In a nutshell"
    You build an `OVOSSkill` intent handler that collects one specific, validated value, using `get_response(validator=..., on_fail=..., num_retries=...)`. `num_retries` limits the silent answers. It does not limit the wrong answers.

**When you'd want this:** an intent needs one specific piece of information, such as a number in a known range, not a free-form sentence. The skill asks again after a bad answer, and speaks a clear message when the user cancels or does not answer.

```python
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill


class ThermostatSkill(OVOSSkill):
    @intent_handler("set_temperature.intent")
    def handle_set_temperature(self, message):
        def in_range(utterance: str) -> bool:
            try:
                return 10 <= int(utterance) <= 30
            except ValueError:
                return False

        response = self.get_response("ask_temperature",
                                     validator=in_range,
                                     on_fail="temperature_out_of_range",
                                     num_retries=2)
        if response is None:
            self.speak_dialog("temperature_not_set")
            return

        self.settings["target_temperature"] = int(response)
        self.speak_dialog("temperature_set", {"temp": response})
```

### Moving parts

- `get_response(dialog='', data=None, validator=None, on_fail=None, num_retries=-1, message=None, wait=True)` speaks `dialog`, listens for a reply, and, if `validator` is given, keeps re-asking until a reply passes it or the question ends. `validator` takes the raw utterance string and returns `True`/`False`; `in_range` above rejects anything that isn't an integer between 10 and 30.
- If `validator` returns a truthy value other than `True`, `get_response` returns that value in place of the utterance. A skill can use this to limit wrong answers. Count the failures in the validator. On the third failure, return a marker such as `"give_up"`. Then test `response` for that marker before you call `int(response)`.
- `on_fail` is what the skill speaks after a failed validation, before it listens again. It can be a dialog name or a string. It can also be a callable that receives the list of transcriptions and returns the string to speak. With no `on_fail`, the skill speaks `dialog` again.
- `num_retries` counts only consecutive silent answers. With `2` above, `get_response` stops after two silent answers in a row. With `0` or `1`, it stops after the first silent answer. Each listening window lasts `skills.get_response_timeout` seconds (default `20`). The start or the end of a recording starts the window again.
- An answer that fails validation causes a reprompt and sets the silent count to zero. No limit applies to wrong answers. `get_response` asks again until the validator accepts an answer, the user says "cancel", or the question is stopped.
- `get_response` returns the matched utterance as a `str` on success, or `None` if it captured no valid response. This occurs when the silent answers reach the limit or the user says "cancel". It also occurs when a stop or a `mycroft.skills.abort_question` message in the same session ends the question. `handle_set_temperature` above checks for `None` and speaks a distinct "gave up" dialog rather than assuming `response` is always usable. See [Get User Response](prompts.md#2-request-extra-information-with-get_response) for `get_response` alongside `ask_yesno` and `ask_selection`.

!!! warning "Alpha channel only"
    With `num_retries=-1`, the prerelease of `ovos-workshop` stops the question after two silent
    answers. In the stable `ovos-workshop`, silence never stops the question with `-1`.

!!! tip "Full production example"
    [`ovos-skill-mark1-ctrl`](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl)'s `handle_custom_eye_color` chains three validated `get_response` calls back to back, one each for red, green, and blue (0-255), all three with `on_fail="error_rgbvalue"` and `num_retries=2`, then falls through to `ask_yesno` to offer saving the result as the default eye color.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Get User Response](prompts.md#2-request-extra-information-with-get_response) · [Continuous conversation](recipe-multi-turn-conversation.md) · [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) · [`ovos-skill-mark1-ctrl`](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl)
