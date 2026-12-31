"""The three featured orosi arches."""

import math

from .activity import pulse
from .export import save
from .materials import badge, frame, gbox
from .scenes import lantern, s_cleardesk, s_notchly
from .shapes import A, C, G, P, R, glow, grad, star, tiles
from .tokens import tone
from .typography import BOLD, SANS, SERIF, T

# ---------------------------------------------------------------- featured: three iwan arches
ARCHES = [
    ("Notchly", "APPS", "apps", ("Your MacBook notch as a glass", "island: media, timers, clipboard."), "Released · macOS 14+"),
    (
        "Fānus Living Seal",
        "FANUS",
        "fanus",
        ("A research engine for honesty", "in conversations with AI."),
        "Python · tests run in CI",
    ),
    ("ClearDesk", "APPS", "apps", ("One glass button hides and", "restores your desktop icons."), "Homebrew · macOS 13+"),
]


def arch(dx):
    """A pointed Persian arch; dx insets it for the inner inlay line."""
    return (
        f"M{12 + dx} {528 - dx}V{196 + dx * 0.4}C{12 + dx} {98 + dx} {88 + dx * 0.6} {76 + dx} 200 {30 + dx * 1.4}"
        f"C{312 - dx * 0.6} {76 + dx} {388 - dx} {98 + dx} {388 - dx} {196 + dx * 0.4}V{528 - dx}Z"
    )


def featured(theme):
    for title, key, kind, lines, tag in ARCHES:
        c, d = getattr(tone, key), {}
        d["in"] = f'<clipPath id="in"><path d="{arch(10)}"/></clipPath>'
        inside = (
            R(0, 0, 400, 540, tiles(d, "t", c, 50, 0.15), rx=0)
            + f'<ellipse cx="200" cy="175" rx="190" ry="180" fill="{glow(d, "halo", c, 0.34)}"/>'
        )
        inside += R(0, 300, 400, 240, grad(d, "floor", tone.BG, tone.BG, True, 0, 1), rx=0) + R(0, 352, 400, 188, tone.BG, rx=0)
        inside += "".join(
            C(x, y, 1.8, c, extra='opacity=".2"', inner=A("opacity", ".2;1;.2", 2.5 + i % 3, begin=i * 0.41))
            for i, (x, y) in enumerate(
                [(74, 150), (110, 108), (156, 92), (262, 100), (312, 130), (336, 196), (62, 236), (338, 268), (200, 112)]
            )
        )

        def hub(q, k):
            return f"{200 + q * math.cos(math.pi * (1 + k / 8)):.1f} {222 + q * math.sin(math.pi * (1 + k / 8)):.1f}"

        for i in range(8):
            col = (c, tone.BIZ, c, tone.RES, c, tone.APPS, c, tone.FANUS)[i]
            inside += P(
                f"M{hub(122, i)}L{hub(196, i)}A196 196 0 0 1 {hub(196, i + 1)}L{hub(122, i + 1)}A122 122 0 0 0 {hub(122, i)}Z",
                "#fff",
                1,
                col,
                extra='fill-opacity=".22" stroke-opacity=".22"',
            )
            inside += P(
                f"M{hub(122, i)}L{hub(159, i + 0.5)}L{hub(122, i + 1)}M{hub(196, i)}L{hub(159, i + 0.5)}L{hub(196, i + 1)}",
                c,
                1,
                extra='stroke-opacity=".5"',
            )
        if kind == "fanus":
            art = lantern(d, c, 200, 208, 1.38)
        else:
            scene = s_notchly if title == "Notchly" else s_cleardesk
            bezel = (
                R(82, 0, 436, 192, "none", c, 24, 3.5)
                + P("M44 200H556L536 216H64Z", c, 3, tone.PANEL)
                + P("M262 200h76l-8 7h-60Z", c, 1.5, tone.BG)
            )
            art = f'<g transform="translate(-10 138) scale(.7)">{scene(d, c)}{bezel}</g>'
        water = "".join(
            f'<ellipse cx="200" cy="316" rx="34" ry="4" fill="none" stroke="{c}" stroke-width="1.4">'
            + A("rx", "34;165", 5, begin=i * 2.5)
            + A("ry", "4;17", 5, begin=i * 2.5)
            + A("opacity", ".75;0", 5, begin=i * 2.5)
            + "</ellipse>"
            for i in range(1)
        )
        water += f'<ellipse cx="200" cy="316" rx="92" ry="9" fill="{glow(d, "pool", c, 0.5)}"/>'
        body = P(arch(0), "none", 0, tone.BG) + G(inside + water + art, extra='clip-path="url(#in)"')
        body += P(arch(0), c, 2.4) + P(arch(10), "#fff" if tone.BG[1] == "0" else c, 1.2, extra='stroke-opacity=".35"')
        body += P(
            arch(0),
            "#fff" if tone.BG[1] == "0" else tone.FANUS,
            3.2,
            extra='pathLength="100" stroke-dasharray="10 90"',
            inner=A("stroke-dashoffset", "100;0", 7),
        )
        body += badge(200, 38, 32, c, kind)
        body += T(d, SERIF, 200, 362, title, 36, tone.INK, "middle", maxw=350)
        body += R(176, 376, 48, 3, c, rx=1.5)
        body += T(d, SANS, 200, 409, lines[0], 21, tone.MUTED, "middle", maxw=350) + T(
            d, SANS, 200, 435, lines[1], 21, tone.MUTED, "middle", maxw=350
        )
        w = BOLD.width(tag, 17) + 30
        body += gbox(200 - w / 2, 449, w, 30, c, 15) + T(d, BOLD, 200, 470, tag, 17, tone.INK, "middle")
        slug = {"Notchly": "notchly", "ClearDesk": "cleardesk"}.get(title, "seal")
        repo = {"notchly": "notchly", "cleardesk": "cleardesk", "seal": "Fanus-Living-Seal"}[slug]
        body += pulse(d, repo, 50, 510, 298, c, short=True)
        save(theme, f"arch-{slug}", 400, 540, f"{title}. {' '.join(lines)}", body, d)


