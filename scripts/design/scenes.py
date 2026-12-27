"""One animated illustration per project."""

import math
import random

from .materials import chip, gbox
from .shapes import A, C, G, P, R, glow, go, grad, spin, star
from .tokens import tone
from .typography import BOLD, SANS, T


# ---------------------------------------------------------------- project scenes (600 x 184)
def s_notchly(d, c):
    wall = grad(d, "wall", "#4C63D9", "#B0569C")
    out = R(92, 10, 416, 174, wall, tone.LINE, 16) + R(92, 10, 416, 18, "#000", extra='opacity=".28"', rx=9)
    out += "".join(C(108 + i * 13, 19, 3, "#fff", extra='opacity=".7"') for i in range(3))
    k = "0;.7;.8;.92;1"
    island = R(
        250,
        10,
        100,
        24,
        "#05070C",
        rx=14,
        inner=A("x", "150;150;250;250;150", 6, k)
        + A("width", "300;300;100;100;300", 6, k)
        + A("height", "132;132;24;24;132", 6, k),
    )
    inner = R(168, 46, 46, 46, grad(d, "art", "#FFB061", "#E4457E"), rx=10)
    inner += R(226, 52, 104, 8, "#fff", rx=4) + R(226, 68, 70, 6, "#8C93A6", rx=3)
    inner += R(226, 84, 120, 4, "#333A4D", rx=2) + R(226, 84, 20, 4, "#fff", rx=2, inner=A("width", "20;120", 6))
    for i in range(6):
        h = [12, 24, 16, 28, 18, 10][i]
        inner += R(
            368 + i * 10,
            68 - h / 2,
            5,
            h,
            "#FF86B0",
            rx=2,
            inner=A("height", f"{h};6;{h}", 0.9 + i * 0.13) + A("y", f"{68 - h / 2};65;{68 - h / 2}", 0.9 + i * 0.13),
        )
    inner += "".join(
        R(170 + i * 46, 104, 28, 28, col, rx=8)
        for i, col in enumerate(["#4C7BF0", "#38C172", "#FF9F43", "#EF4F7A", "#9B6BF2", "#2BB8D6"])
    )
    return out + island + G(inner, A("opacity", "1;1;0;0;1", 6, "0;.66;.7;.95;1"))


def s_cleardesk(d, c):
    out = R(92, 10, 416, 174, grad(d, "desk", "#1C2458", "#5A2E73"), tone.LINE, 16)
    icons = ""
    for j in range(2):
        for i in range(4):
            x, y = 118 + i * 58, 32 + j * 70
            if (i + j) % 2:
                icons += P(f"M{x + 4} {y}h22l10 10v32h-32z", "none", 0, "#E9EEF8") + "".join(
                    R(x + 10, y + 18 + n * 7, 18, 3, "#9AA6C4", rx=1) for n in range(3)
                )
            else:
                icons += (
                    R(x, y + 4, 16, 8, "#7FC4F5", rx=3)
                    + R(x, y + 9, 38, 30, "#59ADEB", rx=5)
                    + R(x, y + 16, 38, 23, "#86CBF7", rx=5)
                )
            icons += R(x + 4, y + 49, 28, 4, "#FFFFFF", rx=2, extra='opacity=".55"')
    out += G(icons, A("opacity", "1;1;0;0;1", 5, "0;.56;.63;.88;1"))
    orb = grad(d, "orb", "#B7A6FF", "#4B45C6", True)
    ripple = C(
        430, 97, 34, "none", "#fff", 2, inner=A("r", "34;34;80;80", 5, "0;.56;.74;1") + A("opacity", "0;.9;0;0", 5, "0;.56;.74;1")
    )
    out += ripple + C(430, 97, 44, glow(d, "og", "#C9BBFF", 0.8)) + C(430, 97, 34, orb, "#E6E0FF", 2)
    out += P("M411 97q19-22 38 0q-19 22-38 0z", "#fff", 3) + C(430, 97, 6, "#fff")
    out += P("M415 112L447 80", "#fff", 3.5, inner=A("opacity", "0;0;1;1;0", 5, "0;.56;.63;.88;1"))
    return out + P("M408 84q8-16 26-18", "#fff", 3, extra='opacity=".7"')


