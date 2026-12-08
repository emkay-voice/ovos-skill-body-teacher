"""Write the guide for parents and teachers – docs/guide/ – from the teacher itself.

    pip install -e . && python tools/make_guide.py      # the Markdown and the boards
    python tools/make_guide.py --pdf                     # and the PDF (needs Chrome or Chromium, and pip install markdown)

Every topic with what the teacher tells, its questions, the right answer and
the "why" it says, the words it explains, the facts per country and a lesson
word for word are taken from the engines, countries.json and the English
dialogs, so the guide says what the teacher really does. The chapters told in
words – what it is, turning it on, how a lesson goes, the safety layer,
talking with your child, privacy – are the hand-written files in docs/guide/
(00-…, 01-…); this script leaves those alone and writes the rest. The tests
check the generated chapters are up to date. CHROME=<path> picks the browser
for the PDF.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "guide"
LANG = "en-US"
LOCALE = ROOT / "locale" / LANG
AGES = {1: "about 4–8", 2: "about 9–12", 3: "about 13–17", 4: "grown-ups"}
LEVEL_NAMES = {1: "My body", 2: "The body changes", 3: "Sexuality and relationships",
               4: "For grown-ups"}
DRAFT = ("> **Draft.** Not reviewed by people who work with children yet – the texts below may change "
         "after the review.")


def lines(key):
    f = LOCALE / f"{key}.dialog"
    return [ln.strip() for ln in f.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")] if f.is_file() else []


def one(key, data=None):
    text = " / ".join(lines(key))
    for k, v in (data or {}).items():
        text = text.replace("{" + k + "}", str(v))
    return text


def first_voc(name):
    f = LOCALE / f"{name}.voc"
    return next((ln.strip() for ln in f.read_text(encoding="utf-8").splitlines()
                 if ln.strip() and not ln.startswith("#")), "") if f.is_file() else ""


def word(concept):
    """"what is a womb" -> "womb": the word, from the first way of asking for it."""
    asked = first_voc("concept_" + concept)
    w = re.sub(r"^(what (is|are|does) (an? |the )?)", "", asked).replace(" mean", "") or concept
    said = re.search(re.escape(w), one("concept_" + concept), re.IGNORECASE)
    return said.group(0) if said and said.group(0).isupper() else w


def cap(text):
    return text[:1].upper() + text[1:]


def topics_in_order():
    """[(level, engine id)] – the children's levels, then the grown-ups'."""
    from ovos_skill_body_teacher.engines import ADULT, LEVELS
    return [(n, eid) for n in sorted(LEVELS) for eid in LEVELS[n]] + [(4, eid) for eid in ADULT]


def fname(n, eid):
    return f"{n:02d}-{eid.replace('_', '-')}.md"


# ---- the generated chapters ------------------------------------------------------

def topic_page(n, level, e):
    from ovos_skill_body_teacher import CONCEPTS
    from ovos_skill_body_teacher import facts
    from ovos_skill_body_teacher.engines import PARTS, BodyParts
    eid = e.id
    say = ("how do I talk with my child about the body?" if level == 4
           else f"let's practise {first_voc('topic_' + eid)}")
    md = [f"# {n}. {one('topic_' + eid)}", "",
          f"*Level {level} – {LEVEL_NAMES[level] if level == 4 else f'{LEVEL_NAMES[level]} ({AGES[level]})'} · say \"{say}\"*",
          "", f"![The board at the start of the topic](../boards/{eid}.svg)", ""]
    md += ["## The teacher tells", ""]
    if isinstance(e, BodyParts):
        md += ["The teacher points at each part of the drawing and names it: " +
               ", ".join(one("part_" + p) for p in PARTS) + ".", ""]
    k = 1
    while lines(f"teach_{eid}_{k}"):
        md.append(f"> {one(f'teach_{eid}_{k}')}")
        md.append(">")
        k += 1
    if md[-1] == ">":
        md[-1] = ""
    md += ["## The questions", ""]
    if isinstance(e, BodyParts):
        md += [f"The teacher points, and asks: *{one('q_body_part')}* The child says the name; the teacher "
               f"says \"{one('step_part_is', {'part': '…'})}\" whatever the answer.", "",
               f"For the private parts: *{one('q_body_part_private')}* – **{one('part_private')}**. "
               "They are named, never drawn: the figure wears swimwear.", ""]
    else:
        md += ["The child answers yes or no; then the teacher says the answer and explains it – the *why* is the "
               "lesson. The first time, the teacher picks among the questions marked ●; once the topic has been gone "
               "through, among all of them. It asks as many as *Questions per topic* says, in a random order.",
               "", "| | Question | Answer | What the teacher says then |", "|---|---|---|---|"]
        for sid in sorted(e.BANK, key=lambda s: (not e.BANK[s][1], s)):
            right, basic = e.BANK[sid]
            md.append(f"| {'●' if basic else ''} | {one(f'q_{eid}_{sid}')} | **{cap(right)}** | "
                      f"{one(f'step_why_{eid}_{sid}')} |")
        md.append("")
    if lines("end_" + eid):
        md += [f"**The goodbye:** {one('end_' + eid)}", ""]
    if facts.TOPIC_FACTS.get(eid):
        example = facts.lines(eid, "DK") + facts.lines(eid, "US")
        md += ["## For the user's country", "",
               "After telling, the teacher says the facts for the country the assistant is set to "
               "(chapter 8). For Denmark and the US:", ""]
        md += [f"- {one(key, {k: (facts.grouped(v) if k == 'number' else country_name(v) if k == 'country' else v) for k, v in data.items()})}"
               for key, data in example]
        md.append("")
    words = [w for w, t in CONCEPTS.items() if t == eid]
    if words:
        md += ["## Words it explains", "",
               "When the teacher is on, these can be asked of the assistant – \"what is …?\" – and it answers:", ""]
        md += [f"- **{word(w)}** – {one('concept_' + w)}" for w in words]
        md.append("")
    return "\n".join(md)


def country_name(code):
    name = one(f"country_{str(code).lower()}")
    return name or code


def topics_index():
    md = ["# The topics", "", DRAFT, "",
          "Every topic, level by level, in the order the teacher takes them. Each page has the board, what the "
          "teacher tells, every question with its answer and what the teacher explains after it, the goodbye, "
          "the facts for the user's country where there are any, and the words it explains.", ""]
    current = None
    for n, (level, eid) in enumerate(topics_in_order(), 1):
        if level != current:
            head = LEVEL_NAMES[level] if level == 4 else f"{LEVEL_NAMES[level]} ({AGES[level]})"
            md += ["", f"## Level {level} – {head}", "", "| | Topic |", "|---|---|"]
            current = level
        md.append(f"| {n} | [{one('topic_' + eid)}](topics/{fname(n, eid)}) |")
    md += ["", "A topic above the chosen level gets one answer: *" + one("ask_grownup") + "*", ""]
    return "\n".join(md)


def words_page():
    from ovos_skill_body_teacher import CONCEPTS
    md = ["# Words the teacher explains", "", DRAFT, "",
          "When the teacher is on and *Answer questions* is set, the assistant answers \"what is …?\" for these "
          "words – only for the words within the chosen level. A word above the level gets: *" +
          one("ask_grownup") + "* After the answer it offers to learn more about the topic.", ""]
    for level, eid in topics_in_order():
        words = [w for w, t in CONCEPTS.items() if t == eid]
        if not words:
            continue
        md += [f"## {one('topic_' + eid)} (level {level})", "", "| Word | What the teacher says |", "|---|---|"]
        md += [f"| {word(w)} | {one('concept_' + w)} |" for w in words]
        md.append("")
    return "\n".join(md)


def facts_page():
    from ovos_skill_body_teacher import facts
    md = ["# Facts for your country", "", DRAFT, "",
          "Some topics end with facts that depend on the country the assistant is set to (`location` in "
          "mycroft.conf). They are in `countries.json`, each with a source and the date it was checked.", "",
          "| Topic | What is said |", "|---|---|"]
    names = {"age": "the age of consent", "advice": "where to get advice on sex and the body",
             "images": "where to get help with nude images"}
    for topic, kinds in facts.TOPIC_FACTS.items():
        md.append(f"| {one('topic_' + topic)} | {', '.join(names[k] for k in kinds)} |")
    md += ["", "## By country", "", "| Country | Age of consent | Advice | Help with images | Checked |",
           "|---|---|---|---|---|"]
    for code, c in sorted(facts.countries().items(), key=lambda kv: re.sub(r"^the ", "", country_name(kv[0]))):
        age = c.get("age_of_consent")
        age = f"{age[0]}–{age[1]} (by state)" if isinstance(age, list) else str(age or "–")
        age = f"[{age}]({c['age_source']})" if c.get("age_source") else age
        advice = "<br>".join(f"[{a['name']}]({a['source']}) ({a['ages']}) {facts.grouped(a['number'])}"
                             for a in c.get("advice", [])) or "–"
        images = "<br>".join(f"[{i['name']}]({i['source']}) "
                             f"{facts.grouped(i['number']) if i.get('number') else i.get('web', '')}"
                             for i in c.get("images", [])) or "–"
        md.append(f"| {cap(re.sub(r'^the ', '', country_name(code)))} | {age} | {advice} | {images} | {c.get('checked', '')} |")
    md += ["", "## Elsewhere", "",
           "A country without an entry, or with no line of a kind, gets the general sentence:", "",
           f"- *The age of consent:* {one('facts_age_unknown')}",
           f"- *Advice:* {one('facts_advice_none')}",
           f"- *Help with images:* {one('facts_images_none')}", "",
           "With an age of consent, the teacher adds: *" + one("facts_age_note") + "*", ""]
    return "\n".join(md)


def transcript_page():
    spec_path = ROOT / "tools" / "transcript.py"
    import importlib.util
    spec = importlib.util.spec_from_file_location("transcript", spec_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    text = module.transcript(LANG, topic="my_body", country="US")
    body = []
    for ln in text.splitlines():
        if not ln.startswith("- "):
            continue
        said = ln[2:]
        if said.startswith(one("answer_yes")[:-4]):        # "The answer is …" – the demo answering itself
            body += [f"> *{said}*", ">"]
        elif said.endswith("?"):
            body += [f"> **{said}**", ">"]
        else:
            body += [f"> {said}", ">"]
    body = body[:-1]
    md = ["# A lesson, word for word", "", DRAFT, "",
          "*My body is mine*, level 1, every word as the teacher says it in the demo. It tells, asks every "
          "question (in **bold**), says the answer itself (in *italics*) and explains. With a child the teacher "
          "waits for the answer instead, and says whether it was right. Then it explains just the same, whatever "
          "the child said. A real lesson asks as many questions as *Questions per topic* says.", ""]
    md += body
    return "\n".join(md)


# ---- the boards ------------------------------------------------------------------

def boards(skill):
    """docs/guide/boards/<topic>.svg – the board as the child sees it when the first question is asked."""
    from ovos_skill_body_teacher.engines import BodyParts, all_engines
    out = GUIDE / "boards"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for e in all_engines():
        if isinstance(e, BodyParts):
            drawing, question = {"picture": "body", "highlight": "knee"}, one("q_body_part")
        else:
            sid = sorted(e.BANK, key=lambda s: (not e.BANK[s][1], s))[0]
            drawing, question = e.PICTURES.get(sid), one(f"q_{e.id}_{sid}")
        board = {"title": one("topic_" + e.id), "lines": [one(f"teach_{e.id}_1") or "", question],
                 "drawing": drawing, "asking": True}
        (out / f"{e.id}.svg").write_text(skill.draw_board(board) + "\n", encoding="utf-8")


def make_skill():
    os.environ.setdefault("XDG_CONFIG_HOME", tempfile.mkdtemp())
    os.environ.setdefault("XDG_DATA_HOME", tempfile.mkdtemp())
    from ovos_utils.fakebus import FakeBus
    from ovos_utils.log import LOG
    LOG.set_level("ERROR")
    from ovos_skill_body_teacher import BodyTeacherSkill
    BodyTeacherSkill.__del__ = lambda self: None
    BodyTeacherSkill.lang = property(lambda self: LANG)
    skill = BodyTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-body-teacher.guide")
    skill.settings["learners_file"] = os.path.join(tempfile.mkdtemp(), "learners.json")
    skill.initialize()
    return skill


# ---- writing ---------------------------------------------------------------------

def generated() -> dict:
    """{path relative to docs/guide: text} – every chapter this script writes, except the transcript."""
    from ovos_skill_body_teacher.engines import all_engines
    engines = {e.id: e for e in all_engines()}
    out = {}
    for n, (level, eid) in enumerate(topics_in_order(), 1):
        out[f"topics/{fname(n, eid)}"] = topic_page(n, level, engines[eid])
    out["10-topics.md"] = topics_index()
    out["11-words-explained.md"] = words_page()
    out["12-facts-for-your-country.md"] = facts_page()
    return {k: v.rstrip() + "\n" for k, v in out.items()}


def build_markdown():
    shutil.rmtree(GUIDE / "topics", ignore_errors=True)
    (GUIDE / "topics").mkdir(parents=True)
    for path, text in generated().items():
        (GUIDE / path).write_text(text, encoding="utf-8")
    skill = make_skill()
    try:
        (GUIDE / "03-a-lesson-word-for-word.md").write_text(transcript_page().rstrip() + "\n", encoding="utf-8")
        boards(skill)
    finally:
        skill.shutdown()


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
body { font-family: "DejaVu Sans", "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #0b5c8f; page-break-before: always; margin-top: 0; }
h1.title { font-size: 30pt; margin-top: 50mm; page-break-before: avoid; }
h2 { font-size: 14pt; color: #0b5c8f; margin-top: 18pt; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0 12pt; }
th, td { border: 1px solid #d5dbe3; padding: 4pt 6pt; vertical-align: top; text-align: left; }
th { background: #eef3f8; }
blockquote { margin: 6pt 0; padding: 2pt 10pt; border-left: 3px solid #22a7f0; background: #f5f9fc; }
blockquote p { margin: 2pt 0; }
img { width: 100%; max-width: 160mm; margin: 4pt 0 8pt; }
h2, h3 { page-break-after: avoid; }
blockquote, tr, li, img { page-break-inside: avoid; }
code { background: #eef3f8; padding: 0 3pt; border-radius: 3px; }
a { color: #0b5c8f; text-decoration: none; }
"""


