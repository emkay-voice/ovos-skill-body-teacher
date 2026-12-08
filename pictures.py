"""The pictures on the board: plain, neutral drawings, as in a school book.

* ``body`` – a child seen from the front, in swimwear. The teacher points at
  one part (``highlight``) with a ring. The private parts are the ones the
  swimwear covers: they are named in words, never drawn.
* ``hand`` – an open hand: "stop, my body is mine" – and five fingers for
  five grown-ups you feel safe with.
* ``growing`` – a tiny dot that grows into a baby.
* ``family`` – simple figures with a word under each (mum, dad, grandma …).
* ``growing_up`` – three plain figures, a child growing taller (puberty).
* ``calendar`` – a month with a few days marked (periods).
* ``hearts`` – two figures and a heart (friendship, being in love, relationships).
* ``bubble`` – two speech bubbles, a question and a yes (consent).
* ``phone`` – a phone with a shield (online, images).
* ``shield`` – a shield with a tick (protection).
* ``people`` – many figures in many colours (sexuality and gender, porn and reality).

No photos. The figures have no hair, clothes or features that say boy or
girl: the words under them do that. Everything is drawn in a box of 400 × 520
and scaled to where the board puts it.
"""
from html import escape

W, H = 400, 520
SKIN = "#c99a6b"
SWIM = "#3d6fb6"
RING = "#ffb347"          # the board's amber: what the teacher points at now
LINE = "#ffffff"
FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
COLOURS = {"adult": ["#22a7f0", "#4cd28a", "#f5c518", "#b07cf0"], "child": "#ef8a5b"}

#: where the teacher points, for each part: (x, y, ring radius)
POINTS = {
    "head": (200, 70, 58), "shoulder": (146, 150, 24), "arm": (110, 200, 26), "elbow": (99, 232, 22),
    "hand": (86, 302, 26), "tummy": (200, 196, 34), "navel": (200, 226, 16), "knee": (170, 392, 24),
    "leg": (168, 345, 28), "foot": (160, 484, 30),
}


def _body(highlight=None):
    out = [
        # arms and legs: thick rounded strokes, hands and feet at their ends
        f'<g fill="none" stroke="{SKIN}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round">',
        '<path d="M146 152 L104 228 L88 296"/><path d="M254 152 L296 228 L312 296"/>',
        '<path d="M172 290 L170 392 L162 474"/><path d="M228 290 L230 392 L238 474"/></g>',
        f'<g fill="{SKIN}"><circle cx="86" cy="304" r="18"/><circle cx="314" cy="304" r="18"/>',
        '<ellipse cx="152" cy="486" rx="30" ry="14"/><ellipse cx="248" cy="486" rx="30" ry="14"/>',
        # neck, body and head
        '<rect x="184" y="110" width="32" height="34" rx="8"/>',
        '<rect x="136" y="136" width="128" height="166" rx="46"/>',
        '<circle cx="200" cy="70" r="50"/></g>',
        # a friendly face
        '<g fill="#2a2018"><circle cx="182" cy="64" r="6"/><circle cx="218" cy="64" r="6"/></g>',
        '<path d="M182 88 Q200 102 218 88" fill="none" stroke="#2a2018" stroke-width="5" stroke-linecap="round"/>',
        # the navel, and the swimwear over the private parts
        '<circle cx="200" cy="226" r="4" fill="#8a6440"/>',
        f'<path d="M137 252 H263 V286 Q263 312 238 312 H214 Q200 312 200 300 Q200 312 186 312 H162 '
        f'Q137 312 137 286 Z" fill="{SWIM}"/>',
    ]
    if highlight == "private":
        out.append(f'<rect x="122" y="238" width="156" height="90" rx="30" fill="none" stroke="{RING}" '
                   f'stroke-width="7"/>')
    elif highlight in POINTS:
        x, y, r = POINTS[highlight]
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{RING}" stroke-width="7"/>')
    return "".join(out)


def _hand():
    """An open hand held up: stop. Five fingers, five grown-ups."""
    c = LINE
    fingers = [(118, 250, 150, 64), (166, 120, 196, 48), (220, 100, 216, 48), (274, 124, 200, 48),
               (322, 168, 160, 44)]
    out = [f'<g fill="none" stroke="{c}" stroke-width="16" stroke-linejoin="round" stroke-linecap="round">']
    out.append('<path d="M120 300 Q110 430 200 470 Q300 480 320 380 L330 300"/>')
    for x, top, length, _ in fingers[1:]:
        out.append(f'<path d="M{x - 22} 310 V{top + 22} A22 22 0 0 1 {x + 22} {top + 22} V310"/>')
    out.append('<path d="M98 322 V222 A22 22 0 0 1 142 222 V322" transform="rotate(-34 120 330)"/>')  # the thumb
    out.append("</g>")
    for k, (x, top, _, _) in enumerate(fingers[1:]):
        out.append(f'<circle cx="{x}" cy="{top + 30}" r="10" fill="{COLOURS["adult"][k % 4]}"/>')
    out.append(f'<circle cx="98" cy="262" r="10" fill="{COLOURS["child"]}"/>')
    return "".join(out)


