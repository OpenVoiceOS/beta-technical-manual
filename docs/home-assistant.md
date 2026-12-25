# OVOS & Home Assistant

<!-- agent-hint
covers: the three ways to join OVOS and Home Assistant
source: OscillateLabsLLC/skill-homeassistant:skill_homeassistant/__init__.py, OscillateLabsLLC/skill-homeassistant:skill_homeassistant/ha_client/logic/connector.py, OpenVoiceOS/ovos-docker:compose/docker-compose.skills-extra.yml, OpenVoiceOS/wyoming-ovos-stt:README.md, OpenVoiceOS/ovos-installer:README.md, OpenVoiceOS/wyoming-ovos-tts:README.md, OpenVoiceOS/wyoming-ovos-wakeword:README.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/home-assistant.md
see: wyoming-bridges.md
-->

!!! abstract "In a nutshell"
    OVOS and [Home Assistant](https://www.home-assistant.io/) (HA) are two different open-source
    projects. This page describes **three ways** to use them together. OVOS can
    *lend its speech engines to* Home Assistant's own voice pipeline. A skill on OVOS can
    *control devices inside* Home Assistant. A community package can *run a full OVOS inside*
    Home Assistant OS. The first two don't depend on each other, so you can use either one
    alone, or both at once. All three are below, with links to the details.

There is no single "OVOS + Home Assistant" switch. This page covers three different setups.
To show an OVOS device in Home Assistant as a media player, and to use it as a Music Assistant
player, see
[OVOS & Music Assistant](music-assistant.md#direction-2-music-assistant-streams-to-an-ovos-device).
The three setups on this page are different, and it's easy to conflate them. Pick the ones that
match what you're trying to do:

| Direction | What it does | Runs where | Details |
|---|---|---|---|
| **HA uses OVOS's engines** | Home Assistant's own [Assist](https://www.home-assistant.io/voice_control/) voice pipeline uses an OVOS wake word, speech-to-text, or text-to-speech plugin instead of (or alongside) its built-in ones | A small OVOS-side bridge process, reachable from HA over the network | [Wyoming Bridges](wyoming-bridges.md) |
| **OVOS controls HA devices** | Your OVOS assistant understands utterances like "turn on the lights" and relays them to your Home Assistant instance | A skill running inside OVOS | See below |
| **Full OVOS inside HAOS** | OVOS Core and its skills run as Home Assistant apps and answer through Assist | Apps on the HAOS host, installed from the `haos-ovos-addons` repository | See below |

---

## Direction 1: Home Assistant uses OVOS's speech engines

Home Assistant's own voice assistant feature (Assist) can use external speech components over
the [Wyoming protocol](https://github.com/rhasspy/wyoming), the same protocol Rhasspy and other
open voice tools speak. OVOS ships three small bridge packages that expose OVOS plugins as
Wyoming servers:
[`wyoming-ovos-stt`](https://github.com/OpenVoiceOS/wyoming-ovos-stt),
[`wyoming-ovos-tts`](https://github.com/OpenVoiceOS/wyoming-ovos-tts), and
[`wyoming-ovos-wakeword`](https://github.com/OpenVoiceOS/wyoming-ovos-wakeword).
The STT and TTS bridges each expose one installed plugin. The wake-word bridge exposes the
wake words of the `hotwords` section in `mycroft.conf`. This lets Home Assistant point Assist
at, say, an OVOS STT plugin without knowing anything about the OVOS plugin system underneath.

!!! warning "Alpha channel only"
    The prerelease of the wake-word bridge (`pip install -U --pre wyoming-ovos-wakeword`) exposes
    only the wake words that have an installed plugin, or an installed fallback plugin. It does
    not expose a wake word that has `"active": false`. The stable release lists the wake words,
    but it cannot load an engine, so it detects no wake word.

This is useful if you already have OVOS plugins configured and tuned, such as a particular STT
model or TTS voice, and want Home Assistant's own Assist pipeline to use them. It saves you
from running a second, separately configured set of speech engines just for HA.

See [Wyoming Bridges](wyoming-bridges.md) for installation, configuration, and the exact HA-side
setup (adding a Wyoming integration pointed at the bridge's host and port).

!!! warning "Pick one brain, not both"
    The two directions correspond to two different architectures. With the Wyoming
    bridges, **Home Assistant is the brain**: HA's Assist pipeline runs the wake word
    and intents, borrowing OVOS's speech engines. With OVOS satellites
    ([HiveMind](satellites.md)), **OVOS is the brain** and controls HA as one of its
    skills. Do not combine a Wyoming wake-word bridge with a HiveMind mic satellite on
    the same device — you would run two competing wake-word pipelines. Decide which
    system owns the conversation first, then follow only that direction's pages.

---

## Direction 2: OVOS controls Home Assistant devices

To have your OVOS assistant turn on lights, adjust a thermostat, or run a scene, you install a
skill that talks to your existing Home Assistant instance over its REST API.

!!! note "The old PHAL plugin is gone"
    An earlier integration, `ovos-PHAL-plugin-homeassistant`, has been removed. The current,
    maintained path is the
    [`skill-homeassistant`](https://github.com/OscillateLabsLLC/skill-homeassistant) skill
    (maintained by OscillateLabs) listed below — see [Deprecated & Removed Repositories](deprecated-repos.md) for the retirement
    note.

### Setting it up

You need two things from your Home Assistant instance before installing the skill:

1. **The URL** of your Home Assistant instance (e.g. `http://homeassistant.local:8123`).
2. **A long-lived access token.** Generate one from your Home Assistant user profile page
   (select your user name in the sidebar, then *Security → Long-lived access tokens → Create
   token*) and keep it secret. It grants the same access as your account.

With those two in hand, either:

- Tick the `homeassistant` feature in the
  [feature selection](ovos-installer-scenarios.md#feature-selection) of
  [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer),
  offered for the `ovos`/`listener` profiles on the `virtualenv` or `containers` install
  method. The installer prompts you for the URL and token during setup, or

    !!! note "RaspOVOS users: this doesn't apply to you"
        The `homeassistant` feature above belongs to the `ovos-installer` flow, for setups
        installed via that installer. If you're on a RaspOVOS image (flashed straight to an
        SD card or USB drive), you never run `ovos-installer` — install the skill directly
        with the command below instead.

- Install the skill yourself afterwards. On RaspOVOS, use `ovos-install`, which installs with
  the correct version constraints:

    ```bash
    ovos-install skill-homeassistant
    ```

    On any other `virtualenv` setup, run `pip install` in the Python environment that runs OVOS:

    ```bash
    pip install skill-homeassistant
    ```

    On a container setup, don't use `pip`. Start the `ovos_skill_homeassistant` service from
    `compose/docker-compose.skills-extra.yml` of
    [ovos-docker](https://github.com/OpenVoiceOS/ovos-docker).

    Then write the URL and token to the skill's settings file,
    `~/.config/mycroft/skills/skill-homeassistant.oscillatelabsllc/settings.json`:

    ```json
    {
      "host": "http://homeassistant.local:8123",
      "api_key": "<your long-lived access token>"
    }
    ```

    `host` must include `http://` or `https://`. Keep the `.oscillatelabsllc` suffix in the
    folder name. On a container setup, the file is in the `skills` folder of
    `OVOS_CONFIG_FOLDER`. With `ovos-installer`, that is
    `~/ovos/config/skills/skill-homeassistant.oscillatelabsllc/`. Restart OVOS to load the
    skill. The [skill README](https://github.com/OscillateLabsLLC/skill-homeassistant) lists
    optional settings, and [Skill Settings](skill-settings.md) explains settings files.

### Example utterances

Which devices respond depends on how your own devices, areas, and scenes are named inside Home
Assistant. With its default settings, the skill finds only the entities that are exposed to
Assist in Home Assistant (`assist_only` in the skill settings):

- "Turn on the living room lights."
- "Turn off the kitchen lights."
- "Tell home assistant to set the thermostat to 20 degrees."
- "Tell home assistant to activate the movie night scene."

The skill's "turn on …" and "turn off …" intents match a device by its name in Home
Assistant. "Turn on …" also activates scenes and runs scripts, for example "turn on movie
night". Lights also have intents for brightness and color, and sensors have an intent that
reads their state. The skill has no intent that sets a thermostat temperature. For that and
other commands, the "tell home assistant to …" phrasing forwards the rest of the sentence to
Home Assistant's own Assist conversation API.

The skill sends the forwarded command with the language set to `en`, also when OVOS uses a
different language. Use this phrasing for English commands. The skill says a short
acknowledgement and does not read Home Assistant's answer aloud.

The skill reads the device list from Home Assistant when it loads and when its settings
change. After you add or rename a device in Home Assistant, say "rebuild device list".

See [What can I say? — Smart Home](skill-examples.md#smart-home) for the skill's catalog entry.

---

## Direction 3: Full OVOS inside Home Assistant OS

!!! info "Community project, not maintained by OpenVoiceOS"
    [haos-ovos-addons](https://github.com/andlo/haos-ovos-addons) and its companion
    [ha-ovos-integration](https://github.com/emkay-voice/ha-ovos-integration) are third-party
    projects, not part of the `OpenVoiceOS` org. Install-from-store convenience trades off
    against depending on someone else's packaging; check the repos' own state before relying
    on them.

`haos-ovos-addons` packages the OVOS Wyoming bridges, `ovos-core`, `ovos-persona`, skill sets,
and debugging tools (`ovos-busmon`, `ovos-tui`, `ovos-control-panel`) as Home Assistant apps.
Home Assistant versions before 2026.2 use the name "add-ons" for apps. In **Settings → Apps**
(**Settings → Add-ons** before 2026.2), open the store, select **⋮ → Repositories** and add the
repo URL. Then install the apps from the store. No manual config files.

For just better STT/TTS/wake word in Assist, the `ovos-wyoming-*` apps alone are enough —
they're the same bridges described in Direction 1 above, just packaged for one-click install.
For full OVOS skills running through Assist, add `ovos-core` and `ovos-skills`, then install
version `v0.8.0` of `ha-ovos-integration` with [HACS](https://hacs.xyz):

1. In HACS, open **⋮ → Custom repositories**. Add
   `https://github.com/emkay-voice/ha-ovos-integration` with the type **Integration**.
2. Download the repository. In the download dialog, under **Need a different version?**, select
   `v0.8.0`. Then restart Home Assistant.
3. Add the **OpenVoiceOS** integration and choose **The OpenVoiceOS add-ons on this Home
   Assistant (haos-ovos-addons)**.
4. In the settings of your Assist pipeline, select **OpenVoiceOS** as the conversation agent.

The integration also shows OVOS config and skill settings as HA entities.

!!! warning "Do not update the integration past v0.8.0"
    `v0.8.0` is the last version that supports the add-ons. Later versions only connect OVOS
    devices to Home Assistant. They do not connect to the add-ons, and the add-ons entry fails
    to load. HACS selects the newest version by default and offers it as an update.

---

---
**Read next:** [Wyoming Bridges](wyoming-bridges.md)
**Related:** [HiveMind](hivemind-agents.md) · [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/) · [Music Assistant](music-assistant.md) · [Wyoming Wake-word Bridge](wyoming-wakeword-bridge.md) · [STT Server](stt-server.md) · [TTS Server](tts-server.md) · [Production Operations](production-operations.md)
