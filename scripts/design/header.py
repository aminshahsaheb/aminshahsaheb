"""Top of the page: hero and collaboration band."""

import random
from datetime import date

from .activity import gem
from .export import save
from .materials import backdrop, badge, beam, frame
from .scenes import lantern
from .shapes import A, C, G, P, R, glow, grad, star
from .sky import NAMES, history, loupe, sky
from .tokens import tone
from .typography import BOLD, SANS, SERIF, T


# ---------------------------------------------------------------- page furniture
def medallion(d, cx, cy, scale, shown):
    """The astrolabe at its chosen size, with the four branch jewels and engraved labels around it."""
    out = C(cx, cy, round(235 * scale), glow(d, "med", tone.FANUS, 0.2))
    zoomed = f'transform="translate({cx * (1 - scale):.1f} {cy * (1 - scale):.1f}) scale({scale})"'
    art, found = sky(d, cx, cy)
    out += G(art, extra=zoomed) + C(cx, cy, round(36 * scale), tone.BG, tone.FANUS, 1.2, 'fill-opacity=".82"')
    out += lantern(d, tone.FANUS, cx, cy + 3, round(0.42 * scale, 3))
    r = 160 * scale
    nodes = [
        (cx, cy - r, tone.APPS, "apps", "Native apps", cx, cy - r - 46),
        (cx + r, cy, tone.FANUS, "fanus", "Human–AI", cx + r + 4, cy + 52),
        (cx, cy + r, tone.BIZ, "biz", "Business", cx, cy + r + 58),
        (cx - r, cy, tone.RES, "research", "Research", cx - r - 4, cy + 52),
    ]
    for x, y, col, kind, name, tx, ty in nodes:
        out += badge(round(x, 1), round(y, 1), 21, col, kind)
        w = BOLD.width(name, 22) + 22
        out += R(
            round(tx - w / 2, 1),
            round(ty - 22, 1),
            round(w, 1),
            31,
            tone.BG,
            "#fff" if tone.BG[1] == "0" else tone.LINE,
            15,
            1,
            'fill-opacity=".82" stroke-opacity=".3"',
        ) + T(d, BOLD, round(tx, 1), round(ty, 1), name, 22, tone.INK, "middle")
    return out + G(loupe(d, cx, cy, found, scale * shown), extra=zoomed)  # the glass rides above everything


def starfield(w, h, count):
    """Quiet stars behind everything; a few breathe."""
    rnd = random.Random(1001)
    out = ""
    for i in range(count):
        x, y, r = rnd.randint(14, w - 14), rnd.randint(14, h - 14), rnd.choice((0.8, 1, 1.2, 1.7))
        breathe = A("opacity", ".15;.9;.15", 3 + i % 5, begin=i * 0.37) if i % 9 == 0 else ""
        out += C(x, y, r, tone.INK if i % 4 else tone.FANUS, extra=f'opacity="{rnd.choice((0.18, 0.28, 0.4))}"', inner=breathe)
    return out


def liquid(d, x, y, text, size, anchor, key):
    w = SERIF.width(text, size)
    left = x - w / 2 if anchor == "middle" else x
    metal = grad(d, key + "g", tone.FANUS, tone.INK, True)  # glyph space is y-up: gold at the foot, ink at the head
    d[key + "g"] = d[key + "g"].replace('offset="1"', 'offset=".72"')
    d[key] = (
        f'<mask id="{key}" maskUnits="userSpaceOnUse" x="{left - 10:.0f}" y="{y - size}" width="{w + 20:.0f}" height="{size * 1.4:.0f}">'
        f"{T(d, SERIF, x, y, text, size, '#fff', anchor)}</mask>"
    )
    band = grad(d, key + "s", "#fff", "#fff", False, 0, 0)
    d[key + "s"] = d[key + "s"].replace(
        '<stop offset="1"', '<stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1"'
    )
    sheen = R(
        round(left - 160),
        y - size,
        120,
        round(size * 1.4),
        band,
        rx=0,
        inner=A("x", f"{left - 160:.0f};{left + w + 40:.0f};{left + w + 40:.0f}", 7, "0;.34;1"),
    )
    return T(d, SERIF, x, y, text, size, metal, anchor) + G(sheen, extra=f'mask="url(#{key})"')


ROLES = ("Systems builder", "Product engineer", "Researcher")


def roles(d, x, y, size, anchor):
    """The three roles; a light passes from one to the next."""
    widths = [BOLD.width(word, size) for word in ROLES]
    gap = size * 1.25
    total = sum(widths) + gap * 2
    left = x - total / 2 if anchor == "middle" else x
    out = ""
    for i, (word, w) in enumerate(zip(ROLES, widths)):
        lit = A("opacity", ".62;1;.62;.62", 6, "0;.12;.34;1", 6 - 2 * i)
        out += G(T(d, BOLD, round(left, 1), y, word, size, tone.FANUS), lit)
        if i < 2:
            out += P(star(left + w + gap / 2, y - size * 0.32, size * 0.24), tone.FANUS, 1.2)
        left += w + gap
    return out


