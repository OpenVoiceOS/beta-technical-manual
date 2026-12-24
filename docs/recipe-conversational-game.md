# A voice game: converse-driven game loop

<!-- agent-hint
covers: a voice game on ConversationalGameSkill
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/game_skill.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/recipe-conversational-game.md
see: skill-cookbook.md
-->

!!! abstract "In a nutshell"
    You build a `ConversationalGameSkill` that runs a full voice game on top of OCP, using `on_play_game`/`on_game_command` so free-form input reaches game logic instead of the intent parser.

**When you'd want this:** the skill runs a game entirely by voice, such as a number-guessing game or a text adventure. While the game is playing, almost anything the user says is game input, not a new command, and the skill must still respond correctly to "stop" or "pause".

`ConversationalGameSkill` (from `ovos_workshop.skills.game_skill` in [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop)) is a small set of `on_*` hooks over `OVOSCommonPlaybackSkill`. The OCP media pipeline treats a game as `MediaType.GAME`: saying "play guess the number" reaches the skill through the same "play X" matching as music or a podcast. The OCP play, pause, resume and stop bus messages drive the game. A spoken "pause" or "stop" takes a different path, which [Moving parts](#moving-parts) describes.

!!! warning "Alpha channel only"
    This recipe needs `ovos-workshop>=9.10.7a1` and `ovos-core>=2.2.4a1`. Install them with `pip install -U --pre "ovos-workshop>=9.10.7a1" "ovos-core>=2.2.4a1"`. In stable `ovos-workshop` 8, the game class has no `can_converse`, so the game gets no free-form input. Stable `ovos-core` 2.1 ignores the list of stages that the own-intent check excludes.

```python
import random

from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills.game_skill import ConversationalGameSkill


class GuessNumberGameSkill(ConversationalGameSkill):
    def __init__(self, *args, **kwargs):
        super().__init__(skill_voc_filename="GuessNumberGameKeyword",
                         *args, **kwargs)
        self.secret = None
        self.guesses_left = 0

    def on_play_game(self):
        # the framework already set self.is_playing True before this runs.
        # "play" is dispatched to OCP, so the game must add itself to converse
        self.activate()
        self.secret = random.randint(1, 100)
        self.guesses_left = 7
        self.speak_dialog("game_start", {"tries": self.guesses_left})

    def on_resume_game(self):
        super().on_resume_game()
        self.activate()  # a long pause removes the game from converse

    def on_stop_game(self):
        self.speak_dialog("game_stop")

    def can_stop(self, message):
        return self.is_playing

    def on_abandon_game(self):
        # called before on_stop_game when the skill is deactivated
        self.speak_dialog("game_abandoned")

    def on_game_command(self, utterance: str, lang: str):
        # converse sends the input here while the game plays and is not paused
        try:
            guess = int(utterance)
        except ValueError:
            self.speak_dialog("not_a_number", expect_response=True)
            return

        self.guesses_left -= 1
        if guess == self.secret:
            self.speak_dialog("guess_correct")
            self.stop_game()
        elif self.guesses_left <= 0:
            self.speak_dialog("guess_out_of_tries", {"answer": self.secret})
            self.stop_game()
        elif guess < self.secret:
            self.speak_dialog("guess_higher", {"tries": self.guesses_left},
                             expect_response=True)
        else:
            self.speak_dialog("guess_lower", {"tries": self.guesses_left},
                             expect_response=True)

    @intent_handler("cheat_hint.intent")
    def handle_cheat_hint(self, message):
        # this is the ONLY declared intent in the whole skill; other input that
        # reaches the converse stage goes to on_game_command above, which
        # keeps the game's own vocabulary out of the intent parser
        if self.is_playing:
            self.speak_dialog("hint_refused")
```

### Moving parts

- `ConversationalGameSkill` subclasses `OVOSGameSkill`, which subclasses `OVOSCommonPlaybackSkill`. The constructor requires `skill_voc_filename`, a `.voc` file (`locale/en-us/vocab/GuessNumberGameKeyword.voc`) listing the game's name, so OCP's search step recognizes "play guess the number" as this skill and not a music query.
- `on_play_game()`, `on_stop_game()`, and `on_game_command()` are the abstract hooks every game must implement. `on_save_game()`/`on_load_game()` are optional overrides that default to speaking a "can't save"/"can't load" dialog if left alone. OCP calls `on_play_game()` after already marking the skill as playing, so `self.is_playing` is `True` inside it.
- `on_pause_game()` and `on_resume_game()` also come from the base class with a working default: an acknowledgement sound, plus an optional dialog gated by the `pause_dialog` setting. Override them only if the game needs more, and call the base method with `super()`.
- Call `self.activate()` in `on_play_game()`. The "play" request is a dispatch to OCP, not to your skill. Without this call, `ovos-core` does not poll the game in converse ([ovos-workshop#837](https://github.com/OpenVoiceOS/ovos-workshop/issues/837)). In a session other than `default`, for example on a [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite, the call does not take effect. There, the game gets free-form input only after one of its own intents runs ([ovos-workshop#845](https://github.com/OpenVoiceOS/ovos-workshop/issues/845)).
- `on_game_command(utterance, lang)` is where free-form game input arrives. The base class's `can_converse` claims the utterance when the skill is playing and not paused, and the utterance would not trigger one of this skill's own `@intent_handler`s. Then `converse()` sends it to `on_game_command`. The own-intent check is `skill_will_match` with the converse, common query and fallback stages excluded (`PROBE_EXCLUDED_STAGES`). That is what "keeping intents inert during play" means in practice. Declare as few `@intent_handler`s as the game truly needs, such as `cheat_hint.intent` above. Other input that reaches the converse stage goes to `on_game_command`: digits, "up", "north", whatever the game vocabulary is. Without this, those utterances would miss every intent and fall through to a fallback skill.
- A spoken "pause" reaches `on_game_command` and does not pause the game, because the converse stage runs before the OCP stages ([ovos-workshop#833](https://github.com/OpenVoiceOS/ovos-workshop/issues/833)). To leave the word to OCP, put the pause words in `locale/en-us/vocab/PauseWords.voc` and add this method to the skill. A paused game declines all input, so "resume" also reaches OCP.

    ```python
    def can_converse(self, message):
        if self.voc_match(message.data["utterances"][0], "PauseWords",
                          message.data.get("lang"), exact=True):
            return False
        return super().can_converse(message)
    ```

- `self.stop_game()` is the base class helper a skill calls to end the game itself, after a correct guess or running out of tries. It clears playback state and then calls `on_stop_game()` for you. Do not call `on_stop_game()` directly.
- A spoken "stop" goes to the high-confidence stage of the stop pipeline, which runs before the converse and OCP stages. It asks each active skill `can_stop()` and tells the chosen skill to stop, which calls `stop_game()`. `ConversationalGameSkill` implements `stop()` but not `can_stop()`, so your skill must implement `can_stop()`. That stage matches exact stop phrases only, such as "stop" or "stop that". A longer phrase such as "stop the game" can reach `on_game_command`, or the medium-confidence stop stage can take it, because the own-intent check includes that stage.
- `on_abandon_game()` runs when the skill receives a deactivation while the game plays and is not paused, for example after `self.deactivate()`. The class then calls `stop_game()`, which calls `on_stop_game()`. When the game is paused, the class does not call `on_abandon_game()` or `stop_game()`. It calls `self.activate()` instead.
- Silence does not deactivate the skill. After `skills.converse.timeout` seconds without activity (default `300`), `ovos-core` removes the skill from the converse candidates and sends it no message. `on_abandon_game()` does not run and `self.is_playing` stays `True`. Free-form input does not reach `on_game_command` until the game becomes active again. This occurs when one of the game's own intents runs. In the `default` session, it also occurs when `self.activate()` runs, for example in `on_resume_game()`.
- Set `self.settings["auto_save"] = True` and implement `on_save_game()` for autosave-before-stop behavior. `ConversationalGameSkill` then calls it on each `converse()` turn that reaches the game, on `stop()`, and on a deactivation while the game plays and is not paused. It does so only when both the setting and the override are present (checked via `save_is_implemented`).

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [ConversationalGameSkill reference](skill-classes-reference.md#conversationalgameskill) · [Converse](converse.md) · [Intent Layers](layers.md) · [A small local media playlist](recipe-local-media-playlist.md) · [OCP Skills](ocp-skills.md) · [Continuous conversation](recipe-multi-turn-conversation.md)