def s_vetro(d, c):
    out = R(170, 16, 260, 160, tone.PANEL, tone.LINE, 24, 2)
    edges = [
        ("Volume", tone.APPS, 422, 40, 6, 112, 474, 100),
        ("Light", tone.FANUS, 172, 40, 6, 112, 126, 100),
        ("Keys", "#8B5CF6", 210, 18, 180, 6, 300, 14),
        ("Media", tone.PINK, 210, 168, 180, 6, 300, 162),
    ]
    for i, (name, col, x, y, w, h, tx, ty) in enumerate(edges):
        a = A("opacity", ".3;1;.3;.3;.3", 8, "0;.12;.25;.6;1", i * 2)
        cx, cy = x + w / 2, y + h / 2
        out += G(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{max(w, 40) * 0.75}" ry="{max(h, 40) * 0.75}" fill="{glow(d, "v%d" % i, col, 0.55)}"/>'
            + R(x, y, w, h, col, rx=3),
            a,
        )
        if i < 2:
            out += T(d, BOLD, tx, ty + 6, name, 19, col, "middle")
        else:
            out += T(d, BOLD, tx, 48 if i == 2 else 154, name, 19, col, "middle")
    finger = C(408, 130, 13, tone.INK, extra='opacity=".9"', inner=A("cy", "134;58;58;134", 4, "0;.45;.6;1"))
    hud = R(232, 76, 136, 34, tone.BG, tone.LINE, 17) + P("M247 89h5l7-6v20l-7-6h-5z", "#4E9BFF", 1.5, "#4E9BFF")
    hud += R(270, 90, 84, 6, tone.LINE, rx=3) + R(
        270, 90, 22, 6, "#4E9BFF", rx=3, inner=A("width", "18;80;80;18", 4, "0;.45;.6;1")
    )
    return out + finger + hud


def s_tap(d, c):
    out = R(60, 24, 344, 144, "#0A0F1C", tone.LINE, 14)
    out += "".join(C(82 + i * 17, 44, 5, col) for i, col in enumerate(["#FF5F57", "#FEBC2E", "#28C840"])) + P(
        "M60 62H404", "#27324A"
    )
    d["type"] = (
        f'<clipPath id="type"><rect x="78" y="76" height="30" width="300">{A("width", "300;300;0;300;300", 6, "0;.45;.47;.8;1")}</rect></clipPath>'
    )
    out += G(T(d, SANS, 80, 97, "$ brew install --cask cleardesk", 20, "#F3EEE2"), extra='clip-path="url(#type)"')
    done = P("M82 130l7 7 13-14", "#4FD18B", 3.5) + T(d, SANS, 112, 137, "cleardesk was installed", 19, "#4FD18B")
    out += G(done, A("opacity", "1;1;0;0;1;1", 6, "0;.45;.47;.8;.85;1"))
    box = P("M452 80l44-22l44 22v52l-44 22l-44-22z", c, 2.5, tone.PANEL) + P("M452 80l44 22l44-22M496 102v52", c, 2.5)
    orb = C(
        496,
        34,
        17,
        grad(d, "orb", "#B7A6FF", "#4B45C6", True),
        "#E6E0FF",
        2,
        inner=A("cy", "26;26;80;80;26", 6, "0;.4;.56;.96;1"),
    )
    return out + P("M414 106h22m-8-8l8 8l-8 8", c, 3) + orb + box


