"""The engines, the texts and the curriculum, with teacher-core's own checks –
and the rules the texts must keep."""
import re
from pathlib import Path

import pytest

from ovos_teacher_core import curriculum
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale

from ovos_skill_body_teacher import facts, pictures
from ovos_skill_body_teacher.engines import ADULT, LEVELS, PARTS, all_engines

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
LANGS = sorted(p.name for p in LOCALE.iterdir() if p.is_dir())
#: written by hand; the others are machine translated from en-US with tools/translations.py
HANDWRITTEN = ["da-DK", "en-US"]
ENGINES = all_engines()
curriculum.load(str(ROOT / "curriculum"), ENGINES)   # the levels are in the YAML, as in the skill


@pytest.mark.parametrize("engine", ENGINES, ids=lambda e: e.id)
def test_engine(engine):
    assert check_engine(engine) == []


def test_texts():
    assert check_dialogs(ENGINES, str(LOCALE), LANGS) == []
    assert check_locale(str(LOCALE), LANGS) == []


def test_curriculum():
    assert check_curriculum(str(ROOT / "curriculum"), ENGINES) == []


def test_every_engine_is_in_a_level():
    assert sorted([e for topics in LEVELS.values() for e in topics] + ADULT) == sorted(e.id for e in ENGINES)


def test_the_levels_match_the_engines():
    by_id = {e.id: e for e in ENGINES}
    for level, topics in LEVELS.items():
        assert all(by_id[t].body_level == level for t in topics)
    assert all(by_id[t].body_level == 4 for t in ADULT)


@pytest.mark.parametrize("lang", LANGS)
def test_the_same_files_in_every_language(lang):
    names = {p.name for p in (LOCALE / "en-US").iterdir()}
    assert {p.name for p in (LOCALE / lang).iterdir()} == names


@pytest.mark.parametrize("lang", LANGS)
def test_every_dialog_is_marked_as_not_reviewed(lang):
    # until people who work with children have read them (REVIEW.md)
    for f in (LOCALE / lang).glob("*.dialog"):
        assert f.read_text(encoding="utf-8").startswith("# DRAFT"), f.name


@pytest.mark.parametrize("lang", LANGS)
def test_every_question_and_explanation_is_there(lang):
    d = LOCALE / lang
    for e in ENGINES:
        for sid in e.items():
            p = e.problem_for_item(sid)
            assert (d / f"q_{p.question}.dialog").is_file()
            for s in p.steps:
                assert (d / f"step_{s.key}.dialog").is_file()
    for part in PARTS:
        assert (d / f"part_{part}.dialog").is_file() and (d / f"choice_{part}.voc").is_file()


#: never ask about the child's own experiences, feelings for someone, or body
PRYING = {
    "da-DK": r"\b(har du nogensinde|har nogen|hvem har|hvad skete|hvordan har du det|hvor gør det ondt|"
             r"er du forelsket|hvem kan du lide)\b",
    "en-US": r"\b(have you ever|has anyone|who did|what happened|how do you feel|where does it hurt|"
             r"are you in love|who do you like)\b",
}


@pytest.mark.parametrize("lang", HANDWRITTEN)
def test_no_question_asks_about_the_child_itself(lang):
    for f in (LOCALE / lang).glob("q_*.dialog"):
        assert not re.search(PRYING[lang], f.read_text(encoding="utf-8").lower()), f.name


@pytest.mark.parametrize("lang", LANGS)
def test_never_assumes_the_parents_are_the_safe_grownups(lang):
    # "mum or dad – if you feel safe with them", never just "tell your parents"
    for f in (LOCALE / lang).glob("*.dialog"):
        text = f.read_text(encoding="utf-8").lower()
        if re.search(r"\b(mor eller far|mum or dad)\b", text):
            assert re.search(r"(hvis du er tryg ved dem|if you feel safe with them)", text), f.name
        assert not re.search(r"\b(sig det til dine forældre|tell your parents)\b", text), f.name


def test_the_pictures_draw():
    for drawing in [{"picture": "body", "highlight": p} for p in PARTS] + [
            {"picture": "hand"}, {"picture": "growing"}] + [
            e.PICTURES[k] for e in ENGINES if hasattr(e, "PICTURES") for k in e.PICTURES]:
        out = pictures.svg(drawing, 0, 0, 300, 400, words=lambda role: role)
        assert out.startswith("<g ") and out.endswith("</g>")


def test_the_private_parts_are_named_not_drawn():
    # the swimwear covers them; the ring shows where, and the words say what
    body = pictures.svg({"picture": "body", "highlight": "private"}, 0, 0, 400, 520)
    assert pictures.SWIM in body


