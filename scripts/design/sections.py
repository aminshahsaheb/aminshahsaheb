"""Branch banners, map, method, buttons, threads and footer."""

import math

from .activity import constellation, gem, history, magnitude, recent
from .export import save
from .materials import KIND, backdrop, badge, beam, corners, frame, gbox, glass, inlay, pill
from .shapes import C, G, P, R, glow, go, spin, star
from .tokens import tone
from .typography import BOLD, SANS, SERIF, T

BRANCHES = [
    ("apps", "APPS", "Native software", "Focused macOS products, shipped with releases", "4 repositories"),
    ("fanus", "FANUS", "Fānus · Human–AI", "Epistemic honesty: continuity without captivity", "5 repositories"),
    ("biz", "BIZ", "Business systems", "One platform core for many kinds of work", "1 repository"),
    ("research", "RES", "Formal and science", "Coordination, institutions, life and claims", "4 repositories"),
    ("markets", "RES", "Market research", "Written rules first, evidence before claims", "2 repositories"),
    ("support", "FANUS", "Crypto support", "Check the asset and network before sending", "4 methods"),
]


MEMBERS = {
    "apps": ("notchly", "cleardesk", "vetro", "homebrew-tap"),
    "fanus": ("Fanus-Living-Seal", "fanus-app", "fanus-presence", "fanus-blueprint", "fanus-verify-prereg-eval"),
    "biz": ("marketfa-platform",),
    "research": ("FCF", "polity-lab", "chemistry-to-life", "tesla369"),
    "markets": ("btc-signal-lab", "btc-decision-engine"),
}


def night(d, w, h):
    """The whole sky, scattered round the closing words: the page ends where it began."""
    slugs = [s for members in MEMBERS.values() for s in members]
    colours = {s: getattr(tone, key) for name, key, *_ in BRANCHES if name in MEMBERS for s in MEMBERS[name]}
    out = ""
    for n, slug in enumerate(slugs):
        row, column = n % 8 // 4, n % 4
        if w > 600:
            x = (54 + column * 62 + row * 30) if n < 8 else (w - 54 - column * 62 - row * 30)
            y = 46 + row * 52 + (n * 37 % 23) - 8
        else:
            x = 40 + (n % 8) * 74 + (n * 29 % 17)
            y = 24 + (n * 13 % 11) if n < 8 else h - 32 + (n * 13 % 11)
        repo = history()["repos"][slug]
        out += gem(d, x, y, magnitude(repo["commits"]) * 0.8, colours[slug], recent(slug), n % 5 * 0.55)
    return out


def banners(theme):
    for slug, key, title, line, count in BRANCHES:
        c = getattr(tone, key)
        for suffix, w, h in (("", 1200, 132), ("-m", 600, 156)):
            d = {}
            body = glass(d, 1, 1, w - 2, h - 2, c, 20)
            body += R(1, 24, 7, h - 48, c, rx=3) + beam(1, 1, w - 2, h - 2, 20, c, 11)
            if slug in MEMBERS:
                box = (800, 26, 190, 80) if not suffix else (330, 116, 230, 28)
                body += constellation(d, MEMBERS[slug], *box, c)
            if not suffix:
                body += G(P(star(78, 66, 48), c, 1, extra='stroke-opacity=".4"'), spin(78, 66, 60)) + badge(
                    78, 66, 38, c, "markets" if slug == "markets" else KIND.get(key, "research")
                )
                body += (
                    T(d, SERIF, 142, 62, title, 42, tone.INK)
                    + T(d, SANS, 143, 100, line, 24, tone.MUTED)
                    + pill(d, 1164, 50, count, c)
                )
            else:
                body += (
                    T(d, SERIF, 36, 68, title, 42, tone.INK)
                    + T(d, SANS, 36, 108, line, 23, tone.MUTED, maxw=540)
                    + T(d, BOLD, 36, 138, count, 19, c)
                )
            save(theme, f"banner-{slug}{suffix}", w, h, f"{title}. {line}. {count}.", body, d)


GROUPS = [
    ("Native apps", "APPS", ["Notchly", "ClearDesk", "Homebrew Tap", "Vetro"]),
    ("Human–AI", "FANUS", ["Living Seal · core", "Fānus App", "Presence", "Blueprint", "Verify Evaluation"]),
    ("Business", "BIZ", ["MarketFa"]),
    ("Research", "RES", ["FCF", "Polity Lab", "Chemistry to Life", "Tesla 3-6-9", "BTC Signal Lab", "BTC Decision Engine"]),
]