def _growing():
    """A tiny dot, a bigger round, a baby – with arrows between."""
    out = [f'<circle cx="70" cy="260" r="6" fill="{LINE}"/>',
           f'<circle cx="185" cy="260" r="30" fill="none" stroke="{LINE}" stroke-width="10"/>',
           f'<circle cx="185" cy="246" r="11" fill="{SKIN}"/>',
           f'<g fill="{SKIN}"><circle cx="318" cy="214" r="34"/>'
           f'<rect x="282" y="244" width="72" height="96" rx="34"/></g>',
           '<g fill="#2a2018"><circle cx="306" cy="210" r="4"/><circle cx="330" cy="210" r="4"/></g>',
           '<path d="M306 226 Q318 236 330 226" fill="none" stroke="#2a2018" stroke-width="4" stroke-linecap="round"/>']
    for x in (100, 230):
        out.append(f'<path d="M{x} 260 H{x + 40} M{x + 28} 248 L{x + 40} 260 L{x + 28} 272" fill="none" '
                   f'stroke="{RING}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


#: who is in each family picture, left to right
FAMILIES = {
    "two_dads": ["dad", "dad", "child"],
    "two_mums": ["mum", "mum", "child"],
    "grandparents": ["grandma", "grandpa", "child"],
    "foster": ["foster_parent", "foster_parent", "child", "child"],
    "one_parent": ["grownup", "child"],
    "adopted": ["parent", "parent", "child"],
    "mum_and_dad": ["mum", "dad", "child"],
}
#: the picture for "must a family have a mum and a dad?": three families, one a row
MANY = ["mum_and_dad", "one_parent", "two_dads"]


def _figure(x, base, child, colour, label=None, scale=1.0):
    h = (120 if child else 180) * scale
    r = (20 if child else 26) * scale
    body_w = (52 if child else 74) * scale
    top = base - h
    out = [f'<circle cx="{x}" cy="{top + r}" r="{r}" fill="{SKIN}"/>',
           f'<path d="M{x - body_w / 2} {base} Q{x - body_w / 2} {top + 2.4 * r} {x} {top + 2.4 * r} '
           f'Q{x + body_w / 2} {top + 2.4 * r} {x + body_w / 2} {base} Z" fill="{colour}"/>']
    if label:
        size = 22 * scale
        out.append(f'<text x="{x}" y="{base + 30 * scale}" {FONT} font-size="{size:.0f}" fill="{LINE}" '
                   f'text-anchor="middle">{escape(label)}</text>')
    return "".join(out)


def _group(roles, x0, x1, base, words, scale=1.0):
    step = (x1 - x0) / len(roles)
    out, k = [], 0
    for i, role in enumerate(roles):
        child = role == "child"
        colour = COLOURS["child"] if child else COLOURS["adult"][k % 4]
        k += 0 if child else 1
        out.append(_figure(x0 + step * (i + 0.5), base, child, colour, words(role), scale))
    return "".join(out)


def _house(x, y, w):
    return (f'<path d="M{x} {y + w * 0.45} L{x + w / 2} {y} L{x + w} {y + w * 0.45} M{x + w * 0.12} {y + w * 0.36} '
            f'V{y + w} H{x + w * 0.88} V{y + w * 0.36}" fill="none" stroke="{LINE}" stroke-width="8" '
            f'stroke-linejoin="round" stroke-linecap="round"/>')


def _heart(x, y, s):
    return (f'<path d="M{x} {y + s * 0.9} C{x - s * 1.4} {y} {x - s * 0.7} {y - s} {x} {y - s * 0.3} '
            f'C{x + s * 0.7} {y - s} {x + s * 1.4} {y} {x} {y + s * 0.9} Z" fill="#ef5b5b"/>')


def _family(kind, words):
    if kind == "many":
        return "".join(_group(FAMILIES[name], 40, W - 40, 150 + row * 165, words, scale=0.7)
                       for row, name in enumerate(MANY))
    if kind == "two_homes":
        return (_house(20, 150, 130) + _house(250, 150, 130)
                + _figure(200, 420, True, COLOURS["child"], words("child"))
                + f'<path d="M150 360 H250" stroke="{RING}" stroke-width="8" stroke-dasharray="14 12" '
                  f'stroke-linecap="round"/>')
    out = _group(FAMILIES[kind], 0, W, 400, words)
    if kind == "foster":
        out = _house(110, 40, 180) + out
    if kind == "adopted":
        out = _heart(200, 120, 34) + out
    return out


def _growing_up():
    return "".join(_figure(x, 440, False, c, None, scale=sc) for x, c, sc in
                   ((80, COLOURS["child"], 0.75), (200, COLOURS["adult"][1], 1.0), (320, COLOURS["adult"][0], 1.25)))


def _calendar():
    out = [f'<rect x="40" y="110" width="320" height="300" rx="24" fill="none" stroke="{LINE}" stroke-width="10"/>',
           f'<path d="M40 170 H360" stroke="{LINE}" stroke-width="10"/>',
           f'<path d="M110 90 V130 M290 90 V130" stroke="{LINE}" stroke-width="12" stroke-linecap="round"/>']
    for k in range(28):
        cx, cy = 76 + (k % 7) * 41, 204 + (k // 7) * 52
        lit = k in (3, 4, 5, 6)
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{13 if lit else 7}" fill="{"#ef5b5b" if lit else "#8fa3bf"}"/>')
    return "".join(out)


def _hearts():
    return (_figure(120, 440, False, COLOURS["adult"][0]) + _figure(280, 440, False, COLOURS["adult"][1])
            + _heart(200, 150, 40))


def _bubble():
    return (f'<path d="M40 80 H250 Q270 80 270 100 V190 Q270 210 250 210 H110 L70 250 V210 H60 Q40 210 40 190 Z" '
            f'fill="{COLOURS["adult"][0]}"/>'
            f'<text x="155" y="170" {FONT} font-size="90" font-weight="bold" fill="{LINE}" text-anchor="middle">?</text>'
            f'<path d="M150 270 H340 Q360 270 360 290 V380 Q360 400 340 400 H330 V440 L290 400 H170 Q150 400 150 380 Z" '
            f'fill="{COLOURS["adult"][1]}"/>'
            f'<path d="M210 335 L245 370 L305 300" fill="none" stroke="{LINE}" stroke-width="16" stroke-linecap="round" '
            f'stroke-linejoin="round"/>')


def _shield(x=200, y=90, w=200):
    h = w * 1.2
    return (f'<path d="M{x} {y} L{x + w / 2} {y + h * 0.18} V{y + h * 0.5} Q{x + w / 2} {y + h * 0.85} {x} {y + h} '
            f'Q{x - w / 2} {y + h * 0.85} {x - w / 2} {y + h * 0.5} V{y + h * 0.18} Z" fill="{COLOURS["adult"][1]}"/>'
            f'<path d="M{x - w * 0.2} {y + h * 0.52} L{x - w * 0.03} {y + h * 0.68} L{x + w * 0.24} {y + h * 0.36}" '
            f'fill="none" stroke="{LINE}" stroke-width="{w * 0.08:.0f}" stroke-linecap="round" stroke-linejoin="round"/>')


def _phone():
    return (f'<rect x="110" y="60" width="180" height="360" rx="30" fill="none" stroke="{LINE}" stroke-width="12"/>'
            f'<circle cx="200" cy="390" r="10" fill="{LINE}"/>'
            + _shield(200, 150, 110))


def _people():
    colours = COLOURS["adult"] + [COLOURS["child"], "#8fa3bf"]
    return "".join(_figure(70 + (k % 4) * 87, 250 + (k // 4) * 200, False, colours[k % len(colours)],
                           None, scale=0.8) for k in range(8))


OTHER = {"growing_up": _growing_up, "calendar": _calendar, "hearts": _hearts, "bubble": _bubble,
         "phone": _phone, "shield": _shield, "people": _people}


def svg(drawing, x, y, w, h, words=lambda role: None) -> str:
    """The drawing as an SVG group, fitted into the box (x, y, w, h).
    ``words(role)`` gives the word under a figure in a family picture."""
    if not drawing:
        return ""
    picture = drawing.get("picture")
    if picture == "body":
        inner = _body(drawing.get("highlight"))
    elif picture == "hand":
        inner = _hand()
    elif picture == "growing":
        inner = _growing()
    elif picture == "family":
        inner = _family(drawing.get("family"), words)
    elif picture in OTHER:
        inner = OTHER[picture]()
    else:
        return ""
    s = min(w / W, h / H)
    dx, dy = x + (w - W * s) / 2, y + (h - H * s) / 2
    return f'<g transform="translate({dx:.1f} {dy:.1f}) scale({s:.3f})">{inner}</g>'
