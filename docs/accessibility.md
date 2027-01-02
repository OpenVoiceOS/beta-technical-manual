# Accessibility

<!-- agent-hint
covers: voice-only use, scenario install, speech rate, earcons, accessibility limits
source: OpenVoiceOS/ovos-installer:utils/scenario.sh, OpenVoiceOS/ovos-installer:ansible/roles/ovos_finalize/tasks/main.yml, TigreGotico/phoonnx:phoonnx/opm.py, TigreGotico/phoonnx:phoonnx/voice.py, OpenVoiceOS/ovos-tts-plugin-edge-tts:ovos_tts_plugin_edge_tts/__init__.py, OpenVoiceOS/ovos-utils:ovos_utils/ssml.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/scripts.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-busmon:ovos_busmon/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/accessibility.md
see: personalize.md, ssml.md
-->

!!! abstract "In a nutshell"
    OVOS is a **voice-first** assistant. Talking to it and hearing it talk back is the primary
    way to use it, not a fallback for a graphical app. That matters if you, or someone you're
    setting this up for, can't reliably use a screen, mouse, or keyboard. A voice interface
    removes those requirements entirely for day-to-day use. Below is a plain statement of what OVOS
    does and does not offer: the install path that avoids a screen reader fighting an
    installer wizard, how to slow down or change the speaking voice for long listening sessions,
    and an honest note on where support is thin. See the [Glossary](glossary.md) for
    terms and [Troubleshooting](troubleshooting.md) if something isn't working.

---

## Voice is not a fallback here

