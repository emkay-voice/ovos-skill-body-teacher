"""Body Teacher (working name): the body, families and – later – puberty,
relationships and sexuality, taught calmly and factually, as at school.

Built on ovos-teacher-core. What makes it different from the other teachers:

* **Off until a parent turns it on.** In the control panel a parent chooses
  the highest level, by the child's age. Until then the skill registers none
  of its intents, answers no questions in OVOS' common query and does nothing
  on the bus – the topic is simply not its to answer.
* **On top of the safety layer.** teacher-core's safety layer (docs/safety.md)
  listens in every lesson here too, and takes over if a child tells something
  serious. It is never behind the parent's switch: "I need help" works even
  when the teacher is off.
* **Nothing about the child is kept.** No scores, no answers, no levels –
  only that a topic was gone through (lesson.py). It never asks about the
  child's own body, feelings or experiences, and it doesn't ask for a name.
* **Not reviewed yet.** Every text is a draft until people who work with
  children have read it (REVIEW.md); the board says so.
"""
from os.path import dirname, join

from ovos_teacher_core import board as _board
from ovos_teacher_core.skill import TeacherSkill
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from . import facts, pictures
from .engines import ADULT, LEVELS, PARTS, all_engines
from .lesson import BodyLesson, covered_at

#: the words that are a concept of their own, and the topic an example comes from
CONCEPTS = {
    # level 1
    "penis": "body_parts", "vulva": "body_parts", "testicles": "body_parts", "navel": "body_parts",
    "private_parts": "body_parts", "womb": "babies", "foster_family": "families",
    # level 2
    "puberty": "puberty", "hormones": "puberty", "wet_dream": "puberty", "period": "periods",
    "consent": "boundaries", "grooming": "online",
    # level 3
    "heterosexual": "identity", "homosexual": "identity", "bisexual": "identity", "asexual": "identity",
    "transgender": "identity", "nonbinary": "identity", "age_of_consent": "consent", "condom": "protection",
    "contraception": "protection", "the_pill": "protection", "sti": "protection", "chlamydia": "protection",
    "sextortion": "images",
}
#: teacher-core's intents that are never behind the parent's switch
ALWAYS = ("safety_help",)
#: the families' words under the figures
ROLES = ("mum", "dad", "parent", "grownup", "grandma", "grandpa", "foster_parent", "child")
#: anonymous questions ("can I ask you something?") are for the oldest
ASK_FROM_LEVEL = 3