def lantern(d, c, x, y, s=1.0):
    flame = P(
        "M0 -22C12 -4 14 8 0 16C-14 8 -12 -4 0 -22Z",
        "none",
        0,
        "#FFC65C",
        inner=A(
            "d",
            "M0 -22C12 -4 14 8 0 16C-14 8 -12 -4 0 -22Z;M3 -27C10 -6 15 8 0 16C-13 8 -13 -6 3 -27Z;M-2 -20C12 -2 13 9 0 16C-15 8 -10 -2 -2 -20Z;M0 -22C12 -4 14 8 0 16C-14 8 -12 -4 0 -22Z",
            1.6,
        ),
    )
    body = C(0, 0, 92, glow(d, "lg", "#FFC65C", 0.5), extra='opacity=".8"', inner=A("opacity", ".6;1;.75;.95;.6", 3.2))
    body += P("M0 -84V-70", c, 2) + C(0, -63, 7, "none", c, 2.5)
    body += P("M-30 -36Q-28 -54 0 -56Q28 -54 30 -36Z", c, 2.5, tone.PANEL)
    body += P("M-30 -36L-40 -2L-26 38H26L40 -2L30 -36Z", c, 2.5) + P(
        "M-14 -36L-18 -2L-12 38M14 -36L18 -2L12 38M-40 -2H40", c, 1, extra='opacity=".55"'
    )
    body += flame + P("M0 -6C5 2 6 7 0 12C-6 7 -5 2 0 -6Z", "none", 0, "#FFF4D6")
    body += P("M-32 38H32L24 50H-24Z", c, 2.5, tone.PANEL) + P("M0 50v8", c, 3) + C(0, 62, 4, c)
    return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'


def s_lantern(d, c):
    out = lantern(d, c, 300, 98, 1.06)
    for i, (name, x, y) in enumerate([("truth", 112, 36), ("evidence", 112, 136), ("flattery", 488, 36), ("memory", 488, 136)]):
        path = f"M{x + (48 if x < 300 else -48)} {y + 14}Q{300} {y + 14} 300 98"
        out += (
            P(path, tone.LINE, 1.5, extra='stroke-dasharray="3 6"')
            + go(path, 3.2, c, 4, i * 0.8)
            + chip(d, x, y - 2, name, c, 19, 108)
        )
    return out


def s_chat(d, c):
    out = ""
    for x, name in [(62, "session one"), (332, "session two")]:
        out += R(x, 14, 206, 150, tone.PANEL, tone.LINE, 16) + T(d, SANS, x + 103, 184, name, 19, tone.MUTED, "middle")
    out += (
        R(78, 32, 122, 30, tone.BG, tone.LINE, 14)
        + R(92, 44, 88, 6, tone.MUTED, rx=3)
        + R(132, 74, 122, 30, tone.BG, c, 14)
        + R(146, 86, 90, 6, c, rx=3)
    )
    out += R(348, 32, 122, 30, tone.BG, tone.LINE, 14) + R(362, 44, 70, 6, tone.MUTED, rx=3) + R(410, 74, 112, 30, tone.BG, c, 14)
    out += "".join(C(448 + i * 18, 89, 4.5, c, inner=A("opacity", ".2;1;.2", 1.3, begin=i * 0.22)) for i in range(3))
    path = "M165 136C240 96 360 96 435 136"
    out += P(path, c, 1.5, extra='stroke-dasharray="4 6"')
    seal = P(star(0, 0, 17), c, 2, tone.BG) + C(0, 0, 4, c)
    return out + f'<g>{seal}<animateMotion path="{path}" dur="4s" repeatCount="indefinite"/></g>'


def s_presence(d, c):
    out = R(72, 14, 456, 164, tone.PANEL, tone.LINE, 16)
    out += "".join(chip(d, 148 + i * 134, 26, n, c, 19, 122) for i, n in enumerate(["/", "/presence", "/api/v1"]))
    d["ecg"] = '<clipPath id="ecg"><rect x="90" y="66" width="270" height="96"/></clipPath>'
    beat = "h40l10-8l10 8h14l8 22l12-56l12 48l8-14h21"
    wave = P("M90 122" + beat * 4, c, 2.5)
    move = '<animateTransform attributeName="transform" type="translate" from="0 0" to="-135 0" dur="2.4s" repeatCount="indefinite"/>'
    out += G(G(wave, move), extra='clip-path="url(#ecg)"')
    for i in range(3):
        out += C(448, 114, 10, "none", c, 2, inner=A("r", "10;52", 3, begin=i) + A("opacity", "1;0", 3, begin=i))
    return out + C(448, 114, 36, glow(d, "pg", c, 0.5)) + C(448, 114, 10, c)


