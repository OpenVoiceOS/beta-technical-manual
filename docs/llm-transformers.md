# Generative AI [Transformer](transformer-plugins.md) Plugins

!!! abstract "In a nutshell"
    These plugins let an AI language model tweak things as the assistant works. They act like an
    editor sitting in the middle of the conversation. They can step in twice: once to clean up or
    rephrase what you just said before the assistant tries to understand it, and once to polish
    the assistant's reply before it's spoken aloud. You can stack several of them and set the
    order they run in. To learn more, see [Transformer Plugins](transformer-plugins.md) and the
    [Glossary](glossary.md).

**Transformer plugins** intercept the OVOS processing pipeline at two points: before intent
matching (utterance transformers) and before [TTS](tts-plugins.md) synthesis (dialog
transformers). They operate independently of the persona system but can use the same LLM
backends.

- **[Utterance](life-of-an-utterance.md) transformers** (`opm.transformer.text`): run after [STT](stt-plugins.md), before NLP.


- **Dialog transformers** (`opm.transformer.dialog`): run after skill response generation, before TTS.

LLM-backed implementations are provided by `ovos-openai-plugin` / `ovos-gguf-plugin`
(dialog transformers).

!!! warning "Alpha channel only"
    This page describes the prerelease of both plugins:

    ```bash
    pip install --pre ovos-openai-plugin ovos-gguf-plugin
    ```

    The stable `ovos-openai-plugin` has the same transformer in the module
    `ovos_solver_openai_persona`. It ignores the `model` key and always requests `gpt-4o-mini`,
    and it does not load without a `key`. `ovos-gguf-plugin` has no stable release.

Multiple transformers of each type can be stacked. Each plugin sets its own `priority`
(lower runs first, OVOS-TRANSFORM-1 §4), and an `"order"` list of plugin names in the config
section overrides it.

---

## Utterance Transformers

Utterance transformers normalize or validate ASR output before it reaches the intent pipeline.
They receive a list of candidate utterances and return a (possibly modified) list plus a context
dict.

A typical utterance transformer normalises informal or noisy speech to standard form, or
classifies ASR output as valid or invalid *before* it reaches intent matching so that garbled
speech like `"Potato stop green light now yes."` is discarded. Its place in the chain follows
the same priority and `"order"` rules.

---

## Dialog Transformers

Dialog transformers receive the final response string from the skill and return a rewritten
version. Only invoked when a `rewrite_prompt` is configured (via config or per-call context).
Falls back to the original dialog on API error.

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

Multiple transformers of the same type can be active at once. Each configured entry under
`dialog_transformers` runs in turn, in the `"order"` list when one is set, else **lower
`priority` first**. Both LLM plugins have the fixed priority 10 and ignore a `priority`
config key, so set the order with the list. Each one's output feeds into
the next. For example, you can run a cheap local pass to strip markdown and jargon, then let an
expensive cloud model add personality on top:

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
ASR output), with lower priority also running first.

---

!!! note "Where this code actually lives"
    `ovos-plugin-manager` defines the `opm.transformer.text` / `opm.transformer.dialog`
    entry-point groups. `ovos-core` runs the utterance transformers and `ovos-audio` runs the
    dialog transformers. Neither implements a transformer itself. The LLM-backed implementations documented here live in their own plugin
    repos: [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) and
    [`ovos-gguf-plugin`](https://github.com/OpenVoiceOS/ovos-gguf-plugin).

*Source code: [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) (transformer contract) ·
[OpenVoiceOS/ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin) ·
[OpenVoiceOS/ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin) (implementations).*

---
**Read next:** [Transformers Overview (Pipeline)](transformer-plugins.md)
**Related:** [OpenAI-compatible](openai-plugin.md) · [GGUF / Local LLM](gguf-plugin.md) · [Agent Engine Types](agent-plugins.md)