CHILD = {"Homebrew Tap", "Fānus App", "Presence", "Blueprint", "Verify Evaluation", "BTC Decision Engine"}


# map labels -> repository, so each box carries the same star as the astrolabe and its card
SLUGS = {
    "Notchly": "notchly",
    "ClearDesk": "cleardesk",
    "Homebrew Tap": "homebrew-tap",
    "Vetro": "vetro",
    "Living Seal · core": "Fanus-Living-Seal",
    "Fānus App": "fanus-app",
    "Presence": "fanus-presence",
    "Blueprint": "fanus-blueprint",
    "Verify Evaluation": "fanus-verify-prereg-eval",
    "MarketFa": "marketfa-platform",
    "FCF": "FCF",
    "Polity Lab": "polity-lab",
    "Chemistry to Life": "chemistry-to-life",
    "Tesla 3-6-9": "tesla369",
    "BTC Signal Lab": "btc-signal-lab",
    "BTC Decision Engine": "btc-decision-engine",
}


def column(d, x, y, width, name, c, items, step=58):
    out = (
        gbox(x, y, width, 56, c, 16, 2)
        + badge(x + 30, y + 28, 21, c, {"Native apps": "apps", "Human–AI": "fanus", "Business": "biz"}.get(name, "research"))
        + T(d, BOLD, x + width / 2 + 12, y + 37, name, 27, tone.INK, "middle")
    )
    parent = None
    for j, item in enumerate(items):
        top = y + 74 + j * step
        indent = 34 if item in CHILD else 0
        if indent:
            trunk = f"M{x + 17} {parent}V{top + 23}H{x + indent}"
            out += P(trunk, c, 2) + go(trunk, 2.6, c, 3.5, j * 0.4)
        else:
            parent = top + 46
        out += gbox(x + indent, top, width - indent, 46, c if not indent else tone.LINE, 11)
        out += T(d, BOLD if not indent else SANS, x + indent + 16, top + 30, item, 19, tone.INK, maxw=width - indent - 44)
        slug = SLUGS[item]
        out += gem(
            d, x + width - 19, top + 23, round(magnitude(history()["repos"][slug]["commits"]) * 0.7, 1), c, recent(slug), j * 0.4
        )
    return out


# The tree of life, as woven into Persian carpets: one trunk, four boughs, every repository a lit fruit.
# branch: colour, emblem, name, junction, name position, leaves (map label, x, y, parent leaf)
TREE = (
    (
        "APPS",
        "apps",
        "Native apps",
        (392, 452),
        (392, 500),
        (
            ("Notchly", 128, 388, None),
            ("Vetro", 318, 372, None),
            ("ClearDesk", 232, 500, None),
            ("Homebrew Tap", 134, 590, "ClearDesk"),
        ),
    ),
    (
        "FANUS",
        "fanus",
        "Human–AI",
        (452, 318),
        (548, 324),
        (
            ("Living Seal · core", 352, 244, None),
            ("Fānus App", 130, 166, "Living Seal · core"),
            ("Presence", 318, 108, "Living Seal · core"),
            ("Blueprint", 508, 166, "Living Seal · core"),
            ("Verify Evaluation", 136, 270, "Living Seal · core"),
        ),
    ),
    ("BIZ", "biz", "Business", (702, 212), (796, 218), (("MarketFa", 752, 108, None),)),
    (
        "RES",
        "research",
        "Research",
        (796, 446),
        (796, 494),
        (
            ("FCF", 724, 310, None),
            ("Polity Lab", 952, 226, None),
            ("Chemistry to Life", 1040, 318, None),
            ("Tesla 3-6-9", 928, 392, None),
            ("BTC Signal Lab", 1012, 478, None),
            ("BTC Decision Engine", 1012, 570, "BTC Signal Lab"),
        ),
    ),
)
ROOTS = ("Understand", "Frame", "Design", "Build", "Verify")


def limb(path, colour, width):
    """A bough: a soft wide glow with a bright core."""
    return P(path, colour, width, extra='stroke-opacity=".22"') + P(
        path, colour, round(width * 0.3, 1), extra='stroke-opacity=".95"'
    )


