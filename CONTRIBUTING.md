# Contributing to the OVOS Technical Manual

This manual is an mkdocs-material site. It serves two very different readers at once — someone
who has never run a voice assistant before, and a senior developer integrating a plugin — so
style choices here favor **clarity and honesty over brevity**. This guide collects the
conventions the existing pages already follow, so new contributions read as part of the same
manual rather than a patchwork.

## Brand and terminology

- Write the project name as **OpenVoiceOS** in prose (one word, two capital letters). Do not use
  "Open Voice OS" in new writing.
- Leave brand spelling untouched inside quoted material — log output, JSON example values,
  external article titles — where it should read exactly as the source does.
- Use **OVOS** as the short form after the first mention on a page.
- Expand jargon and acronyms on first use on a page (e.g. "Speech-to-Text (STT)"), even if the
  term is explained elsewhere in the manual — readers rarely start at the top.

## Headings

- New headings are sentence case ("Configuring the microphone", not "Configuring The
  Microphone"). This is a style for **new content only** — do not mass-rename existing headings
  purely for casing, since that breaks every incoming anchor link.
- Headings describe what the reader will learn or do, not just a component name — prefer "Adding
  a fallback handler" over "Handlers".
- Headings must not embed links — a heading is plain text, never `## [Some Page](some-page.md)`.
  If the heading needs to reference another page, say so in the body text right below it instead.

## Admonitions

mkdocs-material admonitions layer detail without forcing every reader through it. Use them with a
consistent meaning, not interchangeably:

| Admonition | Use it for |
|---|---|
| `!!! abstract "In a nutshell"` | The page-opening summary — what this is and why the reader should care, in plain language. Expected on narrative pages (tutorials, concept pages, guides); optional on short reference/index pages where a one-line intro already does the job. |
| `!!! note` | The canonical choice for background, context, or an edge case the reader can skip if they already know it (e.g. a formal spec pointer, an exception to the main explanation). Prefer `note` over `info` for new content — `info` is a legacy alias from before this convention settled; don't introduce new `info` admonitions for context that's genuinely trivial, and feel free to fold an existing trivial `info` into `note` when you're already touching that section (no mass find-and-replace pass). |
| `!!! tip` | A shortcut, a recommended default, or a faster path than the one just described. |
| `!!! warning` | A breaking change, a risky or destructive config option, or a foot-gun — short of a security concern. |
| `!!! danger` | Data loss or a security-relevant risk (data exposure, RCE-adjacent, credentials). |
| `??? example` / `??? abstract` (collapsible) | Reference material that is useful but would otherwise push the main flow down the page — tables of exhaustive options, deep API listings. |

## Marking content the prerelease channel alone carries

The manual documents the rolling prerelease channel beside the stable one. Two kinds of content
belong to the prerelease channel alone, and each has one marker, so a stable-channel copy of the
manual is a script run and not a reading exercise.

A **block of prose** about something no published stable release carries takes this admonition,
title and all:

```markdown
!!! warning "Alpha channel only"
    What is prerelease-only here, and what a stable install has instead.
```

Write that exact title. A page that needs no wording of its own includes the shared snippet, which
renders the same admonition:

```markdown
--8<-- "snippets/alpha-only.md"
```

An **install command** that needs the prerelease channel carries the `--pre` flag, and the flag is
the marker: `pip install --pre ovos-example`. Say in the surrounding text why the flag is needed
when a reader would otherwise drop it.

An admonition about the *maturity* of a project or a feature is a different thing and keeps its own
wording: maturity is true on every channel. See the [Maturity Scale](docs/maturity.md).

`tools/alpha_only.py` reads both markers:

```bash
python3 tools/alpha_only.py check    # every alpha marker uses the canonical title
python3 tools/alpha_only.py census   # how many markers and --pre commands there are
python3 tools/alpha_only.py strip --dry-run   # what a stable-channel copy would lose
python3 tools/test_alpha_only.py     # the script's own tests
```

`check` fails on any other spelling of the title, the canonical title on another admonition type
included. A title that mentions alpha, a prerelease or an unreleased state and is not the marker
belongs in that script's `ALLOWED_TITLES`, with the reason.

`strip` fails, after writing its changes, when a page it edited still asks for the `--pre` flag in
its prose, and it names every such line.

A sentence that demands the flag, beside a command that no longer carries it, is worse than either
alone. Two ways out: write the sentence so it does not name the flag, or put it inside the
canonical admonition, which the strip removes whole.

## Syncing the main manual

[OpenVoiceOS/ovos-technical-manual](https://github.com/OpenVoiceOS/ovos-technical-manual) is the
manual for the stable channel. The `main-sync` branch of
[OpenVoiceOS/beta-technical-manual](https://github.com/OpenVoiceOS/beta-technical-manual) holds the
tree for it. The `Main Manual Sync Branch` workflow of that repository updates the branch after each
push to its `master` branch. `tools/build_main_sync.py` makes the tree. It is the tree of that
`master` branch, with these differences:

* `mkdocs.yml` has the site URL and the repository names of the main manual
* the text that sends a reader to `OpenVoiceOS/beta-technical-manual` names the main manual, from the
  `REPLACEMENTS` list in the tool
* each page name of the main manual redirects to a page of the tree

The prerelease markers stay in the tree, so a page says where it needs a prerelease.

`tools/main_manual_redirects.yaml` holds the redirects. A page under `unmapped:` in that file has no
redirect, so its address stops working on the main site.

Only a person opens, reviews and merges the pull request to the main manual. No workflow and no
agent does it. Run these commands in your clone of the main manual:

```bash
git remote add beta https://github.com/OpenVoiceOS/beta-technical-manual.git   # one time only
git fetch origin
git fetch beta main-sync
git push origin refs/remotes/beta/main-sync:refs/heads/main-sync
gh pr create --repo OpenVoiceOS/ovos-technical-manual --base master --head main-sync \
  --title "docs: sync from the beta manual" \
  --body "Sync of the manual from the main-sync branch of the beta manual."
```

Merge the pull request with a merge commit. A squash or a rebase removes the history that the two
manuals share, and then the next pull request has conflicts.

Do not commit to the `main-sync` branch. Make each correction in
`OpenVoiceOS/beta-technical-manual`, on `master`.

## Code fences

Every fenced code block **must** carry a language tag (` ```python `, ` ```bash `, ` ```json `,
` ```yaml `, ` ```qml `, or ` ```text ` for logs/diagrams/plain output that isn't a real
language). This drives syntax highlighting and tells the reader what kind of block they are
looking at before reading it. A bare ` ``` ` is only ever acceptable for the *closing* fence.

## Spelling, punctuation, and word choice

- Use American spelling in prose: *behavior*, *color*, *recognize*, *utilize*, *labeled*,
  *canceled*, *catalog*, *initialize*, *normalize* (not *behaviour*, *colour*, *recognise*,
  *utilise*, *labelled*, *cancelled*, *catalogue*, *initialise*, *normalise*). This does **not**
  apply inside quoted material, QML/CSS property names, class names, config keys, bus message
  types, or any other real identifier that is spelled the British way in the actual code (for
  example the `ovos.utterance.cancelled` bus message, or the `ColorScheme` KConfig group, which is
  already American and untouched either way) — copy those exactly as they appear in source.
- Use straight quotes (`'`/`"`), not curly/smart quotes (`'` `'` `"` `"`), in prose.
- Space an em dash on both sides — `word — word`, not `word—word`.
- Say "plugins", not "plug-ins".
- Say "wake word" (two words) in prose; keep it as written wherever it's a real identifier —
  the `wakeword` config keys and enum values, the `recognizer_loop:wakeword` bus message, package
  names like `ovos-ww-plugin-*` or `wakewordlab`, and class names, all stay exactly as they are in
  code.
- Say "messagebus" (one word, lowercase) in prose for the concept. `MessageBus` as a bare word is
  not a real class — the real classes are `MessageBusClient` and `MessageBusEventHandler`; use
  those (in code font) when referring to the class itself.

## Timeless writing

- No "recently", "new in `<version>`", "as of `<date>`", and no changelog narration. The manual
  describes the system as it stands, not its history of getting there.
- No PR numbers or PR links in prose. If something is unreleased or still in development, mark it
  **Upcoming** (the bold word, nothing else) instead of citing the tracking issue or PR.
- No first-person voice, and no meta-commentary about the documentation itself (no "this section
  will...", "as we discussed above" — just say the thing).
- Never attribute or blame a change to a person; the manual describes the system, not its authors.
- Don't add funding, sponsorship, or grant-program mentions to page content.
- Internal links are relative, page-to-page (`other-page.md`, `other-page.md#anchor`), matching
  the rest of the manual — not absolute site URLs.

## Citing something that must not shift under the link

Most links in this manual point at a `dev` branch on purpose, so the reader always sees the
current wording. If you need to **cite** an exact passage elsewhere — an issue, a commit, another
project's docs — link to that file at a specific commit hash instead of `dev`, so the quoted text
cannot change after the fact.

## Single-sourcing facts that appear on more than one page

If the same fact needs to appear on two or more pages (e.g. an exact config value, an ordered
list that must stay byte-identical everywhere it's shown), put it once in `docs/snippets/` and
transclude it with `pymdownx.snippets`' include syntax:

```markdown
--8<-- "snippets/your-fact.md"
```

Never hand-copy the same list into two pages — it will drift. Update the snippet, not the pages
that include it.

## Verify before you write

Every factual claim — class names, method signatures, config keys, bus message types, CLI
commands — should be checked against the installed package or the upstream repository before it
goes in the manual. If a claim can't be verified, soften it or leave it out; don't guess.

## Page templates

Two shapes cover almost everything in this manual:

- **Tutorial** (a reader following along step by step to build something) — see
  [`first-skill.md`](docs/first-skill.md) as the reference example: a nutshell box, then
  numbered steps in the order a reader actually performs them, ending in a working result and a
  "Where next" pointer.
- **Reference** (a reader looking something up) — nutshell box, then a formal-specification
  pointer if one exists, then the technical detail organized under headings a reader can jump to,
  tables for enumerable facts, and a "Related Pages" section at the end.

## Adding a new page

1. Open with the nutshell box: 2-4 plain-language sentences — what this is, why the reader should
   care — before any jargon. This is expected on narrative pages; short reference or index pages
   may skip it if a one-line intro already covers the same ground.
2. Progressively deepen from there; keep the technical depth, just layer it with admonitions
   instead of front-loading it.
3. Add the page to the nav in `mkdocs.yml` — every page must be reachable from navigation.
4. Run the site's pinned mkdocs build and confirm it introduces no new build warnings.
