"""The skill on a fake bus: off until a parent turns it on, the safety layer
always there, and when on – a lesson that keeps nothing but "gone through"."""
import json

import pytest
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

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


def turn_on(skill, monkeypatch, level="1"):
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


def test_the_safety_layer_is_never_behind_the_switch(skill):
    # off, nothing of the subject – but "I need help" is there (teacher-core's safety_help)
    registered = [i[0] for i in skill.intent_service.registered_intents]
    assert "safety_help.intent" in registered
    assert "lesson.intent" not in registered


def test_on_registers_and_off_takes_away(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    assert skill.state() == "on" and {"lesson.intent", "demo.intent", "switch_learner.intent"} <= skill._on
    assert "safety_help.intent" not in skill._on        # registered from the start, never taken away
    assert "niveau 1" in status(skill)
    skill.settings["max_level"] = "0"
    skill._settings_changed()
    assert skill._on == set() and not skill.active
    assert "safety_help.intent" in [i[0] for i in skill.intent_service.registered_intents]


@pytest.mark.parametrize("value", [None, "", "x", "-3"])
def test_a_strange_setting_is_off(skill, value):
    skill.settings["max_level"] = value
    assert skill.max_level == 0


def test_a_level_above_what_exists_is_the_highest(skill):
    skill.settings["max_level"] = "4"            # the grown-ups' level is not a step on the ladder
    assert skill.max_level == 3


def test_each_level_brings_its_topics_and_the_grownups_always(skill, monkeypatch):
    turn_on(skill, monkeypatch, "1")
    assert "puberty" not in skill.allowed_topics() and "adult_talk" in skill.allowed_topics()
    turn_on(skill, monkeypatch, "2")
    assert "puberty" in skill.allowed_topics() and "consent" not in skill.allowed_topics()
    turn_on(skill, monkeypatch, "3")
    assert {"body_parts", "online", "porn", "adult_talk"} <= set(skill.allowed_topics())


def test_a_topic_above_the_level_is_for_a_grownup(skill, monkeypatch):
    turn_on(skill, monkeypatch, "1")
    skill.handle_lesson(Message("x", {"utterance": "lær mig om prævention"}))
    assert text(skill) == "Det er et godt spørgsmål at stille en voksen, du er tryg ved."
    assert skill.concept("hvad er et kondom") is None
    assert skill.quick_answer("hvad er et kondom") is None


def test_not_asked_for_a_topic_it_never_picks_the_grownups(skill, monkeypatch):
    turn_on(skill, monkeypatch, "1")
    skill.answers = ["ja"] * 10
    for _ in range(5):
        skill.handle_lesson(Message("x", {"utterance": "lær mig om kroppen"}))
    assert "Tal med børn om krop" not in text(skill)


def test_level_3_tells_the_age_of_consent_where_the_user_lives(skill, monkeypatch):
    turn_on(skill, monkeypatch, "3")
    monkeypatch.setattr(BodyTeacherSkill, "location", property(lambda self: {"city": {"state": {"country": {"code": "DK"}}}}))
    skill.answers = ["ja"] * 8
    skill.handle_lesson(Message("x", {"utterance": "lær mig om samtykke"}))
    assert "I Danmark er den seksuelle lavalder 15 år." in text(skill)


def test_level_3_says_where_to_get_advice(skill, monkeypatch):
    turn_on(skill, monkeypatch, "3")
    monkeypatch.setattr(BodyTeacherSkill, "location", property(lambda self: {"city": {"state": {"country": {"code": "DK"}}}}))
    skill.answers = ["ja"] * 8
    skill.handle_lesson(Message("x", {"utterance": "lær mig om prævention"}))
    assert "Sexlinien" in text(skill) and "7 0, 2 0, 2 2, 6 6" in text(skill)


def test_ask_anonymously_is_for_level_3(skill, monkeypatch):
    turn_on(skill, monkeypatch, "2")
    skill.handle_ask(Message("x", {}))
    assert text(skill) == "Det er et godt spørgsmål at stille en voksen, du er tryg ved."


def test_ask_anonymously_answers_and_keeps_nothing(skill, monkeypatch):
    turn_on(skill, monkeypatch, "3")
    skill.get_response = lambda *a, **k: "hvad er klamydia"
    skill.handle_ask(Message("x", {}))
    assert "Klamydia er en almindelig kønssygdom" in text(skill)
    assert "klamydia" not in json.dumps(skill.progress.data, ensure_ascii=False).lower()


def test_ask_anonymously_goes_to_the_safety_layer_first(skill, monkeypatch):
    turn_on(skill, monkeypatch, "3")
    skill.get_response = lambda *a, **k: "min kæreste slår mig"
    shown = []
    skill.say_safety = lambda kind, danger=False: shown.append(kind)
    skill.handle_ask(Message("x", {}))
    assert shown == ["hurt"]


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


def test_a_child_telling_something_serious_stops_the_lesson_and_nothing_is_kept(skill, monkeypatch):
    turn_on(skill, monkeypatch)
    learner = skill.progress.add("Ida", "g1")
    skill.answers = ["ja", "min onkel slår mig"]
    skill.handle_lesson(Message("x", {"utterance": "lad os øve min krop er min"}))
    t = text(skill)
    assert "Vi stopper lektionen nu" in t and "ring" in t        # teacher-core's safety layer took over
    assert "Tak, fordi du var med" not in t                       # no bye, no summary
    assert not learner.get("teachers", {}).get("body", {}).get("my_body", {}).get("covered_at")
    assert "slår" not in json.dumps(skill.progress.data, ensure_ascii=False)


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
