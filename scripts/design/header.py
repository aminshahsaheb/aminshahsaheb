"""Top of the page: hero and collaboration band."""

import math

from .export import save
from .materials import backdrop, badge, beam, frame
from .scenes import lantern
from .shapes import A, C, G, P, R, glow, go, grad, spin, star
from .tokens import tone
from .typography import BOLD, SANS, SERIF, T


# ---------------------------------------------------------------- page furniture
def medallion(d, cx, cy, mobile=False):
    out = C(cx, cy, 205, glow(d, "med", tone.FANUS, 0.2)) + C(cx, cy, 160, "none", tone.LINE, 1.5)

    def at(q, k):
        return f"{cx + q * math.cos(k * math.pi / 8):.1f} {cy + q * math.sin(k * math.pi / 8):.1f}"

    for i in range(16):
        col = (tone.APPS, tone.FANUS, tone.BIZ, tone.RES)[i // 4]
        for q0, q1, shift, o in ((58, 122, 0, ".17;.62;.17;.17"), (122, 150, 0.5, ".09;.36;.09;.09")):
            out += P(
                f"M{at(q0, i + shift)}L{at(q1, i + 0.5 + shift)}L{at(q0, i + 1 + shift)}L{at(q0 * 0.72, i + 0.5 + shift)}Z",
                col,
                0.8,
                col,
                extra='opacity=".17" stroke-opacity=".9"',
                inner=A("opacity", o, 6.4, "0;.12;.35;1", round(6.4 - i * 0.4 - shift * 0.8, 2)),
            )
    out += G(
        P(star(cx, cy, 122), tone.FANUS, 1.5) + P(star(cx, cy, 122, 22.5), tone.FANUS, 0.8, extra='opacity=".45"'),
        spin(cx, cy, 120),
    )
    out += G(P(star(cx, cy, 84, 11.25), tone.BIZ, 1.5), spin(cx, cy, 80, True)) + G(
        P(star(cx, cy, 52), tone.APPS, 1.5, tone.PANEL), spin(cx, cy, 60)
    )
    out += "".join(
        C(
            cx + 190 * math.cos(a),
            cy + 190 * math.sin(a),
            1.6,
            tone.FANUS,
            extra='opacity=".25"',
            inner=A("opacity", ".25;.9;.25", 3 + j % 4, begin=j * 0.37),
        )
        for j, a in enumerate(n * math.tau / 24 + math.tau / 48 for n in range(24))
    )
    out += lantern(d, tone.FANUS, cx, cy + 6, 0.52)
    nodes = [
        (cx, cy - 160, tone.APPS, "Native apps", cx, cy - 184),
        (cx + 160, cy, tone.FANUS, "Human–AI", cx + 160, cy + 44),
        (cx, cy + 160, tone.BIZ, "Business", cx, cy + 196),
        (cx - 160, cy, tone.RES, "Research", cx - 160, cy + 44),
    ]
    for i, (x, y, col, name, tx, ty) in enumerate(nodes):
        line = f"M{x} {y}L{cx + (x - cx) * 0.42:.0f} {cy + (y - cy) * 0.42:.0f}"
        out += P(line, col, 1.5) + go(line, 3.4, col, 4, i * 0.85) + badge(x, y, 22, col, ["apps", "fanus", "biz", "research"][i])
        w = BOLD.width(name, 23) + 18
        out += R(
            tx - w / 2,
            ty - 22,
            w,
            31,
            tone.BG,
            "#fff" if tone.BG[1] == "0" else tone.LINE,
            15,
            1,
            'fill-opacity=".55" stroke-opacity=".22"',
        ) + T(d, BOLD, tx, ty, name, 23, tone.INK, "middle")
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


def hero(theme):
    d = {}
    body = backdrop(d, 1200, 500) + medallion(d, 915, 250)
    body += (
        liquid(d, 66, 160, "Amin Shahsaheb", 76, "start", "hn")
        + R(70, 184, 96, 4, tone.FANUS, rx=2)
        + R(172, 184, 34, 4, tone.BIZ, rx=2)
        + R(212, 184, 14, 4, tone.APPS, rx=2)
    )
    body += T(d, BOLD, 68, 232, "Systems builder, product engineer, researcher", 26, tone.FANUS)
    body += T(d, SERIF, 68, 322, "Build with intent. Verify with care.", 35, tone.INK)
    body += T(d, SANS, 68, 368, "Useful software, inspectable systems", 24, tone.MUTED) + T(
        d, SANS, 68, 400, "and reproducible evidence.", 24, tone.MUTED
    )
    save(theme, "hero", 1200, 500, "Amin Shahsaheb. Build with intent. Verify with care.", body, d)
    d = {}
    body = (
        backdrop(d, 600, 850) + liquid(d, 300, 108, "Amin Shahsaheb", 62, "middle", "hm") + R(252, 132, 96, 4, tone.FANUS, rx=2)
    )
    body += T(d, BOLD, 300, 184, "Systems builder · product engineer", 27, tone.FANUS, "middle") + T(
        d, BOLD, 300, 218, "and researcher", 27, tone.FANUS, "middle"
    )
    body += medallion(d, 300, 474, True)
    body += T(d, SERIF, 300, 752, "Build with intent.", 40, tone.INK, "middle") + T(
        d, SERIF, 300, 802, "Verify with care.", 40, tone.INK, "middle"
    )
    save(theme, "hero-m", 600, 850, "Amin Shahsaheb. Build with intent. Verify with care.", body, d)


# ---------------------------------------------------------------- collaboration band
def cta(theme):
    for name, w, h in (("cta", 1200, 156), ("cta-m", 600, 264)):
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
            body += T(d, SERIF, 178, 72, "Open to collaboration", 44, tone.INK)
            body += T(d, SANS, 180, 116, "Code contributors · Research partners · Product collaborations", 24, tone.MUTED)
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
        save(
            theme, name, w, h, "Open to collaboration: code contributors, research partners and product collaborations.", body, d
        )