def facts():
    data = history()
    total = sum(r["commits"] for r in data["repos"].values())
    day = date.fromisoformat(data["checked"])
    return (
        f"{len(data['repos'])} repositories · {total:,} commits",
        f"charted {day.day} {day:%b %Y} · outer ring: commits per week",
    )


def hero(theme):
    label = "Amin Shahsaheb. Systems builder, product engineer, researcher. Build with intent. Verify with care."
    count, when = facts()
    d = {}
    body = backdrop(d, 1200, 600, drift=False) + starfield(1200, 600, 90) + medallion(d, 868, 298, 1.17, 830 / 1200)
    body += liquid(d, 64, 130, "Amin", 100, "start", "h1") + liquid(d, 64, 232, "Shahsaheb", 100, "start", "h2")
    body += R(68, 256, 96, 4, tone.FANUS, rx=2) + R(170, 256, 34, 4, tone.BIZ, rx=2) + R(210, 256, 14, 4, tone.APPS, rx=2)
    body += roles(d, 68, 302, 24, "start")
    body += T(d, SERIF, 68, 376, "Build with intent. Verify with care.", 34, tone.INK)
    body += T(d, SANS, 68, 416, "Useful software, inspectable systems", 23, tone.MUTED) + T(
        d, SANS, 68, 446, "and reproducible evidence.", 23, tone.MUTED
    )
    body += R(68, 484, 470, 82, tone.BG, tone.LINE, 14, 1, 'fill-opacity=".45"')
    body += T(d, BOLD, 88, 519, count, 25, tone.INK, maxw=440) + T(d, SANS, 88, 549, when, 18, tone.MUTED, maxw=440)
    save(theme, "hero", 1200, 600, label, body, d)
    d = {}
    body = backdrop(d, 600, 1040, drift=False) + starfield(600, 1040, 70)
    body += liquid(d, 300, 102, "Amin", 88, "middle", "m1") + liquid(d, 300, 190, "Shahsaheb", 88, "middle", "m2")
    body += R(252, 214, 96, 4, tone.FANUS, rx=2) + roles(d, 300, 258, 22, "middle")
    body += medallion(d, 300, 566, 1.08, 358 / 600)
    body += T(d, SERIF, 300, 878, "Build with intent.", 40, tone.INK, "middle") + T(
        d, SERIF, 300, 926, "Verify with care.", 40, tone.INK, "middle"
    )
    body += T(d, BOLD, 300, 976, count, 26, tone.FANUS, "middle") + T(
        d, SANS, 300, 1008, when, 20, tone.MUTED, "middle", maxw=560
    )
    save(theme, "hero-m", 600, 1040, label, body, d)


# ---------------------------------------------------------------- collaboration band
def latest():
    """The most recently updated repository (the busiest one wins a tie)."""
    repos = history()["repos"]
    slug = max(repos, key=lambda s: (repos[s]["last"], repos[s]["commits"]))
    day = date.fromisoformat(repos[slug]["last"])
    return f"Latest work: {NAMES[slug]} · {day.day} {day:%b}"


def cta(theme):
    news = latest()
    for name, w, h in (("cta", 1200, 164), ("cta-m", 600, 306)):
        d = {}
        body = frame(d, 2, 2, w - 4, h - 4, tone.FANUS, 22, 34) + beam(2, 2, w - 4, h - 4, 22, tone.FANUS, 6)

        def ring(x, y):
            return "".join(
                C(
                    x,
                    y,
                    18,
                    "none",
                    tone.FANUS,
                    1.5,
                    inner=A("r", "24;58", 3, begin=i * 1.5) + A("opacity", ".8;0", 3, begin=i * 1.5),
                )
                for i in range(2)
            )

        if w > 600:
            body += ring(92, 78) + lantern(d, tone.FANUS, 92, 84, 0.72)
            body += T(d, SERIF, 178, 66, "Open to collaboration", 44, tone.INK)
            body += T(d, SANS, 180, 104, "Code contributors · Research partners · Product collaborations", 24, tone.MUTED)
            body += gem(d, 188, 133, 5, tone.GREEN, True) + T(d, SANS, 204, 140, news, 21, tone.GREEN)
            path = "M1040 56v40m-13-13l13 13l13-13"
            body += G(
                P(path, tone.FANUS, 3),
                '<animateTransform attributeName="transform" type="translate" values="0 0;0 8;0 0" dur="1.8s" repeatCount="indefinite"/>',
            )
            body += T(d, BOLD, 1040, 126, "say hello", 19, tone.FANUS, "middle")
        else:
            body += ring(300, 58) + lantern(d, tone.FANUS, 300, 63, 0.56)
            body += T(d, SERIF, 300, 142, "Open to collaboration", 42, tone.INK, "middle")
            body += T(d, SANS, 300, 186, "Code contributors · Research partners", 25, tone.MUTED, "middle")
            body += T(d, SANS, 300, 220, "Product collaborations", 25, tone.MUTED, "middle")
            width = SANS.width(news, 23)
            body += gem(d, 292 - width / 2, 262, 5.5, tone.GREEN, True) + T(
                d, SANS, 308, 270, news, 23, tone.GREEN, "middle", maxw=520
            )
        save(
            theme, name, w, h, "Open to collaboration: code contributors, research partners and product collaborations.", body, d
        )
