"""How the body teacher teaches a topic.

Not teacher-core's lesson with levels, scores and reviews: here nothing is
graded and nothing about the child's answers is kept. A topic goes:

1. The teacher tells – calm, short sentences, the picture on the board.
   ``teach_<topic>_1``, ``teach_<topic>_2`` … (and for the body, it points at
   each part while saying its name).
2. A few questions about made-up situations or facts ("may you say no to a
   hug?"). Whatever the answer, the teacher says *why* – that is the lesson.
3. A short goodbye, ``end_<topic>``.

The only thing remembered is that the topic was gone through (``covered_at``
for the learner who is current, if there is one) – and only when it was
finished. A demo ("show me the body teacher's examples") says the questions
and the answers without asking anything, and remembers nothing.

The text in and text out is teacher-core's Session, so its safety layer
(docs/safety.md) hears every answer the child gives here too.
"""
import time
from typing import Callable, List, Optional

from ovos_teacher_core.lesson import Session, Teacher

from .engines import BodyParts, PARTS


def covered_at(learner: Optional[dict], teacher: str, eid: str) -> int:
    """When ``learner`` last went through the topic (0: never) – without
    adding anything to the learner."""
    return ((learner or {}).get("teachers", {}).get(teacher, {}).get(eid) or {}).get("covered_at") or 0


class BodyLesson(Session):
    """One topic – or, in a demo, several one after the other."""

    def __init__(self, teacher: Teacher, engine_ids: List[str], learner: Optional[dict] = None,
                 count: int = 4, which: str = "basic", demo: bool = False, seed: Optional[int] = None,
                 facts: Optional[Callable[[str], list]] = None):
        super().__init__(teacher, seed)
        self.facts = facts or (lambda topic: [])   # the user's country: age of consent, where to get help
        self.topics = [teacher.engines[e] for e in engine_ids]
        self.engine = self.topics[0]
        self.learner = learner
        self.count = count
        self.which = which
        self.demo = demo
        self.listening = not demo
        self.covered: List[str] = []       # the topics gone through to the end

    # ---- the parts -----------------------------------------------------------
    @property
    def eid(self):
        return self.engine.id

    def _topic(self):
        return self.r.line("topic_" + self.eid)

    def _show(self, drawing):
        """Put a picture on the board for the lines that come next."""
        self.board.drawing = drawing

    def _teach(self):
        """``teach_<topic>_1``, ``_2`` …: told, with the picture."""
        if isinstance(self.engine, BodyParts):
            for part in PARTS:
                if part == "private":
                    continue
                self._show({"picture": "body", "highlight": part})
                self.say("part_is", {"part": part})
            self._show({"picture": "body", "highlight": "private"})
        else:
            first = self.engine.problem_for_item(self.engine.items()[0])
            self._show(first.drawing)
        n = 1
        while self.r.has(f"teach_{self.eid}_{n}"):
            self.say(f"teach_{self.eid}_{n}")
            n += 1
        for key, data in self.facts(self.eid):      # what is true where the user lives
            self.say(key, data)

    def _questions(self):
        # the first questions the first time; all of them once the topic has been gone through
        which = self.which
        if covered_at(self.learner, self.t.id, self.eid):
            which = "more"
        items = self.engine.items(which)
        self.rng.shuffle(items)
        return items[:self.count]

    def _ask_one(self, p):
        """Ask, hear, and explain – whatever the answer was."""
        self.board.clear(self._topic(), p.drawing)
        question = self.r.pair("q_" + p.question, p.data)
        if self.demo:
            self._emit(question)
            self.say("answer_" + (p.answer if p.answer in ("yes", "no") else "part"), p.data)
        else:
            kind, value = yield from self.ask(question, p)
            right = kind == "answer" and self.engine.check(p, value).right
            if isinstance(self.engine, BodyParts):
                self.say("right_part" if right else "part_is", p.data)
                return
            if right:
                self.say("right")
            elif kind == "answer":
                self.say("think_again")
            else:
                self.say("lets_hear")
        if not isinstance(self.engine, BodyParts):      # the name was the answer: nothing more to say
            for s in p.steps:
                self.say("step_" + s.key, s.data)

    # ---- the lesson ------------------------------------------------------------
    def _run(self):
        for engine in self.topics:
            self.engine = engine
            if self.demo and engine is not self.topics[0]:
                yield
            self.board.clear(self._topic())
            self.say("demo_topic_body" if self.demo else "begin", {"topic": self._topic()})
            self._teach()
            if self.demo:
                yield
            else:
                own = "questions_intro_" + self.eid
                self.say(own if self.r.has(own) else "questions_intro")
            for sid in self._questions():
                p = self.engine.problem_for_item(sid)
                yield from self._ask_one(p)
                if self.demo:
                    yield
            self.board.clear(self._topic())
            if self.r.has("end_" + self.eid):
                self.say("end_" + self.eid)
            self.covered.append(self.eid)

    def _finish(self, stopped=False):
        if self.done:
            return
        self.done = True
        if self.covered and not self.demo and self.learner is not None:
            for eid in self.covered:
                self.t.progress.state(self.learner, self.t.id, eid)["covered_at"] = int(time.time())
            self.t.progress.save()
        self.say("bye_body")
