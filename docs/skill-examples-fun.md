# Fun & Trivia Skills

<!-- agent-hint
covers: Example utterances, installer availability, settings and install lines of the fun, trivia and knowledge skills.
source: OpenVoiceOS/ovos-skill-icanhazdadjokes:__init__.py, OpenVoiceOS/ovos-skill-days-in-history:__init__.py, OpenVoiceOS/ovos-skill-number-facts:__init__.py, OpenVoiceOS/ovos-skill-moviemaster:__init__.py, OpenVoiceOS/ovos-skill-wolfie:ovos_skill_wolfie/__init__.py, OpenVoiceOS/ovos-skill-personal:__init__.py, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/virtualenv/skills-requirements.txt.j2, OpenVoiceOS/ovos-docker:compose/docker-compose.skills.yml, OpenVoiceOS/ovos-docker:compose/docker-compose.skills-extra.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-examples.md
-->

!!! abstract "In a nutshell"
    These skills cover jokes, quotes, trivia, general-knowledge lookups, and word games.

The [availability legend](skill-examples.md) defines the labels **Installer default**, **Installer optional** and **Manual install only**.
The labels refer to [`ovos-installer`](ovos-installer.md).
The [Maturity Scale](maturity.md) defines the **Maturity** ratings.

## Fun & Trivia

### Dad Jokes

**Installer optional** (`extra-skills` feature)

Brighten your day with dad humor. Laughter is not guaranteed, but eye rolls are likely.

**Usage examples:**

- Can you tell jokes?
- Make me laugh.
- Do you know any Chuck Norris jokes?
- Tell me a programmer joke.
- Say a joke.

- Tell me a joke.
- Do you know any jokes?

You can ask for a category: dad, Chuck Norris or programmer.
For a subject such as dentists, the skill says that it found no joke.
With no category, the type of joke depends on the language.

