# Wyoming Wake-word Bridge

<!-- agent-hint
covers: The Wyoming wake word server for OVOS plugins: events, command line flags, mycroft.conf keys, zeroconf and known limits.
source: OpenVoiceOS/wyoming-ovos-wakeword:wyoming_ovos_wakeword/__main__.py, OpenVoiceOS/wyoming-ovos-wakeword:pyproject.toml, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/wakewords.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: wyoming-bridges.md
-->

!!! abstract "In a nutshell"
    `wyoming-ovos-wakeword` is one of the three [Wyoming Bridges](wyoming-bridges.md): it exposes
    any installed OVOS wake-word plugin as a Wyoming wake-word detection server, so Home
    Assistant and other Wyoming clients can use an OVOS hotword without knowing anything about
    the OVOS plugin system. See [Wyoming Bridges](wyoming-bridges.md) for the STT and TTS
    bridges and the shared background on the Wyoming protocol.

## Wake-word Bridge (`wyoming-ovos-wakeword`)

Exposes any OVOS wake-word plugin as a Wyoming wake-word detection server.
Supports **multiple simultaneous wake-word models** loaded on demand per client session.

The source code is in
[OpenVoiceOS/wyoming-ovos-wakeword](https://github.com/OpenVoiceOS/wyoming-ovos-wakeword).
To run the server in a container, see
[OpenVoiceOS/ovos-wyoming-docker](https://github.com/OpenVoiceOS/ovos-wyoming-docker).

!!! warning "Alpha channel only"
    This page describes the alpha releases of `wyoming-ovos-wakeword`. The stable release
    cannot load a wake word engine, so it detects no wake word. To get an alpha release, install
    with `pip install -U --pre wyoming-ovos-wakeword`.

### Architecture

```text
Wyoming client                   wyoming-ovos-wakeword              OVOS plugin layer
(Home Assistant,           ┌────────────────────────────────┐
 rhasspy, etc.)            │  AsyncServer (wyoming lib)      │
                           │                                │
 Describe    ─────────────►  OVOSWakeWordEventHandler        │
 Info        ◄─────────────   ._get_info()                  │
                           │                                │
 Detect([names]) ─────────►   .active_detectors = names     │
                           │   .load_wakewords(names) ──────►  OVOSWakeWordFactory
                           │                                │  .create_hotword(name)
 AudioStart  ─────────────►   reset all active models       │
 AudioChunk* ─────────────►   HotWordEngine.update(chunk)   │
                           │   HotWordEngine.found_wake_word()│
 Detection   ◄─────────────   (if detected)                 │
 AudioStop   ─────────────►   (if no detection)             │
 NotDetected ◄─────────────   send NotDetected               │
                           └────────────────────────────────┘
```

**`OVOSWakeWordEventHandler`**

One instance per client connection. Maintains a dict of loaded `HotWordEngine` instances,
keyed by wake-word name (lazy-loaded on first use). The connection is persistent. The
handler keeps running (`return True`) for continuous detection. If an event causes an error,
for example an unknown hotword name in `Detect`, the server sends a Wyoming `Error` event and
closes the connection.

| Event type | Action |
|---|---|
| `Describe` | Send `Info` with each hotword of `mycroft.conf["hotwords"]` that is not disabled and has an installed plugin |
| `Detect` | Update `active_detectors`, lazy-load requested models. Without names, use the default wake word |
| `AudioStart` | Clear the audio buffer, the timestamp and the record of reported wake words, load missing engines, call `reset()` on each active engine |
| `AudioChunk` | Convert audio, feed to each active `HotWordEngine.update()`, check `found_wake_word()`, send `Detection` if triggered |
| `AudioStop` | If no detection occurred, send `NotDetected` |

The server converts the audio to 16 kHz, 16-bit, mono. It gives the audio to the engines in
blocks of 128 ms. It reports each wake word at most once in two seconds of audio.
`Detection.timestamp` is the length of the audio since `AudioStart`, in milliseconds.

### Lazy model loading

Models are loaded the first time they are requested. Once loaded, they are cached for
the lifetime of the connection. The server lists each hotword of `mycroft.conf["hotwords"]`
that is not disabled and has an installed plugin (see [Configuration](#configuration)).
Clients select which to activate with the `Detect` event.

### Running

You need Python 3.11 or later. The server does not install a wake word plugin, so install one
in the same environment. The default OVOS configuration uses
[`ovos-ww-plugin-precise-onnx`](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-onnx)
for the wake word `hey_mycroft`.

```bash
pip install -U --pre wyoming-ovos-wakeword ovos-ww-plugin-precise-onnx
wyoming-ovos-wakeword --uri tcp://0.0.0.0:7893
```

| Argument | Required | Default | Description |
|---|---|---|---|
| `--uri` | No | `stdio://` | `tcp://HOST:PORT` or `unix:///path/to/socket` |
| `--zeroconf` | No | disabled | Enable mDNS/zeroconf service discovery (optional: service name) |
| `--debug` | No | `False` | Enable DEBUG log level |
| `--log-format` | No | `BASIC_FORMAT` | Format string for log messages |
| `--version` | No | — | Print the package version and exit |

Examples:

```bash

# Standard TCP server
wyoming-ovos-wakeword --uri tcp://0.0.0.0:7893

# With zeroconf mDNS discovery (default service name)
wyoming-ovos-wakeword --uri tcp://0.0.0.0:7893 --zeroconf

# With custom zeroconf service name
wyoming-ovos-wakeword --uri tcp://0.0.0.0:7893 --zeroconf my-ovos-wakeword
```

> `--zeroconf` requires a `tcp://` URI and the `zeroconf` package:
> `pip install "wyoming[zeroconf]"`. The default service name is `ovos-ww-plugin`.

### Configuration

The wake words come from `mycroft.conf`, through the OVOS
[configuration stack](config.md). Your entries merge with the default configuration, which
defines more hotwords.

- `mycroft.conf["listener"]["wake_word"]`: default active wake-word name (if no `Detect` event is sent, or `Detect` has no names)


- `mycroft.conf["hotwords"]`: dict of all configured hotword definitions

```json
{
  "listener": {
    "wake_word": "hey_mycroft"
  },
  "hotwords": {
    "hey_mycroft": {
      "module": "ovos-ww-plugin-precise-onnx",
      "model": "https://github.com/OpenVoiceOS/precise-lite-models/raw/master/wakewords/en/hey_mycroft.onnx",
      "trigger_level": 3,
      "sensitivity": 0.5,
      "listen": true
    },
    "hey_mycroft_vosk": {
      "module": "ovos-ww-plugin-vosk",
      "samples": ["hey mycroft"],
      "rule": "fuzzy",
      "listen": true
    },
    "wake_up_vosk": {
      "module": "ovos-ww-plugin-vosk",
      "rule": "fuzzy",
      "samples": ["wake up"],
      "lang": "en-US",
      "wakeup": true
    }
  }
}
```

The server lists a hotword in `Info` when the entry does not have `"active": false`. The
plugin of the entry, or the plugin of an entry in its `fallback_ww` chain, must also be
installed. Clients select a listed hotword by name. The `languages` value of each model is the
`lang` of the entry, or the global `lang`.

### Wyoming message flow

```text
Client → Describe
Server → Info(wake=[WakeProgram(models=[WakeModel(name="hey_mycroft", phrase="Hey Mycroft"), ...])])

Client → Detect(names=["hey_mycroft"])
Client → AudioStart(rate=16000, width=2, channels=1)
       → AudioChunk (raw PCM bytes)
       → AudioChunk ...
Server → Detection(name="hey_mycroft", timestamp=...)   ← during the stream, when the engine detects the wake word
Client → AudioChunk ...
       → AudioStop
Server → NotDetected                                    ← only if no wake word was detected
```

### Zeroconf / mDNS Discovery

When you pass `--zeroconf`, the server announces itself on the local network with
`HomeAssistantZeroconf` from the `wyoming` library. When `--uri` has the address `0.0.0.0` or
`::`, the server announces the address of the computer. Home Assistant and other Wyoming
clients can then discover the service without manual IP configuration.

### Known limits

- Home Assistant shows the plugin of a wake word and not its name. For example, it shows
  `wake-word via ovos-ww-plugin-precise-onnx` for `hey_mycroft`. See
  [wyoming-ovos-wakeword#22](https://github.com/OpenVoiceOS/wyoming-ovos-wakeword/issues/22).
- `ovos-ww-plugin-precise-onnx` misses some speech with blocks of 128 ms, the size that the
  server gives it. See
  [ovos-ww-plugin-precise-onnx#30](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-onnx/issues/30).

---
**Read next:** [Wyoming Bridges](wyoming-bridges.md)
**Related:** [Wake-word Plugins](wake-word-plugins.md) · [Home Assistant](home-assistant.md) · [Plugin Manager](plugin-manager.md)
