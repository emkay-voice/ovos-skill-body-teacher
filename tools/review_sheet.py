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
              "end": "Afslutning", "body_answer": "Barnet siger navnet på den del, læreren peger på."},
    "en-US": {"title": "Body Teacher – all texts for review", "level": "Level", "adult": "For grown-ups",
              "teach": "The teacher tells", "questions": "Questions", "right": "Right answer", "yes": "yes",
              "no": "no", "words": "Words the teacher explains", "facts": "What is said for the user's country",
              "intro": "Draft – not reviewed by professionals. Every question is always followed by the "
                       "explanation, whatever the child answers. The teacher never asks about the child's own "
                       "experiences and keeps only which topics have been gone through.",
              "end": "Goodbye", "body_answer": "The child says the name of the part the teacher points at."},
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

    out = [f"# {t['title']}", "", f"*{t['intro']}*", ""]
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
