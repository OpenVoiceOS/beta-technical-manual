# Generative AI [Transformer](transformer-plugins.md) Plugins
<!-- agent-hint
covers: LLM-backed utterance and dialog transformers, their configuration and chain order
source: OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/dialog_transformers.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/api.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/dialog_transformers.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/chat.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-transcription-validator-plugin:ovos_transcription_validator/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: transformer-plugins.md
-->

!!! abstract "In a nutshell"
    These plugins let an AI language model tweak things as the assistant works. They act like an
    editor sitting in the middle of the conversation. They can step in twice: once to clean up or
    rephrase what you just said before the assistant tries to understand it, and once to polish
    the assistant's reply before it's spoken aloud. You can stack several of them and set the
    order they run in. To learn more, see [Transformer Plugins](transformer-plugins.md) and the
    [Glossary](glossary.md).

OVOS runs [**transformer plugins**](transformer-plugins.md) at several points of the processing
pipeline. This page covers two of them: before intent matching (utterance transformers) and
before [TTS](tts-plugins.md) synthesis (dialog transformers). They operate independently of the
persona system but can use the same LLM backends.

- **[Utterance transformers](utterance-transformers.md)** (`opm.transformer.text`): run after [STT](stt-plugins.md), before NLP.


- **[Dialog transformers](dialog-transformers.md)** (`opm.transformer.dialog`): run after skill response generation, before TTS.