PATHS = [
    ("use", "APPS", "apps", "Use something", ("Notchly · ClearDesk · Vetro", "on your Mac")),
    ("read", "FANUS", "fanus", "Read the engineering", ("Fānus Living Seal · Vetro", "behind a system")),
    ("judge", "RES", "research", "Judge the claims", ("Verify Evaluation · BTC Signal Lab", "how claims are tested")),
]
DOORWAY = "M72 326V152C72 92 132 70 200 44C268 70 328 92 328 152V326Z"


def leaf(d, side, c):
    """One half of a wooden-lattice door: girih panel, three khatam studs and a ring knocker."""
    edge = 72 if side < 0 else 328
    shape = "M72 326V152C72 92 132 70 200 44V326Z" if side < 0 else "M200 44C268 70 328 92 328 152V326H200Z"
    mid = (edge + 200) / 2
    art = P(shape, c, 2, tone.PANEL) + P(shape, "none", 0, tiles(d, "leaf", c, 32, 0.5))
    art += R(mid - 44, 150, 88, 156, "none", c, 6, 1.4, 'stroke-opacity=".7"')
    art += "".join(P(star(mid, y, 13), c, 1.4, tone.BG) for y in (176, 228, 280))
    return art + C(200 + side * 17, 232, 9, "none", tone.INK, 2.4) + C(200 + side * 17, 222, 3, tone.INK)


def swing(art, side):
    """Hinged at the jamb: the leaf turns inwards a little and back, never quite shut."""
    hinge = 72 if side < 0 else 328
    move = (
        '<animateTransform attributeName="transform" type="scale" values=".74 1;.5 1;.5 1;.74 1" '
        'keyTimes="0;.35;.65;1" dur="7s" repeatCount="indefinite"/>'
    )
    return f'<g transform="translate({hinge} 0)"><g transform="scale(.74 1)">{move}<g transform="translate({-hinge} 0)">{art}</g></g></g>'


def doorway(d, c, kind):
    """The arched door itself: warm light, two leaves swinging inwards and the keystone jewel."""
    d["way"] = f'<clipPath id="way"><path d="{DOORWAY}"/></clipPath>'
    hue = glow(d, "hue", c, 0.55 if tone.BG[1] == "0" else 0.18)
    light = R(72, 40, 256, 290, glow(d, "lamp", "#FFFBEA", 1), rx=0) + R(72, 40, 256, 290, hue, rx=0)
    rays = "".join(
        P(f"M200 232L{200 + 190 * math.cos(a):.0f} {232 + 190 * math.sin(a):.0f}", "#FFF4D6", 1.2, extra='stroke-opacity=".35"')
        for a in (math.radians(k * 22.5) for k in range(16))
    )
    flicker = A("fill-opacity", ".10;.30;.30;.10", 7, "0;.35;.65;1")
    out = P("M150 326H250L326 356H74Z", "none", 0, "#FFC65C", 'fill-opacity=".16"', flicker)
    inside = R(72, 40, 256, 290, "#D99A35", rx=0) + light + rays + swing(leaf(d, -1, c), -1) + swing(leaf(d, 1, c), 1)
    out += G(inside, extra='clip-path="url(#way)"')
    return out + P(DOORWAY, c, 3) + P("M60 328H340", c, 3) + badge(200, 44, 27, c, kind)


def doors(theme):
    for slug, key, kind, title, lines in PATHS:
        c, d = getattr(tone, key), {}
        way = doorway(d, c, kind)
        label = f"{title}. {' '.join(lines)}"
        body = frame(d, 8, 8, 384, 462, c, 22, 24) + way
        body += T(d, SERIF, 200, 392, title, 31, tone.INK, "middle", maxw=360)
        body += T(d, SANS, 200, 426, lines[0], 22, c, "middle", maxw=360) + T(
            d, SANS, 200, 452, lines[1], 22, tone.MUTED, "middle", maxw=360
        )
        save(theme, f"door-{slug}", 400, 478, label, body, d)
        # phones: the same door lying beside its words, so three of them stay short
        names = lines[0].split(" · ") if SANS.width(lines[0], 25) > 320 else [lines[0]]
        body = frame(d, 4, 4, 512, 192, c, 20, 18) + f'<g transform="translate(-14 -3) scale(.54)">{way}</g>'
        body += T(d, SERIF, 180, 62, title, 31, tone.INK, maxw=326)
        for n, line in enumerate(names):
            body += T(d, SANS, 180, 104 + n * 30, line, 25, c, maxw=326)
        body += T(d, SANS, 180, 106 + len(names) * 31, lines[1], 24, tone.MUTED, maxw=326)
        save(theme, f"door-{slug}-m", 520, 200, label, body, d)
