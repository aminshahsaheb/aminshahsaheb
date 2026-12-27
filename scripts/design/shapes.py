"""Drawing and motion primitives."""

import math

from .tokens import K


# ---------------------------------------------------------------- shapes and motion
def R(x, y, w, h, fill="none", stroke="none", rx=8, sw=1.5, extra="", inner=""):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{sw}" {extra}>{inner}</rect>'
    )


def C(x, y, r, fill="none", stroke="none", sw=1.5, extra="", inner=""):
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}>{inner}</circle>'
    )


def P(d, stroke, sw=1.5, fill="none", extra="", inner=""):
    return (
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" '
        f'stroke-linejoin="round" {extra}>{inner}</path>'
    )


def A(attr, values, dur, times=None, begin=0):
    t = f' keyTimes="{times}"' if times else ""
    return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" begin="{-begin}s"{t} repeatCount="indefinite"/>'


def G(body, inner="", extra=""):
    return f"<g {extra}>{inner}{body}</g>"


def spin(cx, cy, dur, back=False):
    return (
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
        f'to="{-360 if back else 360} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>'
    )


def go(path, dur, fill, r=5, begin=0):
    return f'<circle r="{r}" fill="{fill}"><animateMotion path="{path}" dur="{dur}s" begin="{-begin}s" repeatCount="indefinite"/></circle>'


def star(cx, cy, r, rot=0):
    pts = [(r if i % 2 == 0 else r * K, math.radians(i * 22.5 + rot - 90)) for i in range(16)]
    return "M" + "L".join(f"{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}" for q, a in pts) + "Z"


def grad(d, gid, a, b, vertical=False, oa=1, ob=1):
    axis = 'x2="0" y2="1"' if vertical else 'x2="1" y2="1"'
    d[gid] = (
        f'<linearGradient id="{gid}" x1="0" y1="0" {axis}><stop offset="0" stop-color="{a}" stop-opacity="{oa}"/>'
        f'<stop offset="1" stop-color="{b}" stop-opacity="{ob}"/></linearGradient>'
    )
    return f"url(#{gid})"


def glow(d, gid, c, o=0.35):
    d[gid] = (
        f'<radialGradient id="{gid}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    )
    return f"url(#{gid})"


def tiles(d, gid, c, size=56, o=0.16):
    """Star-and-cross tiling: stars whose points touch leave crosses between them."""
    d[gid] = (
        f'<pattern id="{gid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">'
        f'<path d="{star(size / 2, size / 2, size / 2)}" fill="none" stroke="{c}" stroke-opacity="{o}"/></pattern>'
    )
    return f"url(#{gid})"