def foliage(p0, p1, p2, p3, colour):
    """Small almond leaves along a bough, alternating sides, as on a carpet's tree."""
    out = ""
    for i, t in enumerate((0.3, 0.46, 0.62, 0.78)):
        u = 1 - t
        x, y = (u**3 * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t**3 * p3[k] for k in (0, 1))
        dx, dy = (3 * u * u * (p1[k] - p0[k]) + 6 * u * t * (p2[k] - p1[k]) + 3 * t * t * (p3[k] - p2[k]) for k in (0, 1))
        heading = math.atan2(dy, dx) + (0.75 if i % 2 else -0.75)
        tip = (x + 25 * math.cos(heading), y + 25 * math.sin(heading))
        nx, ny = -math.sin(heading) * 8, math.cos(heading) * 8
        mx, my = (x + tip[0]) / 2, (y + tip[1]) / 2
        out += P(
            f"M{x:.1f} {y:.1f}Q{mx + nx:.1f} {my + ny:.1f} {tip[0]:.1f} {tip[1]:.1f}Q{mx - nx:.1f} {my - ny:.1f} {x:.1f} {y:.1f}Z",
            colour,
            1,
            colour,
            'fill-opacity=".35" stroke-opacity=".8"',
        )
        out += P(f"M{x:.1f} {y:.1f}L{tip[0]:.1f} {tip[1]:.1f}", colour, 0.7, extra='stroke-opacity=".8"')
    return out


def leaf_tag(d, label, x, y, colour, beat):
    slug = SLUGS[label]
    w = BOLD.width(label, 21) + 58
    out = gbox(round(x - w / 2, 1), y - 23, round(w, 1), 46, colour, 23)
    out += gem(
        d, round(x - w / 2 + 25, 1), y, round(magnitude(history()["repos"][slug]["commits"]), 1), colour, recent(slug), beat
    )
    return out + T(d, BOLD, round(x - w / 2 + 43, 1), y + 7, label, 21, tone.INK)


def tree(theme):
    d = {}
    body = backdrop(d, 1200, 770) + T(d, SERIF, 48, 58, "Four branches, one method", 36, tone.INK)
    brass = tone.FANUS
    for i, word in enumerate(ROOTS):  # the roots are the method; light is drawn up from each
        x = 232 + i * 184
        root = f"M{x} 716C{x} 690 {600 + (x - 600) * 0.35:.0f} 700 600 668"
        body += limb(root, brass, 9) + go(root, 3.2, tone.INK, 3, i * 0.5) + T(d, BOLD, x, 744, word, 21, brass, "middle")
    d["bark"] = (
        f'<linearGradient id="bark" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{brass}"/>'
        f'<stop offset="1" stop-color="{brass}" stop-opacity=".55"/></linearGradient>'
    )
    body += P(
        "M556 686C586 668 590 620 590 558Q600 540 610 558C610 620 614 668 644 686Q600 672 556 686Z", brass, 1.2, "url(#bark)"
    )
    body += C(600, 618, 118, glow(d, "heart", brass, 0.32))
    for n, (key, kind, name, (jx, jy), (nx, ny), leaves) in enumerate(TREE):
        c = getattr(tone, key)
        curve = (
            (600, 562),
            (round(600 + (jx - 600) * 0.15), round(jy + (562 - jy) * 0.45)),
            (round(600 + (jx - 600) * 0.6), jy + 24),
            (jx, jy),
        )
        bough = f"M600 562C{curve[1][0]} {curve[1][1]} {curve[2][0]} {curve[2][1]} {jx} {jy}"
        body += limb(bough, c, 16) + foliage(*curve, c) + go(bough, 3, c, 5, n * 0.7)
        places = {label: (x, y) for label, x, y, _ in leaves}
        for label, x, y, parent in leaves:
            px, py = places[parent] if parent else (jx, jy)
            twig = f"M{px} {py}C{px + (x - px) * 0.5:.0f} {py} {x - (x - px) * 0.15:.0f} {y + (py - y) * 0.4:.0f} {x} {y}"
            body += limb(twig, c, 7) + go(twig, 4.2, tone.INK, 2.4, (n + x) % 5 * 0.6)
        for i, (label, x, y, _) in enumerate(leaves):
            body += leaf_tag(d, label, x, y, c, (n + i) % 5 * 0.55)
        w = BOLD.width(name, 23) + 26
        body += badge(jx, jy, 27, c, kind)
        body += R(round(nx - w / 2, 1), ny - 23, round(w, 1), 33, tone.BG, c, 16, 1.4, 'fill-opacity=".82"')
        body += T(d, BOLD, nx, ny + 1, name, 23, tone.INK, "middle")
    label = "The working field as a tree of life: 16 repositories on four boughs, rooted in one method."
    save(theme, "map", 1200, 770, label, body, d)


