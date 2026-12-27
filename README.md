# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-body-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Body Teacher

> **Alpha, not reviewed – off until a parent turns it on.** None of the
> texts have been read through by people who work with children yet
> ([REVIEW.md](https://github.com/emkay-voice/ovos-skill-body-teacher/blob/main/REVIEW.md)), and twelve of the fourteen languages are machine
> translated. It is out as an alpha, marked as not reviewed here, in the
> control panel and in the Emkay store. Installed, it answers nothing about
> the subject until a parent turns it on in the control panel and chooses the
> highest level: read [the guide](https://github.com/emkay-voice/ovos-skill-body-teacher/blob/main/docs/guide/README.md) first.

> **Alpha release.** 0.1.0a1 is on PyPI so it can be installed and tried. It is
> a pre-release: there will be no final release until the texts have been
> reviewed – the workflow refuses one while any text is still marked as a draft.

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

## A guide for parents and teachers

[The guide](https://github.com/emkay-voice/ovos-skill-body-teacher/blob/main/docs/guide/README.md) ([PDF](https://github.com/emkay-voice/ovos-skill-body-teacher/blob/main/docs/guide/emkay-body-teacher-guide.pdf)) covers turning it on and choosing a level, how a lesson goes, a lesson word for word, the safety layer, and talking with your child yourself. It also has every topic with its board, what the teacher tells, every question, the answer and the explanation, plus the words it explains and the facts per country. Most of it is generated from the teacher itself (`tools/make_guide.py`), and it is a draft like the texts.

## Install

```
pip install --pre ovos-skill-body-teacher
```

or a fixed version: `pip install ovos-skill-body-teacher==0.1.0a1`. Restart
OVOS, then turn it on in the control panel (below) – it does nothing until you do.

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
- "Teach me about puberty", "lær mig om samtykke", "teach me about contraception" – within the chosen level
- "How do I talk with my child about the body?" – the grown-ups' level
- "Can I ask you something private?", "må jeg spørge dig om noget privat?" – from level 3, nothing kept
- Asked of the assistant: "what is a womb?", "hvad er klamydia?" – only words within the chosen level
- During a lesson: "say it again", "I don't know", "stop"

A topic above the chosen level gets one answer: "That's a good question to
ask a grown-up you feel safe with."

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

## Level 2 – "The body changes" (about age 9–12)

| Topic | What |
|---|---|
| **The body changes** | Puberty for all genders: when (between about 8 and 14), hair, sweat, voice, breasts, wet dreams, hormones, and that it's normal to feel unsure |
| **Periods and hygiene** | What a period is, nothing to be ashamed of, sport and swimming, washing, tummy ache, asking the school nurse – for everybody to know |
| **Friendship and being in love** | Falling in love – with any gender, or not at all – friendships that change, no teasing, saying no also to a boyfriend or girlfriend |
| **Boundaries and consent** | A free yes, silence isn't yes, changing your mind, pressure, reading someone's face |
| **Online** | The patterns – a stranger asking for pictures, gifts and "our secret", forwarding, blocking and reporting, threats – never actual lines. Where to get help in the user's country |

## Level 3 – "Sexuality and relationships" (about age 13–17)

| Topic | What |
|---|---|
| **Sexuality and gender** | Hetero, gay, bi, asexual, transgender, non-binary – facts and respect; neutral where laws and politics disagree |
| **Consent and the age of consent** | A free, active and always revocable yes; asleep or drunk can't consent; couples ask too; gifts and threats; the age of consent in the user's country |
| **Contraception and STIs** | Condoms, the pill, emergency contraception, pregnancy the first time, STIs that show no signs, getting tested – and where to get advice in the user's country |
| **Good and unhealthy relationships** | Respect and trust versus jealousy, control, pressure and violence |
| **Nude images and sextortion** | Under 18 is illegal to pass on (with exceptions in some countries for young people's own pictures), sharing without consent, don't pay, it's never your fault, getting pictures taken down in the user's country |
| **Porn and reality** | Made to entertain, not to teach; real bodies differ; consent often isn't shown; for adults |

**Ask anonymously.** From level 3 a young person can say "can I ask you
something private?". The teacher answers from its own texts, within the level,
and keeps nothing. Anything serious goes to the safety layer first. Below
level 3 the answer is "ask a grown-up you feel safe with".

## Level 4 – for grown-ups

How to talk with children about the body and sexuality, age by age, and a few
myths ("does talking about it make them start earlier?" – no). It is not a
step on the age ladder: it is on whenever the teacher is on, and the teacher
never picks it for a child by itself.

## Facts for the user's country

The age of consent, advice lines and where to get help with nude images
depend on the country in `location` (mycroft.conf). They're in
[countries.json](https://github.com/emkay-voice/ovos-skill-body-teacher/blob/main/countries.json), each with a source and the date it was
checked. Denmark has Privatsnak, Sexlinien and Red Barnet's SletDet; the UK
Report Remove; the US Take It Down. A country without an entry gets a general
sentence and "a grown-up you feel safe with".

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

In the control panel: **Turned on for** (off, or level 1, 2 or 3 – the levels below are included), the
number of questions per topic, how long it waits for an answer, whether it
answers questions asked of the assistant (only when turned on, only within the
level), and whether it writes on the screen. The board always says the texts
are a draft.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-body-teacher.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `max_level` | `"0"` | The highest level the teacher is turned on for; the lower ones are included. `"0"`: off. `"1"`: my body (about 4–8 years). `"2"`: the body changes (about 9–12). `"3"`: sexuality and relationships (about 13–17) |
| `practice_count` | `4` | Questions per topic, 2–8 |
| `answer_seconds` | `60` | How long the teacher waits for an answer before asking again, 20–300 seconds |
| `answer_questions` | `true` | When the teacher is on: answer questions about the body, only within the chosen level |
| `show_board` | `true` | Write on the screen while the teacher talks |
| `learners_file` | not set | Another file for the learners and their progress than the one all the teachers share |

For example, level 1 for a child of about 4–8, with more time to think:

```json
{
  "max_level": "1",
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next lesson; restart OpenVoiceOS after changing `learners_file`.

The teacher is off until a grown-up chooses a level. Choose the highest one that fits the child's age, and
remember that the texts are a draft.

## Languages

Danish and English are written by hand. The other Emkay languages – German,
Swedish, Norwegian, Dutch, French, Spanish, Italian, Portuguese (Portugal and
Brazil), Catalan, Galician and Basque – are **machine translated** from the
English texts, so the teacher can be tried in them. They are drafts on top of
drafts: every one of their files says "machine translated, not reviewed", and
they will be translated again from the reviewed texts.

The translations live in `tools/translations/<lang>.json`, one text per file;
`python tools/translations.py` writes `locale/<lang>/` from them, and the tests
check that they follow the English files.

## Category
**Education**

## Tags
#education #body #families #teacher #family

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-body-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
