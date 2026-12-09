# Review

**Status: not reviewed.** Every text in this skill is a draft. Until people
who work with children have read and corrected them, it goes out only as
alphas, off until a parent turns it on, and marked as not reviewed in the
README, the control panel and the Emkay store.

I'd like to ask an organisation like Sex & Samfund (who run Uge Sex), and
the texts that overlap the Rights Teacher (my body is mine, safe grown-ups,
secrets) should agree with what Børns Vilkår or Red Barnet say.

## How a text is marked

- Every dialog file starts with
  `# DRAFT – not reviewed by professionals yet (see REVIEW.md)`, or in the
  machine-translated languages `# DRAFT – machine translated, not reviewed by
  professionals yet (see REVIEW.md)`. The test
  `test_every_dialog_is_marked_as_not_reviewed` checks it.
- The board says "Draft – not reviewed by professionals. For testing only."
  on every picture.
- The control panel and the README say so too.
- No final release while a text is a draft: pushing a version tag fails in
  the workflow ("Reviewed before release"). Alpha, beta and rc tags
  (v0.1.0a1) are let through, so it can be installed and tried.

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

To hear a whole topic as the teacher says it – the questions answered, and
the facts for a country – run `python tools/transcript.py --topic consent
--country DK` (or `--lang en-US`, `--level 2`).

The questions I have for the reviewers are at the top of the review sheet,
in Danish and English (`QUESTIONS` in `tools/review_sheet.py`).

Please review Danish and English. The other languages are machine translated
from English and will be translated again once the English texts have been
corrected – a reviewer for one of them is welcome, but it is best done after.

What happens if a child tells something serious is not in this skill: it is
the shared safety layer in ovos-teacher-core (docs/safety.md), which every
teacher has, and its texts are reviewed there.
