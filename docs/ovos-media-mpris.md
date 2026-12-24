# ovos-media MPRIS Integration

<!-- agent-hint
covers: the ovos-media MPRIS exporter and external player control
source: OpenVoiceOS/ovos-media:ovos_media/mpris/__init__.py, OpenVoiceOS/ovos-media:ovos_media/mpris/exporter.py, OpenVoiceOS/ovos-media:ovos_media/mpris/manager.py, OpenVoiceOS/ovos-media:ovos_media/player/__init__.py, OpenVoiceOS/ovos-media:ovos_media/player/handlers.py, OpenVoiceOS/ovos-media:ovos_media/bus/api.py, OpenVoiceOS/ovos-media:ovos_media/bus/schemas.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/ovos-media-mpris.md
see: ovos-media.md
-->

!!! abstract "In a nutshell"
    [`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) can register on the D-Bus session bus as an MPRIS player (so tools like `playerctl` and desktop media widgets can control it) and, opt-in, can also reflect and take over other MPRIS players already running on the machine. For the core `ovos-media` service this extends, see [ovos-media](ovos-media.md).

!!! warning "Alpha channel only"
    `ovos-media` has prereleases only. Install it with `pip install -U --pre ovos-media`.

!!! note "The legacy stack has MPRIS too, but it ships disabled"
    The sections below describe `ovos-media`'s implementation. The default legacy stack
    ([`ovos-ocp-audio-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin) inside
    [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio)) also registers an MPRIS player, but
    the shipped `mycroft.conf` sets `Audio.backends.OCP.disable_mpris: true`, so it is off until
    you turn it on. You do not have to migrate to `ovos-media` to get MPRIS — see
    [MPRIS in the OCP Audio Plugin](ocp-audio-plugin.md#mpris).

    Note the two stacks spell the setting differently and with opposite polarity: legacy
    `disable_mpris` (shipped `true`) versus `ovos-media`'s `media.enable_mpris` (on unless
    set to `false`).

---

## MPRIS Integration

`ovos-media` integrates with MPRIS in two directions. External MPRIS clients, KDE Connect
included, can control OCP. With `manage_external_players` set to `true`, OCP can also show the
data of other MPRIS players on the same machine and control their playback. The scan skips the
KDE Connect proxy players (`org.mpris.MediaPlayer2.kdeconnect.*`), so OCP does not show or
control the players of connected devices.

```json
{
  "media": {
    "enable_mpris": true,
    "dbus_type": "session"
  }
}

```

| Key (in `media`) | Default | Effect |
| :--- | :--- | :--- |
| `enable_mpris` | `true` | Registers OCP on D-Bus. Only an explicit `false` turns MPRIS off, external player management included. |
| `manage_external_players` | `false` | Reflects and controls other MPRIS players. |
| `dbus_type` | `"session"` | Selects the `"session"` or the `"system"` D-Bus. |
| `mpris_poll_interval` | `1` | Seconds between the steps of the scan. |
| `ignored_players` | `["org.mpris.MediaPlayer2.OCP", "org.mpris.MediaPlayer2.plasma-browser-integration"]` | Bus names that the scan skips. Your list replaces the default, so keep `org.mpris.MediaPlayer2.OCP` in it. |

Confirm OCP is registered with dbus:

```bash
dbus-send --session --dest=org.freedesktop.DBus --type=method_call --print-reply \
  /org/freedesktop/DBus org.freedesktop.DBus.ListNames

# Should show: "org.mpris.MediaPlayer2.OCP"

```

!!! note "Position units differ between the OCP bus and MPRIS"
    Position and length values on the OCP bus and in the media-backend contract
    (`seekValue`, `set_track_position`, `get_track_position`, `get_track_length`, and the GUI's
    `position`/`duration` fields) are **milliseconds**. The exception is the `seconds` field of
    `ovos.common_play.seek`, a relative offset in seconds. MPRIS uses **microseconds**.
    `ovos-media` converts when it exports `Position` and `mpris:length`, when it handles `Seek`,
    `SetPosition` and `Seeked`, and when it reads the `mpris:length` of an external player.

