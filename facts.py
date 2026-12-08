"""What the teacher says for the user's country (countries.json): the age of
consent, lines for advice, and where to get help with nude images.

``lines(topic, country)`` gives ``[(dialog key, data)]`` to say after a
topic's teaching – the general sentence when the country has no entry.
"""
import json
from functools import lru_cache
from os.path import dirname, join
from typing import List, Optional, Tuple

COUNTRIES = join(dirname(__file__), "countries.json")
#: which facts each topic tells
TOPIC_FACTS = {"consent": ("age",), "protection": ("advice",), "images": ("images",), "online": ("images",)}


@lru_cache(maxsize=1)
def countries() -> dict:
    with open(COUNTRIES, encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if not k.startswith("_")}


def _age(c: dict, country: str):
    age = c.get("age_of_consent")
    if isinstance(age, list):
        return [("facts_age_range", {"country": country, "low": age[0], "high": age[1]}), ("facts_age_note", {})]
    if age:
        return [("facts_age", {"country": country, "age": age}), ("facts_age_note", {})]
    return [("facts_age_unknown", {})]


def _advice(c: dict, country: str):
    out = [("facts_advice", {"name": a["name"], "ages": a["ages"], "number": a["number"]}) for a in c.get("advice", ())]
    return out or [("facts_advice_none", {})]


def _images(c: dict, country: str):
    out = []
    for i in c.get("images", ()):
        if i.get("number"):
            out.append(("facts_images_phone", {"name": i["name"], "number": i["number"]}))
        elif i.get("web"):
            out.append(("facts_images_web", {"name": i["name"], "web": i["web"]}))
    return out or [("facts_images_none", {})]


def lines(topic: str, country: Optional[str]) -> List[Tuple[str, dict]]:
    c = countries().get((country or "").upper(), {})
    out = []
    for kind in TOPIC_FACTS.get(topic, ()):
        out += {"age": _age, "advice": _advice, "images": _images}[kind](c, (country or "").upper())
    return out


def grouped(number: str) -> str:
    """"70202281" -> "70 20 22 81": how a Danish number is written; others in fours."""
    digits = "".join(ch for ch in number if ch.isdigit())
    size = 2 if len(digits) == 8 else 4
    return " ".join(digits[i:i + size] for i in range(0, len(digits), size))
