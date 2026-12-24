# GGUF / Local LLM Agent Plugin (`ovos-gguf-plugin`)
<!-- agent-hint
covers: Local GGUF models as chat, summarizer, translation, language detection, dialog transformer and text embeddings plugins.
source: OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/chat.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/summarizer.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/translate.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/dialog_transformers.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/embeddings.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/prompts.py, OpenVoiceOS/ovos-gguf-plugin:pyproject.toml, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: agent-plugins.md
-->

!!! warning "Alpha channel only"
    `ovos-gguf-plugin` has no stable release on PyPI. Read [Release Channels](release-channels.md)
    before you mix channels.

!!! abstract "In a nutshell"
    This plugin runs an AI language model *entirely on your own device*. No accounts, and your text is not sent to a company's servers. With a model file on the device, it needs no internet. This is ideal when privacy or offline use matters. ("GGUF" is the file format these downloadable models come in.) It can chat, summarize, translate, detect languages, and more. See [AI Agents & Personas](personas.md) for the bigger picture and the [Glossary](glossary.md) for unfamiliar terms.

`ovos-gguf-plugin` runs local GGUF models through
[`llama-cpp-python`](https://github.com/abetlen/llama-cpp-python). It needs no API keys. With a
local `.gguf` file it needs no network, so it suits offline, air-gapped, or privacy-sensitive
deployments.

It provides a chat engine, a summarizer, translation and language-detection, a
text-embeddings plugin, and a dialog transformer.

Models load from a [Hugging Face Hub](https://huggingface.co) repository (downloaded on first
use) or from a local `.gguf` file path. Each engine loads its own `llama_cpp.Llama` instance.
You can share one `Llama` between engines by passing `gguf_engine=` in code.

Install: `pip install -U --pre ovos-gguf-plugin`

PyPI has `llama-cpp-python` as source code only, so the install compiles it. Install a C and C++
compiler first. On Debian or Raspberry Pi OS, run `sudo apt install build-essential`.

**GitHub**: [OpenVoiceOS/ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin)

---

## Plugins Overview

| Entry point | Plugin name | Class | Source |
|---|---|---|---|
| `opm.agents.chat` | `ovos-chat-gguf-plugin` | `GGUFChatEngine` | `ovos_gguf_plugin/chat.py` |
| `opm.agents.summarizer` | `ovos-summarizer-gguf-plugin` | `GGUFSummarizer` | `ovos_gguf_plugin/summarizer.py` |
| `opm.lang.translate` | `ovos-translate-gguf-plugin` | `GGUFTextTranslator` | `ovos_gguf_plugin/translate.py` |
| `opm.lang.detect` | `ovos-lang-detect-gguf-plugin` | `GGUFTextLangDetector` | `ovos_gguf_plugin/translate.py` |
| `opm.transformer.dialog` | `ovos-dialog-transformer-gguf-plugin` | `GGUFDialogTransformer` | `ovos_gguf_plugin/dialog_transformers.py` |
| `opm.embeddings.text` | `ovos-gguf-embeddings-plugin` | `GGUFEmbeddings` | `ovos_gguf_plugin/embeddings.py` |

!!! note "Scope"
    This plugin does **not** ship coref / reranker / extractive-QA / NLI / yes-no / memory
    engines, a chat-summarizer, or an utterance transformer. For reranking, install a
    reranker plugin such as `ovos-flashrank-reranker-plugin` (no OVOS org plugin implements
    `opm.agents.reranker`, see [Agent Plugins](agent-plugins.md)).

---

## Common Configuration Keys

Model loading happens in `GGUFChatEngine`, which the other engines delegate to, except `GGUFEmbeddings`: it loads its own model, and its `model` defaults to `"labse"`.

| Key | Type | Default | Description |
|---|---|---|---|
| `model` | `str` | required | Hugging Face repo id (`"owner/repo-name-GGUF"`) or absolute path to a `.gguf` file. |
| `remote_filename` | `str` | `*Q4_K_M.gguf` | Glob that selects the GGUF file in a Hub repo. It must match exactly one file, or the load fails. The match is case-sensitive on Linux and macOS. Ignored for a local-file `model`. |
| `n_gpu_layers` | `int` | `0` | Layers offloaded to GPU. `0` means CPU only. `-1` means all layers on GPU. |
| `chat_format` | `str` | `null` | `llama-cpp-python` chat template name (auto-detected if unset). |
| `max_tokens` | `int` | `null` | Maximum tokens in the completion. With `null`, the answer can use the rest of the context window. |
| `verbose` | `bool` | `true` | Pass-through to `llama_cpp.Llama`. |
| `system_prompt` | `str` | `null` | Default system prompt. |
| `allow_system_prompts` | `bool` | `false` | When `true`, caller system messages are merged with the configured prompt. When `false`, they are stripped. |
| `end_markers` | `list` or `str` | `END_MARKERS` in `chat.py` | Chat-template end markers that the streaming methods remove. `[]` stops the removal. `continue_chat` does not remove them. |
| `drop_incomplete_sentences` | `bool` | `true` | `stream_sentences` drops a last fragment with no end punctuation, unless it is the only text. |

!!! warning "The context window is 512 tokens"
    The chat engine does not set `n_ctx`, so `llama-cpp-python` uses its default of 512 tokens.
    The summarizer, translator, language detector, and dialog transformer use the chat engine,
    so the limit applies to them too. The system prompt, the history, and the answer share the
    512 tokens. A longer prompt fails with `Requested tokens (...) exceed context window of 512`.
    An answer that reaches the limit is cut. An `n_ctx` config key has no effect on these engines.

    For a larger window, load the model in Python and give it to the engine:

    ```python
    from llama_cpp import Llama
    from ovos_gguf_plugin.chat import GGUFChatEngine

    llama = Llama(model_path="/path/to/model.gguf", n_ctx=4096)
    engine = GGUFChatEngine(gguf_engine=llama)
    ```

A `model` value that is an existing file path is loaded with `Llama(model_path=...)`. Otherwise
it is treated as a Hub repo id and loaded with `Llama.from_pretrained(repo_id=..., filename=...)`.

!!! note "Translation and language detection override two defaults"
    `ovos-translate-gguf-plugin` and `ovos-lang-detect-gguf-plugin` set `n_gpu_layers` to
    `-1` (full GPU offload) instead of `0`. The translator also ships a working default
    `model`, `TheBloke/TowerInstruct-7B-v0.1-GGUF`, so `model` is not required there — only
    the language detector still requires it explicitly.

### Minimal configuration (Hub model)

```json
{
  "model": "microsoft/Phi-3-mini-4k-instruct-gguf",
  "remote_filename": "*q4.gguf",
  "n_gpu_layers": 0
}
```

!!! note "First run downloads the model"
    The first time a Hub `model` is used, `Llama.from_pretrained` downloads the matching GGUF
    file from Hugging Face and caches it locally. For the example
    above, the quantized file (`Phi-3-mini-4k-instruct-q4.gguf`) is about **2.2 GiB**. Expect
    anywhere from under a minute to several minutes, depending on your internet connection.
    Larger models (7B+) commonly run several GiB and take longer. The file downloads only once.

    Each time the engine loads a Hub repo id, `llama-cpp-python` asks Hugging Face for the file
    list of the repo. A Hub repo id therefore needs a network connection at each start. To run
    with no network, download the `.gguf` file and set `model` to its path (see
    [Local file configuration](#local-file-configuration)). The plugin then makes no network
    request, and inference runs on the device.

### Local file configuration

```json
{
  "model": "/home/user/models/llama-3.1-8b.gguf",
  "n_gpu_layers": 20
}
```

---

## Chat Engine (`opm.agents.chat`)

**Class:** `GGUFChatEngine` (`ovos_gguf_plugin/chat.py:GGUFChatEngine`)

**OPM plugin name:** `ovos-chat-gguf-plugin`

Multi-turn conversational LLM using a local GGUF model. Implements `continue_chat`,
`stream_tokens`, and `stream_sentences`.

It has the same `ChatEngine` interface as
`OpenAIChatEngine`, so a persona can use it for offline chat. It does not support tool calls
(`supports_tools` is `False`) and ignores the `tools` argument. For tool calls, use the
[OpenAI-compatible](openai-plugin.md) engine.

```json
{
  "ovos-chat-gguf-plugin": {
    "model": "microsoft/Phi-3-mini-4k-instruct-gguf",
    "remote_filename": "*q4.gguf",
    "n_gpu_layers": 0,
    "system_prompt": "You are a helpful assistant."
  }
}
```

### Offline persona example

Download the `.gguf` file first. Save the persona as `~/.config/ovos_persona/local-phi3.json`.
Add the [persona pipeline](persona-pipeline.md) to your pipeline configuration (see
[Pipeline placement](personas.md#pipeline-placement)).

!!! warning "Alpha channel only"
    The `handlers` key and the `ovos-chat-gguf-plugin` engine need the `ovos-persona`
    prerelease: `pip install -U --pre ovos-persona`. The stable `ovos-persona` reads only the
    `solvers` key.

```json
{
  "name": "Local Phi-3",
  "handlers": ["ovos-chat-gguf-plugin"],
  "ovos-chat-gguf-plugin": {
    "model": "/home/user/models/Phi-3-mini-4k-instruct-q4.gguf",
    "n_gpu_layers": 0,
    "system_prompt": "You are a concise, helpful voice assistant."
  }
}
```

Activate by voice: `"Chat with Local Phi-3"`.

---

## Summarizer (`opm.agents.summarizer`)

**Class:** `GGUFSummarizer` (`ovos_gguf_plugin/summarizer.py:GGUFSummarizer`)

**OPM plugin name:** `ovos-summarizer-gguf-plugin`

Condenses a document into a short summary using a local GGUF model. Delegates generation to a
`GGUFChatEngine`.

The system prompt and user prompt default to the plugin's localized
`.prompt` files. Override with `system_prompt` and `prompt_template` (a template with a
`{content}` placeholder).

The plugin ships `en-us` prompt files only, so every other language uses the English prompts.
This applies to all the engines that use prompts. To change a system prompt, set `system_prompt`.
To translate the prompts, add `locale/<lang>/` files to the package (see the
[localization guide](https://github.com/OpenVoiceOS/ovos-gguf-plugin/blob/dev/docs/localization.md)).

| Key | Type | Default | Description |
|---|---|---|---|
| `system_prompt` | `str` | localized `summarize_system` prompt | Instruction for the summarisation model. |
| `prompt_template` | `str` | localized `summarize_user` prompt | Template with a `{content}` placeholder. |

```json
{
  "ovos-summarizer-gguf-plugin": {
    "model": "/path/to/model.gguf",
    "max_tokens": 256
  }
}
```

---

## Translation & Language Detection (`opm.lang.translate`, `opm.lang.detect`)

**Classes:** `GGUFTextTranslator` / `GGUFTextLangDetector` (`ovos_gguf_plugin/translate.py`)

**OPM plugin names:** `ovos-translate-gguf-plugin` / `ovos-lang-detect-gguf-plugin`

Translate text between languages or detect a text's language using a local GGUF model. See
[Translation Plugins](translation-plugins.md) for how OVOS uses these two plugin types.

```json
{
  "language": {
    "translation_module": "ovos-translate-gguf-plugin",
    "detection_module": "ovos-lang-detect-gguf-plugin",
    "ovos-translate-gguf-plugin": {
      "model": "/path/to/model.gguf"
    },
    "ovos-lang-detect-gguf-plugin": {
      "model": "/path/to/model.gguf"
    }
  }
}
```

---

## Dialog Transformer (`opm.transformer.dialog`)

**Class:** `GGUFDialogTransformer` (`ovos_gguf_plugin/dialog_transformers.py:GGUFDialogTransformer`)

**OPM plugin name:** `ovos-dialog-transformer-gguf-plugin`

Runs after skill response generation, before [TTS](tts-plugins.md) synthesis. Rewrites skill
responses with a local GGUF model. It only runs when a `rewrite_prompt` is configured (via
config or `context["prompt"]`). Otherwise it falls back to the original dialog.

The system prompt defaults to the localized `dialog_transform_system` prompt. See
[Dialog Transformers](dialog-transformers.md) for this plugin type.

Priority: `10`. The plugin ignores a `priority` config key. See
[Stacking Transformers](llm-transformers.md#stacking-transformers).

!!! warning "Alpha channel only"
    To set the order of the transformers, use the `order` list under `dialog_transformers`. A
    transformer that is not in the list does not run.

    The `order` list needs the `ovos-audio` prerelease: `pip install -U --pre ovos-audio`. The
    stable `ovos-audio` ignores `order` and runs the higher `priority` first.

```json
{
  "dialog_transformers": {
    "ovos-dialog-transformer-gguf-plugin": {
      "model": "/path/to/model.gguf",
      "rewrite_prompt": "Rewrite in a warm, friendly tone. Remove markdown.",
      "n_gpu_layers": 20
    }
  }
}
```

---

## Text Embeddings (`opm.embeddings.text`)

**Class:** `GGUFEmbeddings` (`ovos_gguf_plugin/embeddings.py:GGUFEmbeddings`)

**OPM plugin name:** `ovos-gguf-embeddings-plugin`

Returns the embedding vector of a text (`get_embeddings`). It does not use `GGUFChatEngine`.

| Key | Default | Description |
|---|---|---|
| `model` | `labse` | A friendly name from [`GGUFEmbeddings.DEFAULT_MODELS`](https://github.com/OpenVoiceOS/ovos-gguf-plugin/blob/dev/ovos_gguf_plugin/embeddings.py), a Hub repo id, or a local `.gguf` path. |
| `remote_filename` | `*Q4_K_M.gguf` | Used only with a Hub repo id. |
| `n_gpu_layers` | `0` | Layers offloaded to GPU. |
| `verbose` | `false` | `llama.cpp` log output. |

Every key other than `model` and `remote_filename` goes to `llama_cpp.Llama` (for example
`n_ctx`). A friendly name and a Hub repo id load from Hugging Face, so they need a network
connection at each start.

If the model does not load, the plugin logs the error and `get_embeddings` raises
`RuntimeError`. A Hugging Face rate limit (HTTP 429) is different: the plugin raises that error
while it loads. A `Llama` that you give as `gguf_engine=` must be made with `embedding=True`.

The [local RAG memory plugin](persona-memory.md) uses this plugin by default.

---

## Model Selection Guide

| Use case | Recommended model size | Example |
|---|---|---|
| Real-time voice (low latency) | 1B to 4B parameters | `Phi-3-mini` (3.8B) Q4_K_M |
| General purpose | 7B to 8B parameters | `Llama-3.1-8B` Q4_K_M |
| Memory-constrained devices | 1B to 1.5B parameters | `Qwen2.5-1.5B` Q4_K_M |

Quantization level guide:

- `Q4_K_M`: good balance of quality and speed (recommended default)


- `Q8_0`: higher quality, roughly 2x the memory of Q4


- `Q2_K`: smallest/fastest, lowest quality

---

## GPU Acceleration

Set `n_gpu_layers` to offload transformer layers to a CUDA or Metal GPU:

```json
{
  "model": "/path/to/llama-3.1-8b.gguf",
  "n_gpu_layers": -1
}
```

`-1` offloads all layers (full GPU inference). Values > 0 offload that many layers (partial
offload for limited VRAM). `0` = CPU only.

`llama-cpp-python` must be compiled with support for the GPU. On macOS the build enables Metal
by default. For an NVIDIA GPU, compile it again with CUDA:

```bash
CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python --force-reinstall --no-cache-dir
```

`--no-cache-dir` makes `pip` compile the package again. Without it, `pip` can reuse the build
from the plugin install, which has no CUDA support.

---

*Source code: [OpenVoiceOS/ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin).*

---
**Read next:** [LLM Transformers](llm-transformers.md)
**Related:** [OpenAI-compatible](openai-plugin.md) · [Agent Engine Types](agent-plugins.md) · [Personas & PersonaService](personas.md)