def system_map(theme):
    tree(theme)
    d, y, body = {}, 96, ""
    for name, key, items in GROUPS:
        body += column(d, 40, y, 520, name, getattr(tone, key), items)
        y += 74 + len(items) * 58 + 24
    body = backdrop(d, 600, y) + T(d, SERIF, 300, 60, "Four branches, one method", 35, tone.INK, "middle") + body
    save(theme, "map-m", 600, y, "Map of 16 projects and how they connect.", body, d)


def method(theme):
    steps = [
        ("Understand", "the real need", "APPS"),
        ("Frame", "scope and limits", "FANUS"),
        ("Design", "roles and structure", "BIZ"),
        ("Build", "in testable steps", "RES"),
        ("Verify", "record evidence", "FANUS"),
    ]
    d = {}
    body = backdrop(d, 1200, 230) + P("M130 88H1070", tone.LINE, 3) + go("M130 88H1070", 7.5, tone.INK, 8)
    for i, (n, sub, key) in enumerate(steps):
        x, c = 130 + i * 235, getattr(tone, key)
        body += badge(x, 88, 46, c, None) + T(d, SERIF, x, 101, str(i + 1), 36, tone.INK, "middle")
        body += T(d, SERIF, x, 172, n, 30, tone.INK, "middle") + T(d, SANS, x, 204, sub, 20, tone.MUTED, "middle")
    save(theme, "method", 1200, 230, "Method: understand, frame, design, build, verify.", body, d)
    d = {}
    body = backdrop(d, 600, 620) + P("M100 72V548", tone.LINE, 3) + go("M100 72V548", 7.5, tone.INK, 8)
    for i, (n, sub, key) in enumerate(steps):
        y, c = 72 + i * 119, getattr(tone, key)
        body += badge(100, y, 44, c, None) + T(d, SERIF, 100, y + 12, str(i + 1), 35, tone.INK, "middle")
        body += T(d, SERIF, 180, y - 2, n, 40, tone.INK) + T(d, SANS, 180, y + 36, sub, 27, tone.MUTED)
    save(theme, "method-m", 600, 620, "Method: understand, frame, design, build, verify.", body, d)


def icon(kind, c):
    """Generic glyphs (camera, bubble, plane, card, coin, bolt, list), not brand logos."""
    return {
        "camera": R(42, 46, 40, 30, "none", c, 8, 2.5) + C(62, 61, 8, "none", c, 2.5) + P("M52 46l4-7h12l4 7", c, 2.5),
        "bubble": P("M42 58a20 17 0 1 1 9 14l-9 5l3-9a17 17 0 0 1-3-10z", c, 2.5)
        + "".join(C(54 + i * 8, 58, 2, c) for i in range(3)),
        "plane": P("M41 58L84 42L72 80L60 68Z M60 68L84 42M60 68v12l7-7", c, 2.5),
        "idcard": R(41, 44, 42, 34, "none", c, 6, 2.5)
        + C(54, 56, 5, "none", c, 2)
        + P("M47 70q7-9 14 0M66 55h11M66 64h11", c, 2),
        "gift": R(44, 56, 36, 24, "none", c, 3, 2.5)
        + R(41, 48, 42, 9, "none", c, 2, 2.5)
        + P("M62 48v32M62 48q-16-14-10 0M62 48q16-14 10 0", c, 2.5),
        "coin": C(62, 60, 20, "none", c, 2.5)
        + P("M55 50h9a5 5 0 0 1 0 10h-9zM55 60h11a5 5 0 0 1 0 10H55zM59 46v4M65 46v4M59 70v4M65 70v4", c, 2.2),
        "list": R(45, 41, 34, 40, "none", c, 6, 2.5) + P("M53 52h18M53 61h18M53 70h11", c, 2.5),
    }[kind]


