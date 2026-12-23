# Contribute Translations with OVOS Localize

!!! abstract "In a nutshell"
    OVOS only speaks the languages that volunteers have translated it into. You can be one of them without writing any code. OVOS Localize is a website where you translate the short phrases the assistant says and listens for, right in your browser. If you can use a translation app, you can help OVOS understand and speak your language. See the [Glossary](glossary.md) for unfamiliar terms.

Want OVOS to speak your language? You don't need to be a programmer to help. **OVOS
Localize** is a web app where you translate the phrases OVOS says and understands,
right in your browser. It needs no code, no setup, and no command line.

!!! info "GitLocalize"
    OVOS does not use the third-party service *GitLocalize*. Translations happen on
    **[OVOS Localize](https://openvoiceos.github.io/ovos-localize/)**,
    a purpose-built tool that understands OVOS resource files (intents, dialogs,
    vocabularies) and shows you the actual skill code each phrase belongs to. If you
    have GitLocalize bookmarks, switch to the link above.

> **Live site:** **[openvoiceos.github.io/ovos-localize](https://openvoiceos.github.io/ovos-localize/)**

---

## What you'll be translating

OVOS skills keep their language in small text files. You'll mostly meet three kinds:

| File | Holds | Plain English |
|---|---|---|
| **dialogs** (`.dialog`) | sentences **OVOS speaks** | "The weather today is {temperature} degrees." |
| **intents** (`.intent`) | sentences **the user says** | "what is the weather like" |
| **vocab** (`.voc`) | keywords / fragments | "weather", "forecast" |

You translate the *meaning*, not word-for-word. The tool shows which skill each
phrase comes from and, when it knows it, the code that uses the phrase.

---

## Step 1 — Open the site and pick a language

1. Go to **[openvoiceos.github.io/ovos-localize](https://openvoiceos.github.io/ovos-localize/)**.
2. Press **Set languages** in the header to choose the language you want to translate into,
   then pick the **skill** you want to work on. The dashboard shows how complete each language
   is, so you can see where help is needed most.

!!! tip "Don't see your language?"
    Languages are added on request. Ask in the
    [OVOS Matrix chat](https://matrix.to/#/#OpenVoiceOS:matrix.org) or
    [open an issue on ovos-localize](https://github.com/OpenVoiceOS/ovos-localize/issues) and
    we'll enable it.

!!! tip "Lines starting with `#` are comments"
    Some files open with one or more `#` lines. The skill's resource loader strips them
    before the phrases reach the matcher, so they are notes about the file rather than
    phrases to translate. Translate the lines below them and leave the notes alone.

## Step 2 — Translate

The editor has two columns:

- **Left**: the original English phrases.
- **Right**: where you type your translation, with a live preview below it so you can see how
  it expands.

When OVOS Localize knows the Python function that uses the file, a **Code** button above the
editor shows that function, so you understand *when* OVOS says or expects the phrase.

When the editor shows an **Auto-translate** button, you can use it to get a
machine-translation starting point, then fix it up. This is much faster than starting from a blank box.

You submit one file at a time. When you're happy with a file, you file it for
translation and OVOS Localize opens a pre-filled GitHub issue for that single file. A bot
turns it into a pull request.

## Step 3 — Submit

When you're happy with a file, click **Submit**. OVOS Localize opens a pre-filled GitHub issue
in a new tab. Create that issue, and a bot turns it into a pull request on GitHub. A native speaker or maintainer reviews
it, and once merged your translation ships in the next skill release. You'll need a free
**GitHub account** to submit, but you never have to touch git or write code.

---

## The syntax rules (important)

OVOS phrases use a few special markers. Keep these intact or the skill can break.

### Variables — `{curly braces}`

Variables are placeholders that get filled in at runtime (a name, a number, a city).

- Original: `My name is {name}`
- Spanish: `Mi nombre es {name}`

**Rules:**

- **Never translate** the text inside `{ }`. Copy it exactly.
- You may **move** a variable to fit your language's grammar.
- Don't invent new variables, and don't let two variables touch. Keep at least one
  real word between them.

### Alternatives & optional words — `(a|b|c)`

The `(option1|option2)` syntax offers interchangeable choices; an empty option makes a
word optional.

- Alternatives: `I love (cats|dogs|birds)` → `Amo (gatos|perros|pájaros)`
- Optional word: `I (really|) love it` → `(Realmente|) me encanta`

### Variants (repeated phrasings)

Most files hold several lines that say the same thing in different ways, so OVOS can
recognize (or speak) varied phrasings. Each line is a **variant**. (A *slot* is something
else: a `{variable}` placeholder inside a line.)

- Translate **at least one** variant per file.
- If a line doesn't make sense in your language, leave it out. Your file can have fewer lines
  than the English one. Don't write a mark such as `[UNUSED]`: no tool removes it, and OVOS
  reads it as a line of your translation.
- Need more room for natural variations? Add a new line and write another translation.

---

## Tips for good translations

- **Meaning over literalness**: convey what's meant, not a word-for-word swap.
- **Be consistent**: use the same term for the same concept throughout.
- **Use the code context** (the **Code** button) when a phrase is ambiguous.
- **Sound natural**: these are things a person says out loud to a voice assistant.
- **Watch for a "hollow" line**: a line with a double space in it, or one that ends on a bare
  article or preposition, is a sign a word got dropped in translation. A line like that can be
  a phrase that nobody says, so re-read it and put the missing word back.

---

## Where this fits in OVOS

OVOS Localize is the entry point for translators. Internally it reads the same locale
files described in **[Customizing Language Resources](lang-customization.md)** and
feeds the broader **[Language Support](lang-support.md)** effort. Developers who want to
validate locale files in CI can use its `ovos-localize-cli` tool; translators never need it.

For the technical side of multilingual support, language selection, parsers, and
translation plugins, see the **[Language Support overview](lang-support.md)**.

---

## Need help?

- **Matrix chat:** [#OpenVoiceOS:matrix.org](https://matrix.to/#/#OpenVoiceOS:matrix.org)
- **Issues:** [ovos-localize on GitHub](https://github.com/OpenVoiceOS/ovos-localize/issues)

Every translation makes OVOS usable for more people around the world.

---
**Read next:** [Translation Plugins](translation-plugins.md)
**Related:** [Bidirectional Translation](bidirectional-translation.md) · [Customizing Language Resources](lang-customization.md) · [Contributing](contributing.md)

!!! note "Making your own skill translatable"
    This tutorial is for *translators*. If you are a skill **author** adding languages to your
    own skill, the workflow is different: ship a `locale/<lang>/` folder per language
    ([Customizing Language Resources](lang-customization.md) covers the file formats),
    describe per-locale metadata in [`skill.json`](skill-json.md#language-support), and
    lint the result in CI with
    [`spec-lint.yml`](gh-automations-repo-skill-checks.md#spec-lintyml).
