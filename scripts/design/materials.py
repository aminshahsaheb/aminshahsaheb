"""The visual language: glass, beads, gem badges and emblems."""

import math

from .shapes import A, C, G, P, R, glow, grad, star, tiles
from .tokens import K, tone
from .typography import BOLD, T


def gbox(x, y, w, h, c, rx, sw=1.4):
    """Small glass bead: see-through fill, light pooled on top, a bright upper lip."""
    dark = tone.BG[1] == "0"
    return (
        R(x, y, w, h, tone.PANEL, rx=rx, extra='fill-opacity=".62"')
        + R(
            x + 2,
            y + 2,
            w - 4,
            round(max(4, h * 0.42), 1),
            "#fff",
            rx=max(2, rx - 3),
            extra=f'fill-opacity="{0.07 if dark else 0.6}"',
        )
        + R(x, y, w, h, "none", c, rx, sw)
        + P(f"M{x + rx:.1f} {y + 1.8:.1f}H{x + w - rx:.1f}", "#fff", 1.1, extra=f'stroke-opacity="{0.5 if dark else 0.95}"')
    )


def chip(d, cx, y, text, c, size=15, w=None):
    w = w or BOLD.width(text, size) + 22
    return gbox(cx - w / 2, y, w, size + 13, c, (size + 13) / 2) + T(d, BOLD, cx, y + size + 4, text, size, tone.INK, "middle")


# ---------------------------------------------------------------- one visual language
# Every branch has one emblem, used on the hero, map, banners, cards and featured arches.
def emblem(kind, cx, cy, k, c):
    if kind == "apps":  # window
        g = R(-9, -7, 18, 14, "none", c, 3, 1.8) + P("M-9 -2.5H9", c, 1.6) + C(-5.5, -4.8, 0.9, c)
    elif kind == "fanus":  # lantern
        g = P("M-6 -5Q0 -11 6 -5ZM-6 -5L-8 1L-5 8H5L8 1L6 -5", c, 1.7) + C(0, 1.5, 2.4, c) + P("M0 -9V-11", c, 1.6)
    elif kind == "biz":  # one core, connected workspaces
        g = (
            P("M0 0L-7 -7M0 0L7 -7M0 0V8", c, 1.6)
            + R(-3.5, -3.5, 7, 7, c, rx=1.5)
            + "".join(C(x, y, 2.4, c) for x, y in ((-7, -7), (7, -7), (0, 8)))
        )
    elif kind == "research":  # astrolabe
        g = C(0, 0, 9, "none", c, 1.7) + P("M-9 0H9M0 -9V9", c, 0.9) + P("M-5.5 5.5L5.5 -5.5", c, 2) + C(0, 0, 2, c)
    elif kind == "data":  # stacked store
        g = "".join(
            f'<ellipse cx="0" cy="{y}" rx="8" ry="3" fill="none" stroke="{c}" stroke-width="1.6"/>' for y in (-6, 0, 6)
        ) + P("M-8 -6V6M8 -6V6", c, 1.6)
    else:  # markets: candles
        g = P("M-6 -8V8M0 -9V5M6 -5V9", c, 1.3) + R(-8, -4, 4, 8, c, rx=1) + R(-2, -6, 4, 7, c, rx=1) + R(4, -1, 4, 6, c, rx=1)
    return f'<g transform="translate({cx} {cy}) scale({k})">{g}</g>'


def badge(cx, cy, r, c, kind):
    pts = [
        (cx + q * math.cos(a), cy + q * math.sin(a))
        for q, a in ((r if i % 2 == 0 else r * K, math.radians(i * 22.5 - 90)) for i in range(16))
    ]
    facets = "".join(
        f'<path d="M{cx} {cy}L{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}Z" fill="{"#fff" if i % 2 else "#000"}" opacity="{0.34 if i % 2 else 0.2}"/>'
        for i, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:] + pts[:1]))
    )
    gem = P(star(cx, cy, r * 1.17), c, 0.9, extra='stroke-opacity=".35"') + P(star(cx, cy, r), "none", 0, c) + facets
    gem += P(star(cx, cy, r), "#fff", 1, extra='stroke-opacity=".6"') + C(
        cx, cy, round(r * 0.63, 1), tone.BG, "#fff", 1, 'stroke-opacity=".4"'
    )
    gem += P(
        f"M{cx - r * 0.46:.1f} {cy - r * 0.2:.1f}A{r * 0.5:.1f} {r * 0.5:.1f} 0 0 1 {cx + r * 0.1:.1f} {cy - r * 0.49:.1f}",
        "#fff",
        max(1, r / 18),
        extra='stroke-opacity=".55"',
    )
    return gem + (emblem(kind, cx, cy, round(r / 19, 3), c) if kind else "")


def corners(d, x, y, w, h, c, r=30):
    """Quarter stars in the corners, the way a tiled panel is cut at its border."""
    cid = f"cn{x}{y}{w}{h}"
    d[cid] = f'<clipPath id="{cid}">{R(x, y, w, h, "#000", rx=18)}</clipPath>'
    stars = "".join(
        P(star(px, py, r), c, 1.3, extra='stroke-opacity=".75"')
        + P(star(px, py, r * 0.55, 22.5), c, 0.9, extra='stroke-opacity=".45"')
        for px in (x, x + w)
        for py in (y, y + h)
    )
    return G(stars, extra=f'clip-path="url(#{cid})"')


def inlay(x, y, w, h, c, rx):
    return R(x + 6, y + 6, w - 12, h - 12, "none", c, rx - 5, 1, 'stroke-opacity=".28"')