# ---- the country facts -------------------------------------------------------------

def test_every_country_has_a_source_and_a_date():
    for cc, c in facts.countries().items():
        assert c.get("age_of_consent") and c.get("age_source", "").startswith("https://") and c.get("checked"), cc
        for line in c.get("advice", []) + c.get("images", []):
            assert line["source"].startswith("https://") and line["checked"], (cc, line["name"])
            assert line.get("number") or line.get("web"), (cc, line["name"])


def test_the_facts_for_denmark_the_us_and_elsewhere():
    assert facts.lines("consent", "DK")[0] == ("facts_age", {"country": "DK", "age": 15})
    assert facts.lines("consent", "us")[0][0] == "facts_age_range"
    assert facts.lines("consent", None) == [("facts_age_unknown", {})]
    assert [k for k, _ in facts.lines("protection", "DK")] == ["facts_advice", "facts_advice"]
    assert facts.lines("protection", "SE") == [("facts_advice_none", {})]
    assert facts.lines("images", "GB")[0][0] == "facts_images_web"
    assert facts.lines("online", "XX") == [("facts_images_none", {})]
    assert facts.lines("puberty", "DK") == []
    assert facts.grouped("70202281") == "70 20 22 81"


@pytest.mark.parametrize("lang", LANGS)
def test_every_country_and_fact_can_be_said(lang):
    d = LOCALE / lang
    for cc in facts.countries():
        assert (d / f"country_{cc.lower()}.dialog").is_file()
    for key in ("facts_age", "facts_age_range", "facts_age_unknown", "facts_age_note", "facts_advice",
                "facts_advice_none", "facts_images_phone", "facts_images_web", "facts_images_none"):
        assert (d / f"{key}.dialog").is_file()


@pytest.mark.parametrize("lang", LANGS)
def test_every_label_on_the_control_panel_has_a_text(lang):
    import json
    page = (ROOT / "controlpanel.json").read_text(encoding="utf-8")
    texts = json.loads((LOCALE / lang / "controlpanel.json").read_text(encoding="utf-8"))
    used = set(re.findall(r'"((?:body|teacher)\.[a-z_.0-9]+)"', page))      # common.* is the panel's own
    assert sorted(used - set(texts)) == []


@pytest.mark.parametrize("lang", HANDWRITTEN)
def test_the_review_sheets_are_up_to_date(lang):
    # python tools/review_sheet.py after changing a text
    import importlib.util
    spec = importlib.util.spec_from_file_location("review_sheet", ROOT / "tools" / "review_sheet.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert (ROOT / "docs" / "review" / f"{lang}.md").read_text(encoding="utf-8") == module.sheet(lang)


def test_the_transcript_tells_every_topic():
    import importlib.util
    spec = importlib.util.spec_from_file_location("transcript", ROOT / "tools" / "transcript.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    text = module.transcript("da-DK", level=1, country="DK")
    for topic in ("Kroppens dele", "Min krop er min", "Hvor kommer babyer fra", "Familier er forskellige",
                  "Tal med børn om krop og seksualitet"):
        assert f"## {topic}" in text
    assert "Puberteten" not in text                     # level 2 is not in level 1


@pytest.mark.parametrize("lang", sorted(set(LANGS) - set(HANDWRITTEN)))
def test_a_machine_translation_says_so_and_follows_en(lang):
    # python tools/translations.py after changing tools/translations/<lang>.json
    import json
    source = json.loads((ROOT / "tools" / "translations" / f"{lang}.json").read_text(encoding="utf-8"))
    for f in (LOCALE / lang).glob("*.dialog"):
        assert f.read_text(encoding="utf-8").startswith("# DRAFT – machine translated"), f.name
    keys = {k for k in source if not k.startswith("_")}
    assert keys == {f.name for f in (LOCALE / "en-US").iterdir() if f.name not in ("skill.json", "controlpanel.json")}
    for name, text in source.items():
        if name.startswith("_"):
            continue
        lines = [text] if isinstance(text, str) else text
        written = [line for line in (LOCALE / lang / name).read_text(encoding="utf-8").splitlines()
                   if line and not line.startswith("#")]
        assert written == lines, name


def test_the_guide_is_up_to_date():
    # python tools/make_guide.py --pdf after changing a text
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_guide", ROOT / "tools" / "make_guide.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for path, text in module.generated().items():
        assert (ROOT / "docs" / "guide" / path).read_text(encoding="utf-8") == text, path