def build_pdf():
    import markdown
    chrome = os.environ.get("CHROME") or next(
        (shutil.which(c) for c in ("google-chrome", "chromium", "chromium-browser", "chrome", "microsoft-edge")
         if shutil.which(c)), None)
    if not chrome:
        sys.exit("The PDF needs Chrome or Chromium (or CHROME=<path>).")
    parts = []
    for f in sorted(p.name for p in GUIDE.iterdir() if re.match(r"\d\d-.*\.md$", p.name)):
        parts.append(GUIDE / f)
        if f == "10-topics.md":
            parts += sorted((GUIDE / "topics").glob("*.md"))
    body = []
    for path in parts:
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"\]\((topics/)?[^)]+\.md\)", "]()", text)
        text = text.replace("](../boards/", f"]({(GUIDE / 'boards').as_uri()}/")
        html = markdown.markdown(text.replace(" {.title}", ""), extensions=["tables"])
        if " {.title}" in text:
            html = html.replace("<h1>", "<h1 class='title'>", 1)
        body.append(html)
    html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Emkay's Body Teacher – a guide for parents "
            f"and teachers</title><style>{CSS}</style></head><body>" + "\n".join(body) + "</body></html>")
    tmp = Path(tempfile.mkdtemp())
    page = tmp / "guide.html"
    page.write_text(html, encoding="utf-8")
    out = GUIDE / "emkay-body-teacher-guide.pdf"
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", f"--user-data-dir={tmp}/profile", f"--print-to-pdf={out}",
                    page.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDF (needs Chrome or Chromium, and markdown)")
    args = ap.parse_args()
    build_markdown()
    print("wrote", GUIDE)
    if args.pdf:
        build_pdf()
