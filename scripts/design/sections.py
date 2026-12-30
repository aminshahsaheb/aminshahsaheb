"""Branch banners, map, method, buttons, threads and footer."""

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
        out += T(d, BOLD if not indent else SANS, x + indent + 16, top + 30, item, 20, tone.INK, maxw=width - indent - 24)
    return out


def system_map(theme):
    d = {}
    body = backdrop(d, 1200, 610) + T(d, SERIF, 600, 62, "Four branches, one method", 37, tone.INK, "middle")
    body += P("M600 82V108M156 130V108H1044V130M452 108V130M748 108V130", tone.LINE, 2)
    for i, (name, key, items) in enumerate(GROUPS):
        body += column(d, 30 + i * 296, 130, 252, name, getattr(tone, key), items)
    body += T(d, SANS, 748, 300, "indented = built from", 17, tone.MUTED, "middle") + T(
        d, SANS, 748, 323, "or serves the line above", 17, tone.MUTED, "middle"
    )
    body += T(d, BOLD, 600, 586, "Understand → frame → design → build → verify", 23, tone.FANUS, "middle")
    save(theme, "map", 1200, 610, "Map of 16 projects and how they connect.", body, d)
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
