# Play a local file with ovos-media

<!-- agent-hint
covers: install and enable ovos-media, start the daemon, and play one local audio file over the messagebus
source: OpenVoiceOS/ovos-media:README.md, OpenVoiceOS/ovos-media:docs/getting-started.md, OpenVoiceOS/ovos-media:docs/configuration.md, OpenVoiceOS/ovos-media:docs/backend-events.md, OpenVoiceOS/ovos-media:ovos_media/media_backends/base.py, OpenVoiceOS/ovos-media:ovos_media/bus/api.py, OpenVoiceOS/ovos-media:ovos_media/player/handlers.py, OpenVoiceOS/ovos-media-plugin-cli:ovos_media_plugin_cli/__init__.py, OpenVoiceOS/ovos-utils:ovos_utils/ocp.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && grep -q 'ovos.common_play.play' docs/ovos-media-story.md && grep -q "ovos.common_play.track.state {'state': 23}" docs/ovos-media-story.md
see: ovos-media.md, migration-ocp-to-media.md
-->

Play one local audio file through the [`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) daemon and read its playback state on the [messagebus](bus-service.md). The example uses the command-line backend, so it needs no media service account.

!!! abstract "In a nutshell"
    `ovos-media` is the opt-in replacement for the legacy OVOS audio service. This page turns off legacy media playback, starts the daemon, and plays a three-second WAV file. [`ovos-audio`](audio-service.md) keeps text-to-speech (TTS). The daemon is a proof of concept: [Media Service (ovos-media)](ovos-media.md) gives its maturity.

!!! warning "Alpha channel only"
    `ovos-media` and [`ovos-media-plugin-cli`](https://github.com/OpenVoiceOS/ovos-media-plugin-cli) publish prerelease versions only. The install command needs `--pre`.

## Example

With the daemon running, this client plays `tone.wav` and prints the state messages:

```python
import threading
import time
from pathlib import Path

from ovos_bus_client import MessageBusClient, Message
from ovos_utils.ocp import MediaType, PlaybackType, PlayerState

bus = MessageBusClient()
bus.run_in_thread()

pong = bus.wait_for_response(
    Message("ovos.common_play.ping"),
    reply_type="ovos.common_play.pong",
    timeout=5,
)
if pong is None:
    raise SystemExit("ping: no answer")
print("ping:", pong.msg_type)

ended = threading.Event()


def on_state(msg):
    # handlers run on worker threads: one write keeps each line whole
    print(f"{msg.msg_type} {msg.data}\n", end="")
    if (msg.msg_type == "ovos.common_play.player.state"
            and msg.data["state"] == PlayerState.STOPPED):
        ended.set()


for topic in (
    "ovos.common_play.media.state",
    "ovos.common_play.track.state",
    "ovos.common_play.player.state",
):
    bus.on(topic, on_state)

track = {
    "uri": Path("tone.wav").resolve().as_uri(),
    "title": "Test Tone",
    "media_type": MediaType.MUSIC,
    "playback": PlaybackType.AUDIO,
}
bus.emit(Message("ovos.common_play.play", {"media": track, "playlist": [track]}))
print("play request sent:", track["title"])

time.sleep(1.5)
reply = bus.wait_for_response(
    Message("ovos.common_play.status"),
    reply_type="ovos.common_play.status.response",
    timeout=5,
)
print("while playing:")
print("  player_state:", reply.data.get("player_state"))
print("  title:", reply.data.get("title"))

if not ended.wait(timeout=30):
    bus.emit(Message("ovos.common_play.stop"))
    raise SystemExit("the track did not end in 30 seconds")
reply = bus.wait_for_response(
    Message("ovos.common_play.status"),
    reply_type="ovos.common_play.status.response",
    timeout=5,
)
print("after the track ended:")
print("  player_state:", reply.data.get("player_state"))

bus.emit(Message("ovos.common_play.stop"))
time.sleep(1)
bus.close()
```

```text
ping: ovos.common_play.pong
play request sent: Test Tone
ovos.common_play.media.state {'state': 3}
ovos.common_play.player.state {'state': 1}
ovos.common_play.track.state {'state': 23}
while playing:
  player_state: 1
  title: Test Tone
ovos.common_play.media.state {'state': 7}
ovos.common_play.player.state {'state': 0}
after the track ended:
  player_state: 0
ovos.common_play.media.state {'state': 1}
```

The messagebus client runs handlers on worker threads, and the daemon can send `track.state` before `player.state`. Adjacent state lines can therefore change places.

## Steps

Do all steps in one directory, for example `~/ovos-test`. Its full path, with symbolic links resolved, must contain only ASCII letters, digits, `/`, `-`, `_`, `.` and `~`. The file does not play from a directory with a space or an accent in its path, for example `My Music` or `Música`. The client percent-encodes these characters, and the backend does not decode them ([ovos-media-plugin-cli#51](https://github.com/OpenVoiceOS/ovos-media-plugin-cli/issues/51)).

### 1. Install the daemon and a backend

Install FFmpeg, which provides `ffmpeg`, `ffplay` and `ffprobe`. The example uses Python 3.12. Create an environment and install the daemon, the command-line backend and the messagebus:

```bash
uv venv --python 3.12 --seed .venv
.venv/bin/pip install -U --pre ovos-media ovos-media-plugin-cli ovos-messagebus
```

Check the installed packages:

```bash
.venv/bin/pip show ovos-media ovos-media-plugin-cli ovos-messagebus | grep -E '^(Name|Version):'
```

```text
Name: ovos-media
Version: 4.3.2a2
Name: ovos-media-plugin-cli
Version: 1.0.4a1
Name: ovos-messagebus
Version: 0.2.7a1
```

The version numbers on your system can be higher.

### 2. Enable the daemon and select the backend

Put this configuration in `~/.config/mycroft/mycroft.conf`:

```json
{
  "enable_old_audioservice": false,
  "media": {
    "audio_players": {
      "cli": {
        "module": "ovos-media-audio-plugin-cli",
        "command": "ffplay -nodisp -autoexit -loglevel error"
      }
    },
    "preferred_audio_services": ["cli"]
  }
}
```

`enable_old_audioservice` stops the legacy service from playing media. Keep `ovos-audio` running for TTS. The `module` value is the entry-point name of the command-line backend. The backend puts the path of the local file at the end of `command`. `preferred_audio_services` selects the local name `cli`.

### 3. Create a test tone

Run these commands in the same directory:

```bash
ffmpeg -y -f lavfi -i "sine=frequency=440:duration=3" -loglevel error tone.wav
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 tone.wav
```

```text
3.000000
```

### 4. Start the messagebus and the daemon

Start the messagebus in one terminal:

```bash
.venv/bin/ovos-messagebus
```

Start the daemon in a second terminal, from the same directory:

```bash
.venv/bin/ovos-media
```

The daemon prints its log in this terminal. The log contains `Media service is ready.` when startup finishes. The errors `No video backends loaded` and `No web backends loaded` are normal here, because the example installs only an audio backend. On a host with no audio device, put `SDL_AUDIODRIVER=dummy` before the daemon command. `ffplay` then plays without sound.

### 5. Play the file

Save the example as `play.py` in the directory that contains `tone.wav`, then run it in a third terminal:

```bash
.venv/bin/python play.py
```

The client prints the output shown in the example. It asks for the status while the tone plays, waits for `player.state` `0`, and then asks again. Make sure that no other track plays when you start the client.

`player.state` `0` means that playback stopped for any cause: the end of the last track in the queue, a stop request or a failure. For a longer track, increase the 30-second timeout.

## If it fails

| What you see | Cause | What to do |
| :--- | :--- | :--- |
| `Connection Refused. Is Messagebus Service running?` | The messagebus is not running | Start `ovos-messagebus`, then start `ovos-media` |
| `ping: no answer` | The daemon is not running or cannot reach the messagebus | Start `ovos-media`. Check that its log contains `Media service is ready.` |
| `ovos.common_play.media.state {'state': 8}`, and the daemon log contains `configured but not installed` | The backend package is missing | Install `ovos-media-plugin-cli` in the environment of the daemon, then restart the daemon |
| `ovos.common_play.media.state {'state': 8}`, and the daemon log contains `reported a playback error` | The player command is missing, or it exited with an error code | Check that `ffplay` runs, and check the `command` value |
| `ovos.common_play.media.state {'state': 7}` immediately, then `player_state: 0` below `while playing:`. The daemon terminal shows an `ffplay` error, for example `No such file or directory` | `ffplay` cannot read the file. It exits with code 0, so the daemon reports a normal end of the track | Check that `tone.wav` is in the directory where you run the client. If the directory path has a space or an accent, use a different directory, as [Steps](#steps) describes |

## Reference

The daemon sends these state values:

| Topic | Value | Meaning |
| :--- | :--- | :--- |
| `ovos.common_play.media.state` | `3` | `MediaState.LOADED_MEDIA` |
| `ovos.common_play.media.state` | `7` | `MediaState.END_OF_MEDIA` |
| `ovos.common_play.media.state` | `1` | `MediaState.NO_MEDIA` |
| `ovos.common_play.media.state` | `8` | `MediaState.INVALID_MEDIA`, only when playback fails |
| `ovos.common_play.player.state` | `1` | `PlayerState.PLAYING` |
| `ovos.common_play.player.state` | `0` | `PlayerState.STOPPED` |
| `ovos.common_play.track.state` | `23` | `TrackState.PLAYING_AUDIO` |

The configuration keys in the example have these defaults:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `enable_old_audioservice` | `true` | Read by `ovos-audio`. Set it to `false` so that the legacy service does not play media |
| `media.audio_players` | `{}` | Entries for `opm.media.audio` plugins, keyed by a local name |
| `media.audio_players.<name>.module` | none (required) | Entry-point name of the backend plugin. The daemon ignores an entry without it |
| `media.audio_players.<name>.command` | none | Player command of the command-line backend. With no value, the backend finds a player on the system |
| `media.preferred_audio_services` | none | Ordered backend names for audio |

## More information

- [Media Service (ovos-media)](ovos-media.md) describes the daemon, its maturity and its relation to the legacy audio service.
- [OCP to ovos-media](migration-ocp-to-media.md) explains the move from the legacy service.
- [Audio Service](audio-service.md) describes `ovos-audio`. [Bus Service](bus-service.md) describes the messagebus.
- The source repositories are [ovos-media](https://github.com/OpenVoiceOS/ovos-media), [ovos-media-plugin-cli](https://github.com/OpenVoiceOS/ovos-media-plugin-cli), [ovos-messagebus](https://github.com/OpenVoiceOS/ovos-messagebus) and [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio).
- [Getting started](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/getting-started.md) and [Configuration](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/configuration.md) are the ovos-media source pages for this example.

---
**Read next:** [ovos-media OCP Pipeline Plugin](ovos-media-pipeline.md)
**Related:** [Media Service (ovos-media)](ovos-media.md) · [OCP to ovos-media](migration-ocp-to-media.md) · [Media Playback Plugins](media-plugins.md)