def buttons(theme):
    for slug, name, sub, key, kind in [
        ("instagram", "Instagram", "@Amin_shahsaheb", "PINK", "camera"),
        ("whatsapp", "WhatsApp", "+98 919 881 8465", "GREEN", "bubble"),
        ("telegram", "Telegram", "@Kingsaheb", "APPS", "plane"),
        ("card", "Digital card", "biokart.ir", "FANUS", "idcard"),
        ("donatr", "Donatr", "All payment methods", "BIZ", "gift"),
        ("bitcoffee", "BitCoffee", "BTC only", "FANUS", "coin"),
        ("addresses", "Addresses", "Networks and checks", "APPS", "list"),
    ]:
        c, d = getattr(tone, key), {}
        body = (
            frame(d, 6, 6, 388, 112, c, 20, 18)
            + C(62, 62, 52, glow(d, "g", c, 0.28))
            + P(star(62, 62, 38), c, 1.2, extra='opacity=".55"', inner=spin(62, 62, 40))
        )
        big = slug in ("instagram", "whatsapp", "telegram", "card")
        body += (
            icon(kind, c)
            + T(d, SERIF, 116, 58, name, 38 if big else 33, tone.INK)
            + T(d, SANS, 116, 95 if big else 91, sub, 28 if big else 23, tone.MUTED, maxw=262)
            + R(374, 46, 4, 32, c, rx=2)
        )
        save(theme, f"btn-{slug}", 400, 124, f"{name}: {sub}", body, d)


def footer(theme):
    for name, w, h in (("footer", 1200, 150), ("footer-m", 600, 250)):
        d, cx = {}, w / 2
        body = glass(d, 1, 1, w - 2, h - 2, tone.FANUS, 24)
        body += R(
            cx - min(300, cx - 14),
            16 if w > 600 else 56,
            min(600, w - 28),
            h - 32 if w > 600 else h - 112,
            tone.BG,
            extra='opacity=".86"',
            rx=20,
        )
        body += night(d, w, h)
        if w > 600:
            body += T(d, SERIF, cx, 72, "Best Never Rest", 44, tone.INK, "middle") + T(
                d, BOLD, cx, 114, "Strategy → Architecture → Product → Evidence", 21, tone.FANUS, "middle"
            )
        else:
            body += T(d, SERIF, cx, 108, "Best Never Rest", 52, tone.INK, "middle") + T(
                d, BOLD, cx, 152, "Strategy → Architecture", 29, tone.FANUS, "middle"
            )
            body += T(d, BOLD, cx, 186, "→ Product → Evidence", 29, tone.FANUS, "middle")
        body += corners(d, 1, 1, w - 2, h - 2, tone.FANUS, 40) + inlay(1, 1, w - 2, h - 2, tone.FANUS, 24)
        save(theme, name, w, h, "Best Never Rest. Strategy, architecture, product, evidence.", body, d)


# ---------------------------------------------------------------- the thread between sections
def threads():
    """One transparent asset per colour, readable on light and dark pages alike."""
    for key, col, kind in (
        ("gold", "#C28E22", "fanus"),
        ("blue", "#5A7BE8", "apps"),
        ("turq", "#1FA797", "biz"),
        ("coral", "#DC6656", "research"),
    ):
        tone.use(BG="#0B1526", PANEL="none")  # dark gem centre reads on both themes
        d = {}
        body = ""
        for x0, x1 in ((60, 548), (1140, 652)):
            d[f"f{x0}"] = (
                f'<linearGradient id="f{x0}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">'
                f'<stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="1" stop-color="{col}"/></linearGradient>'
            )
            body += R(min(x0, x1), 31, abs(x1 - x0), 2, f"url(#f{x0})", rx=1) + go(f"M{x0} 32H{x1}", 5, col, 3.5)
        body += (
            P("M520 26l6 6l-6 6l-6-6Z", col, 1.6)
            + C(680, 32, 11, "none", col, 1.6)
            + P("M675 34l5-5l5 5", col, 2)
            + badge(600, 32, 28, col, kind)
        )
        save("thread", f"thread-{key}", 1200, 64, "", body, d)