!!! warning "Alpha channel only"
    From version 0.4.1a3, a request for a pun also gets a joke in English.
    From version 0.27.0a1, you can also ask for blonde, crude and edgy jokes in English.
    To install it, use `pip install -U --pre ovos-skill-icanhazdadjokes`.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-icanhazdadjokes](https://github.com/OpenVoiceOS/ovos-skill-icanhazdadjokes) · `pip install ovos-skill-icanhazdadjokes` · Maturity: Stable

### Parrot

**Installer default** with the virtualenv installer. With containers it is **Installer optional** (`extra-skills` feature).

Turn OpenVoiceOS into an echoing parrot! Make OVOS repeat whatever you want.

**Usage examples:**

- Tell me what I just said.
- say Goodnight, Gracie
- speak I can say anything you'd like!
- start parrot
- repeat Once upon a midnight dreary, while I pondered, weak and weary, Over many a quaint and curious volume of forgotten lore

- Repeat what you just said
- What did I just say?
- Can you repeat that?
- stop parrot
- Repeat that

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-parrot](https://github.com/OpenVoiceOS/ovos-skill-parrot) · `pip install ovos-skill-parrot` · Maturity: Stable

### Confucius Quotes

**Manual install only**

Quotes from Confucius.

**Usage examples:**

- Quote from Confucius
- When did Confucius die
- When was Confucius born
- Who is Confucius

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-confucius-quotes](https://github.com/OpenVoiceOS/ovos-skill-confucius-quotes) · `pip install ovos-skill-confucius-quotes` · Maturity: Stable

### Today in History

**Manual install only**

Provides historical events for today or any other calendar day using information pulled from
Wikipedia.

**Usage examples:**

- who died today in history?
- who was born today in history?
- What historical events happened on June 16th?
- Tell me about events in history on December 12th
- What happened today in history?

!!! warning "Alpha channel only"
    From version 0.10.0a1, the skill also answers questions about a year and requests for date trivia:

    - What happened in the year 1492?
    - Curiosity about the year 1992
    - Trivia about tomorrow
    - Fact about yesterday

    To install it, use `pip install -U --pre ovos-skill-days-in-history`.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-days-in-history](https://github.com/OpenVoiceOS/ovos-skill-days-in-history) · `pip install ovos-skill-days-in-history` · Maturity: Stable

### Number Facts

**Manual install only**

Facts about numbers.

!!! warning "The skill cannot give facts"
    The skill gets all its facts from numbersapi.com. That service does not answer.
    See [ovos-skill-number-facts issue 153](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/153).

**Usage examples:**

- random number trivia
- random math fact
- fact about number 666
- math fact about number 7

For facts about a date or a year, see [Today in History](#today-in-history).

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-number-facts](https://github.com/OpenVoiceOS/ovos-skill-number-facts) · `pip install ovos-skill-number-facts` · Maturity: Stable

### Movie Master

**Manual install only**

Find information about movies, actors, and production details. Easily find information about a
movie with your voice.

**Usage examples:**

- What are popular movies playing now?
- Tell me about the movie _______
- What genres does the flick _______ belong to?
- Who plays in the movie _______?
- How long is the movie _______?

- Give me a synopsis of the movie _______.
- Describe the film _______
- What is the movie _______ about?
- What are the highest rated movies out?
- When was the movie _______ made?
- What films do you recommend like _______?

!!! warning "Alpha channel only"
    From version 0.0.14a5, the skill also searches for movies and TV shows by genre:

    - Find comedy movies.
    - Find crime TV shows.

    To install it, use `pip install -U --pre ovos-skill-moviemaster`.

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-moviemaster](https://github.com/OpenVoiceOS/ovos-skill-moviemaster) · `pip install ovos-skill-moviemaster` · Maturity: Stable

    Set your own free [TMDb API key](https://www.themoviedb.org/settings/api) as `apiv3` in the
    [skill settings](skill-settings.md) file
    `~/.config/mycroft/skills/ovos-skill-moviemaster.openvoiceos/settings.json`.
    Use the v3 key, not the v4 key.

    !!! warning "Alpha channel only"
        From version 0.1.1a1, the skill has no built-in key.
        Without your key, it speaks an error instead of an answer.

### ISS Location

**Manual install only**

Track the location of the International Space Station.

**Usage examples:**

- When is the ISS passing over
- Where is the ISS
- Tell me the ISS location
- how many people are on board of the space station
- Who is on board of the space station?

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-iss-location](https://github.com/OpenVoiceOS/ovos-skill-iss-location) · `pip install ovos-skill-iss-location` · Maturity: Stable

### DuckDuckGo

**Installer default**

Answer factual questions with DuckDuckGo Instant Answers.

**Usage examples:**

- search duck duck go for Marie Curie
- ask duck duck go when was Albert Einstein born
- look up the Eiffel Tower on duck duck go

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-ddg](https://github.com/OpenVoiceOS/ovos-skill-ddg) · `pip install ovos-skill-ddg` · Maturity: Stable

### Wikipedia

**Installer default**

Query Wikipedia for a summary answer.

**Usage examples:**

- Search wikipedia for chocolate
- Tell me about beans on wikipedia
- Check Wikipedia for beans
- What does wikipedia say about the Pembroke Welsh Corgi
- Tell me about Elon Musk on wiki

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-wikipedia](https://github.com/OpenVoiceOS/ovos-skill-wikipedia) · `pip install ovos-skill-wikipedia` · Maturity: Mature

### WikiHow

**Installer default** with the virtualenv installer. With containers it is **Installer optional** (`extra-skills` feature).

How to do nearly everything.

**Usage examples:**

- how do i get my dog to stop barking
- how to boil an egg

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-wikihow](https://github.com/OpenVoiceOS/ovos-skill-wikihow) · `pip install ovos-skill-wikihow` · Maturity: Stable

### Wolfie (Wolfram Alpha)

**Installer default** with the virtualenv installer. With containers it is **Installer optional** (`extra-skills` feature).

Use Wolfram Alpha for general knowledge questions.

Get your own free AppID from [developer.wolframalpha.com](https://developer.wolframalpha.com/).
Set it as `api_key` in the [skill settings](skill-settings.md) file
`~/.config/mycroft/skills/ovos-skill-wolfie.openvoiceos/settings.json`. Then restart the skill.

```json
{
  "api_key": "YOUR-WOLFRAM-APPID"
}
```

!!! warning "Alpha channel only"
    From version 0.6.0a1, the skill reads the AppID from `appid`, not from `api_key`.
    With `ovos-wolfram-alpha-plugin` 1.1.5a1 or later, there is no built-in AppID, so without yours the skill gives no answer.
    To install it, use `pip install -U --pre ovos-skill-wolfie`.

    ```json
    {
      "appid": "YOUR-WOLFRAM-APPID"
    }
    ```

**Usage examples:**

- How tall is Mount Everest?
- What's 18 times 4?
- How many inches in a meter?
- What is Madonna's real name?
- When was The Rocky Horror Picture Show released?
- ask the wolf what is the speed of light

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-wolfie](https://github.com/OpenVoiceOS/ovos-skill-wolfie) · `pip install ovos-skill-wolfie` · Maturity: Mature

### Wordnet

**Manual install only** with the virtualenv installer. The Docker images include it.

Use Wordnet to answer dictionary-like questions.

**Usage examples:**

- what is the definition of ...
- what is the antonym of ...

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-wordnet](https://github.com/OpenVoiceOS/ovos-skill-wordnet) · `pip install ovos-skill-wordnet` · Maturity: Stable

### Spelling

**Installer default** with the virtualenv installer. The containers method does not include it.

Provides the spelling of words and phrases upon request.

**Usage examples:**

- How do you spell bureaucracy?
- How do you spell aardvark?
- Spell omnipotence
- Spell succotash

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-spelling](https://github.com/OpenVoiceOS/ovos-skill-spelling) · `pip install ovos-skill-spelling` · Maturity: Stable

### Personal

**Installer default**

Learn history and personality of the assistant. Ask about the 'birth' and parentage of the voice
assistant and get a taste of the community who is fostering this open source artificial
intelligence.

You can change the answers in the [skill settings](skill-settings.md):

| Setting | Default |
| --- | --- |
| `assistant_name` | taken from the wake word |
| `year_of_birth` | `2015` |
| `location_of_birth` | `Lawrence Kansas` |
| `creator` | `OpenVoiceOS` |

**Usage examples:**

- Where were you born?
- What are you?
- When were you created?
- Who made you?

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-personal](https://github.com/OpenVoiceOS/ovos-skill-personal) · `pip install ovos-skill-personal` · Maturity: Stable

### Randomness

**Installer default** with the virtualenv installer. With containers it is **Installer optional** (`extra-skills` feature).

Flips a coin, rolls dice and picks a number.

**Usage examples:**

- flip a coin
- roll a die
- pick a number between 1 and 10

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-randomness](https://github.com/OpenVoiceOS/ovos-skill-randomness) · `pip install ovos-skill-randomness`

### Count

**Installer default** with the virtualenv installer. The containers method does not include it.

Counts aloud.

**Usage examples:**

- count to 10

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-count](https://github.com/OpenVoiceOS/ovos-skill-count) · `pip install ovos-skill-count`

### Hello World

**Installer default**

Introductory [skill](skill-design-guidelines.md) so that skill authors can see how an OVOS skill
is put together.

**Usage examples:**

- Hello world
- Thank you
- How are you?

??? note "Install"
    [:material-github: OpenVoiceOS/ovos-skill-hello-world](https://github.com/OpenVoiceOS/ovos-skill-hello-world) · `pip install ovos-skill-hello-world` · Maturity: Stable

---

**Read next:** [Skill Examples](skill-examples.md)
**Related:** [Cool Things You Can Do](showcase.md) · [Your First Skill](first-skill.md) · [Skill Dev F.A.Q.](skill-dev-faq.md)
