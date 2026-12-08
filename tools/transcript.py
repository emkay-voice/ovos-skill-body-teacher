"""Print what the teacher says, topic by topic – as in the demo, every question
with its answer and explanation, and the facts for a country.

    pip install -e . && python tools/transcript.py                 # Danish, every level, Denmark
    python tools/transcript.py --lang en-US --country GB --level 2
    python tools/transcript.py --topic consent --country US

No assistant is needed: the lessons are text in, text out (teacher-core's Session).
"""
import argparse
import os
import tempfile

LANG_COUNTRY = {"da-DK": "DK", "en-US": "US"}


def transcript(lang: str, level: int = 3, topic: str = None, country: str = None) -> str:
    os.environ.setdefault("XDG_CONFIG_HOME", tempfile.mkdtemp())
    os.environ.setdefault("XDG_DATA_HOME", tempfile.mkdtemp())
    from ovos_utils.fakebus import FakeBus
    from ovos_utils.log import LOG
    LOG.set_level("ERROR")
    from ovos_skill_body_teacher import BodyTeacherSkill, facts
    from ovos_skill_body_teacher.engines import ADULT, LEVELS
    from ovos_skill_body_teacher.lesson import BodyLesson

    BodyTeacherSkill.__del__ = lambda self: None
    BodyTeacherSkill.lang = property(lambda self: lang)
    skill = BodyTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-body-teacher.transcript")
    skill.settings["learners_file"] = os.path.join(tempfile.mkdtemp(), "learners.json")
    skill.initialize()
    country = (country or LANG_COUNTRY.get(lang) or "").upper() or None
    r = skill._teacher().renderer
    topics = [topic] if topic else [e for n in sorted(LEVELS) if n <= level for e in LEVELS[n]] + list(ADULT)
    out = []
    for eid in topics:
        lesson = BodyLesson(skill._teacher(), [eid], None, which="more", demo=True, count=99, seed=1,
                            facts=lambda t: facts.lines(t, country))
        out += [f"## {r.line('topic_' + eid)}", ""]
        turn = lesson.start()
        while True:
            out += [f"- {line}" for line in turn.lines]
            if turn.done:
                break
            turn = lesson.respond(None)
        out.append("")
    skill.shutdown()
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lang", default="da-DK")
    ap.add_argument("--level", type=int, default=3, help="the highest level (1–3); the grown-ups' level is always in")
    ap.add_argument("--topic", help="one topic, e.g. consent")
    ap.add_argument("--country", help="ISO code for the country facts, e.g. DK, GB, US")
    a = ap.parse_args()
    print(transcript(a.lang, a.level, a.topic, a.country))


if __name__ == "__main__":
    main()
