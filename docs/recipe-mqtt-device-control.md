# Control an external device: publish to an MQTT broker

<!-- agent-hint
covers: a skill that publishes to an MQTT broker
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/recipe-mqtt-device-control.md
see: skill-cookbook.md
-->

!!! abstract "In a nutshell"
    You build an `OVOSSkill` that controls a networked device over MQTT, publishing commands with `paho.mqtt.client.Client` behind the same timeout-plus-spoken-error safety pattern as an HTTP call. `OVOSSkill` comes from [ovos-workshop](https://github.com/OpenVoiceOS/OVOS-workshop). The MQTT client comes from [paho-mqtt](https://github.com/eclipse-paho/paho.mqtt.python).

**When you'd want this:** a device on the network, such as a smart plug or a relay board, listens for commands on an MQTT topic. The skill publishes to that topic on a voice command. It uses the same timeout-plus-spoken-error pattern as [Recipe 3](recipe-safe-api-call.md), applied to a broker connection instead of an HTTP call.

This recipe needs a broker client that OVOS does not ship. Declare it in your skill's
[`pyproject.toml`](skill-structure.md) (`dependencies = ["paho-mqtt>=2.0.0"]`) and install it, or every run stops at
`ModuleNotFoundError: No module named 'paho'`. The code uses `mqtt.CallbackAPIVersion`, which needs paho-mqtt 2.0.0 or later.

```python
import paho.mqtt.client as mqtt
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

BROKER_HOST = "192.168.1.50"
BROKER_PORT = 1883
TOPIC = "home/office/plug1/set"
KEEPALIVE = 60
PUBLISH_TIMEOUT = 5


class MqttPlugSkill(OVOSSkill):
    def initialize(self):
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                                  client_id="ovos-mqtt-plug-skill")
        # connect_async() does not block. The loop thread connects,
        # and retries until the broker answers.
        self.client.connect_async(BROKER_HOST, BROKER_PORT, keepalive=KEEPALIVE)
        self.client.loop_start()

    @intent_handler("turn_on_plug.intent")
    def handle_turn_on(self, message):
        self._publish("ON", "plug_turned_on", "plug_unreachable")

    @intent_handler("turn_off_plug.intent")
    def handle_turn_off(self, message):
        self._publish("OFF", "plug_turned_off", "plug_unreachable")

    def _publish(self, payload, ok_dialog, fail_dialog):
        try:
            if not self.client.is_connected():
                raise RuntimeError("not connected to the broker")
            info = self.client.publish(TOPIC, payload, qos=1)
            info.wait_for_publish(timeout=PUBLISH_TIMEOUT)
            if not info.is_published():
                raise TimeoutError("publish did not confirm in time")
        except (OSError, TimeoutError, ValueError, RuntimeError) as e:
            self.log.warning(f"MQTT publish failed: {e}")
            self.speak_dialog(fail_dialog)
            return
        self.speak_dialog(ok_dialog)

    def shutdown(self):
        self.client.disconnect()
        self.client.loop_stop()
```

### Moving parts

- `mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=...)` is the current, non-deprecated way to construct a client. Give each device a unique `client_id`, or the broker drops the duplicate session.
- `connect_async(host, port, keepalive=...)` stores the address and returns at once. The loop thread then connects, and tries again if the broker does not answer. The wait between attempts grows to a maximum of 120 seconds. Each attempt to open the connection stops after `client.connect_timeout` seconds (5 by default). `keepalive` is a different value: it sets the MQTT ping interval after the connection succeeds.
- `loop_start()` runs the client's network loop on a background thread. The loop connects, reconnects after a lost connection, and reads the broker acknowledgement. Without it, the client never connects, because `connect_async()` only stores the address. In `shutdown()`, call `disconnect()` first and then `loop_stop()`. `loop_stop()` waits for the thread to end. On an open connection, the thread does not end while a QoS 1 message has no acknowledgement.
- `publish(topic, payload, qos=...)` returns an `MQTTMessageInfo`. `wait_for_publish(timeout=...)` blocks until the broker acknowledges it, or the timeout elapses. `is_published()` tells whether the acknowledgement arrived, so a network drop mid-call is caught instead of silently swallowed.
- `publish()` raises `ValueError` for a bad topic or a payload that is too large. `wait_for_publish()` raises `RuntimeError` or `ValueError` when the client cannot send the message. Catch these errors and speak a dialog. This is the same safety pattern as [Calling an external API safely](recipe-safe-api-call.md). The payload must be a string, bytes, a bytearray, an int, a float or `None`. For other types, `publish()` raises `TypeError`, so convert a dict to a JSON string first.
- paho keeps a QoS 1 message that has no acknowledgement, and sends it again after a reconnect. The `is_connected()` check stops a command from going into this queue while the client is disconnected. If no acknowledgement arrives in time, the device can still switch after the skill says that the command failed.
- `disconnect()` closes the connection cleanly. Pair it with `loop_stop()` in `shutdown()` so the skill doesn't leave a background thread or an open socket behind when unloaded.
- By default, a skill declares that it needs the network and the internet. A stable `ovos-core` then waits for the internet before it loads this skill. A prerelease `ovos-core` waits only when `skills.use_deferred_loading` is `true`. For a broker on the local network, override `runtime_requirements` with `internet_before_load=False` and `requires_internet=False`. See [Runtime Requirements](skill-runtime-requirements.md).
- The broker address and the topic are constants in this recipe. To let the user change them, read them from [Skill Settings](skill-settings.md).
- If the hardware is attached to the OVOS device itself, a [PHAL plugin](phal.md) is the intended home for device control. A skill and broker like this one suits a device reachable over the network instead.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Calling an external API safely](recipe-safe-api-call.md) · [PHAL plugin](phal.md) · [Ambient bus-event behavior](recipe-ambient-bus-events.md)
