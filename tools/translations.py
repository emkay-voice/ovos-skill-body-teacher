"""Write the texts for the Emkay languages besides Danish and English (those
are written by hand) from tools/translations/<lang>.json, so they can be read
and corrected in one place. Machine translated and not reviewed – like every
text here, they are drafts until people who work with children have read them
(REVIEW.md), and corrections from native speakers are very welcome.

    python tools/translations.py

Each language file is JSON:
  {"<file name in locale/>": text, or a list of lines (intents, vocab, dialogs with variants),
   "_skill": {"name", "description", "examples"}            -> skill.json
   "_panel": {"body.title", "body.intro", …}                -> controlpanel.json, with teacher-core's shared words}

It checks that every language has exactly the files English has, with the same {fields}.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
FIELDS = re.compile(r"{(\w+)}")
NOTE = "# DRAFT – machine translated, not reviewed by professionals yet (see REVIEW.md)\n"
SHARED = ("teacher.answer_seconds", "teacher.answer_seconds.hint", "teacher.answer_questions",
          "teacher.show_board", "teacher.show_board.hint", "teacher.demo")


def fields(text) -> set:
    return {f.lower() for f in FIELDS.findall("\n".join(text) if isinstance(text, list) else text)}


def english():
    out = {}
    for p in (LOCALE / "en-US").iterdir():
        if p.name in ("skill.json", "controlpanel.json"):
            continue
        out[p.name] = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    return out


def core_panel(lang):
    import ovos_teacher_core
    path = Path(ovos_teacher_core.__file__).parent / "locale" / lang / "controlpanel.json"
    if not path.exists():
        path = Path(ovos_teacher_core.__file__).parent / "locale" / "en-US" / "controlpanel.json"
    return json.loads(path.read_text(encoding="utf-8"))


def write(lang):
    data = json.loads((ROOT / "tools" / "translations" / f"{lang}.json").read_text(encoding="utf-8"))
    skill, panel = data.pop("_skill"), data.pop("_panel")
    en = english()
    missing, extra = set(en) - set(data), set(data) - set(en)
    assert not missing and not extra, f"{lang}: missing {sorted(missing)}, extra {sorted(extra)}"
    for name, text in data.items():
        if name.endswith((".dialog", ".intent")):
            assert fields(text) == fields(en[name]), f"{lang}/{name}: fields {fields(text)} != {fields(en[name])}"
    en_panel = json.loads((LOCALE / "en-US" / "controlpanel.json").read_text(encoding="utf-8"))
    own = {k for k in en_panel if k.startswith("body.")}
    assert set(panel) == own, f"{lang}: panel {sorted(own ^ set(panel))}"
    out = LOCALE / lang
    out.mkdir(exist_ok=True)
    for old in out.iterdir():
        old.unlink()
    for name, text in data.items():
        lines = text if isinstance(text, list) else [text]
        (out / name).write_text((NOTE if name.endswith(".dialog") else "") + "\n".join(lines) + "\n", encoding="utf-8")
    shared = core_panel(lang)
    (out / "controlpanel.json").write_text(
        json.dumps({**{k: shared[k] for k in SHARED}, **panel}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    base = json.loads((LOCALE / "en-US" / "skill.json").read_text(encoding="utf-8"))
    (out / "skill.json").write_text(json.dumps({**base, **skill}, ensure_ascii=False, indent=1) + "\n",
                                    encoding="utf-8")
    print(f"{lang}: {len(data)} files")


def main():
    for f in sorted((ROOT / "tools" / "translations").glob("*.json")):
        write(f.stem)


if __name__ == "__main__":
    main()
