"""Principles lanterns and the layered technical scope, both read from README.md."""

from .export import save
from .materials import badge, frame, gbox
from .scenes import lantern
from .shapes import A, C, G, P, R, glow, go, star
from .tokens import ROOT, tone
from .typography import BOLD, SANS, SERIF, T


# ---------------------------------------------------------------- README is the source for the next two drawings
def section(title):
    return (ROOT / "README.md").read_text(encoding="utf-8").split(f"## {title}\n", 1)[1].split("\n## ", 1)[0]


def two_lines(text):
    words = text.split()
    cuts = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return min(cuts, key=lambda c: max(SERIF.width(c[0], 29), SERIF.width(c[1], 29)))


def principles(theme):
    """Five lanterns on one cord: the principles are the lights the work is done by."""
    names = [
        p.strip()
        for p in next(line for line in section("Principles").splitlines() if line.startswith("**")).strip("*").split("\u00b7")
    ]

    def lamp(d, x, y, scale, hang, i):
        turn = C(
            x,
            y + 2,
            92 * scale + 14,
            glow(d, "turn", "#FFC65C", 0.65),
            extra='opacity="0"',
            inner=A("opacity", "0;1;0;0;0;0", 10, "0;.1;.22;.5;.8;1", 10 - 2 * i),
        )
        sway = (
            f'<animateTransform attributeName="transform" type="rotate" values="-1.6 {x} {hang};1.6 {x} {hang};-1.6 {x} {hang}" '
            f'dur="{6 + i * 0.5}s" begin="-{i * 1.3}s" repeatCount="indefinite"/>'
        )
        chain = P(f"M{x} {hang}V{y - 84 * scale:.0f}", tone.FANUS, 1.8, extra='stroke-dasharray="1 5"')
        return turn + G(chain + lantern(d, tone.FANUS, x, y, scale), sway)

    d = {}
    xs = [150, 375, 600, 825, 1050]
    body = frame(d, 2, 2, 1196, 396, tone.FANUS, 24, 40)
    cord = "M36 38Q93 74 150 58" + "".join(f"Q{a + 112} 100 {a + 225} 58" for a in xs[:-1]) + "Q1107 74 1164 38"
    body += P(cord, tone.FANUS, 2)
    for i, (x, y, name) in enumerate(zip(xs, (182, 200, 216, 200, 182), names)):
        body += lamp(d, x, y, 0.84, 58, i) + P(star(x, 58, 10), tone.FANUS, 1.6, tone.BG)
        a, b = two_lines(name)
        body += T(d, SERIF, x, 334, a, 29, tone.INK, "middle", maxw=224) + T(
            d, SERIF, x, 370, b, 29, tone.INK, "middle", maxw=224
        )
    label = "Principles: " + ", ".join(names) + "."
    save(theme, "principles", 1200, 400, label, body, d)
    d = {}
    body = frame(d, 2, 2, 596, 616, tone.FANUS, 24, 36)
    for i, name in enumerate(names):
        y = 78 + i * 116
        body += lamp(d, 94, y, 0.58, y - 80 if i else 4, i) + T(d, SERIF, 176, y + 10, name, 31, tone.INK, maxw=400)
    save(theme, "principles-m", 600, 620, label, body, d)


def scope_rows():
    rows = [
        [c.strip() for c in line.strip().strip("|").split("|")]
        for line in section("Technical scope").splitlines()
        if line.startswith("|")
    ]
    return [(r[0], [t.strip() for t in r[1].split(",")]) for r in rows[2:]]


def wrap(items, size, avail):
    lines, used = [[]], 0
    for item in items:
        w = BOLD.width(item, size) + 28
        if used + w > avail and lines[-1]:
            lines.append([])
            used = 0
        lines[-1].append((item, w))
        used += w + 10
    return lines


def scope(theme):
    """An architectural section: each layer rests on the next, verification is the foundation."""
    rows, colors, kinds = scope_rows(), [tone.APPS, tone.BIZ, tone.RES, tone.FANUS], ["apps", "biz", "data", "research"]
    label = "Technical scope. " + " ".join(f"{n}: {', '.join(t)}." for n, t in rows)
    for name, w, size, left, avail in (("scope", 1200, 20, 448, 688), ("scope-m", 600, 22, 76, 466)):
        phone = w == 600
        d, body, y, mids = {}, "", 44, []
        x0, x1 = (38, 562) if phone else (78, 1150)
        for i, (title, tech) in enumerate(rows):
            c, base = colors[i % 4], i == len(rows) - 1
            chips = wrap(tech, size, avail)
            h = len(chips) * 44 + (70 if phone else 30) + ((40 if phone else 16) if base else 0)
            slab = P(f"M{x0} {y}l18 -16H{x1 + 18}l-18 16Z", c, 1.4, c, extra='fill-opacity=".22"')
            slab += P(f"M{x1} {y}l18 -16v{h}l-18 16Z", c, 1.4, c, extra='fill-opacity=".10"')
            slab += R(x0, y, x1 - x0, h, tone.BG, c, 0, 1.8) + R(x0, y, x1 - x0, h, c, rx=0, extra='fill-opacity=".06"')
            if base:  # section hatching marks the ground it all stands on
                d["hatch"] = (
                    f'<pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                    f'<path d="M0 0V12" stroke="{c}" stroke-opacity=".4" stroke-width="2"/></pattern>'
                )
                slab += R(x0, y + h - 12, x1 - x0, 12, "url(#hatch)", rx=0)
            mid = y + (32 if phone else h / 2 - (8 if base else 0))
            mids.append(mid)
            if phone:
                slab += T(d, SERIF, x0 + 38, mid + 10, title, 30, tone.INK, maxw=470)
                if base:
                    slab += T(d, SANS, x1 - 22, y + h - 24, "the foundation", 21, c, "end")
            else:
                lines = two_lines(title) if SERIF.width(title, 28) > 300 else (title,)
                for n, line in enumerate(lines):
                    slab += T(d, SERIF, x0 + 46, mid + 10 + (n - (len(lines) - 1) / 2) * 31, line, 28, tone.INK, maxw=300)
                if base:
                    slab += T(d, SANS, x0 + 46, mid + 58, "the foundation", 19, c)
            top = y + (60 if phone else (h - len(chips) * 44 - (16 if base else 0)) / 2 + 4)
            for row, line in enumerate(chips):
                x = left
                for item, cw in line:
                    slab += gbox(x, top + row * 44, round(cw, 1), 36, c, 18) + T(
                        d, BOLD, x + cw / 2, top + row * 44 + 25, item, size, tone.INK, "middle"
                    )
                    x += cw + 10
            body += slab + badge(x0, round(mid), 24, c, kinds[i % 4])
            y += h + 26
        light = f"M{x0} {mids[-1]:.0f}V{mids[0]:.0f}"
        body = P(light, tone.FANUS, 1.6, extra='stroke-dasharray="3 6"') + body
        body += go(light, 5, tone.INK, 4.5)
        height = y + 2
        save(theme, name, w, height, label, frame(d, 2, 2, w - 4, height - 4, tone.FANUS, 24, 36) + body, d)
