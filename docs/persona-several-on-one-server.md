# Run Several Personas on One Server

<!-- agent-hint
covers: several persona files behind one ovos-persona-server
source: OpenVoiceOS/ovos-persona-server:ovos_persona_server/__main__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__init__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/persona.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/chat.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/ollama.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/config.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/memory.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/persona-several-on-one-server.md
see: persona-server.md
-->

--8<-- "snippets/alpha-only.md"

This page serves several [personas](personas.md) from one [`ovos-persona-server`](https://github.com/OpenVoiceOS/ovos-persona-server) process. You want to reach your personas over HTTP, from apps that speak the OpenAI or Ollama API. Of these two APIs, only the OpenAI API can keep a separate memory for each user, because only an OpenAI request has a `user` field.

## What the setup includes

- The `model` field of each request selects the persona.
- With `CHAT_MEMORY=transparent`, the `user` field selects the memory of one person.
- Each persona keeps its own memory, so a user has a separate history with each persona.
- The default memory comes from [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona). It is in RAM, so a server restart erases it.
- For each user and persona, the default memory holds 5 messages. A request gets the last 2 complete exchanges.
- To keep more, add `"ovos-agents-short-term-memory-plugin": {"max_history": 20}` to each persona file. These 20 messages are 10 exchanges.
- To keep facts after a restart, see [Make a persona remember](persona-remember.md).
- An OpenAI app uses the base URL `http://<server>:8337/openai/v1`. An Ollama app uses the host `http://<server>:8337/ollama`.
- An Ollama request has no `user` field. With `CHAT_MEMORY=transparent`, all Ollama users of one persona share one history. OpenAI requests without a `user` value use the same history.
- Keep `CHAT_MEMORY` off when more than one person uses an Ollama app.

## Steps

--8<-- "snippets/community-servers.md"

1. Install the server and the [OpenAI-compatible plugin](openai-plugin.md), [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin):

    ```bash
    pip install -U --pre ovos-persona-server ovos-openai-plugin
    ```

2. Save two personas, `~/personas/ada.json` and `~/personas/bo.json`. This is `ada.json`:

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

3. Start the server. It loads every `*.json` file in the directory:

    ```bash
    CHAT_MEMORY=transparent ovos-persona-server --personas-dir ~/personas
    ```

    The server has no authentication and listens on all network interfaces. To accept requests from the same machine only, add `--host 127.0.0.1`.

4. List the personas:

    ```bash
    curl -s localhost:8337/openai/v1/models | python3 -c 'import sys,json; print([m["id"] for m in json.load(sys.stdin)["data"]])'
    ```

5. Send requests to both personas for one user:

    ```bash
    ask() {
      curl -s localhost:8337/openai/v1/chat/completions \
        -H 'content-type: application/json' \
        -d "{\"model\":\"$1\",\"user\":\"$2\",\"messages\":[{\"role\":\"user\",\"content\":\"$3\"}]}" |
        python3 -c 'import sys,json; print(json.load(sys.stdin)["choices"][0]["message"]["content"])'
    }
    ask ada alice "What is your name? Answer with your name only."
    ask bo alice "What is your name? Answer with your name only."
    ask ada alice "Remember this: my cat is called Pixel. Reply only with OK."
    ask ada alice "What is my cat called? Answer with the name only."
    ask bo alice "What is my cat called? If you do not know, say UNKNOWN."
    ```

Output of a run:

```text
['ada', 'bo']
Ada.
Bo.
OK.
Pixel.
UNKNOWN.
```

`bo` does not see what Alice told `ada`. An unknown `model` value gets HTTP 404 with the list of available personas.

The server trusts the `user` value and does not check it, so this setup fits trusted clients only. On a server that untrusted clients share, keep `CHAT_MEMORY` off. See [Memory, RAG & embeddings](persona-server.md#memory-rag-embeddings).

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| The server does not start | Two persona files have the same name | Give each persona a unique `name` |
| All users share one history | The client sends no `user` field | Send a different `user` value for each person |
| Users of an Ollama app see the facts of other users | The Ollama API has no `user` field, so all its requests use one session | Use the OpenAI API with a different `user` value for each person, or start the server without `CHAT_MEMORY` |
| The server forgets between requests | `CHAT_MEMORY` is not `transparent` | Start the server with `CHAT_MEMORY=transparent` |

## Related pages

- [Personas and Memory](personas-and-memory.md)
- [Persona Server](persona-server.md)
- [Give each person their own memory](persona-family-memory.md)
- [Personas and PersonaService](personas.md)
- [OpenAI-compatible plugin](openai-plugin.md)
- [Persona Memory Plugins](persona-memory.md)
