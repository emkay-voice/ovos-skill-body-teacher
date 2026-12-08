"""The body teacher's engines. They know no language: ids in, ids out – the
teacher's dialogs say them.

Level 1, "My body" (about age 4–8) – see below. Level 2, "The body changes"
(about 9–12): puberty, periods and hygiene, friendship and being in love,
boundaries and consent in everyday life, online. Level 3, "Sexuality and
relationships" (about 13–17): sexuality and gender, consent and the age of
consent, contraception and STIs, good and unhealthy relationships, nude
images and sextortion, porn and reality. Level 4 is for grown-ups: how to
talk with children about the body and sexuality – outside the age ladder.

Level 1:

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


# ---- level 2: the body changes (about 9–12) ---------------------------------

class Level2(YesNoEngine):
    body_level = 2
    grade_from, grade_to = "g3", "g6"


class Puberty(Level2):
    """What happens in puberty, for all genders, and that it differs."""
    id = "puberty"
    voice_fit = BOTH
    BANK = {
        "same_age": (NO, True),            # puberty starts at the same age for everybody
        "hair_sweat": (YES, True),         # hair in new places, more sweat
        "unsure": (YES, True),             # it's normal to feel unsure about your body
        "voice": (YES, False),             # the voice can get deeper, and crack for a while
        "breasts": (YES, False),           # breasts can grow or be sore – boys' too, for a while
        "night": (YES, False),             # sperm can come out at night while asleep (wet dreams)
        "hormones": (YES, False),          # hormones start it – and moods can swing
    }
    PICTURES = {k: {"picture": "growing_up"} for k in BANK}


class Periods(Level2):
    """Periods and hygiene – for everyone to know about."""
    id = "periods"
    voice_fit = BOTH
    BANK = {
        "what": (YES, True),               # a little blood from the vagina about once a month
        "shame": (NO, True),               # periods are dirty, something to be ashamed of
        "sport": (YES, True),              # you can do sport and swim
        "wash": (YES, True),               # everybody should wash every day in puberty
        "pain": (YES, False),              # periods can give tummy ache
        "ask": (YES, False),               # you can ask the school nurse
    }
    PICTURES = {k: {"picture": "calendar"} for k in BANK}


class Feelings(Level2):
    """Friendship and being in love – with any gender, or not at all."""
    id = "feelings"
    voice_fit = BOTH
    BANK = {
        "in_love": (YES, True),            # it's normal to fall in love
        "any_gender": (YES, True),         # you can fall in love with someone of the same gender
        "must": (NO, True),                # you must be in love to be normal
        "friends_change": (YES, False),    # friendships can change in puberty
        "tease": (NO, False),              # it's fine to tease someone about who they're in love with
        "no_to_partner": (YES, False),     # you may say no to holding hands or a kiss, also with a boyfriend/girlfriend
    }
    PICTURES = {k: {"picture": "hearts"} for k in BANK}


class Boundaries(Level2):
    """Boundaries and consent in everyday life."""
    id = "boundaries"
    voice_fit = BOTH
    BANK = {
        "ask_photo": (YES, True),          # ask before you post a picture of a friend
        "silence": (NO, True),             # saying nothing means yes
        "change_mind": (YES, True),        # you may change your mind after saying yes
        "pressure": (NO, False),           # a yes after being pushed and pushed is a real yes
        "body_language": (YES, False),     # you can often see on someone that something isn't all right
    }
    PICTURES = {k: {"picture": "bubble"} for k in BANK}


class Online(Level2):
    """Online: the patterns to know – never actual lines to say or write."""
    id = "online"
    voice_fit = BOTH
    BANK = {
        "stranger_photo": (NO, True),      # send a picture of you to someone you don't know in real life
        "too_nice": (YES, True),           # someone can be extra nice or give gifts to get something
        "secret_chat": (NO, True),         # keep it secret if someone online says your chat is secret
        "show_grownup": (YES, True),       # you may show a grown-up something unpleasant you got
        "forward": (NO, False),            # forward a picture someone sent you without asking
        "block": (YES, False),             # you can block and report in most apps and games
        "threat": (YES, False),            # you can get help if someone threatens to share something
    }
    PICTURES = {k: {"picture": "phone"} for k in BANK}


# ---- level 3: sexuality and relationships (about 13–17) ------------------------

class Level3(YesNoEngine):
    body_level = 3
    grade_from, grade_to = "g7", "g10"
    voice_fit = BOTH


class Identity(Level3):
    """Sexuality and gender identity: facts and respect, neutral where there
    is political disagreement."""
    id = "identity"
    BANK = {
        "words": (YES, True),              # hetero, homo, bi and asexual are words for who you're attracted to
        "choose": (NO, True),              # you choose your sexuality like a jumper
        "gender_identity": (YES, True),    # gender identity is the gender you feel you are
        "label": (NO, False),              # you must have a word for yourself before you're ready
        "laws_differ": (YES, False),       # countries and people disagree about laws on gender and sexuality
        "who_to_tell": (YES, False),       # you decide who you tell
    }
    PICTURES = {k: {"picture": "people"} for k in BANK}


class Consent(Level3):
    """Consent as a free, active and always revocable yes – and the age of
    consent where the user lives."""
    id = "consent"
    BANK = {
        "active_yes": (YES, True),         # consent is a free, active yes you can always take back
        "asleep_drunk": (NO, True),        # someone asleep or very drunk can consent
        "partners": (NO, True),            # being boyfriend/girlfriend means you always have consent
        "age_law": (YES, True),            # there is a law on how old you must be
        "adult_teen": (NO, False),         # a grown-up and someone under the age of consent is fine if the young one says yes
        "gifts": (NO, False),              # a yes for money, gifts or under threat is free
    }
    PICTURES = {k: {"picture": "bubble"} for k in BANK}


class Protection(Level3):
    """Contraception and STIs, and where to get tested and advice."""
    id = "protection"
    BANK = {
        "condom": (YES, True),             # a condom protects against pregnancy and STIs
        "pill": (NO, True),                # the pill protects against STIs
        "see_it": (NO, True),              # you can always see if someone has an STI
        "test": (YES, True),               # you can get tested at the doctor's
        "first_time": (YES, False),        # you can get pregnant the first time
        "emergency": (YES, False),         # there is emergency contraception
    }
    PICTURES = {k: {"picture": "shield"} for k in BANK}


class Relationships(Level3):
    """Good and unhealthy relationships: jealousy, control and pressure."""
    id = "relationships"
    BANK = {
        "control": (NO, True),             # checking your phone and deciding who you see is love
        "good": (YES, True),               # a good relationship: you can say no without being afraid
        "pressure": (NO, True),            # if you love them you send pictures when pushed
        "help": (YES, False),              # you can get help if a relationship makes you afraid
        "violence": (NO, False),           # hitting or threats are fine when someone is very angry
    }
    PICTURES = {k: {"picture": "hearts"} for k in BANK}


class Images(Level3):
    """Nude images, sharing and sextortion: the law, and where to get help."""
    id = "images"
    BANK = {
        "under_18": (YES, True),           # nudes of anyone under 18 are illegal to share – even if they sent them
        "without_consent": (NO, True),     # you may share a private picture of someone without asking
        "pay": (NO, True),                 # pay or send more when someone threatens to share
        "removal": (YES, True),            # you can get help to have a picture taken down
        "fault": (NO, False),              # it's your own fault if a picture is shared on
        "received": (YES, False),          # delete a nude of someone under 18 you were sent
    }
    PICTURES = {k: {"picture": "phone"} for k in BANK}


class Porn(Level3):
    """Porn and reality, in plain, factual words."""
    id = "porn"
    BANK = {
        "real": (NO, True),                # porn shows how sex and bodies usually are
        "consent_shown": (NO, True),       # porn always shows how to ask for consent
        "adults": (YES, True),             # porn is made for adults, with an age limit of 18 in most countries
        "talk": (YES, False),              # it's fine to close it and talk to someone if it made you uneasy
        "compare": (NO, False),            # your body should look like the bodies in porn
    }
    PICTURES = {k: {"picture": "people"} for k in BANK}


# ---- level 4: for grown-ups -----------------------------------------------------

class AdultTalk(YesNoEngine):
    """How to talk with children about the body and sexuality, at every age."""
    id = "adult_talk"
    body_level = 4
    grade_from, grade_to = "g10", "g10"
    BANK = {
        "too_early": (NO, True),           # talking about it makes children start earlier
        "real_names": (YES, True),         # teach small children the proper names
        "one_talk": (NO, True),            # one big talk is enough
        "dont_know": (YES, True),          # it's fine to say "I don't know, let's find out together"
        "child_tells": (YES, True),        # if a child tells something serious: listen calmly, don't push with questions
        "safe_grownup": (YES, False),      # it's good that a child has other safe grown-ups than you
    }
    PICTURES = {k: {"picture": "family", "family": "adopted"} for k in BANK}


#: the topics of each level, in the order they are taught. Level 4 is for
#: grown-ups and is on whenever the teacher is on – not a step on the age ladder.
LEVELS = {
    1: ["body_parts", "my_body", "babies", "families"],
    2: ["puberty", "periods", "feelings", "boundaries", "online"],
    3: ["identity", "consent", "protection", "relationships", "images", "porn"],
}
ADULT = ["adult_talk"]


def all_engines():
    return [BodyParts(), MyBody(), Babies(), Families(),
            Puberty(), Periods(), Feelings(), Boundaries(), Online(),
            Identity(), Consent(), Protection(), Relationships(), Images(), Porn(),
            AdultTalk()]