def s_blueprint(d, c):
    out = R(72, 10, 456, 174, "none", tone.LINE, 14)
    out += "".join(P(f"M{x} 10V184", tone.LINE, 0.6) for x in range(100, 528, 28)) + "".join(
        P(f"M72 {y}H528", tone.LINE, 0.6) for y in range(38, 184, 28)
    )
    for i, n in enumerate(["architecture", "state", "api", "ledger"]):
        x, hw = [(146, 64), (268, 50), (374, 50), (480, 50)][i][0], [64, 50, 50, 50][i]
        out += (
            R(x - hw, 18, 2 * hw, 30, tone.BG, tone.LINE, 7)
            + R(x - hw, 18, 2 * hw, 30, "none", c, 7, 2, inner=A("opacity", "1;0;0;0", 8, "0;.25;.6;1", i * 2))
            + T(d, SANS, x, 39, n, 19, tone.INK, "middle")
        )
    wires = "M300 92V112M170 134V112H430V134"
    out += P(
        wires, c, 2, extra='pathLength="100" stroke-dasharray="100"', inner=A("stroke-dashoffset", "0;0;100;0", 6, "0;.6;.61;1")
    )
    for x, y, n in [(300, 62, "core"), (170, 134, "presence"), (430, 134, "blueprint")]:
        out += gbox(x - 62, y, 124, 32, c, 6, 2) + T(d, BOLD, x, y + 23, n, 19, tone.INK, "middle")
    cur = C(0, 0, 13, "none", tone.INK, 2) + P("M-20 0h12M8 0h12M0 -20v12M0 8v12", tone.INK, 2)
    return out + f'<g opacity=".8">{cur}<animateMotion path="M232 98L368 98L300 172Z" dur="9s" repeatCount="indefinite"/></g>'


