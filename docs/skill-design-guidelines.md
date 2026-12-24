# Voice User Interface Design Guidelines

<!-- agent-hint
covers: Voice interaction design for skills: intents, statements and questions, confirmations, conversations, context and error handling.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-skill-alerts:__init__.py, OpenVoiceOS/ovos-skill-alerts:locale/en-US/dialog/confirm_timer_started.dialog, OpenVoiceOS/ovos-skill-wikipedia:ovos_skill_wikipedia/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-best-practices.md
-->

!!! abstract "In a nutshell"
    Designing for voice is different from designing a screen: people speak to your skill in many different ways, and you can't show them buttons or menus to guide them. The methods below plan, sketch, and test a skill idea before you start coding, so the finished result feels natural to talk to instead of something you have to learn. Think of it as drawing a conversation on paper first. New terms are explained in the [Glossary](glossary.md).

!!! note "Scope: voice interaction design"
    Applying principles of Voice User Interface Design helps you define and validate a skill's
    features before you start development. The methods below help plan, prototype, and test
    your skill during the early design stages.

    The subject is **designing the conversation**: when to confirm, how much to say, how
    to phrase prompts. It is independent of any programming language. For the **code-level**
    practices that implement these ideas (which method to override, which API to call), see
    [Skill Design Best Practices](skill-best-practices.md).

    Credits: Voice User Interface Design Guidelines based on the
    [original work of Derick Schweppe](https://derickschweppe.com/mycroft-ai-user-experience).

## Interactions

### Intents

Let's start with an example. A user in Melbourne, Australia might want to know about the weather. To ask for this
information, they might say:

> "Hey Mycroft, what's today's weather like?"
>
> "Hey Mycroft, what's the weather like in Melbourne?"
>
> "Hey Mycroft, weather"

Even though these are three different expressions, for most of us they probably have roughly the same meaning. In each
case we would assume the user expects OVOS to respond with today's weather for their current location.

It is up to us as Skill creators to teach OVOS the variety of ways that a user might express the same intent. This is a key
part of the design process. It is the key difference between a Skill that kind of works if you know what to say, and a
Skill that feels intuitive and natural to talk to.

This is handled by a pipeline plugin whose job it is to learn from your Skill what intents it can handle, and extract
from the user's speech any key information that might be useful for your Skill. In this case it might include the
specified date and location.

To write intents, see [Intent Design](intents.md). For the plugins that match them, see
[OVOS Intent Pipeline](pipelines-overview.md).


### Statements and Questions

A **Question** asks the user for a response, while a **Statement** provides information to the user that does not need a
follow-up response. For example a weather forecast like this would be considered a statement:

> Today's forecast is sunny with a high of 60 and a low of 45.

#### Statements

For a lot of skills the conversation might end with a simple statement from OVOS, and no further action is necessary.
Try to imagine what the user is trying to accomplish, if a simple statement gets the job done there is no reason to keep
the conversation rolling, and in fact a follow-up might annoy the user with unnecessary interaction.

#### Questions

It may be tempting to always give users specific instructions like traditional automated phone systems \(Interactive
Voice Response\). Many phone systems are notorious for being too verbose and difficult to follow.

With OVOS we're trying to break that mold and make the interaction natural. If you follow the phone system method you
may be giving the user the exact phrasing to say, but you're also taking up valuable time and training them to think the
system is very narrow in capability. If the user gives a response that your skill cannot handle,
create follow-up questions that steer the user back on track.

Remember, there are no errors in a cooperative conversation.

**Avoid**

| Speaker     |                                                                    |
|:------------|:-------------------------------------------------------------------|
| **Mycroft** | _How many people are playing? For example, you can say 2 players._ |

**Better**

| Speaker     |                                              |
|:------------|:---------------------------------------------|
| **Mycroft** | _How many players?_                          |
| **User**    | _My Brother and Myself_                      |
| **Mycroft** | _I'm sorry, what was the number of players?_ |
| **User**    | _Two_                                        |

In the first example the user is told explicitly what they can say, but the question is unnatural, we don't typically
suggest responses to a conversation partner in real life. These long-winded questions can become tiresome if they are used
repeatedly throughout the skill. Remember the phone system example, typically poorly designed automated phone systems
inundate the user with many options and additional instructions at every step of the interaction.

In the second example we see a better question, although the user gives a response that is easy for a human to understand
it is more difficult to design a skill to understand. Instead, the skill designer can ask the question again in a different way to
steer the user back on track and doesn't require them to start the interaction over. In this case the follow-up question changes
the wording slightly to make it clear that the user needs to say a number. The next time the user interacts with this
Skill, they will likely say a number in their first interaction.

Determining whether to respond to the user with a statement or a question can be a bit tricky. When the user is
somewhat vague it is tempting to assume the user's intent to speed along the interaction. Sometimes this is the
right approach and sometimes it is not. If you are very confident in the user's input then it is alright to assume, and
respond with a statement. For example, the [Wikipedia skill](https://github.com/OpenVoiceOS/ovos-skill-wikipedia) searches Wikipedia and speaks the top result.

**Wikipedia Skill**

| Speaker     |                                                                                                                                                                                                                                                   |
|:------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **User**    | _Tell me about Abraham Lincoln_                                                                                                                                                                                                                   |
| **Mycroft** | _Abraham Lincoln was an American statesman and lawyer who served as the 16th president of the United States from 1861 to 1865. Lincoln led the nation through its greatest moral, constitutional, and political crisis in the American Civil War_. |

In contrast, let's look at an example of where a follow-up question is a better approach. You're working on a skill that
gives important information about birds, such as wingspan, laden and unladen airspeed, etc.

**Avoid**

| **Speaker** |                                                                        |
|:------------|:-----------------------------------------------------------------------|
| **User**    | _what is the airspeed velocity of an unladen swallow?_                 |
| **Mycroft** | _The unladen airspeed of the european swallow is 20.1 miles per hour._ |

**Better**

| Speaker     |                                                                        |
|:------------|:-----------------------------------------------------------------------|
| **User**    | _What is the airspeed velocity of an unladen Swallow?_                 |
| **Mycroft** | _What do you mean, African or European Swallow?_                       |
| **User**    | European Swallow.                                                      |
| **Mycroft** | _The unladen airspeed of the European Swallow is 20.1 miles per hour._ |

In the first example Mycroft assumes the user is referring to the European Swallow, however there is nothing to give
confidence to that assumption. In this case it's dangerous to assume the User meant the European Swallow since it is
just as likely they meant the African Swallow. When there is no confidence in one answer versus another, OVOS should
follow up with a question as demonstrated in the second example.

Another approach to solving this problem is to offer the most likely answer and inform the user that there are other
answers available with a statement.

### Confirmations

Confirmation approaches can also be defined by Statements or Questions, but when we talk about them in the context of
confirmations we call them Implicit and Explicit.

#### Implicit Confirmation

This type of confirmation is also a statement. The idea is to parrot the information back to the user to confirm that it
was correct, but not require additional input from the user. The implicit confirmation can be used in a majority of
situations. For example, the [Alerts skill](https://github.com/OpenVoiceOS/ovos-skill-alerts) uses implicit
confirmation when it creates a timer. See [Alerts & Time Skills](skill-examples-alerts-time.md).

**Alerts Skill (timer)**

| Speaker     |                                          |
|:------------|:-----------------------------------------|
| **User**    | _Hey Mycroft set a timer for 5 minutes_  |
| **Mycroft** | `Timer for five minutes, starting now.`  |

**Avoid**

| Speaker     |                                                |
|:------------|:-----------------------------------------------|
| **User**    | _Hey Mycroft, add bananas to my shopping list_ |
| **Mycroft** | _done_                                         |

**Better**

| Speaker     |                                                |
|:------------|:-----------------------------------------------|
| **User**    | _Hey Mycroft, add bananas to my shopping list_ |
| **Mycroft** | _Adding bananas_                               |

#### Explicit Confirmation

This type of confirmation requires an input from the user to verify everything is correct. Only use explicit
confirmation when needed as it can be tedious for the user to always confirm their input. This strategy is best when
there are multiple steps, and it would be difficult to fix a misstep without starting over, or when deleting or
modifying an existing multistep input.

In a skill, use [`ask_yesno()`](prompts.md#3-yesno-questions-with-ask_yesno) for an explicit confirmation.

**Avoid**

| **Speaker** |                                                                |
|:------------|:---------------------------------------------------------------|
| **User**    | _Hey Mycroft, set an alarm for 9:00 am tomorrow_               |
| **Mycroft** | _Ok, I've set an alarm for 9:00 am tomorrow, is that correct?_ |
| **User**    | _Yes_                                                          |
| **Mycroft** | _9:00 am alarm set_                                            |

**Better**

| Speaker     |                                                              |
|:------------|:-------------------------------------------------------------|
| **User**    | _Hey Mycroft, set an alarm for 9:00 am tomorrow_             |
| **Mycroft** | I've set an alarm for tomorrow at 9:00 am, 16 hours from now |

The first example requires the user to confirm the alarm. Since the interaction is quite short it isn't necessary to use
explicit confirmation.

**Avoid**

| **Speaker** |                                                                               |
|:------------|:------------------------------------------------------------------------------|
| **User**    | _Hey Mycroft, set a calendar event for a meeting with Chris Stevens_          |
| **Mycroft** | _When is the event?_                                                          |
| **User**    | _Tomorrow at 11:00 am_                                                        |
| **Mycroft** | _should I send an invite to Chris Stevens?_                                   |
| **User**    | _Yes_                                                                         |
| **Mycroft** | _Alright, I've created a meeting for Tomorrow at 11:00 am with Chris Stevens_ |
| **User**    | _Cancel my 11:00 am meeting tomorrow_                                         |
| **Mycroft** | _Done_                                                                        |

**Better**

| Speaker     |                                                                               |
|:------------|:------------------------------------------------------------------------------|
| **User**    | _Hey Mycroft, set a calendar event for a meeting with Chris Stevens_          |
| **Mycroft** | _When is the event?_                                                          |
| **User**    | _Tomorrow at 11:00 am_                                                        |
| **Mycroft** | _should I send an invite to Chris Stevens?_                                   |
| **User**    | Yes                                                                           |
| **Mycroft** | _Alright, I've created a meeting for Tomorrow at 11:00 am with Chris Stevens_ |
| **User**    | _Cancel my 11:00 am meeting tomorrow_                                         |
| **Mycroft** | _Are you sure you want to delete your meeting tomorrow at 11:00 am?_          |
| **User**    | _Yes_                                                                         |

Both examples use explicit and implicit confirmation correctly until the end of the interaction when the user wants to
cancel the event. Unlike setting a simple timer or an alarm creating this calendar event requires multiple steps and
would require reasonable effort to recreate. There may also be significant consequences if the request was
misinterpreted and the meeting was canceled unintentionally.

## Conversations

Any time the user needs to input a lot of information or the user needs to sort through a variety of options a conversation will be needed.
Users may be used to systems that require them to separate input into different chunks. 
For example, many personal navigation devices \(GPS units\) require users to input the street number, street name, city, and state separately, like this:

| Speaker               |                             |
|:----------------------|:----------------------------|
| **Navigation Device** | _What is the street number_ |
| **User**              | _123_                       |
| **Navigation Device** | _What is the street name_   |
| **User**              | _Main Street_               |
| **Navigation Device** | _What is the city_          |
| **User**              | _Springfield_               |
| **Navigation Device** | _What is the state_         |
| **User**              | _Oregon_                    |

This was a limitation of the technology, both the [STT](stt-plugins.md) and intent-matching pipeline plugin were not capable of handling an entire address. 
With OVOS you do not need to separate the address into multiple inputs. 
It's also easy to think like a traditional GUI and translate what are typically separate fields into questions for the user,
but that will only slow down the interaction. 

The best solution is to allow the user to input information both ways, all at once, or in pieces. 
For example, an alarm skill can let the user set a recurring alarm all in one go, or in steps.
The two dialogs below are a design sketch.
The [Alerts skill](https://github.com/OpenVoiceOS/ovos-skill-alerts) handles alarms.
For an alarm without media, its follow-up question asks only for a missing time, not for a day.

**In Steps:**

| Speaker     |                                                 |
|:------------|:------------------------------------------------|
| **User**    | _Hey Mycroft, set a recurring alarm_            |
| **Mycroft** | _For what day?_                                 |
| **User**    | _weekdays_                                      |
| **Mycroft** | _For what time?_                                |
| **User**    | _7 am_                                          |
| **Mycroft** | I've set a recurring Alarm for 7 am on weekdays |

**All at once:**

| Speaker  |                                                         |
|:---------|:--------------------------------------------------------|
| **User** | Hey Mycroft, set a recurring alarm for weekdays at 7 am |
| Mycroft  | I've set a recurring Alarm for 7 am on weekdays         |

### Context

Conversational context is a given when speaking to another person, but not always when interacting with a computer-based system. Many skills are designed for only a quick back-and-forth interaction and can operate well without conversational context. Context can still add much to a skill and make the interaction feel more natural. Here are some examples of how to use context in conversation. 

| Speaker     |                                                                                                                                                                                                                                          |
|:------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **User**    | _Who is Shaquille O'Neal_                                                                                                                                                                                                                |
| **Mycroft** | _Shaquille O'Neal is an American former professional basketball player who is a sports analyst on the television program Inside the NBA on TNT. He is considered one of the greatest players in National Basketball Association history_ |
| **User**    | _How tall is he?_                                                                                                                                                                                                                        |
| **Mycroft** | _seven foot 1 inches tall_                                                                                                                                                                                                               |
| **User**    | _when did he retire_                                                                                                                                                                                                                     |
| **Mycroft** | _2011_                                                                                                                                                                                                                                   |

To keep a detail for a follow-up question, see [Context](context.md#follow-up-questions).
To handle follow-up utterances in an active skill, see [Converse](converse.md).

## Error Handling

Inevitably, the user will say something that your skill can't handle. It's best not to think of these as errors on the part of the user, remember there aren't really errors in conversations. Conversations are naturally cooperative with both parties seeking to continue to a successful outcome. Keeping that in mind you should do your best to avoid Error Handling that is a dead-end.

**Avoid**

| Speaker     |                                        |
|:------------|:---------------------------------------|
| **User**    | _Timer_                                |
| **Mycroft** | _I'm sorry I can't help you with that_ |

**Better**

| **Speaker** |                         |
|:------------|:------------------------|
| **User**    | _Timer_                 |
| **Mycroft** | _A timer for how long?_ |
| **User**    | _5 minutes_             |

In the first example OVOS does not give the user any options to finish the job they set out to do. Try to avoid situations where the user has to start the conversation over.

To ask for a missing detail, use [`get_response()`](prompts.md#2-request-extra-information-with-get_response).
To handle utterances that no intent matches, see [Fallback Skill](fallbacks.md).

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Design Best Practices](skill-best-practices.md)
**Related:** [Skill Structure](skill-structure.md) · [Asking the User for Responses in OVOS Skills](prompts.md) · [SSMLBuilder](ssml.md) · [Statements](statements.md)
