"""The body teacher's engines. They know no language: ids in, ids out – the
teacher's dialogs say them.

Level 1, "My body" (about age 4–8):

* ``body_parts`` – the body's proper names, on a neutral drawing: the teacher
  points, the child says the name.
* ``my_body`` – my body is mine: you may say no, you ask others first, and you
  may always tell a grown-up you feel safe with.
* ``babies`` – where babies come from, in one simple sentence.
* ``families`` – families are different.

Every question is about a made-up situation or a fact – never about the
child's own body, feelings or experiences. Each engine has a ``body_level``:
the teacher only uses the engines at or below the level a parent chose.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, SCREEN, VOICE, Engine, Param, Problem, Step

YES, NO = "yes", "no"

#: the parts the teacher points at on the drawing, in the order it shows them.
#: "private" is the parts the swimsuit covers – named, never drawn.
PARTS = ["head", "shoulder", "arm", "elbow", "hand", "tummy", "navel", "private", "knee", "leg", "foot"]
#: the ones asked the youngest; the rest come in "more"
BASIC_PARTS = ["head", "arm", "hand", "tummy", "knee", "foot", "private"]


class BodyEngine(Engine):
    body_level = 1
    grade_from, grade_to = "p4", "g2"
    levels = []   # curriculum/levels/<engine>.yaml


class BodyParts(BodyEngine):
    """Point at a part of the body on the drawing: what is it called?"""
    id = "body_parts"
    voice_fit = SCREEN     # the teacher points on the picture
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]

    def make(self, params, rng):
        pool = BASIC_PARTS if params["set"] == "basic" else PARTS
        return self.problem_for_item(rng.choice(pool))

    def items(self, which="more"):
        return list(BASIC_PARTS if which == "basic" else PARTS)

    def problem_for_item(self, part) -> Problem:
        question = "body_part_private" if part == "private" else "body_part"
        return Problem(question=question, data={"part": part}, answer=part, kind=CHOICE, choices=list(PARTS),
                       display="?", drawing={"picture": "body", "highlight": part},
                       steps=[Step("part_is", {"part": part})])


class YesNoEngine(BodyEngine):
    """A bank of yes-or-no questions by id, each with its right answer and a
    "why", which is the lesson. ``basic`` asks the first ones, ``more`` all."""
    voice_fit = VOICE
    #: id -> (right answer, in the basic set)
    BANK = {}
    #: id -> what the board shows while it is asked
    PICTURES = {}
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]

    def items(self, which="more"):
        return [k for k, (_, basic) in self.BANK.items() if basic or which == "more"]

    def problem_for_item(self, sid) -> Problem:
        key = f"{self.id}_{sid}"
        return Problem(question=key, data={}, answer=self.BANK[sid][0], kind=CHOICE, choices=[YES, NO],
                       display="?", drawing=self.PICTURES.get(sid), steps=[Step("why_" + key)])

    def make(self, params, rng):
        return self.problem_for_item(rng.choice(self.items(params["set"])))


class MyBody(YesNoEngine):
    """My body is mine: saying no, asking first, private parts, secrets about
    the body, and grown-ups you feel safe with."""
    id = "my_body"
    BANK = {
        "say_no_hug": (YES, True),         # you may say no to a hug, even from family
        "stop_means_stop": (YES, True),    # when someone says stop, you stop – and so do they
        "ask_first": (YES, True),          # ask before you hug someone
        "private_parts": (NO, True),       # others may touch your private parts if they want to
        "tell_safe_grownup": (YES, True),  # you may tell a grown-up you feel safe with
        "body_secret": (NO, False),        # keep it secret if someone says something about your body must be
        "doctor": (YES, False),            # the doctor may look, with a grown-up you feel safe with there
        "tell_again": (YES, False),        # not listened to? tell another grown-up
    }
    PICTURES = {k: {"picture": "hand"} for k in BANK}


class Babies(YesNoEngine):
    """Where babies come from – in one simple sentence, and a few questions."""
    id = "babies"
    voice_fit = BOTH
    BANK = {
        "grows_inside": (YES, True),       # a baby grows inside, in a womb, before it is born
        "stork": (NO, True),               # babies come with the stork
        "nine_months": (YES, False),       # it takes about nine months
        "egg_and_sperm": (YES, False),     # a baby starts when a tiny egg and a tiny sperm cell meet
    }
    PICTURES = {k: {"picture": "growing"} for k in BANK}


class Families(YesNoEngine):
    """Families are different."""
    id = "families"
    voice_fit = BOTH
    BANK = {
        "mum_and_dad_only": (NO, True),    # a family must always have a mum and a dad
        "two_dads": (YES, True),           # a family can have two dads
        "two_mums": (YES, True),           # … or two mums
        "grandparents": (YES, True),       # a child can live with their grandparents
        "foster": (YES, False),            # a child can live in a foster family
        "one_parent": (YES, False),        # one grown-up and a child is a family too
        "two_homes": (YES, False),         # some children have two homes
        "adopted": (YES, False),           # a child can be adopted and get a new family
    }
    PICTURES = {
        "mum_and_dad_only": {"picture": "family", "family": "many"},
        **{k: {"picture": "family", "family": k} for k in
           ("two_dads", "two_mums", "grandparents", "foster", "one_parent", "two_homes", "adopted")},
    }


#: the topics of each level, in the order they are taught
LEVELS = {1: ["body_parts", "my_body", "babies", "families"]}


def all_engines():
    return [BodyParts(), MyBody(), Babies(), Families()]