def s_prereg(d, c):
    def grid(x0, cols, hits, label):
        g = "".join(C(x0 + (i % cols) * 14, 22 + (i // cols) * 13, 4.2, c if i in hits else tone.LINE) for i in range(cols * 10))
        for i in hits:
            g += C(
                x0 + (i % cols) * 14,
                22 + (i // cols) * 13,
                8,
                "none",
                c,
                2,
                inner=A("r", "6;13;6", 2) + A("opacity", "1;.2;1", 2),
            )
        return g + T(d, BOLD, x0 + (cols - 1) * 7, 174, label, 19, tone.INK, "middle")

    out = grid(92, 10, {44}, "1 of 100 flagged") + grid(312, 15, {32, 108}, "2 of 150 flagged")
    return out + P("M265 16V176", tone.LINE, 1.5, extra='stroke-dasharray="4 6"')


def s_market(d, c):
    out = ""
    spots = [
        ("retail", 108, 30),
        ("service", 108, 94),
        ("repair", 108, 158),
        ("food", 492, 30),
        ("wholesale", 492, 94),
        ("manufacturing", 492, 158),
    ]
    for i, (name, x, y) in enumerate(spots):
        path = f"M300 94C{220 if x < 300 else 380} 94 {240 if x < 300 else 360} {y} {x + (74 if x < 300 else -74)} {y}"
        out += (
            P(path, tone.LINE, 2)
            + go(path, 3, c, 4.5, i * 0.5)
            + gbox(x - 74, y - 18, 148, 36, c, 10)
            + T(d, BOLD, x, y + 7, name, 19, tone.INK, "middle")
        )
    out += C(300, 94, 92, glow(d, "mg", c, 0.35))
    out += G(P(star(300, 94, 62), c, 2, tone.PANEL), spin(300, 94, 50)) + P(star(300, 94, 48, 22.5), c, 1, extra='opacity=".5"')
    return out + T(d, BOLD, 300, 91, "shared", 20, tone.INK, "middle") + T(d, BOLD, 300, 113, "core", 20, tone.INK, "middle")


def s_fcf(d, c):
    nodes = [(300, 32, "person"), (124, 142, "organisation"), (476, 142, "AI agent")]
    loop = "M300 32L124 142H476Z"
    out = P(loop, tone.LINE, 2.5) + P("".join(f"M{x} {y}L300 100" for x, y, _ in nodes), c, 1.2, extra='stroke-dasharray="3 6"')
    out += go(loop, 6, c, 8) + go(loop, 6, tone.INK, 5, 3)
    for x, y, n in nodes:
        out += chip(d, x, y - 17, n, c, 19, 148)
    out += C(300, 100, 30, tone.PANEL, c, 2) + P("M287 100l9 9l18-19", c, 4, inner=A("opacity", "1;1;0;0;1", 3, "0;.6;.65;.85;1"))
    return out + T(d, SANS, 300, 172, "evidence held outside the claimant", 19, tone.MUTED, "middle")


def s_polity(d, c):
    out = (
        P("M138 46L300 8L462 46Z", c, 2, tone.PANEL)
        + R(146, 46, 308, 10, c, rx=2)
        + R(134, 150, 332, 8, c, rx=2)
        + R(120, 160, 360, 7, tone.LINE, rx=2)
    )
    out += P(star(300, 32, 9), tone.INK, 1.5)
    for i, n in enumerate(["Japan", "China", "Iran"]):
        x = 196 + i * 104
        out += R(x - 22, 58, 44, 8, tone.INK, rx=2) + R(x - 15, 68, 30, 76, tone.PANEL, c, 3, 2)
        out += "".join(P(f"M{x + k} 72V140", c, 1, extra='opacity=".6"') for k in (-6, 0, 6))
        out += R(x - 22, 142, 44, 8, tone.INK, rx=2) + T(d, BOLD, x, 184, n, 19, tone.INK, "middle")
        out += C(x, 106, 40, glow(d, "pl%d" % i, c, 0.6), inner=A("opacity", "0;1;0;0", 6, "0;.17;.34;1", i * 2))
    return out


def s_cells(d, c):
    rnd = random.Random(11)
    out = C(300, 96, 108, glow(d, "cg", c, 0.3))
    for _ in range(26):
        x, y = rnd.choice([rnd.randint(70, 190), rnd.randint(410, 530)]), rnd.randint(14, 154)
        out += C(
            x, y, rnd.choice([3, 4, 5]), tone.MUTED, extra='opacity=".45"', inner=A("cy", f"{y};{y - 12};{y}", rnd.randint(4, 8))
        )
    for r, w in ((76, 2.5), (66, 1.5)):
        out += C(300, 96, r, "none", c, w, inner=A("r", f"{r};{r + 5};{r - 2};{r}", 5))
    out += "".join(
        P(f"M{300 + 71 * math.cos(a):.1f} {96 + 71 * math.sin(a):.1f}l{6 * math.cos(a):.1f} {6 * math.sin(a):.1f}", c, 1)
        for a in [i * math.tau / 36 for i in range(36)]
    )
    for i, (x, y, col) in enumerate(
        [(276, 70, tone.INK), (326, 90, tone.INK), (282, 116, tone.INK), (318, 132, tone.RES), (300, 94, tone.INK)]
    ):
        strand = "".join(C(x + j * 8 - 16, y + math.sin(j * 1.4) * 5, 4.5, col) for j in range(5))
        out += G(strand, spin(x, y, 9 + i * 3, i % 2))
    out += (
        T(d, SANS, 128, 180, "molecules", 19, tone.MUTED, "middle")
        + P("M372 56L420 30", tone.MUTED, 1)
        + T(d, SANS, 426, 32, "protocell", 19, tone.INK)
    )
    return out


def s_mod9(d, c):
    p = {n: (300 + 74 * math.sin(n * math.tau / 9), 96 - 74 * math.cos(n * math.tau / 9)) for n in range(1, 10)}

    def seq(s):
        return "M" + "L".join(f"{p[n][0]:.1f} {p[n][1]:.1f}" for n in s)

    out = C(300, 96, 74, "none", tone.LINE, 1.5)
    out += P(
        seq([1, 2, 4, 8, 7, 5, 1]),
        c,
        2.5,
        extra='pathLength="100" stroke-dasharray="100"',
        inner=A("stroke-dashoffset", "0;0;100;0", 8, "0;.5;.51;1"),
    )
    out += P(seq([3, 6, 9, 3]), tone.BIZ, 1.5, extra='stroke-dasharray="4 5"') + go(seq([1, 2, 4, 8, 7, 5, 1]), 8, tone.INK, 4)
    for n, (x, y) in p.items():
        out += C(x, y, 13, tone.PANEL, tone.BIZ if n % 3 == 0 else c, 2) + T(d, BOLD, x, y + 7, str(n), 19, tone.INK, "middle")
    return (
        out
        + T(d, BOLD, 128, 90, "×2 mod 9", 21, c, "middle")
        + T(d, SANS, 128, 118, "1 2 4 8 7 5", 19, tone.MUTED, "middle")
        + T(d, BOLD, 472, 90, "3 6 9", 21, tone.BIZ, "middle")
        + T(d, SANS, 472, 118, "a base-10 effect", 19, tone.MUTED, "middle")
    )


def s_signal(d, c):
    out = R(72, 10, 456, 174, "none", tone.LINE, 14) + "".join(P(f"M72 {y}H528", tone.LINE, 0.6) for y in (54, 98, 142))
    closes = [138, 128, 134, 110, 118, 96, 104, 86, 98, 80, 90, 66, 76, 58, 70, 50]
    prev = 148
    for i, y in enumerate(closes):
        x, up = 92 + i * 27, y < prev
        top, h = min(y, prev), max(abs(y - prev), 4)
        col = tone.BIZ if up else c
        body = P(f"M{x + 6} {top - 9}V{top + h + 9}", col, 1.5) + R(x, top, 12, h, col if i < 9 else tone.BG, col, 2)
        out += G(body, A("opacity", "1;1;0;0;1;1", 9, f"0;.45;.48;{0.50 + i * 0.027:.3f};{0.52 + i * 0.027:.3f};1"))
        prev = y
    out += P("M331 16V178", tone.FANUS, 2, extra='stroke-dasharray="6 6"')
    return (
        out + T(d, BOLD, 318, 36, "rules written", 19, tone.FANUS, "end") + T(d, BOLD, 345, 172, "tested forward", 19, tone.INK)
    )


def s_engine(d, c):
    steps = ["market data", "validate", "risk check", "journal"]
    line = "M96 78H504"
    out = P(line, tone.LINE, 3) + go(line, 4, c, 7)
    for i, n in enumerate(steps):
        x = 96 + i * 136
        out += P(star(x, 78, 27), c, 2, tone.PANEL) + P(
            f"M{x - 9} 78l7 7l12-14", c, 3.5, inner=A("opacity", "1;1;.15;1;1", 4, "0;.6;.7;.85;1", i)
        )
        out += T(d, BOLD, x, 128, n, 19, tone.INK, "middle")
    out += R(196, 146, 208, 36, tone.BG, c, 18, 2) + R(214, 161, 16, 12, c, rx=3) + P("M217 161v-4a5 5 0 0 1 10 0v4", c, 2)
    return out + T(d, BOLD, 310, 171, "places no orders", 19, tone.INK, "middle")
