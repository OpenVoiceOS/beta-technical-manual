# Make It Yours

<!-- agent-hint
covers: change the wake word, voice, speech rate and language
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-utils:ovos_utils/json_helper.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-yaml-editor:ovos_yaml_editor/__init__.py, TigreGotico/phoonnx:phoonnx/opm.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/wakewords.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/personalize.md
see: config.md
-->

!!! abstract "In a nutshell"
    You just installed OVOS and it works. Now you want it to sound like *your* assistant: a
    different name to wake it up, a different voice answering you, or a different language
    altogether. Each of these changes, and the speech rate, is a small edit to the same file,
    `~/.config/mycroft/mycroft.conf`. Each section below is a quick reference for one of them,
    and links to the full page with more detail and more options.

!!! tip "Want to do this by voice instead of editing files?"
    Everything below needs opening a text file. The services watch this file. They load a
    changed voice or speech rate by themselves. If you create the file while OVOS
    runs, restart OVOS one time: on the stable and testing channels, the services watch only a
    file that existed when they started. [Change your voice](#change-your-voice) gives another
    exception on those channels. Restart OVOS after you change the wake word or the language. If you'd rather
    change your wake word, voice, or volume by *talking* to your assistant, see
    [What can I say?](skill-examples.md) and [It's Not Working: Quick Fixes](everyday-help.md)
    for what's already possible hands-free (e.g. volume) versus what still needs a config edit
    (wake word, voice, language).

All the settings below live in your personal config file at
**`~/.config/mycroft/mycroft.conf`** (create it if it doesn't exist yet. See
[Configuration Management](config.md) for how the layering works). It is JSON that also
accepts comments. A comment must be on its own line and start with `//` or `#`. A comment
after a value, or a `/* */` block, stops the whole file from loading. Open the file with any
text editor, for example:

```bash
nano ~/.config/mycroft/mycroft.conf
```

!!! tip "Prefer a browser over a terminal?"
    RaspOVOS images ship two web editors.
    [`ovos-yaml-editor`](https://github.com/OpenVoiceOS/ovos-yaml-editor) edits this same
    configuration in the browser (port 9210).
    [`ovos-skill-config-tool`](https://github.com/OscillateLabsLLC/ovos-skill-config-tool) edits
    individual skill settings (port 8000). Open `http://<device-ip>:9210` from any
    computer on your network. On raspOVOS, both editors use the user `ovos` and the password
    `ovos`. Change the password on a network that you do not trust: see the
    [raspOVOS Commands Reference](raspovos-commands-reference.md).

    Some raspOVOS images, for example the `hybrid` and `offline` images, do not start
    `ovos-yaml-editor`. If port 9210 does not answer, run
    `EDITOR_USERNAME=ovos EDITOR_PASSWORD=<password> ovos-yaml-editor --host 0.0.0.0` on the
    device.

    On other installs you can add them with pip. Run `pip install ovos-yaml-editor`, then
    `ovos-yaml-editor --host 0.0.0.0`. Without `--host`, the editor accepts connections only
    from the device itself. Its default login is `admin` / `password`. Set `EDITOR_USERNAME`
    and `EDITOR_PASSWORD` to change it.

    To change one skill's own settings, not the global config, use the [Web-Based
    Settings UI](skill-settings.md#web-based-settings-ui-community) instead. No
    terminal needed.

After you save the file, check that it still parses. A stray missing comma or bracket will
stop it from loading. Because `mycroft.conf` allows `//` comments, plain `json.tool` will
reject it even when it's fine. Use the same comment-aware loader OVOS itself uses. This runs
a small Python command directly in the terminal. Paste it exactly as shown:

```bash
python3 -c "from ovos_utils.json_helper import load_commented_json; load_commented_json('$HOME/.config/mycroft/mycroft.conf'); print('OK')"
```

This prints `OK` if the file is valid, or a `JSONDecodeError` if it is not. The loader joins
the file into one line before it reads it. The error therefore always says `line 1`, and its
column does not give the place in your file. Look for a missing comma, quote or bracket in the
lines that you changed last.

To see the value that OVOS reads, run `ovos-config show --section <name>`. The command is part
of [`ovos-config`](https://github.com/OpenVoiceOS/ovos-config). See
[Configuration Management](config.md#cli-reference) for the full CLI. When the file parses, the
services load a changed voice or speech rate.
[Change your voice](#change-your-voice) gives one exception. Restart OVOS after a change of the
wake word or the language. Without the restart, a wake word change can make the listener use the
wrong microphone plugin. On the stable and testing channels, also restart it if you created the file while OVOS
ran:

--8<-- "snippets/restart-ovos.md"

## Change your wake word

```json
{
  "listener": { "wake_word": "hey_computer" },
  "hotwords": {
    "hey_computer": { "module": "ovos-ww-plugin-vosk", "listen": true }
  }
}
```

To pick your own phrase with no training, see [Change the Wake Word Without Training](change-wake-word-without-training.md). To make the assistant answer only your voice, see [Make OVOS Answer Only Your Voice](answer-only-your-voice.md).

As with voices below, the plugin must be installed into the same environment OVOS runs in
before the config can use it. This example uses
[`ovos-ww-plugin-vosk`](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk)
(`pip install ovos-ww-plugin-vosk`). Take a
custom hotword like this one, with no `fallback_ww` configured. A module that fails to
load is logged loudly (an `ERROR` with a traceback in the listener log) and simply dropped,
so the assistant stops responding to that wake word.

The shipped default `hey_mycroft`
behaves differently. Its config chains through `fallback_ww` entries, so a failed primary
engine there falls back to the next engine. On the stable and testing
[release channels](release-channels.md) the chain is
precise-lite → precise → vosk → pocketsphinx. On the alpha channel it is precise-onnx → WakeForge (streaming) → WakeForge → vosk.
The assistant keeps listening, though each failed engine still logs its own `ERROR`
(see [Wake-word Plugins](wake-word-plugins.md)). Full walkthrough,
plugin choices, and tuning: [Wake-word Plugins](wake-word-plugins.md#change-your-wake-word).

## Change your voice

Install the plugin's package first. Unlike most tweaks here, this one needs a terminal.
OVOS has no on-device UI to install plugins.
[`phoonnx`](https://github.com/TigreGotico/phoonnx)
ships the `ovos-tts-plugin-phoonnx` plugin,
so without it OVOS has nothing to load and the voice won't actually change. Activate the
same Python [virtual environment](glossary.md) OVOS runs in
*before* running this, or the plugin installs somewhere OVOS never looks. On raspOVOS
images and ovos-installer setups this is the environment the installer created, for
example `source ~/.venvs/ovos/bin/activate`:

```bash
pip install phoonnx
```

Many voices, the default English and German ones included, use the eSpeak phonemizer. The stable
release of `phoonnx` runs the `espeak-ng` command for them, so install that system package too,
for example with `sudo apt-get install espeak-ng`.

!!! warning "Alpha channel only"
    The prerelease of `phoonnx` needs the `espeak` extra for these voices:

    ```bash
    pip install -U --pre "phoonnx[espeak]"
    ```

Make sure to install it into the same Python environment OVOS itself runs in. See the
note in [TTS Plugins](tts-plugins.md#change-your-voice).

```json
{
  "tts": {
    "module": "ovos-tts-plugin-phoonnx"
  }
}
```

If `mycroft.conf` existed when OVOS started, you do not need to restart OVOS for a voice change.
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) watches the configuration
files. When `tts.module` or the settings block of that plugin changes, it shuts down the old
voice and loads the new one. A change to another key in the `tts` section, such as `lang`,
does not reload the voice. The
log of `ovos-audio` shows `(re)loading TTS engine` when this happens.

!!! warning "Alpha channel only"
    On the stable channel (`ovos-audio` 0.4.0) and the testing channel (`ovos-audio` 1.2.0),
    the voice reloads only when the settings block of the plugin changes, for example a new
    `voice` value. If you change only `module`, and neither plugin has a settings block, the
    old voice keeps speaking until you restart OVOS. On the alpha channel, `ovos-audio` also
    reloads when `module` changes.

Browse voice samples and see every available plugin: [TTS Plugins](tts-plugins.md#change-your-voice).

## Make it talk slower

There is no single global speaking-rate setting. Rate lives in the active TTS plugin's own
config block, under whichever key that plugin exposes. For `ovos-tts-plugin-phoonnx`, the key
is `length_scale` (the stable release 1.3.3 reads it as `length-scale`). A value above 1 gives
slower speech:

```json
{
  "tts": {
    "ovos-tts-plugin-phoonnx": { "length_scale": 1.2 }
  }
}
```

For another plugin, check its entry in the [TTS Plugins Reference](tts-plugins-reference.md).
If you are setting up a device for someone who needs a slower, steadier voice, see
[Accessibility](accessibility.md#tuning-speech-for-long-listening-sessions). It walks through
picking a voice that stays clear at a reduced rate. It also covers engines that cannot change
their pace.

## Change your language

```json
{
  "lang": "de-DE"
}
```

This one line sets the language of the assistant. A voice or a speech-to-text model that your
config names stays in use. If the block of your TTS plugin has a `voice` value, remove it or
set a voice of the new language. `ovos-config autoconfigure` with `--male` writes such a value.
The raspOVOS image builds run that command as root, so its result is not in the config file of the user `ovos`.

Want the *recommended* plugins and voice for that language? Run this command afterwards, with
`--male` or `--female`:

```bash
ovos-config autoconfigure -l de-DE --offline --male
```

The command replaces the `tts` and `stt` sections of your user config. It also rewrites the
file without comments. Without `--male` or `--female`, it sets no voice. It removes your TTS
settings, so the plugin from the lower config layers applies, by default an online server. The
command also writes other settings of the language. For German, these include the units, the
date and time formats, and the hotword that wakes OVOS from sleep mode. The command lists a
selected TTS or STT plugin that is not installed, but it does not check the wake-word plugins.
Install the missing plugins, then restart OVOS.

Full picture, supported-language table, and gaps to watch for:
[Language Support](lang-support.md).

!!! tip "Switching language"
    `lang` sets the primary language. `secondary_langs` lists the other languages that OVOS
    accepts and loads resources for. This key alone does not make OVOS recognize speech in
    them. The speech step must tag the utterance with the language, for example with a
    language-detection plugin. The `stt_lang` key of a wake word does not change the language of
    the command that follows it. See
    [Language Selection](lang-selection.md) for how OVOS picks a language per utterance.

---

**Read next:** [Fun stuff to try](showcase.md)
**Related:** [Configuration Management](config.md) · [Wake-word Plugins](wake-word-plugins.md) · [TTS Plugins](tts-plugins.md) · [Language Support](lang-support.md) · [CLI Tools](cli-tools.md) · [Release Channels](release-channels.md)