Every core interaction works with sound alone, no display required. That includes waking the
assistant, asking a question, hearing the answer, adjusting [volume](skill-examples-utilities.md#volume),
and asking what it can do. This isn't a design aspiration. A skill is not required to register
any [GUI](gui-service.md) page at all, and a skill with nothing to show on screen simply speaks
its response instead. The OVOS GUI stack is itself
[deprecated and not generally usable](gui-service.md) while its replacement is built. So
voice-only really is how most OVOS devices operate in practice, screen or no screen.

## Installing without fighting a screen reader

The interactive [`ovos-installer`](ovos-installer.md) wizard is a series of arrow-key menus in a
terminal. That can be awkward to navigate with a screen reader reading a live, redrawing TUI.
The installer has a second path built for exactly this kind of non-interactive setup: a
[**scenario file**](ovos-installer.md#non-interactive-scenario-install). This is a plain YAML
file that lists every choice up front (installation method, channel, profile, features), and the
installer reads and applies it without displaying a single menu. Write (or have someone write)
the scenario file once, in a plain text editor, and run the installer against it. This avoids
the interactive wizard entirely. Write the file to `~/.config/ovos-installer/scenario.yaml`
before running the installer, and it reads that file automatically instead of showing any menus.
See [Non-interactive (scenario) install](ovos-installer.md#non-interactive-scenario-install) for
the full file format and ready-made examples.

You can also answer the setup questions in a web browser, on any computer. The
[web wizard](ovos-installer.md#set-up-from-the-web-wizard) gives you one command to paste into
the terminal of the device. It installs from the alpha channel and does not offer every
installer option.

## Tuning speech for long listening sessions

For someone listening to OVOS for extended periods, two things help most: a comfortable speaking
rate, and a voice that stays intelligible at that rate. There is no single global "speaking rate"
setting shared by every voice. OVOS supports many [TTS plugins](tts-plugins.md), and any rate or
voice key a given engine accepts lives in that plugin's own configuration block. It is keyed by
the plugin's module name, under `tts` in `mycroft.conf`, following the pattern
`tts.<module-name>.<key>` (for example, `tts.ovos-tts-plugin-phoonnx.voice`).
[`ovos-tts-plugin-phoonnx`](tts-plugins-reference.md#ovos-tts-plugin-phoonnx)
and [`ovos-tts-plugin-edge-tts`](tts-plugins-reference.md#ovos-tts-plugin-edge-tts) each expose their own
`voice` key for picking a specific speaker. The
[TTS Plugins Reference](tts-plugins-reference.md) describes each plugin.
`ovos-tts-plugin-phoonnx` reads `length_scale` (a larger value speaks slower; the stable release
1.3.3 reads the key as `length-scale`), and
`ovos-tts-plugin-edge-tts` reads `rate` (for example `"-20%"`). The defaults of
`ovos-tts-plugin-edge-tts` are `voice`: `en-US-AriaNeural` and `rate`: `+0%`. For another plugin,
check its own repository before falling back to SSML below.

!!! warning "Alpha channel only"
    Install the `phoonnx` prerelease with `pip install -U --pre phoonnx`. It reads the SSML
    `<prosody rate>` tag, and the stable release does not. Some phoonnx engines cannot change
    their pace, for example Orpheus and Llasa. For a voice of such an engine, also set
    `tts.ovos-tts-plugin-phoonnx.stretch_pace` to `true`. If you do not, `length_scale` has no
    effect.

Rate control is per-plugin config, so check the active plugin's page first. [SSML](ssml.md)'s
`<prosody rate="...">` tag is a niche fallback, applied per-utterance from a skill. It is
**experimental**. It works only in TTS plugins that declare SSML support, for example espeakNG
and Amazon Polly. A plugin with no SSML support, for example `ovos-tts-plugin-edge-tts`, gets
plain text, so the tag has no effect there:

!!! note "This one is for people who write skills"
    The snippet below is Python code that goes inside a skill. If you do not write
    skills, ask the skill author for a rate option, or pick a calmer voice instead.

```python
from ovos_utils.ssml import SSMLBuilder

builder = SSMLBuilder(speak_tag=True)
ssml_text = builder.say_slow("Here is the reminder you asked for.").build()
self.speak(ssml_text)
```

A plugin that declares no SSML tags gets the plain text, so SSML is safe there. A plugin that
declares SSML tags gets the markup. If the markup is not valid, or the engine does not support a
value in it, the engine can return an error and the user hears nothing. See [SSML](ssml.md). Also,
don't rely on it as your primary rate-control mechanism. Prefer a plugin's own rate or speed
config key where one exists.

## Motor and cognitive access

Voice-first interaction is itself the main accessibility feature for limited dexterity. Nothing
in day-to-day use requires precise pointing, a keyboard, or reaching a physical control. A
[wake word](wake-word-plugins.md) and speech cover waking, asking, and adjusting
[volume](skill-examples-utilities.md#volume) without touching the device at all. These points help
with motor, cognitive, and speech access:

- **Wake-word sensitivity.** If pressing a physical button or repeating a phrase precisely is
  hard, tune the wake word to trigger more easily rather than relying on a hands-on retry. See
  [Wake-word Plugins](wake-word-plugins.md#wake-word-configuration) for the `sensitivity` and
  `trigger_level` keys, and the "It's not listening to me" section of
  [It's Not Working](everyday-help.md#its-not-listening-to-me) for the quick version.
- **A switch or key instead of the wake word.** The `ovos-listen` command starts listening as if
  you said the wake word (see [Command-line Tools](cli-tools.md)). Bind it to a keyboard shortcut,
  or to a switch tool that can run a command. Then you say only the request.
- **Fewer, calmer confirmation steps.** For anyone who finds fast disambiguation prompts hard to
  follow, a common need for cognitive or attention-related disabilities, favor skills and
  phrasing that resolve in one turn over ones that chain several "did you mean X or Y"
  clarifications. Keep requests short and literal. [What can I say?](skill-examples.md) lists the
  phrasing each skill actually expects, which avoids triggering a clarification round-trip at
  all. This is a usage pattern more than a config switch. OVOS has no built-in setting that slows
  down or simplifies its clarification dialog.
- **If speaking isn't reliable.** Voice-first is itself a barrier for non-verbal users and anyone
  with a motor speech disorder, severe stutter, or temporary voice loss. You can type instead. Use
  [`ovos-tui`](https://github.com/andlo/ovos-tui-client), a terminal client: you type what you
  would say, and you read the reply. `ovos-installer` adds it to virtualenv installs (every
  profile except satellite), where you run `~/.venvs/ovos/bin/ovos-tui`. On an `ovos` or
  `listener` container install, run `docker exec -it ovos_cli ovos-tui`. `ovos-simple-cli` (see
  [Command-line Tools](cli-tools.md)) also sends typed text, but it does not print the reply.
  OVOS only speaks it.

## Know your earcons

The short status sounds are the assistant's status display when you can't see a screen. The OVOS
packages ship sound files for three of them: wake confirmed (`sounds.start_listening`), request
acknowledged (`sounds.acknowledge`), and nothing matched (`sounds.error`). The cancel cue
(`sounds.cancel`) has no sound file in the packages: set the key to your own file to hear it. The
capture-finished cue (`sounds.end_listening`) plays only when a recording session stops, not
after an ordinary command, and it also needs your own file.

Each cue is a configurable file, so you can swap any of them for sounds you tell apart more
easily. The full trigger table lives at
[Audio Service: Audio feedback cues](audio-service.md#audio-feedback-cues-earcons).

## Where support is thin

- **Typed input needs a terminal or a web browser.** The device screen is not a reliable place to
  type. In a terminal, use `ovos-tui`. In a web browser, use the chat panel of
  [`ovos-busmon`](troubleshooting-bus.md), or a chat client of a
  [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) network.
- **The legacy GUI stack is deprecated.** Anything that depended on visual screen content, rather
  than speech, is not a reliable path regardless of assistive technology. See
  [GUI Service](gui-service.md) for the current status and the replacement effort underway.
- **No dedicated screen-reader integration exists for the installer's interactive wizard mode**
  beyond the scenario file and the web wizard above. The terminal wizard is a standard terminal
  menu, not one built with screen-reader affordances.
- **Speaking-rate control is per-plugin, not a single global switch** (see above). Expect to look
  up the specific voice or plugin in use rather than finding one universal setting.
- **The device screen does not reliably caption spoken replies.** A Deaf or Hard-of-Hearing user
  can read the replies as text in these places:
    - `ovos-tui`, the terminal client above. It shows what you typed or said, and what OVOS
      answered.
    - [`ovos-busmon`](troubleshooting-bus.md), in a web browser. Its message stream shows every
      spoken reply, and its chat panel shows the replies to what you type there.
    - The audio service log. Each spoken sentence has a line that contains `Speak:`. Read it with
      `ovos-logs show -l audio`.
- **No dedicated tuning exists for limited dexterity or cognitive load beyond what's described
  above.** Wake-word sensitivity and phrasing choices help, but there is no built-in "simplified
  mode" or slower confirmation flow.

---

**Source:** [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) · [phoonnx](https://github.com/TigreGotico/phoonnx) · [ovos-tts-plugin-edge-tts](https://github.com/OpenVoiceOS/ovos-tts-plugin-edge-tts) · [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client) · [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils)

**Read next:** [Make it yours](personalize.md) · [It's not behaving](everyday-help.md)
**Related:** [Wake-word Plugins](wake-word-plugins.md) · [Command-line Tools](cli-tools.md) · [SSML](ssml.md) · [Troubleshooting & Debugging](troubleshooting.md)