LLM-backed dialog transformers come from
[`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) and
[`ovos-gguf-plugin`](https://github.com/OpenVoiceOS/ovos-gguf-plugin). An LLM-backed utterance
transformer comes from
[`ovos-transcription-validator-plugin`](https://github.com/OpenVoiceOS/ovos-transcription-validator-plugin).

!!! warning "Alpha channel only"
    This page describes the prerelease of the two dialog transformer plugins:

    ```bash
    pip install -U --pre ovos-openai-plugin ovos-gguf-plugin
    ```

    The stable `ovos-openai-plugin` has the same transformer in the module
    `ovos_solver_openai_persona`. It ignores the `model` and `max_tokens` keys. It always
    requests `gpt-4o-mini` with a limit of 100 tokens. It does not load without a `key`.
    `ovos-gguf-plugin` has no stable release.

    The `"order"` list and the rule that a lower `priority` runs first need the prerelease of
    `ovos-core` and `ovos-audio`:

    ```bash
    pip install -U --pre ovos-core ovos-audio
    ```

    The stable releases of these two services ignore `"order"` and run the higher `priority`
    first.

    The `/openai/v1` URL on this page needs the prerelease of `ovos-persona-server`:

    ```bash
    pip install -U --pre ovos-persona-server
    ```

    The stable `ovos-persona-server` has its chat route at `/v1`.

Multiple transformers of each type can be stacked. Each plugin sets its own `priority`
for the run order. The box above gives the order of each release. With the prerelease services, an
`"order"` list of plugin names in the config section overrides it.

---

## Utterance Transformers

Utterance transformers normalize or validate ASR output before it reaches the intent pipeline.
They receive a list of candidate utterances and return a (possibly modified) list plus a context
dict.

A typical utterance transformer normalizes informal or noisy speech to standard form, or
classifies ASR output as valid or invalid *before* it reaches intent matching so that garbled
speech like `"Potato stop green light now yes."` is discarded. Its place in the chain follows
the same priority and `"order"` rules.

[`ovos-transcription-validator-plugin`](utterance-transformers.md#ovos-transcription-validator-plugin)
is an LLM-backed utterance transformer. It asks an OpenAI-compatible model if the transcription
is valid. When the answer is not `True`, it cancels the utterance. When the request fails, the
utterance passes.

By default, the plugin sends each transcription to the public server
`https://llama.smartgic.io/v1`. The entry `ovos-transcription-validator-plugin` under
`utterance_transformers` loads the plugin. The plugin reads `api_url`, `api_key` and `model`
from a second entry, `ovos-transcription-validator`.

---

## Dialog Transformers

Dialog transformers receive the final response string from the skill and return a rewritten
version.

`ovos-audio` sends a reply through the chain only when the `speak` Message carries a skill id
(`data.meta.skill` or `context.skill_id`). It skips the skills listed in
`dialog_transformers.blacklisted_skills`. The default list holds
`skill-ovos-icanhazdadjokes.openvoiceos`. The dad-joke skill registers as
`ovos-skill-icanhazdadjokes.openvoiceos`, so to keep jokes verbatim, set the list yourself:

```json
{
  "dialog_transformers": {
    "blacklisted_skills": ["ovos-skill-icanhazdadjokes.openvoiceos"]
  }
}
```

The OpenAI and GGUF transformers below rewrite a reply only when they have a prompt. The prompt
is the `prompt` key of the `speak` Message context, or else `rewrite_prompt` from the config.
Without a prompt, they return the dialog unchanged. If the model call raises an error, the
original dialog is spoken.

### OpenAI Dialog Transformer

`OpenAIDialogTransformer` — `ovos_openai_plugin/dialog_transformers.py:OpenAIDialogTransformer`

Entry point: `opm.transformer.dialog` (`ovos-dialog-transformer-openai-plugin`)

Works with any OpenAI-compatible endpoint: OpenAI, Ollama, llama.cpp, or
`ovos-persona-server`:

```json
{
  "dialog_transformers": {
    "ovos-dialog-transformer-openai-plugin": {
      "api_url": "https://api.openai.com/v1",
      "key": "sk-...",
      "model": "gpt-4o-mini",
      "rewrite_prompt": "rewrite the text as if you were explaining it to a 5-year-old"
    }
  }
}

```

| Key | Default | Meaning |
|---|---|---|
| `api_url` | `https://api.openai.com/v1` | Base URL. The plugin appends `/chat/completions`. For Ollama, use `http://localhost:11434/v1`. For [`ovos-persona-server`](persona-server.md), use `http://localhost:8337/openai/v1`. |
| `key` | empty | API key. A local server that needs no key works without it. |
| `model` | `gpt-4o-mini` | Model name sent to the server. |
| `system_prompt` | `Your task is to rewrite text as if it was spoken by a different character` | System message for the rewrite. |
| `max_tokens` | `300` | Maximum number of tokens in the reply. A longer rewrite is cut. |

See [OpenAI-compatible plugins](openai-plugin.md#dialog-transformer-opmtransformerdialog).

### GGUF Dialog Transformer

`GGUFDialogTransformer` — `ovos_gguf_plugin/dialog_transformers.py:GGUFDialogTransformer`

Fully offline alternative using a local GGUF model:

```json
{
  "dialog_transformers": {
    "ovos-dialog-transformer-gguf-plugin": {
      "model": "/path/to/model.gguf",
      "rewrite_prompt": "Rewrite in a warm, friendly tone.",
      "n_gpu_layers": 20
    }
  }
}

```

`model` is required. It is the path of a local GGUF file, or a Hugging Face repository id. For a
repository id, the plugin downloads the file that matches `remote_filename` (default
`*Q4_K_M.gguf`). Use a local file for a setup without a network. `n_gpu_layers` defaults to `0`,
and `system_prompt` replaces the built-in rewrite instruction. The model input and the rewrite
share a context window of 512 tokens. See
[GGUF / Local LLM](gguf-plugin.md#dialog-transformer-opmtransformerdialog).

---

## Rewrite Prompt Examples

The `rewrite_prompt` value is the most important lever. Examples across all transformer
implementations:

| Prompt | Effect |
|---|---|
| `"Rewrite so it sounds natural when spoken aloud. Remove markdown."` | TTS-safe output |
| `"Rewrite as if explaining to a 5-year-old."` | Simpler vocabulary |
| `"Rewrite in the style of a grumpy old pirate."` | Character voice |
| `"Make it sound enthusiastic and upbeat."` | Tone adjustment |
| `"Remove all technical jargon."` | Plain language |
| `"Explain it like you're a Shakespearean actor."` | Archaic dramatic style |

---

## Stacking Transformers

Multiple transformers of the same type can be active at once. A plugin loads when its name is a
key under `dialog_transformers` or is in the `"order"` list. An entry with `"active": false`
does not load.

Without an `"order"` list, all loaded plugins run in `priority` order. The direction depends on the
`ovos-core` and `ovos-audio` releases, see the warning at the start of this page. With an `"order"`
list, only the plugins in the list run, in list order. A loaded plugin that is not in the list
does not run.

Both LLM dialog plugins have the fixed priority 10 and ignore a `priority` config key, so set
the order with the list. Each one's output feeds into the next. For example, you can run a
cheap local pass to strip markdown and jargon, then let an expensive cloud model add
personality on top:

```json
{
  "dialog_transformers": {
    "order": ["ovos-dialog-transformer-gguf-plugin", "ovos-dialog-transformer-openai-plugin"],
    "ovos-dialog-transformer-gguf-plugin": {
      "model": "/path/to/model.gguf",
      "rewrite_prompt": "Remove all markdown and technical jargon; keep it plain and short.",
      "n_gpu_layers": 20
    },
    "ovos-dialog-transformer-openai-plugin": {
      "api_url": "https://api.openai.com/v1",
      "key": "sk-...",
      "model": "gpt-4o-mini",
      "rewrite_prompt": "Rewrite in the style of a grumpy old pirate."
    }
  }
}

```

With this configuration, a skill's dialog is rewritten twice before TTS: first the GGUF
transformer runs locally to clean the raw text, then its output is passed to
the OpenAI transformer to apply the character voice. If either call fails, the transformer
service passes its input through unchanged, so the chain degrades gracefully.

Utterance transformers work the same way but run before intent matching (cleaning or validating
ASR output).

---

!!! note "Where this code actually lives"
    `ovos-plugin-manager` defines the `opm.transformer.text` / `opm.transformer.dialog`
    entry-point groups. `ovos-core` runs the utterance transformers and `ovos-audio` runs the
    dialog transformers. Neither implements a transformer itself. The LLM-backed implementations documented here live in their own plugin
    repos: [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin),
    [`ovos-gguf-plugin`](https://github.com/OpenVoiceOS/ovos-gguf-plugin) and
    [`ovos-transcription-validator-plugin`](https://github.com/OpenVoiceOS/ovos-transcription-validator-plugin).

*Source code: [OpenVoiceOS/ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) (transformer contract) ·
[OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) and
[OpenVoiceOS/ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) (runners) ·
[OpenVoiceOS/ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin),
[OpenVoiceOS/ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin) and
[OpenVoiceOS/ovos-transcription-validator-plugin](https://github.com/OpenVoiceOS/ovos-transcription-validator-plugin) (implementations).*

---
**Read next:** [Transformers Overview (Pipeline)](transformer-plugins.md)
**Related:** [OpenAI-compatible](openai-plugin.md) · [GGUF / Local LLM](gguf-plugin.md) · [Agent Engine Types](agent-plugins.md) · [Utterance Transformers](utterance-transformers.md) · [Dialog Transformers](dialog-transformers.md) · [Persona Server](persona-server.md)
