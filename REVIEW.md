# Review

**Status: not reviewed.** Every text in this skill is a draft. Until people
who work with children have read and corrected them, the skill is for
internal testing only and won't go in the Emkay store.

I'd like to ask an organisation like Sex & Samfund (who run Uge Sex), and
the texts that overlap the Rights Teacher (my body is mine, safe grown-ups,
secrets) should agree with what Børns Vilkår or Red Barnet say.

## How a text is marked

- Every dialog file starts with
  `# DRAFT – not reviewed by professionals yet (see REVIEW.md)`. The test
  `test_every_dialog_is_marked_as_not_reviewed` checks it.
- The board says "Draft – not reviewed by professionals. For testing only."
  on every picture.
- The control panel and the README say so too.

When a language has been reviewed, the line comes off its dialogs, the test
changes to that language being reviewed, and this file says by whom and when.

## What to look at

The easiest way in is the review sheet: every text, level by level, with
each question's right answer and explanation – [docs/review/da-DK.md](docs/review/da-DK.md)
in Danish and [docs/review/en-US.md](docs/review/en-US.md) in English. It is
written from the texts by `tools/review_sheet.py`, and the tests check it is
up to date.

All the texts a child hears are in `locale/da-DK/` and `locale/en-US/`:

| Files | What |
|---|---|
| `teach_<topic>_<n>.dialog` | What the teacher tells, in order |
| `q_<topic>_<id>.dialog` | The questions |
| `step_why_<topic>_<id>.dialog` | The explanation after each question – the actual lesson |
| `end_<topic>.dialog` | The goodbye of each topic |
| `concept_<word>.dialog` | Short answers to "what is a …?" asked of the assistant |
| `part_<part>.dialog`, `role_<role>.dialog` | The names of the body parts and the words under the family pictures |

| `facts_*.dialog`, `country_*.dialog` | What is said for the user's country |
| `ask_*.dialog` | Asking anonymously (level 3) |

`engines.py` lists which answer is right for each question.
[`countries.json`](countries.json) has the age of consent, advice lines and
help with images per country, each with a source and the date it was checked.

Questions we have:

1. **The names.** Are "penis, pung, testikler, vulva, skede, numse" the right
   proper names at this age, alongside "tissemand" and "tissekone"? Should
   English name children's words too?
2. **Boys and girls.** The teacher says "many bodies have a penis … most boys
   do; other bodies have a vulva … most girls do". Is that right for age 4–8?
3. **Private parts.** "Others may only touch them to keep you clean or well,
   for example at the doctor's" – is that the right way to say it?
4. **Where babies come from**, in one sentence: "A baby starts when a tiny egg
   and a tiny sperm cell meet, and then the baby grows for about nine months
   in a womb inside a tummy before it is born."
5. **The pictures**: a neutral figure in swimwear, the private parts named but
   not drawn. Enough, or should the names be shown on a drawing as in some
   school books?
6. **Safe grown-ups**: a teacher, a pedagogue, someone in the family, or mum or
   dad *if you feel safe with them* – never assuming it is the parents.

For levels 2–4:

7. **Puberty**: the ages (about 8–14 for puberty, 10–15 for periods), and
   "most boys / most girls" alongside "those with a penis / a womb".
8. **Online and images**: the patterns are described, never actual lines. Is
   "show it on your own screen, but don't send it on" the right advice for a
   9–12-year-old who got something unpleasant?
9. **The law**: "nude pictures of anyone under 18 are illegal to pass on in
   most countries – even with consent; some countries have exceptions for
   young people sending pictures of themselves to each other, but they must
   never be passed on". Denmark has such an exception from 15. Should the
   teacher say the country's own rule, as it does for the age of consent?
10. **Sexuality and gender**: is it neutral enough where laws and politics
    disagree?
11. **The grown-ups' level**: the age steps, and the advice if a child tells
    something serious.

What happens if a child tells something serious is not in this skill: it is
the shared safety layer in ovos-teacher-core (docs/safety.md), which every
teacher has, and its texts are reviewed there.
