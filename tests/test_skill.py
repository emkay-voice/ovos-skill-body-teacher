"""The skill on a fake bus: off until a parent turns it on, locked without the
safety layer, and when on – a lesson that keeps nothing but "gone through"."""
import json

import pytest
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

import ovos_skill_body_teacher as body
from ovos_skill_body_teacher import BodyTeacherSkill


@pytest.fixture
def skill(tmp_path, monkeypatch):
    BodyTeacherSkill.__del__ = lambda self: None
    monkeypatch.setattr(BodyTeacherSkill, "lang", property(lambda self: "da-DK"))
    bus = FakeBus()
    s = BodyTeacherSkill(bus=bus, skill_id="ovos-skill-body-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers, s.asked_name = [], [], False
    s.say = lambda text, *a, **k: s.said.append(text)
    s.speak = lambda text, *a, **k: s.said.append(text)

    def get_response(dialog=None, *a, **k):
        s.asked_name = True                      # the body teacher never asks anything this way
        return None
    s.get_response = get_response
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.gui = None
    yield s
    s.shutdown()


def turn_on(skill, monkeypatch, level="1", safety=True):
    monkeypatch.setattr(body, "safety_layer_ready", lambda: safety)
    skill.settings["max_level"] = level
    skill._settings_changed()


def status(skill):
    got = []
    skill.bus.on("ovos.teacher.body.status.response",
                 lambda m: got.append((Message.deserialize(m) if isinstance(m, str) else m).data))
    skill.handle_status(Message("ovos.teacher.body.status"))
    return got[-1]["items"][0]["name"]


def text(skill):
    return " ".join(t for t in skill.said if isinstance(t, str))


# ---- off until a parent turns it on -------------------------------------------

def test_off_by_default(skill):
    assert skill.max_level == 0 and not skill.active and skill.state() == "off"
    assert skill._on == set()                    # no intents registered at all
    assert "lesson.intent" in skill._intents     # … but known, for when it is turned on
    assert "Slået fra" in status(skill)


def test_off_it_answers_nothing(skill):
    skill.handle_lesson(Message("x", {"utterance": "lær mig om kroppen"}))
    skill.handle_demo(Message("x", {}))
    assert skill.said == []
    assert skill.quick_answer("hvad er en livmoder") is None
    assert skill.concept("hvad er en livmoder") is None
    assert not skill.can_converse(Message("x", {"utterances": ["ja"]}))


def test_turned_on_but_no_safety_layer_is_locked(skill, monkeypatch):
    turn_on(skill, monkeypatch, safety=False)
    assert skill.state() == "locked" and not skill.active
    assert skill._on == set()
    assert "låst" in status(skill) and "teacher-core#20" in status(skill)
    skill.handle_lesson(Message("x", {"utterance": "lær mig om kroppen"}))
    assert skill.said == []
    assert skill.quick_answer("hvad er en livmoder") is None


def test_the_real_teacher_core_has_no_safety_layer_yet():
    # when teacher-core#20 lands this fails, and the lock opens by itself
    assert body.safety_layer_ready() is False


def test_on_registers_and_off_takes_away(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    assert skill.state() == "on" and {"lesson.intent", "demo.intent", "switch_learner.intent"} <= skill._on
    assert "niveau 1" in status(skill)
    skill.settings["max_level"] = "0"
    skill._settings_changed()
    assert skill._on == set() and not skill.active


@pytest.mark.parametrize("value", [None, "", "x", "-3"])
def test_a_strange_setting_is_off(skill, value):
    skill.settings["max_level"] = value
    assert skill.max_level == 0


def test_a_level_above_what_exists_is_the_highest(skill):
    skill.settings["max_level"] = "4"
    assert skill.max_level == 1


# ---- when on -----------------------------------------------------------------------

def test_a_lesson_on_my_body(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    skill.answers = ["ja", "nej", "ja", "ved ikke"]
    skill.handle_lesson(Message("x", {"utterance": "lad os øve min krop er min"}))
    t = text(skill)
    assert "Din krop er din" in t and "voksen, du er tryg ved" in t
    assert not skill.asked_name


def test_it_keeps_only_that_a_topic_was_gone_through(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    learner = skill.progress.add("Ida", "g1")
    skill.progress.save()
    skill.answers = ["hovedet", "maven", "foden", "knæet"]
    skill.handle_lesson(Message("x", {"utterance": "lær mig om kroppens dele"}))
    st = learner["teachers"]["body"]["body_parts"]
    assert st["covered_at"] > 0
    assert st["levels"] == {} and st["mistakes"] == {}      # no answers, no scores
    with open(skill.settings["learners_file"], encoding="utf-8") as f:
        saved = json.load(f)
    assert "hovedet" not in json.dumps(saved, ensure_ascii=False)


def test_stopped_half_way_keeps_nothing(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    learner = skill.progress.add("Ida", "g1")
    skill.answers = ["stop"]
    skill.handle_lesson(Message("x", {"utterance": "lær mig om familier"}))
    assert not learner.get("teachers", {}).get("body", {}).get("families", {}).get("covered_at")


def test_body_parts_are_heard_by_name(skill, monkeypatch):
    from ovos_skill_body_teacher.engines import BodyParts
    p = BodyParts().problem_for_item("knee")
    assert skill.parse_answer("det er knæet", p, "da-DK") == "knee"
    assert skill.parse_answer("de private dele", BodyParts().problem_for_item("private"), "da-DK") == "private"
    assert skill.parse_answer("bananer", p, "da-DK") is None


def test_words_within_the_level_only(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    assert skill.concept("hvad er en livmoder") == ("womb", "babies")
    qa = skill.quick_answer("hvad er en plejefamilie")
    assert qa and "plejefamilie" in qa["answer"].lower()
    assert skill.quick_answer("hvad er sex") is None              # not in level 1
    assert skill.quick_answer("hvorfor er min penis rød") is None  # not a word explained: not ours


def test_the_demo_shows_every_topic_and_keeps_nothing(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    learner = skill.progress.add("Ida", "g1")
    skill.settings["demo_pause"] = 0
    skill.handle_demo(Message("x", {}))
    t = text(skill)
    for topic in ("Kroppens dele", "Min krop er min", "Hvor kommer babyer fra", "Familier er forskellige"):
        assert topic in t
    assert not learner.get("teachers", {}).get("body")


def test_the_board_says_it_is_a_draft_and_shows_the_picture(skill):
    svg = skill.draw_board({"title": "Kroppens dele", "lines": ["Det her er knæet."], "current": "Det her er knæet.",
                            "drawing": {"picture": "body", "highlight": "knee"}})
    assert "ikke gennemset af fagfolk" in svg and "translate(" in svg
    plain = skill.draw_board({"title": "Kroppen", "lines": ["Hej"], "current": "Hej"})
    assert "ikke gennemset af fagfolk" in plain