def glass(d, x, y, w, h, c, rx=22, lx=0.18):
    """Liquid glass: coloured light behind, lensed tiles, a refraction streak and a lit rim."""
    dark, k = tone.BG[1] == "0", f"g{x}_{y}_{w}_{h}"
    c2 = tone.BIZ if c == tone.APPS else tone.APPS
    d[k] = f'<clipPath id="{k}">{R(x, y, w, h, "#000", rx=rx)}</clipPath>'
    pane = grad(d, k + "p", "#FFFFFF", "#FFFFFF", False, 0.11 if dark else 0.9, 0.012 if dark else 0.25)
    d[k + "r"] = (
        f'<linearGradient id="{k}r" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{0.75 if dark else 1}"/>'
        f'<stop offset=".38" stop-color="{c}" stop-opacity=".22"/><stop offset=".68" stop-color="{c}" stop-opacity=".18"/>'
        f'<stop offset="1" stop-color="{c}" stop-opacity="1"/></linearGradient>'
    )
    inside = (
        f'<ellipse cx="{x + w * lx:.0f}" cy="{y}" rx="{w * 0.46:.0f}" ry="{min(h * 0.75, 250):.0f}" fill="{glow(d, k + "a", c, 0.46 if dark else 0.24)}"/>'
        f'<ellipse cx="{x + w * (1.08 - lx):.0f}" cy="{y + h}" rx="{w * 0.4:.0f}" ry="{min(h * 0.7, 230):.0f}" fill="{glow(d, k + "b", c2, 0.3 if dark else 0.16)}"/>'
    )
    inside += R(x, y, w, h, tiles(d, k + "t", c, 64, 0.11), rx=0) + R(x, y, w, h, pane, rx=0)
    inside += P(
        f"M{x + w * 0.6:.0f} {y}h{w * 0.11:.0f}L{x + w * 0.47:.0f} {y + h}h{-w * 0.11:.0f}Z",
        "none",
        0,
        "#fff",
        extra=f'fill-opacity="{0.035 if dark else 0.45}"',
    )
    out = R(x + 3, y + 6, w - 6, h - 2, "#000", rx=rx, extra=f'opacity="{0.3 if dark else 0.09}"') + R(x, y, w, h, tone.BG, rx=rx)
    out += G(inside, extra=f'clip-path="url(#{k})"')
    out += R(x + 0.2, y + 0.2, w - 2, h - 2, "none", "#59D8FF", rx - 1, 1, 'stroke-opacity=".3"') + R(
        x + 1.8, y + 1.8, w - 2, h - 2, "none", "#FF77C2", rx - 1, 1, 'stroke-opacity=".2"'
    )
    return (
        out
        + R(x + 1, y + 1, w - 2, h - 2, "none", f"url(#{k}r)", rx - 1, 2)
        + R(x + 6, y + 6, w - 12, h - 12, "none", "#fff" if dark else c, rx - 5, 1, 'stroke-opacity=".09"')
    )


def beam(x, y, w, h, rx, c, dur=8):
    """A bead of light that runs around the edge of the glass."""
    return R(
        x + 1,
        y + 1,
        w - 2,
        h - 2,
        "none",
        c,
        rx - 1,
        2.6,
        'pathLength="100" stroke-dasharray="9 91"',
        A("stroke-dashoffset", "100;0", dur),
    )


def frame(d, x, y, w, h, c, rx=22, r=30, lx=0.18):
    return glass(d, x, y, w, h, c, rx, lx) + G(corners(d, x, y, w, h, c, r), extra='opacity=".55"')


KIND = {"APPS": "apps", "FANUS": "fanus", "BIZ": "biz", "RES": "research"}


def kind_of(slug, branch):
    return "markets" if slug.startswith("btc-") else KIND[branch]


def stage_back(d, c, x, y, w, h):
    return R(x, y, w, h, tiles(d, "tile", c, 46, 0.13), rx=18) + R(x, y, w, h, glow(d, "back", c, 0.16), rx=18)


def pill(d, right, y, text, c):
    w = BOLD.width(text, 19) + 30
    return (
        gbox(right - w, y, w, 31, c, 15)
        + C(right - w + 14, y + 15.5, 3.5, c)
        + T(d, BOLD, right - w + 23, y + 22, text, 19, tone.INK)
    )


def backdrop(d, w, h, rx=26, drift=True):
    d["bk"] = f'<clipPath id="bk">{R(1, 1, w - 2, h - 2, "#000", rx=rx)}</clipPath>'
    dark, lights = tone.BG[1] == "0", ""
    for i, (c, fx, fy) in enumerate(
        ((tone.APPS, 0.62, 0.08), (tone.FANUS, 0.86, 0.45), (tone.BIZ, 0.66, 0.96), (tone.RES, 0.48, 0.55))
    ):
        x = w * fx
        lights += (
            f'<ellipse cx="{x:.0f}" cy="{h * fy:.0f}" rx="{w * 0.24:.0f}" ry="{min(h * 0.42, 260):.0f}" fill="{glow(d, f"d{i}", c, 0.34 if dark else 0.2)}">'
            + (A("cx", f"{x:.0f};{x + w * 0.07:.0f};{x - w * 0.05:.0f};{x:.0f}", 14 + i * 3) if drift else "")
            + "</ellipse>"
        )
    return (
        glass(d, 1, 1, w - 2, h - 2, tone.FANUS, rx)
        + G(lights, extra='clip-path="url(#bk)"')
        + G(corners(d, 1, 1, w - 2, h - 2, tone.FANUS, 46), extra='opacity=".55"')
    )
