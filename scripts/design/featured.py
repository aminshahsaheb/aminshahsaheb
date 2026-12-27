"""The three featured orosi arches."""

import math

from .export import save
from .materials import badge, gbox
from .scenes import lantern, s_cleardesk, s_notchly
from .shapes import A, C, G, P, R, glow, grad, tiles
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
        body += T(d, SERIF, 200, 376, title, 37, tone.INK, "middle", maxw=350)
        body += R(176, 392, 48, 3, c, rx=1.5)
        body += T(d, SANS, 200, 428, lines[0], 21, tone.MUTED, "middle", maxw=350) + T(
            d, SANS, 200, 456, lines[1], 21, tone.MUTED, "middle", maxw=350
        )
        w = BOLD.width(tag, 17) + 30
        body += gbox(200 - w / 2, 478, w, 30, c, 15) + T(d, BOLD, 200, 499, tag, 17, tone.INK, "middle")
        slug = {"Notchly": "notchly", "ClearDesk": "cleardesk"}.get(title, "seal")
        save(theme, f"arch-{slug}", 400, 540, f"{title}. {' '.join(lines)}", body, d)