---

## External Player Reflection & Takeover

`OcpMprisExporter` (`ovos_media/mpris/__init__.py`) has two roles, referred to as **Role A** and
**Role B**. Role A is registering OCP itself on the D-Bus session bus (above), active unless
`enable_mpris` is `false`, and it is what lets an MPRIS client like `playerctl` control OCP:

```bash
playerctl --player=OCP pause
playerctl --player=OCP play
playerctl --player=OCP next
playerctl --player=OCP metadata
```

`--player=OCP` selects the bus name `org.mpris.MediaPlayer2.OCP`. While a track plays, OCP
reports `CanPlay` as `false`. A client that checks `CanPlay` before a play-pause request then
sends nothing, so the example uses `pause` and `play`.

Role B is the opt-in second role, and lets OCP *reflect and take over* other MPRIS players
already running on the same machine (Spotify, VLC, Firefox, and so on):

```json
{
  "media": {
    "enable_mpris": true,
    "manage_external_players": true
  }
}

```

With `manage_external_players` enabled, OCP periodically scans D-Bus for other
`org.mpris.MediaPlayer2.*` players and mirrors their metadata and playback state onto
its own OCP bus messages, so an external player's now-playing info shows up the same way
native OCP media does.

When an external player sends a `Playing` signal, OCP stops its own playback. OCP does not
resume when the external player stops. When OCP starts a track, it stops each external player
that plays.

The takeover has these limits:

- A player that already plays when OCP finds it sends no such signal. It becomes the
  now-playing entry, but the OCP track continues
  ([ovos-media#344](https://github.com/OpenVoiceOS/ovos-media/issues/344)).
- An external player that quits can stay as now-playing
  ([ovos-media#352](https://github.com/OpenVoiceOS/ovos-media/issues/352)).
- A `Paused` or `Stopped` signal from any external player changes the state of the current track
  ([ovos-media#349](https://github.com/OpenVoiceOS/ovos-media/issues/349)).

While an external player is the now-playing entry, the OCP controls act as follows:

- Next and previous go to the active external player while it plays. Resume goes to the same
  player.
- Pause and stop requests pause each external player that plays.
- The `ovos.common_play.shuffle.toggle` and `ovos.common_play.repeat.toggle` messages go to the
  active external player. OCP mirrors the repeat state of that player. It mirrors shuffle only
  when a player signals a change, so shuffle that is already on when OCP finds the player shows
  as off.
- Seek, `ovos.common_play.shuffle.set`/`unset` and `ovos.common_play.repeat.set`/`unset` do not
  reach the external player. The voice intents for shuffle and repeat send these messages.
- A write to the MPRIS `Shuffle` or `LoopStatus` property of OCP does not reach the external
  player.

Not every external player reports an `xesam:url` in its metadata. When one does not, OCP
synthesizes a `mpris://<player-name>` URI so the reflected now-playing entry can still be
built.

A separate watcher process can report an external player with the
`ovos.common_play.mpris.now_playing` bus message. No published package provides such a watcher:
[`ovos-media-plugin-mpris`](media-plugins.md#ovos-media-plugin-mpris), which `ovos-media` names
for this message, is unpublished. The message takes these keys:

| Key | Meaning |
| :--- | :--- |
| `external_player` or `skill_id` | The MPRIS bus name of the player. Required. |
| `title`, `artist`, `album`, `image` | Track metadata. |
| `length` | Track length in milliseconds. |
| `state` | `"Playing"` (default), `"Paused"` or `"Stopped"`. |
| `skill_icon` | Optional icon. |

A `Playing` report from a new player stops the playback of OCP. If `manage_external_players` is
`false`, the OCP transport controls do not reach that player.

---
**Read next:** [ovos-media Configuration](ovos-media.md#configuration)
**Related:** [ovos-media](ovos-media.md) · [ovos-media Legacy Compatibility](ovos-media-compat.md) · [Audio Service](audio-service.md)
