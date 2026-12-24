# Use a Persona per Device

<!-- agent-hint
covers: a different persona for each device or session
source: OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, JarbasHiveMind/hivemind-websocket-client:hivemind_bus_client/client.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/persona-per-device.md
see: personas.md
-->

--8<-- "snippets/alpha-only.md"

This page gives each device its own persona on one OVOS install. You have more than one device, for example a speaker in the kitchen and one in the bedroom. You want a different persona in each room.

## What the setup includes

- A summon command, such as "talk to ada", sets `persona_id` on the session of the device that heard it.
- Other devices keep their own persona, or none.
- A release command, such as "stop talking to ada", clears `persona_id` on that session only.

## Steps

--8<-- "snippets/community-servers.md"

1. Install the packages:

    ```bash
    pip install -U --pre ovos-persona ovos-openai-plugin
    ```

2. Save two personas, `personas/ada.json` and `personas/bo.json`. This is `ada.json`:

    ```json
    {
      "name": "ada",
      "handlers": ["ovos-chat-openai-plugin"],
      "ovos-chat-openai-plugin": {
        "api_url": "https://llama.smartgic.io/v1",
        "key": "sk-none",
        "model": "qwen2.5:7b",
        "system_prompt": "Your name is Ada. You answer in at most fifteen words. When asked your name, say Ada."
      }
    }
    ```

    For `bo.json`, change the name to `bo` and change the system prompt to the name Bo.

3. Save this script as `devices.py` and run it from the directory that holds `personas`. It sends the voice commands of two devices through the persona intent matcher:

    ```python
    from ovos_bus_client.message import Message
    from ovos_bus_client.session import Session
    from ovos_persona import PersonaService
    from ovos_utils.fakebus import FakeBus

    svc = PersonaService(bus=FakeBus(), config={"personas_path": "personas"})


    def heard(text, sess):
        msg = Message("recognizer_loop:utterance", {"utterances": [text]}, {"session": sess.serialize()})
        match = svc.match_high([text], "en-US", msg)
        return match.updated_session if match else sess


    kitchen = heard("talk to ada", Session("kitchen"))
    bedroom = heard("talk to bo", Session("bedroom"))
    for sess in (kitchen, bedroom, Session("hall")):
        print(sess.session_id, "->", sess.persona_id)
    for sess in (kitchen, bedroom):
        print(sess.session_id, "says:", " ".join(svc.query("What is your name? Answer with your name only.",
                                                         sess.persona_id, sess)))
    kitchen = heard("stop talking to ada", kitchen)
    print("kitchen after release ->", kitchen.persona_id)
    ```

Output of a run:

```text
kitchen -> ada
bedroom -> bo
hall -> None
kitchen says: Ada.
bedroom says: Bo.
kitchen after release -> None
```

## Use the personas on your devices

The script calls the persona matcher directly. On a real install, `ovos-core` must load the personas and run the persona stage.

1. Install the two packages in the Python environment that runs `ovos-core`.
2. Copy `ada.json` and `bo.json` to `~/.config/ovos_persona/`.
3. Add the persona stage to `intents.pipeline` in `~/.config/mycroft/mycroft.conf`. A `pipeline` list in this file replaces the default list, so give the full list:

    ```json
    {
      "intents": {
        "pipeline": [
          "ovos-stop-pipeline-plugin-high",
          "ovos-converse-pipeline-plugin",
          "ovos-ocp-pipeline-plugin-high",
          "ovos-padatious-pipeline-plugin-high",
          "ovos-adapt-pipeline-plugin-high",
          "ovos-m2v-pipeline-high",
          "ovos-persona-pipeline-plugin-high",
          "ovos-ocp-pipeline-plugin-medium",
          "ovos-fallback-pipeline-plugin-high",
          "ovos-stop-pipeline-plugin-medium",
          "ovos-padatious-pipeline-plugin-medium",
          "ovos-adapt-pipeline-plugin-medium",
          "ovos-fallback-pipeline-plugin-medium",
          "ovos-fallback-pipeline-plugin-low"
        ]
      }
    }
    ```

4. Restart OVOS.

--8<-- "snippets/restart-ovos.md"

With the persona stage in this position, high-confidence skill intents match first. While a persona is active, its stage takes every utterance that reaches it, so the stages after it do not run. When no persona is active, those stages work as usual. See [Persona pipeline](persona-pipeline.md) for other positions.

The session field `persona_id` selects the persona of a device. A client can set `persona_id` in the session that it sends, with no voice command. The persona is active for each message that carries the field.

The persona service also keeps, in memory, the persona that each session id summons by voice. A release command ends that persona. A session without `persona_id` does not clear it.

On a [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) mesh, each [satellite](satellites.md) has its own session id. The HiveMind Python client does not send `persona_id` back to the server. Thus a satellite keeps its persona through the memory of the persona service. The persona stays until a release command, a restart of `ovos-core`, or a restart of the satellite. A restarted satellite takes a new session id.

The HiveMind server must run the full OVOS agent ([hivemind-ovos-agent-plugin](https://github.com/JarbasHiveMind/hivemind-ovos-agent-plugin)). With [hivemind-persona-agent-plugin](https://github.com/JarbasHiveMind/hivemind-persona-agent-plugin), the server has one persona, and the summon and release commands do not apply. See [HiveMind agents](hivemind-agents.md).

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| All devices change persona together | The devices share one session id | Give each device its own session id |
| The assistant says that it does not know the persona | The name does not match a loaded persona. The session keeps the persona that it had | Use the name from the persona file. Look in the log for `Failed to load` |
| The summon has no effect | No persona stage is in `intents.pipeline` | Add `ovos-persona-pipeline-plugin-high`. See [Persona pipeline](persona-pipeline.md) |

## Related pages

- [Personas and Memory](personas-and-memory.md)
- [Personas](personas.md)
- [Persona pipeline](persona-pipeline.md)
- [Run several personas on one server](persona-several-on-one-server.md)
- [ovos-persona on GitHub](https://github.com/OpenVoiceOS/ovos-persona)
- [ovos-openai-plugin on GitHub](https://github.com/OpenVoiceOS/ovos-openai-plugin)
