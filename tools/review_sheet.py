"""Write the texts as one readable sheet for the people reviewing them.

    pip install -e . && python tools/review_sheet.py    # docs/review/da-DK.md and en-US.md

Level by level, topic by topic: what the teacher tells, each question with the
right answer and the explanation, the words it explains, and what it says for
the user's country. Run it again after changing a text; the tests check the
sheets are up to date.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TITLES = {
    "da-DK": {"title": "Kropslærer – alle tekster til gennemsyn", "level": "Niveau", "adult": "For voksne",
              "teach": "Læreren fortæller", "questions": "Spørgsmål", "right": "Rigtigt svar", "yes": "ja",
              "no": "nej", "words": "Ord, læreren forklarer", "facts": "Det, der siges for brugerens land",
              "intro": "Kladde – ikke gennemset af fagfolk. Hvert spørgsmål efterfølges altid af forklaringen, "
                       "uanset hvad barnet svarer. Læreren spørger aldrig ind til barnets egne oplevelser og gemmer "
                       "kun, hvilke emner der er gennemgået.",
              "end": "Afslutning", "body_answer": "Barnet siger navnet på den del, læreren peger på.",
              "questions_head": "Spørgsmål til jer, der gennemser"},
    "en-US": {"title": "Body Teacher – all texts for review", "level": "Level", "adult": "For grown-ups",
              "teach": "The teacher tells", "questions": "Questions", "right": "Right answer", "yes": "yes",
              "no": "no", "words": "Words the teacher explains", "facts": "What is said for the user's country",
              "intro": "Draft – not reviewed by professionals. Every question is always followed by the "
                       "explanation, whatever the child answers. The teacher never asks about the child's own "
                       "experiences and keeps only which topics have been gone through.",
              "end": "Goodbye", "body_answer": "The child says the name of the part the teacher points at.",
              "questions_head": "Questions for the reviewers"},
}

#: what I'd like the reviewers to look at in particular
QUESTIONS = {
    "da-DK": [
        "**Navnene.** Er penis, pung, testikler, vulva, skede og numse de rigtige ord i 4–8-årsalderen, ved siden af "
        "tissemand og tissekone?",
        "**Drenge og piger.** Læreren siger \"mange kroppe har en penis … det har de fleste drenge; andre kroppe har "
        "en vulva … det har de fleste piger\". Er det rigtigt for 4–8-årige?",
        "**De private dele.** \"Andre må kun røre ved dem for at holde dig ren eller rask, for eksempel hos lægen\" – "
        "er det den rigtige måde at sige det på?",
        "**Hvor kommer babyer fra** i én sætning – se niveau 1.",
        "**Tegningerne.** En neutral figur i badetøj, hvor de private dele bliver nævnt, men ikke tegnet. Er det nok, "
        "eller skal navnene stå på en tegning som i nogle skolebøger?",
        "**Trygge voksne.** En lærer, en pædagog, en i familien, eller mor eller far, hvis man er tryg ved dem – "
        "læreren går aldrig ud fra, at det er forældrene.",
        "**Puberteten.** Alderen (ca. 8–14 år for puberteten, 10–15 for menstruation), og \"de fleste drenge/piger\" "
        "ved siden af \"dem med en penis/livmoder\".",
        "**Nettet og billeder.** Mønstrene bliver beskrevet, aldrig konkrete replikker. Er \"vis det på din egen "
        "skærm, men send det ikke videre\" det rigtige råd til en 9–12-årig, der har fået noget ubehageligt?",
        "**Loven.** \"Nøgenbilleder af nogen under 18 år er i de fleste lande ulovlige at dele videre – også med "
        "samtykke. Nogle lande har undtagelser for unge, der sender billeder af sig selv til hinanden.\" Danmark har "
        "sådan en undtagelse fra 15 år. Skal læreren sige landets egne regler, som den gør med lavalderen?",
        "**Seksualitet og køn.** Er det neutralt nok, hvor love og politik er uenige?",
        "**Voksenniveauet.** Alderstrinene, og rådet hvis et barn fortæller noget alvorligt.",
        "**Rights Teacher.** \"Min krop er min\", trygge voksne og hemmeligheder findes også i Emkays lærer om børns "
        "rettigheder. Skal de to sige det med de samme ord?",
        "**Landefakta.** Er Privatsnak, Sexlinien og SletDet de rigtige steder at henvise til, og for de rigtige "
        "aldre?",
    ],
    "en-US": [
        "**The names.** Are penis, scrotum, testicles, vulva, vagina and bottom the right words at age 4–8? Should "
        "English name children's own words too, as Danish does?",
        "**Boys and girls.** The teacher says \"many bodies have a penis … most boys do; other bodies have a vulva … "
        "most girls do\". Is that right for 4–8-year-olds?",
        "**Private parts.** \"Others may only touch them to keep you clean or well, for example at the doctor's\" – "
        "is that the right way to say it?",
        "**Where babies come from**, in one sentence – see level 1.",
        "**The pictures.** A neutral figure in swimwear, the private parts named but not drawn. Enough, or should "
        "the names be shown on a drawing as in some school books?",
        "**Safe grown-ups.** A teacher, a pedagogue, someone in the family, or mum or dad if you feel safe with "
        "them – the teacher never assumes it is the parents.",
        "**Puberty.** The ages (about 8–14 for puberty, 10–15 for periods), and \"most boys/girls\" alongside "
        "\"those with a penis/a womb\".",
        "**Online and images.** The patterns are described, never actual lines. Is \"show it on your own screen, but "
        "don't send it on\" the right advice for a 9–12-year-old who got something unpleasant?",
        "**The law.** \"In most countries, nude pictures of anyone under 18 are illegal to pass on – even with "
        "consent. Some countries have exceptions for young people sending pictures of themselves to each other.\" "
        "Denmark has such an exception from 15. Should the teacher say the country's own rule, as it does for the "
        "age of consent?",
        "**Sexuality and gender.** Is it neutral enough where laws and politics disagree?",
        "**The grown-ups' level.** The age steps, and the advice if a child tells something serious.",
        "**Rights Teacher.** \"My body is mine\", safe grown-ups and secrets are also in Emkay's children's rights "
        "teacher. Should the two say it in the same words?",
        "**Country facts.** Are Privatsnak, Sexlinien and SletDet (Denmark), Report Remove (UK) and Take It Down "
        "(US) the right places to point to, and for the right ages?",
    ],
}


def sheet(lang: str) -> str:
    from ovos_skill_body_teacher import CONCEPTS
    from ovos_skill_body_teacher.engines import ADULT, LEVELS, PARTS, BodyParts, all_engines
    engines = {e.id: e for e in all_engines()}
    t, d = TITLES[lang], ROOT / "locale" / lang

    def lines(key):
        f = d / f"{key}.dialog"
        return [ln.strip() for ln in f.read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.startswith("#")] if f.is_file() else []

    def one(key):
        return " / ".join(lines(key))

    out = [f"# {t['title']}", "", f"*{t['intro']}*", "", f"## {t['questions_head']}", ""]
    out += [f"{n}. {q}" for n, q in enumerate(QUESTIONS[lang], 1)] + [""]
    for level, topics in [(n, LEVELS[n]) for n in sorted(LEVELS)] + [(4, ADULT)]:
        out += [f"## {t['level']} {level}" + (f" – {t['adult']}" if level == 4 else ""), ""]
        for eid in topics:
            e = engines[eid]
            out += [f"### {one('topic_' + eid)}", "", f"**{t['teach']}**", ""]
            if isinstance(e, BodyParts):
                out += [f"- {one('part_' + p)}" for p in PARTS]
            n = 1
            while lines(f"teach_{eid}_{n}"):
                out.append(f"- {one(f'teach_{eid}_{n}')}")
                n += 1
            out += ["", f"**{t['questions']}**", ""]
            if isinstance(e, BodyParts):
                out += [f"- {one('q_body_part')} – {t['body_answer']}",
                        f"- {one('q_body_part_private')} – {one('part_private')}"]
            else:
                for sid in e.items():
                    answer = t["yes"] if e.BANK[sid][0] == "yes" else t["no"]
                    out += [f"- {one(f'q_{eid}_{sid}')}",
                            f"  - *{t['right']}: {answer}.* {one(f'step_why_{eid}_{sid}')}"]
            if lines("end_" + eid):
                out += ["", f"*{t['end']}:* {one('end_' + eid)}"]
            out.append("")
        words = [name for name, eid in CONCEPTS.items() if eid in topics]
        if words:
            out += [f"**{t['words']}**", ""] + [f"- {one('concept_' + w)}" for w in words] + [""]
    out += [f"## {t['facts']}", ""]
    out += [f"- `{p.stem}`: {one(p.stem)}" for p in sorted(d.glob("facts_*.dialog"))]
    countries = json.loads((ROOT / "countries.json").read_text(encoding="utf-8"))
    out += ["", "```json", json.dumps({k: v for k, v in countries.items() if not k.startswith("_")},
                                      ensure_ascii=False, indent=1), "```", ""]
    return "\n".join(out)


def main():
    out_dir = ROOT / "docs" / "review"
    out_dir.mkdir(parents=True, exist_ok=True)
    for lang in TITLES:
        (out_dir / f"{lang}.md").write_text(sheet(lang), encoding="utf-8")
        print(out_dir / f"{lang}.md")


if __name__ == "__main__":
    main()