class BodyTeacherSkill(TeacherSkill):
    teacher_id = "body"
    practice_count = 4

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: no network needed at any time
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    def __init__(self, *args, **kwargs):
        self._intents = {}          # intent file -> handler: what would be registered when turned on
        self._core_intents = {}     # teacher-core's shared intents ("it's Sofie's turn")
        self._on = set()            # what is registered right now
        super().__init__(*args, **kwargs)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    @property
    def locale_root(self):
        return join(dirname(__file__), "locale")

    def make_engines(self):
        return all_engines()

    def initialize(self):
        super().initialize()
        self.register_intent_file("ask.intent", self.handle_ask)      # behind the switch, like the rest
        self.add_event("ovos.teacher.body.status", self.handle_status)
        self.settings_change_callback = self._settings_changed
        self._apply_gate()

    # ---- the parent's switch -------------------------------------------------------
    @property
    def max_level(self) -> int:
        """The highest level a parent chose in the control panel; 0: off."""
        try:
            level = int(self.settings.get("max_level") or 0)
        except (TypeError, ValueError):
            return 0
        return min(max(level, 0), max(LEVELS))       # the grown-ups' level is not on the ladder

    @property
    def active(self) -> bool:
        return self.max_level > 0

    def state(self) -> str:
        return "on" if self.active else "off"

    def allowed_topics(self):
        """The topics of every level up to the parent's choice – and the
        grown-ups' level, which is on whenever the teacher is."""
        if not self.active:
            return []
        return [e for level in sorted(LEVELS) if level <= self.max_level for e in LEVELS[level]] + list(ADULT)

    def country(self):
        from ovos_teacher_core.safety import country_of
        try:
            return country_of(self.location)
        except Exception:  # noqa: BLE001 – no location: the general sentences
            return None

    def _lesson_for(self, topics, learner, **kwargs):
        country = self.country()
        return BodyLesson(self._teacher(), topics, learner, facts=lambda topic: facts.lines(topic, country),
                          count=int(self.settings.get("practice_count", self.practice_count)), **kwargs)

    def register_intent_file(self, intent_file, handler, *args, **kwargs):
        if handler is None:            # ovos-workshop's own re-enabling
            return super().register_intent_file(intent_file, handler, *args, **kwargs)
        self._intents[intent_file] = handler
        if self.active:
            super().register_intent_file(intent_file, handler, *args, **kwargs)
            self._on.add(intent_file)

    def _register_core_intent(self, name, handler):
        if name in ALWAYS:                   # the safety layer is never switched off
            return super()._register_core_intent(name, handler)
        self._core_intents[name] = handler
        if self.active:
            super()._register_core_intent(name, handler)
            self._on.add(f"{name}.intent")

    def _apply_gate(self):
        """Register the intents when the teacher is on; take them away when not."""
        if self.active:
            for name, handler in self._intents.items():
                if name not in self._on:
                    super().register_intent_file(name, handler)
                    self._on.add(name)
            for name, handler in self._core_intents.items():
                if f"{name}.intent" not in self._on:
                    super()._register_core_intent(name, handler)
                    self._on.add(f"{name}.intent")
            return
        for name in list(self._on):
            self.intent_service.remove_intent(name)
            self.remove_event(f"{self.skill_id}:{name}")
            self._on.discard(name)
        if self._session is not None:
            self.stop()

    def _settings_changed(self, *_):
        self.replace_skills()
        self._apply_gate()
        self.announce()                    # the teacher pipeline: on or off, and which topics
        self.log.info(f"{self.skill_id}: {self.state()}, level {self.max_level}")

    def handle_status(self, message):
        """The control panel's status line: off, or on and up to which level."""
        r = self._teacher().renderer
        state = self.state()
        self.bus.emit(message.response({"items": [{"name": r.line("status_" + state, {"level": self.max_level})}]}))

    # ---- everything the teacher does is behind the switch ----------------------
    def pipeline_open(self) -> bool:
        """The teacher pipeline sends nothing here while a parent has it switched off."""
        return self.active

    def announced_engines(self):
        """Only the topics up to the level the parent chose."""
        return [e for e in self.allowed_topics() if e in self.engines]

    def can_converse(self, message=None) -> bool:
        return self.active and super().can_converse(message)

    def quick_answer(self, utterance):
        if not self.active:
            return None
        return super().quick_answer(utterance)

    def handle_lesson(self, message):
        if not self.active:
            return
        topic = self.topic_in(message.data.get("topic") or message.data.get("utterance") or "")
        topics = self.allowed_topics()
        if topic and topic not in topics:
            # above the level the parent chose
            self._say("ask_grownup")
            return
        learner = self._learner(ask=False)
        if not topic:
            # the one gone through longest ago (or never) – the grown-ups' only when asked for
            ladder = [e for e in topics if e not in ADULT]
            topic = min(ladder, key=lambda e: (covered_at(learner, self.teacher_id, e), ladder.index(e)))
        if not self.can_teach(topic):
            self._say("needs_screen", {"topic": self._teacher().renderer.line("topic_" + topic)})
            return
        self.run(self._lesson_for([topic], learner))

    def handle_demo(self, message):
        """"Show me the body teacher's examples": every topic the parent turned
        on, told and with the questions answered – nobody is asked, nothing kept."""
        if not self.active:
            return
        topic = self.topic_in(message.data.get("topic") or "")
        topics = [topic] if topic in self.allowed_topics() else self.allowed_topics()
        topics = [t for t in topics if self.can_teach(t)]
        if topics:
            lesson = self._lesson_for(topics, None, which="more", demo=True)
            lesson.count = 99
            self.run(lesson)

    # ---- words the teacher explains (also in the common query) ------------------
    def concept(self, utterance):
        if not self.active:
            return None
        said = f" {(utterance or '').lower().strip(' .!?')} "
        for name, eid in CONCEPTS.items():
            if eid in self.allowed_topics() and any(f" {p.lower()} " in said
                                                     for p in self.voc_list(f"concept_{name}") or []):
                return name, eid
        return None

    def after_answer(self, data):
        # yes to "shall we learn more about it?": the topic the word belongs to
        if self.active and data.get("engine") in self.allowed_topics():
            self.run(self._lesson_for([data["engine"]], self._learner(ask=False)))

    # ---- ask anonymously (level 3) -------------------------------------------
    def handle_ask(self, message):
        """"Can I ask you something private?": the question is answered from
        the teacher's own texts, within the level – and kept nowhere. Anything
        serious goes to the safety layer first. Below level 3: ask a grown-up."""
        if not self.active:
            return
        if self.max_level < ASK_FROM_LEVEL:
            self._say("ask_grownup")
            return
        r = self._teacher().renderer
        said = self.get_response(r.line("ask_what")) or ""
        s = self.safety()
        kind = s.heard(said)
        if kind:
            self.say_safety(kind, s.danger(said))
            return
        found = self.concept(said)
        if found:
            self._say("concept_" + found[0])
            return
        self._say("ask_unknown")
        for key, data in facts.lines("protection", self.country()):
            self._say(key, data)

    # ---- how values are said and heard ---------------------------------------
    def say_value(self, value, field, lang):
        if field == "part" and value in PARTS:
            return self._teacher_words(lang).line(f"part_{value}")
        if field == "country" and value:
            words = self._teacher_words(lang)
            key = f"country_{str(value).lower()}"
            return words.line(key) if words.has(key) else str(value)
        if field == "number" and value:
            from ovos_teacher_core.safety import said_number
            return said_number(facts.grouped(str(value)))
        return None

    def write_value(self, value, field, lang):
        if field == "number" and value:
            return facts.grouped(str(value))
        return None

    def _teacher_words(self, lang):
        if not hasattr(self, "_words"):
            self._words = {}
        if lang not in self._words:
            from ovos_teacher_core.speech import Renderer
            self._words[lang] = Renderer(lang, [self.locale_root])
        return self._words[lang]

    def parse_answer(self, utterance, problem, lang):
        """A part of the body by its name ("det er knæet"); yes and no are
        teacher-core's. The last name said wins."""
        if problem is None:
            return super().parse_answer(utterance, problem, lang)
        said = f" {(utterance or '').lower().strip(' .!?')} "
        found = []
        for choice in problem.choices or []:
            for phrase in self.voc_list(f"choice_{choice}") or []:
                at = said.rfind(f" {phrase.lower()} ")
                if at >= 0:
                    found.append((at, choice))
        return max(found)[1] if found else None

    # ---- the board: the picture on the left, the words on the right ------------
    def draw_board(self, board: dict) -> str:
        """teacher-core's board – with the picture on the left when there is
        one, and always the line saying the texts are a draft."""
        r = self._teacher().renderer
        drawing = board.get("drawing")
        width, height = 960, 600
        if drawing:
            words = lambda role: r.line(f"role_{role}") if role in ROLES else None
            out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
                   f'<rect width="{width}" height="{height}" fill="{_board.BACKGROUND}"/>'
                   f'<rect x="16" y="16" width="356" height="{height - 32}" rx="28" fill="{_board.CARD}" '
                   f'stroke="{_board.LINE}" stroke-width="3"/>'
                   f'{pictures.svg(drawing, 36, 36, 316, height - 110, words)}'
                   f'{_words_panel(board, 388, width - 404, height)}</svg>')
        else:
            out = _board.svg(board, width, height)
        note = _escape(r.line("not_reviewed"))
        return out.replace("</svg>", f'<text x="{width / 2}" y="{height - 26}" {FONT} font-size="20" '
                                     f'fill="{_board.AMBER}" text-anchor="middle">{note}</text></svg>')

    # ---- the staff room: only which topics were gone through --------------------
    def section(self, learner) -> dict:
        r = self._teacher().renderer
        mine = learner.get("teachers", {}).get(self.teacher_id, {})
        topics = [{"title": r.line("topic_" + eid), "full": True, "last_seen": st.get("covered_at")}
                  for eid, st in mine.items() if eid in self.engines and st.get("covered_at")]
        return {"teacher": self.teacher_id, "title": r.line("subject"), "topics": topics}

    def publish_sections(self, learners=None):
        if self.active:
            super().publish_sections(learners)


FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'


def _words_panel(board, x, w, height) -> str:
    """The board's words in a card of width ``w`` at ``x``: the title made to
    fit, the newest line lit up – as teacher-core's board, only narrower."""
    from textwrap import wrap
    pad, size = 28, 30
    out = [f'<rect x="{x}" y="16" width="{w}" height="{height - 32}" rx="28" fill="{_board.CARD}" '
           f'stroke="{_board.LINE}" stroke-width="3"/>']
    y = 96
    title = board.get("title") or ""
    if title:
        tsize = min(56, int((w - 2 * pad) / (0.62 * max(len(title), 1))))
        out.append(f'<text x="{x + w / 2}" y="{y}" {FONT} font-size="{tsize}" font-weight="bold" '
                   f'fill="{_board.TEXT}" text-anchor="middle">{_escape(title)}</text>')
        y += 28
        out.append(f'<line x1="{x + pad}" y1="{y}" x2="{x + w - pad}" y2="{y}" stroke="{_board.LINE}" '
                   f'stroke-width="3"/>')
    lines = board.get("lines") or []
    chars = int((w - 2 * pad) / (size * 0.56))
    rows = [(part, i == len(lines) - 1) for i, line in enumerate(lines) for part in (wrap(line, chars) or [""])]
    room = int((height - y - 70) / (size * 1.4))
    for text, newest in rows[-room:] if room > 0 else []:
        y += int(size * 1.4)
        colour = (_board.AMBER if board.get("asking") else _board.ACCENT) if newest else _board.DIM
        weight = ' font-weight="bold"' if newest else ""
        out.append(f'<text x="{x + pad}" y="{y}" {FONT} font-size="{size}"{weight} fill="{colour}">'
                   f'{_escape(text)}</text>')
    return "".join(out)


def _escape(text):
    from html import escape
    return escape(text or "")
