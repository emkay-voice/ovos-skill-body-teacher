# <img src='icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Body Teacher (working name)

> **Concept** – an idea being tried out: built, but not yet used day to day.
> It may change a lot, or be dropped. Not in the Emkay store yet.

> **Draft – for internal testing only.** None of the texts have been reviewed
> by people who work with children yet ([REVIEW.md](REVIEW.md)). It won't go in
> the Emkay store until they have.

A calm, factual teacher of the body, boundaries and families – and later
puberty, relationships and sexuality – right for the child's age, as at
school. In Denmark this is a compulsory subject in the folkeskole
("sundheds- og seksualundervisning og familiekundskab"); the content follows
the WHO Regional Office for Europe's *Standards for Sexuality Education in
Europe* and UNESCO's *International technical guidance on sexuality education*.
Made for [Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers.

[![Build](https://github.com/emkay-voice/ovos-skill-body-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-body-teacher/actions/workflows/publish.yml)

## Off until a parent turns it on

The teacher is **off** when it is installed. A parent turns it on in the
control panel and chooses the highest level, by the child's age. Until then it
registers none of its intents and answers nothing about the subject – not in a
lesson, not as an answer to a question asked of the assistant. Set an access
code on the control panel, so only grown-ups can change it.

**The safety layer is always there.** ovos-teacher-core's safety layer
([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md))
listens in every lesson here too. If a child tells something serious, the
lesson stops, the teacher answers calmly, points to a grown-up the child feels
safe with and to the helpline, and nothing about it is kept. It is never
behind the parent's switch: "I need help" works even when the teacher is off.

## Examples

When turned on:

- "Teach me about the body", "lær mig om kroppen" – the topic gone through longest ago
- "Let's practise my body is mine", "lad os øve min krop er min"
- "Where do babies come from?", "hvor kommer babyer fra?"
- "Teach me about families", "lær mig om familier"
- "Show me all the body teacher examples" – every topic, told and answered, nobody asked
- Asked of the assistant: "what is a womb?", "hvad er en plejefamilie?" – only words within the chosen level
- During a lesson: "say it again", "I don't know", "stop"

## Level 1 – "My body" (about age 4–8)

| Topic | What |
|---|---|
| **Body parts** | The body's proper names on a neutral drawing – the teacher points, the child says the name. The private parts are the ones a swimsuit covers; their proper names (penis, testicles, vulva, vagina, bottom) are said and written, never drawn |
| **My body is mine** | You may say no, also to someone you love. Stop means stop. Ask before you hug. Private parts are yours. No secrets about your body. The doctor, with a grown-up you feel safe with. Tell a grown-up you feel safe with – and another one if the first doesn't listen |
| **Where babies come from** | One simple sentence, and a few questions |
| **Families are different** | A mum and a dad, one grown-up, two mums, two dads, grandparents, a foster family, two homes, adoption |

Each topic is told first, with the picture on the board, then a few questions
about made-up situations or facts. Whatever the answer, the teacher says why –
that is the lesson. Nothing is graded.

Levels 2–4 (puberty; sexuality and relationships; for grown-ups) are in the
plan and come after review.

## Ground rules

- Factual and right for the age; never explicit. No role play.
- It never asks about the child's own experiences, feelings for someone, or
  body. The tests check the questions for it.
- It never assumes the parents are the safe grown-ups: "a grown-up you feel
  safe with – a teacher, a pedagogue, someone in the family, or your mum or
  dad *if you feel safe with them*".
- Respect for all families, bodies and genders.
- The pictures are plain and neutral, as in a school book: figures with no
  features that say boy or girl, in swimwear. No photos.

## What is kept

Nothing personal. The teacher doesn't ask for a name. If a learner from the
other teachers is current, it remembers only that a topic was gone through –
not the answers, not a score, not a level. A topic stopped half way is not
remembered, and nor is anything in a demo.

## Settings

In the control panel: **Turned on for** (off, or the highest level), the
number of questions per topic, how long it waits for an answer, whether it
answers questions asked of the assistant (only when turned on, only within the
level), and whether it writes on the screen. The board always says the texts
are a draft.

## Languages

Danish and English, written by hand. The other Emkay languages come after
review – translating texts that may still change would be wasted work.

## Category
**Education**

## Tags
#education #body #families #teacher #kids

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
