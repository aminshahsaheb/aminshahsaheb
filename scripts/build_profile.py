"""Builds all profile artwork: dark + light themes, desktop + phone layouts.
Type is converted to paths so it renders identically everywhere.
Run: pip install fonttools uharfbuzz && python scripts/build_profile.py"""
import json
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
import urllib.request
from datetime import date
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "v3"
FONTS = "https://raw.githubusercontent.com/google/fonts/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/"

# Persian tile glazes: night glaze for dark mode, porcelain for light mode.
THEMES = {
    "dark": dict(BG="#0B1526", PANEL="#111F36", LINE="#263A60", INK="#F3EEE2", MUTED="#9DAAC0",
                 APPS="#7B9AFF", FANUS="#E9B44C", BIZ="#3FC5B7", RES="#EC8070", PINK="#E58AB8", GREEN="#63C794"),
    "light": dict(BG="#F8FAFD", PANEL="#EAF0F9", LINE="#C9D5E9", INK="#0F1D3A", MUTED="#4C5B78",
                  APPS="#3457C9", FANUS="#8C5D05", BIZ="#0C7A6F", RES="#B94434", PINK="#B03E75", GREEN="#1F7A4B"),
}
K = math.cos(math.pi / 4) / math.cos(math.pi / 8)  # exact inner radius of two interlaced squares


# ---------------------------------------------------------------- type
class Font:
    def __init__(self, path, key):
        local = Path("/tmp") / Path(path).name
        if not local.exists():
            urllib.request.urlretrieve(FONTS + path.replace("[", "%5B").replace("]", "%5D"), local)
        self.tt = TTFont(local)
        self.hb = hb.Font(hb.Face(local.read_bytes()))
        self.key, self.gs, self.upm = key, self.tt.getGlyphSet(), self.tt["head"].unitsPerEm

    def shape(self, s):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, s, size):
        return sum(p.x_advance for _, p in self.shape(s)) * size / self.upm


SERIF = Font("marcellus/Marcellus-Regular.ttf", "s")
SANS = Font("firasans/FiraSans-Regular.ttf", "r")
BOLD = Font("firasans/FiraSans-Medium.ttf", "m")
FARSI = Font("vazirmatn/Vazirmatn[wght].ttf", "f")


def T(d, font, x, y, s, size, fill, anchor="start", maxw=None):
    w = font.width(s, size)
    if maxw and w > maxw:
        raise ValueError(f"text too wide ({w:.0f}>{maxw}): {s}")
    x -= w / 2 if anchor == "middle" else w if anchor == "end" else 0
    cur, uses = 0, []
    for info, pos in font.shape(s):
        gid = f"{font.key}{info.codepoint}"
        if gid not in d:
            pen = SVGPathPen(font.gs)
            font.gs[font.tt.getGlyphName(info.codepoint)].draw(pen)
            d[gid] = f'<path id="{gid}" d="{pen.getCommands()}"/>'
        uses.append(f'<use href="#{gid}" x="{cur + pos.x_offset}" y="{pos.y_offset}"/>')
        cur += pos.x_advance
    k = size / font.upm
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})">{"".join(uses)}</g>'


# ---------------------------------------------------------------- shapes and motion
def R(x, y, w, h, fill="none", stroke="none", rx=8, sw=1.5, extra="", inner=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" {extra}>{inner}</rect>')


def C(x, y, r, fill="none", stroke="none", sw=1.5, extra="", inner=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}>{inner}</circle>'


def P(d, stroke, sw=1.5, fill="none", extra="", inner=""):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-linejoin="round" {extra}>{inner}</path>')


def A(attr, values, dur, times=None, begin=0):
    t = f' keyTimes="{times}"' if times else ""
    return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" begin="{-begin}s"{t} repeatCount="indefinite"/>'


def G(body, inner="", extra=""):
    return f"<g {extra}>{inner}{body}</g>"


def spin(cx, cy, dur, back=False):
    return (f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
            f'to="{-360 if back else 360} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>')


def go(path, dur, fill, r=5, begin=0):
    return f'<circle r="{r}" fill="{fill}"><animateMotion path="{path}" dur="{dur}s" begin="{-begin}s" repeatCount="indefinite"/></circle>'


def star(cx, cy, r, rot=0):
    pts = [(r if i % 2 == 0 else r * K, math.radians(i * 22.5 + rot - 90)) for i in range(16)]
    return "M" + "L".join(f"{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}" for q, a in pts) + "Z"


def grad(d, gid, a, b, vertical=False, oa=1, ob=1):
    axis = 'x2="0" y2="1"' if vertical else 'x2="1" y2="1"'
    d[gid] = (f'<linearGradient id="{gid}" x1="0" y1="0" {axis}><stop offset="0" stop-color="{a}" stop-opacity="{oa}"/>'
              f'<stop offset="1" stop-color="{b}" stop-opacity="{ob}"/></linearGradient>')
    return f"url(#{gid})"


def glow(d, gid, c, o=.35):
    d[gid] = f'<radialGradient id="{gid}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    return f"url(#{gid})"


def tiles(d, gid, c, size=56, o=.16):
    """Star-and-cross tiling: stars whose points touch leave crosses between them."""
    d[gid] = (f'<pattern id="{gid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">'
              f'<path d="{star(size / 2, size / 2, size / 2)}" fill="none" stroke="{c}" stroke-opacity="{o}"/></pattern>')
    return f"url(#{gid})"


SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


def still(svg):
    """Motion-free copy for people who ask their system to reduce motion: every
    animated attribute takes its first value and travelling dots are removed."""
    root = ET.fromstring(svg)
    for parent in list(root.iter()):
        for el in list(parent):
            motion = el.find(f"{{{SVG_NS}}}animateMotion")
            if motion is not None and el.tag.endswith("circle") and el.get("cx") is None:
                parent.remove(el)
                continue
            for kid in list(el):
                if kid.tag == f"{{{SVG_NS}}}animate":
                    el.set(kid.get("attributeName"), kid.get("values").split(";")[0])
                elif kid.tag == f"{{{SVG_NS}}}animateMotion":
                    x, y = re.match(r"M([\d.]+)[ ,]([\d.]+)", kid.get("path")).groups()
                    el.set("transform", f"translate({x} {y})")
                elif kid.tag != f"{{{SVG_NS}}}animateTransform":
                    continue
                el.remove(kid)
    return ET.tostring(root, encoding="unicode")


def save(theme, name, w, h, label, body, d):
    (OUT / theme).mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="{SVG_NS}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
           f'<defs>{"".join(d.values())}</defs>{body}</svg>')
    (OUT / theme / f"{name}.svg").write_text(svg, encoding="utf-8")
    copy = OUT / theme / f"{name}-still.svg"
    if "<animate" in svg:
        copy.write_text(still(svg), encoding="utf-8")


def gbox(x, y, w, h, c, rx, sw=1.4):
    """Small glass bead: see-through fill, light pooled on top, a bright upper lip."""
    dark = BG[1] == "0"
    return (R(x, y, w, h, PANEL, rx=rx, extra='fill-opacity=".62"')
            + R(x + 2, y + 2, w - 4, round(max(4, h * .42), 1), "#fff", rx=max(2, rx - 3), extra=f'fill-opacity="{.07 if dark else .6}"')
            + R(x, y, w, h, "none", c, rx, sw)
            + P(f"M{x + rx:.1f} {y + 1.8:.1f}H{x + w - rx:.1f}", "#fff", 1.1, extra=f'stroke-opacity="{.5 if dark else .95}"'))


def chip(d, cx, y, text, c, size=15, w=None):
    w = w or BOLD.width(text, size) + 22
    return gbox(cx - w / 2, y, w, size + 13, c, (size + 13) / 2) + T(d, BOLD, cx, y + size + 4, text, size, INK, "middle")


# ---------------------------------------------------------------- one visual language
# Every branch has one emblem, used on the hero, map, banners, cards and featured arches.
def emblem(kind, cx, cy, k, c):
    if kind == "apps":      # window
        g = R(-9, -7, 18, 14, "none", c, 3, 1.8) + P("M-9 -2.5H9", c, 1.6) + C(-5.5, -4.8, .9, c)
    elif kind == "fanus":   # lantern
        g = P("M-6 -5Q0 -11 6 -5ZM-6 -5L-8 1L-5 8H5L8 1L6 -5", c, 1.7) + C(0, 1.5, 2.4, c) + P("M0 -9V-11", c, 1.6)
    elif kind == "biz":     # one core, connected workspaces
        g = P("M0 0L-7 -7M0 0L7 -7M0 0V8", c, 1.6) + R(-3.5, -3.5, 7, 7, c, rx=1.5) + "".join(C(x, y, 2.4, c) for x, y in ((-7, -7), (7, -7), (0, 8)))
    elif kind == "research":  # astrolabe
        g = C(0, 0, 9, "none", c, 1.7) + P("M-9 0H9M0 -9V9", c, .9) + P("M-5.5 5.5L5.5 -5.5", c, 2) + C(0, 0, 2, c)
    elif kind == "data":    # stacked store
        g = "".join(f'<ellipse cx="0" cy="{y}" rx="8" ry="3" fill="none" stroke="{c}" stroke-width="1.6"/>' for y in (-6, 0, 6)) + P("M-8 -6V6M8 -6V6", c, 1.6)
    else:                   # markets: candles
        g = P("M-6 -8V8M0 -9V5M6 -5V9", c, 1.3) + R(-8, -4, 4, 8, c, rx=1) + R(-2, -6, 4, 7, c, rx=1) + R(4, -1, 4, 6, c, rx=1)
    return f'<g transform="translate({cx} {cy}) scale({k})">{g}</g>'


def badge(cx, cy, r, c, kind):
    pts = [(cx + q * math.cos(a), cy + q * math.sin(a)) for q, a in
           ((r if i % 2 == 0 else r * K, math.radians(i * 22.5 - 90)) for i in range(16))]
    facets = "".join(f'<path d="M{cx} {cy}L{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}Z" fill="{"#fff" if i % 2 else "#000"}" opacity="{.34 if i % 2 else .2}"/>'
                     for i, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:] + pts[:1])))
    gem = P(star(cx, cy, r * 1.17), c, .9, extra='stroke-opacity=".35"') + P(star(cx, cy, r), "none", 0, c) + facets
    gem += P(star(cx, cy, r), "#fff", 1, extra='stroke-opacity=".6"') + C(cx, cy, round(r * .63, 1), BG, "#fff", 1, 'stroke-opacity=".4"')
    gem += P(f"M{cx - r * .46:.1f} {cy - r * .2:.1f}A{r * .5:.1f} {r * .5:.1f} 0 0 1 {cx + r * .1:.1f} {cy - r * .49:.1f}", "#fff", max(1, r / 18), extra='stroke-opacity=".55"')
    return gem + (emblem(kind, cx, cy, round(r / 19, 3), c) if kind else "")


def corners(d, x, y, w, h, c, r=30):
    """Quarter stars in the corners, the way a tiled panel is cut at its border."""
    cid = f"cn{x}{y}{w}{h}"
    d[cid] = f'<clipPath id="{cid}">{R(x, y, w, h, "#000", rx=18)}</clipPath>'
    stars = "".join(P(star(px, py, r), c, 1.3, extra='stroke-opacity=".75"') + P(star(px, py, r * .55, 22.5), c, .9, extra='stroke-opacity=".45"')
                    for px in (x, x + w) for py in (y, y + h))
    return G(stars, extra=f'clip-path="url(#{cid})"')


def inlay(x, y, w, h, c, rx):
    return R(x + 6, y + 6, w - 12, h - 12, "none", c, rx - 5, 1, 'stroke-opacity=".28"')


def glass(d, x, y, w, h, c, rx=22, lx=.18):
    """Liquid glass: coloured light behind, lensed tiles, a refraction streak and a lit rim."""
    dark, k = BG[1] == "0", f"g{x}_{y}_{w}_{h}"
    c2 = BIZ if c == APPS else APPS
    d[k] = f'<clipPath id="{k}">{R(x, y, w, h, "#000", rx=rx)}</clipPath>'
    pane = grad(d, k + "p", "#FFFFFF", "#FFFFFF", False, .11 if dark else .9, .012 if dark else .25)
    d[k + "r"] = (f'<linearGradient id="{k}r" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{.75 if dark else 1}"/>'
                  f'<stop offset=".38" stop-color="{c}" stop-opacity=".22"/><stop offset=".68" stop-color="{c}" stop-opacity=".18"/>'
                  f'<stop offset="1" stop-color="{c}" stop-opacity="1"/></linearGradient>')
    inside = (f'<ellipse cx="{x + w * lx:.0f}" cy="{y}" rx="{w * .46:.0f}" ry="{min(h * .75, 250):.0f}" fill="{glow(d, k + "a", c, .46 if dark else .24)}"/>'
              f'<ellipse cx="{x + w * (1.08 - lx):.0f}" cy="{y + h}" rx="{w * .4:.0f}" ry="{min(h * .7, 230):.0f}" fill="{glow(d, k + "b", c2, .3 if dark else .16)}"/>')
    inside += R(x, y, w, h, tiles(d, k + "t", c, 64, .11), rx=0) + R(x, y, w, h, pane, rx=0)
    inside += P(f"M{x + w * .6:.0f} {y}h{w * .11:.0f}L{x + w * .47:.0f} {y + h}h{-w * .11:.0f}Z", "none", 0, "#fff", extra=f'fill-opacity="{.035 if dark else .45}"')
    out = R(x + 3, y + 6, w - 6, h - 2, "#000", rx=rx, extra=f'opacity="{.3 if dark else .09}"') + R(x, y, w, h, BG, rx=rx)
    out += G(inside, extra=f'clip-path="url(#{k})"')
    out += R(x + .2, y + .2, w - 2, h - 2, "none", "#59D8FF", rx - 1, 1, 'stroke-opacity=".3"') + R(x + 1.8, y + 1.8, w - 2, h - 2, "none", "#FF77C2", rx - 1, 1, 'stroke-opacity=".2"')
    return out + R(x + 1, y + 1, w - 2, h - 2, "none", f"url(#{k}r)", rx - 1, 2) + R(x + 6, y + 6, w - 12, h - 12, "none", "#fff" if dark else c, rx - 5, 1, 'stroke-opacity=".09"')


def beam(x, y, w, h, rx, c, dur=8):
    """A bead of light that runs around the edge of the glass."""
    return R(x + 1, y + 1, w - 2, h - 2, "none", c, rx - 1, 2.6, 'pathLength="100" stroke-dasharray="9 91"', A("stroke-dashoffset", "100;0", dur))


def frame(d, x, y, w, h, c, rx=22, r=30, lx=.18):
    return glass(d, x, y, w, h, c, rx, lx) + G(corners(d, x, y, w, h, c, r), extra='opacity=".55"')


KIND = {"APPS": "apps", "FANUS": "fanus", "BIZ": "biz", "RES": "research"}


def kind_of(slug, branch):
    return "markets" if slug.startswith("btc-") else KIND[branch]


# ---------------------------------------------------------------- project scenes (600 x 184)
def s_notchly(d, c):
    wall = grad(d, "wall", "#4C63D9", "#B0569C")
    out = R(92, 10, 416, 174, wall, LINE, 16) + R(92, 10, 416, 18, "#000", extra='opacity=".28"', rx=9)
    out += "".join(C(108 + i * 13, 19, 3, "#fff", extra='opacity=".7"') for i in range(3))
    k = "0;.7;.8;.92;1"
    island = R(250, 10, 100, 24, "#05070C", rx=14, inner=A("x", "150;150;250;250;150", 6, k) + A("width", "300;300;100;100;300", 6, k) + A("height", "132;132;24;24;132", 6, k))
    inner = R(168, 46, 46, 46, grad(d, "art", "#FFB061", "#E4457E"), rx=10)
    inner += R(226, 52, 104, 8, "#fff", rx=4) + R(226, 68, 70, 6, "#8C93A6", rx=3)
    inner += R(226, 84, 120, 4, "#333A4D", rx=2) + R(226, 84, 20, 4, "#fff", rx=2, inner=A("width", "20;120", 6))
    for i in range(6):
        h = [12, 24, 16, 28, 18, 10][i]
        inner += R(368 + i * 10, 68 - h / 2, 5, h, "#FF86B0", rx=2,
                   inner=A("height", f"{h};6;{h}", 0.9 + i * .13) + A("y", f"{68 - h / 2};65;{68 - h / 2}", 0.9 + i * .13))
    inner += "".join(R(170 + i * 46, 104, 28, 28, col, rx=8) for i, col in enumerate(["#4C7BF0", "#38C172", "#FF9F43", "#EF4F7A", "#9B6BF2", "#2BB8D6"]))
    return out + island + G(inner, A("opacity", "1;1;0;0;1", 6, "0;.66;.7;.95;1"))


def s_cleardesk(d, c):
    out = R(92, 10, 416, 174, grad(d, "desk", "#1C2458", "#5A2E73"), LINE, 16)
    icons = ""
    for j in range(2):
        for i in range(4):
            x, y = 118 + i * 58, 32 + j * 70
            if (i + j) % 2:
                icons += P(f"M{x + 4} {y}h22l10 10v32h-32z", "none", 0, "#E9EEF8") + "".join(R(x + 10, y + 18 + n * 7, 18, 3, "#9AA6C4", rx=1) for n in range(3))
            else:
                icons += R(x, y + 4, 16, 8, "#7FC4F5", rx=3) + R(x, y + 9, 38, 30, "#59ADEB", rx=5) + R(x, y + 16, 38, 23, "#86CBF7", rx=5)
            icons += R(x + 4, y + 49, 28, 4, "#FFFFFF", rx=2, extra='opacity=".55"')
    out += G(icons, A("opacity", "1;1;0;0;1", 5, "0;.56;.63;.88;1"))
    orb = grad(d, "orb", "#B7A6FF", "#4B45C6", True)
    ripple = C(430, 97, 34, "none", "#fff", 2, inner=A("r", "34;34;80;80", 5, "0;.56;.74;1") + A("opacity", "0;.9;0;0", 5, "0;.56;.74;1"))
    out += ripple + C(430, 97, 44, glow(d, "og", "#C9BBFF", .8)) + C(430, 97, 34, orb, "#E6E0FF", 2)
    out += P("M411 97q19-22 38 0q-19 22-38 0z", "#fff", 3) + C(430, 97, 6, "#fff")
    out += P("M415 112L447 80", "#fff", 3.5, inner=A("opacity", "0;0;1;1;0", 5, "0;.56;.63;.88;1"))
    return out + P("M408 84q8-16 26-18", "#fff", 3, extra='opacity=".7"')


def s_vetro(d, c):
    out = R(170, 16, 260, 160, PANEL, LINE, 24, 2)
    edges = [("Volume", APPS, 422, 40, 6, 112, 474, 100), ("Light", FANUS, 172, 40, 6, 112, 126, 100),
             ("Keys", "#8B5CF6", 210, 18, 180, 6, 300, 14), ("Media", PINK, 210, 168, 180, 6, 300, 162)]
    for i, (name, col, x, y, w, h, tx, ty) in enumerate(edges):
        a = A("opacity", ".3;1;.3;.3;.3", 8, "0;.12;.25;.6;1", i * 2)
        cx, cy = x + w / 2, y + h / 2
        out += G(f'<ellipse cx="{cx}" cy="{cy}" rx="{max(w, 40) * .75}" ry="{max(h, 40) * .75}" fill="{glow(d, "v%d" % i, col, .55)}"/>' + R(x, y, w, h, col, rx=3), a)
        if i < 2:
            out += T(d, BOLD, tx, ty + 6, name, 19, col, "middle")
        else:
            out += T(d, BOLD, tx, 48 if i == 2 else 154, name, 19, col, "middle")
    finger = C(408, 130, 13, INK, extra='opacity=".9"', inner=A("cy", "134;58;58;134", 4, "0;.45;.6;1"))
    hud = R(232, 76, 136, 34, BG, LINE, 17) + P("M247 89h5l7-6v20l-7-6h-5z", "#4E9BFF", 1.5, "#4E9BFF")
    hud += R(270, 90, 84, 6, LINE, rx=3) + R(270, 90, 22, 6, "#4E9BFF", rx=3, inner=A("width", "18;80;80;18", 4, "0;.45;.6;1"))
    return out + finger + hud


def s_tap(d, c):
    out = R(60, 24, 344, 144, "#0A0F1C", LINE, 14)
    out += "".join(C(82 + i * 17, 44, 5, col) for i, col in enumerate(["#FF5F57", "#FEBC2E", "#28C840"])) + P("M60 62H404", "#27324A")
    d["type"] = f'<clipPath id="type"><rect x="78" y="76" height="30" width="300">{A("width", "300;300;0;300;300", 6, "0;.45;.47;.8;1")}</rect></clipPath>'
    out += G(T(d, SANS, 80, 97, "$ brew install --cask cleardesk", 20, "#F3EEE2"), extra='clip-path="url(#type)"')
    done = P("M82 130l7 7 13-14", "#4FD18B", 3.5) + T(d, SANS, 112, 137, "cleardesk was installed", 19, "#4FD18B")
    out += G(done, A("opacity", "1;1;0;0;1;1", 6, "0;.45;.47;.8;.85;1"))
    box = P("M452 80l44-22l44 22v52l-44 22l-44-22z", c, 2.5, PANEL) + P("M452 80l44 22l44-22M496 102v52", c, 2.5)
    orb = C(496, 34, 17, grad(d, "orb", "#B7A6FF", "#4B45C6", True), "#E6E0FF", 2, inner=A("cy", "26;26;80;80;26", 6, "0;.4;.56;.96;1")) 
    return out + P("M414 106h22m-8-8l8 8l-8 8", c, 3) + orb + box


def lantern(d, c, x, y, s=1.0):
    flame = P("M0 -22C12 -4 14 8 0 16C-14 8 -12 -4 0 -22Z", "none", 0, "#FFC65C",
              inner=A("d", "M0 -22C12 -4 14 8 0 16C-14 8 -12 -4 0 -22Z;M3 -27C10 -6 15 8 0 16C-13 8 -13 -6 3 -27Z;M-2 -20C12 -2 13 9 0 16C-15 8 -10 -2 -2 -20Z;M0 -22C12 -4 14 8 0 16C-14 8 -12 -4 0 -22Z", 1.6))
    body = C(0, 0, 92, glow(d, "lg", "#FFC65C", .5), extra='opacity=".8"', inner=A("opacity", ".6;1;.75;.95;.6", 3.2))
    body += P("M0 -84V-70", c, 2) + C(0, -63, 7, "none", c, 2.5)
    body += P("M-30 -36Q-28 -54 0 -56Q28 -54 30 -36Z", c, 2.5, PANEL)
    body += P("M-30 -36L-40 -2L-26 38H26L40 -2L30 -36Z", c, 2.5) + P("M-14 -36L-18 -2L-12 38M14 -36L18 -2L12 38M-40 -2H40", c, 1, extra='opacity=".55"')
    body += flame + P("M0 -6C5 2 6 7 0 12C-6 7 -5 2 0 -6Z", "none", 0, "#FFF4D6")
    body += P("M-32 38H32L24 50H-24Z", c, 2.5, PANEL) + P("M0 50v8", c, 3) + C(0, 62, 4, c)
    return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'


def s_lantern(d, c):
    out = lantern(d, c, 300, 98, 1.06)
    for i, (name, x, y) in enumerate([("truth", 112, 36), ("evidence", 112, 136), ("flattery", 488, 36), ("memory", 488, 136)]):
        path = f"M{x + (48 if x < 300 else -48)} {y + 14}Q{300} {y + 14} 300 98"
        out += P(path, LINE, 1.5, extra='stroke-dasharray="3 6"') + go(path, 3.2, c, 4, i * .8) + chip(d, x, y - 2, name, c, 19, 108)
    return out


def s_chat(d, c):
    out = ""
    for x, name in [(62, "session one"), (332, "session two")]:
        out += R(x, 14, 206, 150, PANEL, LINE, 16) + T(d, SANS, x + 103, 184, name, 19, MUTED, "middle")
    out += R(78, 32, 122, 30, BG, LINE, 14) + R(92, 44, 88, 6, MUTED, rx=3) + R(132, 74, 122, 30, BG, c, 14) + R(146, 86, 90, 6, c, rx=3)
    out += R(348, 32, 122, 30, BG, LINE, 14) + R(362, 44, 70, 6, MUTED, rx=3) + R(410, 74, 112, 30, BG, c, 14)
    out += "".join(C(448 + i * 18, 89, 4.5, c, inner=A("opacity", ".2;1;.2", 1.3, begin=i * .22)) for i in range(3))
    path = "M165 136C240 96 360 96 435 136"
    out += P(path, c, 1.5, extra='stroke-dasharray="4 6"')
    seal = P(star(0, 0, 17), c, 2, BG) + C(0, 0, 4, c)
    return out + f'<g>{seal}<animateMotion path="{path}" dur="4s" repeatCount="indefinite"/></g>'


def s_presence(d, c):
    out = R(72, 14, 456, 164, PANEL, LINE, 16)
    out += "".join(chip(d, 148 + i * 134, 26, n, c, 19, 122) for i, n in enumerate(["/", "/presence", "/api/v1"]))
    d["ecg"] = '<clipPath id="ecg"><rect x="90" y="66" width="270" height="96"/></clipPath>'
    beat = "h40l10-8l10 8h14l8 22l12-56l12 48l8-14h21"
    wave = P("M90 122" + beat * 4, c, 2.5)
    move = '<animateTransform attributeName="transform" type="translate" from="0 0" to="-135 0" dur="2.4s" repeatCount="indefinite"/>'
    out += G(G(wave, move), extra='clip-path="url(#ecg)"')
    for i in range(3):
        out += C(448, 114, 10, "none", c, 2, inner=A("r", "10;52", 3, begin=i) + A("opacity", "1;0", 3, begin=i))
    return out + C(448, 114, 36, glow(d, "pg", c, .5)) + C(448, 114, 10, c)


def s_blueprint(d, c):
    out = R(72, 10, 456, 174, "none", LINE, 14)
    out += "".join(P(f"M{x} 10V184", LINE, .6) for x in range(100, 528, 28)) + "".join(P(f"M72 {y}H528", LINE, .6) for y in range(38, 184, 28))
    for i, n in enumerate(["architecture", "state", "api", "ledger"]):
        x, hw = [(146, 64), (268, 50), (374, 50), (480, 50)][i][0], [64, 50, 50, 50][i]
        out += R(x - hw, 18, 2 * hw, 30, BG, LINE, 7) + R(x - hw, 18, 2 * hw, 30, "none", c, 7, 2, inner=A("opacity", "1;0;0;0", 8, "0;.25;.6;1", i * 2)) + T(d, SANS, x, 39, n, 19, INK, "middle")
    wires = "M300 92V112M170 134V112H430V134"
    out += P(wires, c, 2, extra='pathLength="100" stroke-dasharray="100"', inner=A("stroke-dashoffset", "0;0;100;0", 6, "0;.6;.61;1"))
    for x, y, n in [(300, 62, "core"), (170, 134, "presence"), (430, 134, "blueprint")]:
        out += gbox(x - 62, y, 124, 32, c, 6, 2) + T(d, BOLD, x, y + 23, n, 19, INK, "middle")
    cur = C(0, 0, 13, "none", INK, 2) + P("M-20 0h12M8 0h12M0 -20v12M0 8v12", INK, 2)
    return out + f'<g opacity=".8">{cur}<animateMotion path="M232 98L368 98L300 172Z" dur="9s" repeatCount="indefinite"/></g>'


def s_prereg(d, c):
    def grid(x0, cols, hits, label):
        g = "".join(C(x0 + (i % cols) * 14, 22 + (i // cols) * 13, 4.2, c if i in hits else LINE) for i in range(cols * 10))
        for i in hits:
            g += C(x0 + (i % cols) * 14, 22 + (i // cols) * 13, 8, "none", c, 2, inner=A("r", "6;13;6", 2) + A("opacity", "1;.2;1", 2))
        return g + T(d, BOLD, x0 + (cols - 1) * 7, 174, label, 19, INK, "middle")

    out = grid(92, 10, {44}, "1 of 100 flagged") + grid(312, 15, {32, 108}, "2 of 150 flagged")
    return out + P("M265 16V176", LINE, 1.5, extra='stroke-dasharray="4 6"')


def s_market(d, c):
    out = ""
    spots = [("retail", 108, 30), ("service", 108, 94), ("repair", 108, 158), ("food", 492, 30), ("wholesale", 492, 94), ("manufacturing", 492, 158)]
    for i, (name, x, y) in enumerate(spots):
        path = f"M300 94C{220 if x < 300 else 380} 94 {240 if x < 300 else 360} {y} {x + (74 if x < 300 else -74)} {y}"
        out += P(path, LINE, 2) + go(path, 3, c, 4.5, i * .5) + gbox(x - 74, y - 18, 148, 36, c, 10) + T(d, BOLD, x, y + 7, name, 19, INK, "middle")
    out += C(300, 94, 92, glow(d, "mg", c, .35))
    out += G(P(star(300, 94, 62), c, 2, PANEL), spin(300, 94, 50)) + P(star(300, 94, 48, 22.5), c, 1, extra='opacity=".5"')
    return out + T(d, BOLD, 300, 91, "shared", 20, INK, "middle") + T(d, BOLD, 300, 113, "core", 20, INK, "middle")


def s_fcf(d, c):
    nodes = [(300, 32, "person"), (124, 142, "organisation"), (476, 142, "AI agent")]
    loop = "M300 32L124 142H476Z"
    out = P(loop, LINE, 2.5) + P("".join(f"M{x} {y}L300 100" for x, y, _ in nodes), c, 1.2, extra='stroke-dasharray="3 6"')
    out += go(loop, 6, c, 8) + go(loop, 6, INK, 5, 3)
    for x, y, n in nodes:
        out += chip(d, x, y - 17, n, c, 19, 148)
    out += C(300, 100, 30, PANEL, c, 2) + P("M287 100l9 9l18-19", c, 4, inner=A("opacity", "1;1;0;0;1", 3, "0;.6;.65;.85;1"))
    return out + T(d, SANS, 300, 172, "evidence held outside the claimant", 19, MUTED, "middle")


def s_polity(d, c):
    out = P("M138 46L300 8L462 46Z", c, 2, PANEL) + R(146, 46, 308, 10, c, rx=2) + R(134, 150, 332, 8, c, rx=2) + R(120, 160, 360, 7, LINE, rx=2)
    out += P(star(300, 32, 9), INK, 1.5)
    for i, n in enumerate(["Japan", "China", "Iran"]):
        x = 196 + i * 104
        out += R(x - 22, 58, 44, 8, INK, rx=2) + R(x - 15, 68, 30, 76, PANEL, c, 3, 2)
        out += "".join(P(f"M{x + k} 72V140", c, 1, extra='opacity=".6"') for k in (-6, 0, 6))
        out += R(x - 22, 142, 44, 8, INK, rx=2) + T(d, BOLD, x, 184, n, 19, INK, "middle")
        out += C(x, 106, 40, glow(d, "pl%d" % i, c, .6), inner=A("opacity", "0;1;0;0", 6, "0;.17;.34;1", i * 2))
    return out


def s_cells(d, c):
    rnd = random.Random(11)
    out = C(300, 96, 108, glow(d, "cg", c, .3))
    for _ in range(26):
        x, y = rnd.choice([rnd.randint(70, 190), rnd.randint(410, 530)]), rnd.randint(14, 154)
        out += C(x, y, rnd.choice([3, 4, 5]), MUTED, extra='opacity=".45"', inner=A("cy", f"{y};{y - 12};{y}", rnd.randint(4, 8)))
    for r, w in ((76, 2.5), (66, 1.5)):
        out += C(300, 96, r, "none", c, w, inner=A("r", f"{r};{r + 5};{r - 2};{r}", 5))
    out += "".join(P(f"M{300 + 71 * math.cos(a):.1f} {96 + 71 * math.sin(a):.1f}l{6 * math.cos(a):.1f} {6 * math.sin(a):.1f}", c, 1) for a in [i * math.tau / 36 for i in range(36)])
    for i, (x, y, col) in enumerate([(276, 70, INK), (326, 90, INK), (282, 116, INK), (318, 132, RES), (300, 94, INK)]):
        strand = "".join(C(x + j * 8 - 16, y + math.sin(j * 1.4) * 5, 4.5, col) for j in range(5))
        out += G(strand, spin(x, y, 9 + i * 3, i % 2))
    out += T(d, SANS, 128, 180, "molecules", 19, MUTED, "middle") + P("M372 56L420 30", MUTED, 1) + T(d, SANS, 426, 32, "protocell", 19, INK)
    return out


def s_mod9(d, c):
    p = {n: (300 + 74 * math.sin(n * math.tau / 9), 96 - 74 * math.cos(n * math.tau / 9)) for n in range(1, 10)}
    seq = lambda s: "M" + "L".join(f"{p[n][0]:.1f} {p[n][1]:.1f}" for n in s)
    out = C(300, 96, 74, "none", LINE, 1.5)
    out += P(seq([1, 2, 4, 8, 7, 5, 1]), c, 2.5, extra='pathLength="100" stroke-dasharray="100"', inner=A("stroke-dashoffset", "0;0;100;0", 8, "0;.5;.51;1"))
    out += P(seq([3, 6, 9, 3]), BIZ, 1.5, extra='stroke-dasharray="4 5"') + go(seq([1, 2, 4, 8, 7, 5, 1]), 8, INK, 4)
    for n, (x, y) in p.items():
        out += C(x, y, 13, PANEL, BIZ if n % 3 == 0 else c, 2) + T(d, BOLD, x, y + 7, str(n), 19, INK, "middle")
    return out + T(d, BOLD, 128, 90, "×2 mod 9", 21, c, "middle") + T(d, SANS, 128, 118, "1 2 4 8 7 5", 19, MUTED, "middle") + T(d, BOLD, 472, 90, "3 6 9", 21, BIZ, "middle") + T(d, SANS, 472, 118, "a base-10 effect", 19, MUTED, "middle")


def s_signal(d, c):
    out = R(72, 10, 456, 174, "none", LINE, 14) + "".join(P(f"M72 {y}H528", LINE, .6) for y in (54, 98, 142))
    closes = [138, 128, 134, 110, 118, 96, 104, 86, 98, 80, 90, 66, 76, 58, 70, 50]
    prev = 148
    for i, y in enumerate(closes):
        x, up = 92 + i * 27, y < prev
        top, h = min(y, prev), max(abs(y - prev), 4)
        col = BIZ if up else c
        body = P(f"M{x + 6} {top - 9}V{top + h + 9}", col, 1.5) + R(x, top, 12, h, col if i < 9 else BG, col, 2)
        out += G(body, A("opacity", "1;1;0;0;1;1", 9, f"0;.45;.48;{.50 + i * .027:.3f};{.52 + i * .027:.3f};1"))
        prev = y
    out += P("M331 16V178", FANUS, 2, extra='stroke-dasharray="6 6"')
    return out + T(d, BOLD, 318, 36, "rules written", 19, FANUS, "end") + T(d, BOLD, 345, 172, "tested forward", 19, INK)


def s_engine(d, c):
    steps = ["market data", "validate", "risk check", "journal"]
    line = "M96 78H504"
    out = P(line, LINE, 3) + go(line, 4, c, 7)
    for i, n in enumerate(steps):
        x = 96 + i * 136
        out += P(star(x, 78, 27), c, 2, PANEL) + P(f"M{x - 9} 78l7 7l12-14", c, 3.5, inner=A("opacity", "1;1;.15;1;1", 4, "0;.6;.7;.85;1", i))
        out += T(d, BOLD, x, 128, n, 19, INK, "middle")
    out += R(196, 146, 208, 36, BG, c, 18, 2) + R(214, 161, 16, 12, c, rx=3) + P("M217 161v-4a5 5 0 0 1 10 0v4", c, 2)
    return out + T(d, BOLD, 310, 171, "places no orders", 19, INK, "middle")


# slug, title, branch, scene, two lines, stack, status
PROJECTS = [
    ("notchly", "Notchly", "APPS", s_notchly, "A glass island in the MacBook notch:", "media, timers, shelf, apps, clipboard.", "Swift · SwiftUI · AppKit", "Released"),
    ("cleardesk", "ClearDesk", "APPS", s_cleardesk, "One floating glass button that hides", "and restores your desktop icons.", "Swift · AppKit", "Released"),
    ("vetro", "Vetro", "APPS", s_vetro, "Trackpad edges as controls for volume,", "light and media. Based on Brink.", "Rust · Tauri", "Released"),
    ("homebrew-tap", "Homebrew Tap", "APPS", s_tap, "The cask that installs ClearDesk", "with one brew command.", "Shell · Ruby cask", "Distribution"),
    ("Fanus-Living-Seal", "Fānus Living Seal", "FANUS", s_lantern, "The canonical core: protocol, runtime,", "evidence-weighted memory, verify API.", "Python · FastAPI", "Core"),
    ("fanus-app", "Fānus App", "FANUS", s_chat, "A quiet conversation interface", "with context that carries over.", "JavaScript · serverless", "Live"),
    ("fanus-presence", "Fānus Presence", "FANUS", s_presence, "Public experience, runtime observation", "and the API gateway.", "TypeScript · Next.js", "Live"),
    ("fanus-blueprint", "Fānus Blueprint", "FANUS", s_blueprint, "See and inspect the architecture.", "A window, not the engine.", "HTML · three.js", "Live"),
    ("fanus-verify-prereg-eval", "Verify Evaluation", "FANUS", s_prereg, "Pre-registered, author-run test of", "Fānus Verify on external data.", "Python", "Published eval"),
    ("marketfa-platform", "MarketFa", "BIZ", s_market, "One shared core, workspaces per", "industry. Iran-first business operations.", "TypeScript · NestJS · PostgreSQL", "In development"),
    ("FCF", "FCF", "RES", s_fcf, "Commitments between people, orgs and", "AI agents without central authority.", "TLA+ · specification", "Research baseline"),
    ("polity-lab", "Polity Lab", "RES", s_polity, "Legitimacy, succession and how", "institutions correct their errors.", "Comparative research", "Foundations"),
    ("chemistry-to-life", "Chemistry to Life", "RES", s_cells, "How do parts become a whole?", "Claim ledger and tested calculations.", "Python", "In progress"),
    ("tesla369", "Tesla 3-6-9", "RES", s_mod9, "An evidence-graded, bilingual audit of", "3-6-9, Vortex Math and the Rodin coil.", "Python", "Audit"),
    ("btc-signal-lab", "BTC Signal Lab", "RES", s_signal, "Hypotheses on BTC movement, tested", "forward under written rules.", "Python · Pine Script", "Research"),
    ("btc-decision-engine", "BTC Decision Engine", "RES", s_engine, "Deterministic BTC/USDT decision support", "on public data. Places no orders.", "Python · Streamlit", "Prototype"),
]
WIDE = {"Fanus-Living-Seal", "marketfa-platform"}


def stage_back(d, c, x, y, w, h):
    return R(x, y, w, h, tiles(d, "tile", c, 46, .13), rx=18) + R(x, y, w, h, glow(d, "back", c, .16), rx=18)


def pill(d, right, y, text, c):
    w = BOLD.width(text, 19) + 30
    return gbox(right - w, y, w, 31, c, 15) + C(right - w + 14, y + 15.5, 3.5, c) + T(d, BOLD, right - w + 23, y + 22, text, 19, INK)


def card(theme, slug, title, branch, scene, l1, l2, stack, status):
    c, d = globals()[branch], {}
    side = .12 if slug in ("notchly", "vetro", "fanus-app", "fanus-blueprint", "FCF", "chemistry-to-life", "btc-signal-lab") else .88
    body = frame(d, 8, 8, 584, 388, c, lx=side) + stage_back(d, c, 14, 14, 572, 206) + f'<g transform="translate(0 24)">{scene(d, c)}</g>'
    body += R(36, 222, 528, 2, grad(d, "rule", c, c, False, 1, 0), rx=1)
    body += R(-60, 221.5, 46, 3, grad(d, "glint", "#fff", "#fff", False, 0, 1), rx=1.5, inner=A("x", "36;518;600;600", 7, "0;.28;.281;1", round(len(slug) % 7 * .9, 1)))
    body += T(d, SERIF, 34, 266, title, 37, INK) + T(d, SANS, 34, 300, l1, 22, MUTED, maxw=532) + T(d, SANS, 34, 328, l2, 22, MUTED, maxw=532)
    body += T(d, BOLD, 34, 371, stack, 19, c, maxw=340) + pill(d, 566, 350, status, c)
    body += badge(548, 254, 23, c, kind_of(slug, branch))
    save(theme, f"card-{slug}", 600, 404, f"{title}. {l1} {l2} {status}.", body, d)
    if slug not in WIDE:
        return
    d = {}
    body = frame(d, 8, 8, 1184, 344, c, 24, 40) + beam(8, 8, 1184, 344, 24, c, 10) + stage_back(d, c, 520, 14, 666, 332) + f'<g transform="translate(523 56) scale(1.1)">{scene(d, c)}</g>'
    body += badge(66, 74, 25, c, kind_of(slug, branch)) + T(d, SERIF, 104, 92, title, 50, INK) + R(46, 114, 120, 3, c, rx=1)
    body += T(d, SANS, 46, 164, l1, 27, MUTED, maxw=490) + T(d, SANS, 46, 200, l2, 27, MUTED, maxw=490)
    body += T(d, BOLD, 46, 256, stack, 21, c) + pill(d, 46 + BOLD.width(status, 19) + 30, 284, status, c)
    if slug == "Fanus-Living-Seal":
        body += T(d, FARSI, 104 + SERIF.width(title, 50) + 18, 92, "فانوس", 34, c)
    save(theme, f"wide-{slug}", 1200, 360, f"{title}. {l1} {l2} {status}.", body, d)


# ---------------------------------------------------------------- page furniture
def medallion(d, cx, cy, mobile=False):
    out = C(cx, cy, 205, glow(d, "med", FANUS, .2)) + C(cx, cy, 160, "none", LINE, 1.5)
    at = lambda q, k: f"{cx + q * math.cos(k * math.pi / 8):.1f} {cy + q * math.sin(k * math.pi / 8):.1f}"
    for i in range(16):
        col = (APPS, FANUS, BIZ, RES)[i // 4]
        for q0, q1, shift, o in ((58, 122, 0, ".17;.62;.17;.17"), (122, 150, .5, ".09;.36;.09;.09")):
            out += P(f"M{at(q0, i + shift)}L{at(q1, i + .5 + shift)}L{at(q0, i + 1 + shift)}L{at(q0 * .72, i + .5 + shift)}Z", col, .8, col,
                     extra='opacity=".17" stroke-opacity=".9"', inner=A("opacity", o, 6.4, "0;.12;.35;1", round(6.4 - i * .4 - shift * .8, 2)))
    out += G(P(star(cx, cy, 122), FANUS, 1.5) + P(star(cx, cy, 122, 22.5), FANUS, .8, extra='opacity=".45"'), spin(cx, cy, 120))
    out += G(P(star(cx, cy, 84, 11.25), BIZ, 1.5), spin(cx, cy, 80, True)) + G(P(star(cx, cy, 52), APPS, 1.5, PANEL), spin(cx, cy, 60))
    out += "".join(C(cx + 190 * math.cos(a), cy + 190 * math.sin(a), 1.6, FANUS, extra='opacity=".25"', inner=A("opacity", ".25;.9;.25", 3 + j % 4, begin=j * .37))
                   for j, a in enumerate(n * math.tau / 24 + math.tau / 48 for n in range(24)))
    out += lantern(d, FANUS, cx, cy + 6, .52)
    nodes = [(cx, cy - 160, APPS, "Native apps", cx, cy - 184), (cx + 160, cy, FANUS, "Human–AI", cx + 160, cy + 44),
             (cx, cy + 160, BIZ, "Business", cx, cy + 196), (cx - 160, cy, RES, "Research", cx - 160, cy + 44)]
    for i, (x, y, col, name, tx, ty) in enumerate(nodes):
        line = f"M{x} {y}L{cx + (x - cx) * .42:.0f} {cy + (y - cy) * .42:.0f}"
        out += P(line, col, 1.5) + go(line, 3.4, col, 4, i * .85) + badge(x, y, 22, col, ["apps", "fanus", "biz", "research"][i])
        w = BOLD.width(name, 23) + 18
        out += R(tx - w / 2, ty - 22, w, 31, BG, "#fff" if BG[1] == "0" else LINE, 15, 1, 'fill-opacity=".55" stroke-opacity=".22"') + T(d, BOLD, tx, ty, name, 23, INK, "middle")
    return out


def backdrop(d, w, h, rx=26):
    d["bk"] = f'<clipPath id="bk">{R(1, 1, w - 2, h - 2, "#000", rx=rx)}</clipPath>'
    dark, lights = BG[1] == "0", ""
    for i, (c, fx, fy) in enumerate(((APPS, .62, .08), (FANUS, .86, .45), (BIZ, .66, .96), (RES, .48, .55))):
        x = w * fx
        lights += (f'<ellipse cx="{x:.0f}" cy="{h * fy:.0f}" rx="{w * .24:.0f}" ry="{min(h * .42, 260):.0f}" fill="{glow(d, f"d{i}", c, .34 if dark else .2)}">'
                   + A("cx", f"{x:.0f};{x + w * .07:.0f};{x - w * .05:.0f};{x:.0f}", 14 + i * 3) + "</ellipse>")
    return glass(d, 1, 1, w - 2, h - 2, FANUS, rx) + G(lights, extra='clip-path="url(#bk)"') + G(corners(d, 1, 1, w - 2, h - 2, FANUS, 46), extra='opacity=".55"')


def liquid(d, x, y, text, size, anchor, key):
    w = SERIF.width(text, size)
    left = x - w / 2 if anchor == "middle" else x
    metal = grad(d, key + "g", FANUS, INK, True)  # glyph space is y-up: gold at the foot, ink at the head
    d[key + "g"] = d[key + "g"].replace('offset="1"', 'offset=".72"')
    d[key] = (f'<mask id="{key}" maskUnits="userSpaceOnUse" x="{left - 10:.0f}" y="{y - size}" width="{w + 20:.0f}" height="{size * 1.4:.0f}">'
              f'{T(d, SERIF, x, y, text, size, "#fff", anchor)}</mask>')
    band = grad(d, key + "s", "#fff", "#fff", False, 0, 0)
    d[key + "s"] = d[key + "s"].replace('<stop offset="1"', '<stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1"')
    sheen = R(round(left - 160), y - size, 120, round(size * 1.4), band, rx=0, inner=A("x", f"{left - 160:.0f};{left + w + 40:.0f};{left + w + 40:.0f}", 7, "0;.34;1"))
    return T(d, SERIF, x, y, text, size, metal, anchor) + G(sheen, extra=f'mask="url(#{key})"')


def hero(theme):
    d = {}
    body = backdrop(d, 1200, 500) + medallion(d, 915, 250)
    body += liquid(d, 66, 160, "Amin Shahsaheb", 76, "start", "hn") + R(70, 184, 96, 4, FANUS, rx=2) + R(172, 184, 34, 4, BIZ, rx=2) + R(212, 184, 14, 4, APPS, rx=2)
    body += T(d, BOLD, 68, 232, "Systems builder, product engineer, researcher", 26, FANUS)
    body += T(d, SERIF, 68, 322, "Build with intent. Verify with care.", 35, INK)
    body += T(d, SANS, 68, 368, "Useful software, inspectable systems", 24, MUTED) + T(d, SANS, 68, 400, "and reproducible evidence.", 24, MUTED)
    save(theme, "hero", 1200, 500, "Amin Shahsaheb. Build with intent. Verify with care.", body, d)
    d = {}
    body = backdrop(d, 600, 850) + liquid(d, 300, 108, "Amin Shahsaheb", 62, "middle", "hm") + R(252, 132, 96, 4, FANUS, rx=2)
    body += T(d, BOLD, 300, 184, "Systems builder · product engineer", 27, FANUS, "middle") + T(d, BOLD, 300, 218, "and researcher", 27, FANUS, "middle")
    body += medallion(d, 300, 474, True)
    body += T(d, SERIF, 300, 752, "Build with intent.", 40, INK, "middle") + T(d, SERIF, 300, 802, "Verify with care.", 40, INK, "middle")
    save(theme, "hero-m", 600, 850, "Amin Shahsaheb. Build with intent. Verify with care.", body, d)


BRANCHES = [
    ("apps", "APPS", "Native software", "Focused macOS products, shipped with releases", "4 repositories"),
    ("fanus", "FANUS", "Fānus · Human–AI", "Epistemic honesty: continuity without captivity", "5 repositories"),
    ("biz", "BIZ", "Business systems", "One platform core for many kinds of work", "1 repository"),
    ("research", "RES", "Formal and science", "Coordination, institutions, life and claims", "4 repositories"),
    ("markets", "RES", "Market research", "Written rules first, evidence before claims", "2 repositories"),
    ("support", "FANUS", "Crypto support", "Check the asset and network before sending", "4 methods"),
]


def banners(theme):
    for slug, key, title, line, count in BRANCHES:
        c = globals()[key]
        for suffix, w, h in (("", 1200, 132), ("-m", 600, 156)):
            d = {}
            body = glass(d, 1, 1, w - 2, h - 2, c, 20)
            body += R(1, 24, 7, h - 48, c, rx=3) + beam(1, 1, w - 2, h - 2, 20, c, 11)
            if not suffix:
                body += G(P(star(78, 66, 48), c, 1, extra='stroke-opacity=".4"'), spin(78, 66, 60)) + badge(78, 66, 38, c, "markets" if slug == "markets" else KIND.get(key, "research"))
                body += T(d, SERIF, 142, 62, title, 42, INK) + T(d, SANS, 143, 100, line, 24, MUTED) + pill(d, 1164, 50, count, c)
            else:
                body += T(d, SERIF, 36, 68, title, 42, INK) + T(d, SANS, 36, 108, line, 23, MUTED, maxw=540) + T(d, BOLD, 36, 138, count, 19, c)
            save(theme, f"banner-{slug}{suffix}", w, h, f"{title}. {line}. {count}.", body, d)


GROUPS = [("Native apps", "APPS", ["Notchly", "ClearDesk", "Homebrew Tap", "Vetro"]),
          ("Human–AI", "FANUS", ["Living Seal · core", "Fānus App", "Presence", "Blueprint", "Verify Evaluation"]),
          ("Business", "BIZ", ["MarketFa"]),
          ("Research", "RES", ["FCF", "Polity Lab", "Chemistry to Life", "Tesla 3-6-9", "BTC Signal Lab", "BTC Decision Engine"])]
CHILD = {"Homebrew Tap", "Fānus App", "Presence", "Blueprint", "Verify Evaluation", "BTC Decision Engine"}


def column(d, x, y, width, name, c, items, step=58):
    out = gbox(x, y, width, 56, c, 16, 2) + badge(x + 30, y + 28, 21, c, {"Native apps": "apps", "Human–AI": "fanus", "Business": "biz"}.get(name, "research")) + T(d, BOLD, x + width / 2 + 12, y + 37, name, 27, INK, "middle")
    parent = None
    for j, item in enumerate(items):
        top = y + 74 + j * step
        indent = 34 if item in CHILD else 0
        if indent:
            trunk = f"M{x + 17} {parent}V{top + 23}H{x + indent}"
            out += P(trunk, c, 2) + go(trunk, 2.6, c, 3.5, j * .4)
        else:
            parent = top + 46
        out += gbox(x + indent, top, width - indent, 46, c if not indent else LINE, 11)
        out += T(d, BOLD if not indent else SANS, x + indent + 16, top + 30, item, 20, INK, maxw=width - indent - 24)
    return out


def system_map(theme):
    d = {}
    body = backdrop(d, 1200, 610) + T(d, SERIF, 600, 62, "Four branches, one method", 37, INK, "middle")
    body += P("M600 82V108M156 130V108H1044V130M452 108V130M748 108V130", LINE, 2)
    for i, (name, key, items) in enumerate(GROUPS):
        body += column(d, 30 + i * 296, 130, 252, name, globals()[key], items)
    body += T(d, SANS, 748, 300, "indented = built from", 17, MUTED, "middle") + T(d, SANS, 748, 323, "or serves the line above", 17, MUTED, "middle")
    body += T(d, BOLD, 600, 586, "Understand → frame → design → build → verify", 23, FANUS, "middle")
    save(theme, "map", 1200, 610, "Map of 16 projects and how they connect.", body, d)
    d, y, body = {}, 96, ""
    for name, key, items in GROUPS:
        body += column(d, 40, y, 520, name, globals()[key], items)
        y += 74 + len(items) * 58 + 24
    body = backdrop(d, 600, y) + T(d, SERIF, 300, 60, "Four branches, one method", 35, INK, "middle") + body
    save(theme, "map-m", 600, y, "Map of 16 projects and how they connect.", body, d)


def method(theme):
    steps = [("Understand", "the real need", "APPS"), ("Frame", "scope and limits", "FANUS"), ("Design", "roles and structure", "BIZ"),
             ("Build", "in testable steps", "RES"), ("Verify", "record evidence", "FANUS")]
    d = {}
    body = backdrop(d, 1200, 230) + P("M130 88H1070", LINE, 3) + go("M130 88H1070", 7.5, INK, 8)
    for i, (n, sub, key) in enumerate(steps):
        x, c = 130 + i * 235, globals()[key]
        body += badge(x, 88, 46, c, None) + T(d, SERIF, x, 101, str(i + 1), 36, INK, "middle")
        body += T(d, SERIF, x, 172, n, 30, INK, "middle") + T(d, SANS, x, 204, sub, 20, MUTED, "middle")
    save(theme, "method", 1200, 230, "Method: understand, frame, design, build, verify.", body, d)
    d = {}
    body = backdrop(d, 600, 620) + P("M100 72V548", LINE, 3) + go("M100 72V548", 7.5, INK, 8)
    for i, (n, sub, key) in enumerate(steps):
        y, c = 72 + i * 119, globals()[key]
        body += badge(100, y, 44, c, None) + T(d, SERIF, 100, y + 12, str(i + 1), 35, INK, "middle")
        body += T(d, SERIF, 180, y - 2, n, 40, INK) + T(d, SANS, 180, y + 36, sub, 27, MUTED)
    save(theme, "method-m", 600, 620, "Method: understand, frame, design, build, verify.", body, d)


def icon(kind, c):
    """Generic glyphs (camera, bubble, plane, card, coin, bolt, list), not brand logos."""
    return {
        "camera": R(42, 46, 40, 30, "none", c, 8, 2.5) + C(62, 61, 8, "none", c, 2.5) + P("M52 46l4-7h12l4 7", c, 2.5),
        "bubble": P("M42 58a20 17 0 1 1 9 14l-9 5l3-9a17 17 0 0 1-3-10z", c, 2.5) + "".join(C(54 + i * 8, 58, 2, c) for i in range(3)),
        "plane": P("M41 58L84 42L72 80L60 68Z M60 68L84 42M60 68v12l7-7", c, 2.5),
        "idcard": R(41, 44, 42, 34, "none", c, 6, 2.5) + C(54, 56, 5, "none", c, 2) + P("M47 70q7-9 14 0M66 55h11M66 64h11", c, 2),
        "gift": R(44, 56, 36, 24, "none", c, 3, 2.5) + R(41, 48, 42, 9, "none", c, 2, 2.5) + P("M62 48v32M62 48q-16-14-10 0M62 48q16-14 10 0", c, 2.5),
        "coin": C(62, 60, 20, "none", c, 2.5) + P("M55 50h9a5 5 0 0 1 0 10h-9zM55 60h11a5 5 0 0 1 0 10H55zM59 46v4M65 46v4M59 70v4M65 70v4", c, 2.2),
        "list": R(45, 41, 34, 40, "none", c, 6, 2.5) + P("M53 52h18M53 61h18M53 70h11", c, 2.5),
    }[kind]


def buttons(theme):
    for slug, name, sub, key, kind in [
        ("instagram", "Instagram", "@Amin_shahsaheb", "PINK", "camera"), ("whatsapp", "WhatsApp", "+98 919 881 8465", "GREEN", "bubble"),
        ("telegram", "Telegram", "@Kingsaheb", "APPS", "plane"), ("card", "Digital card", "biokart.ir", "FANUS", "idcard"),
        ("donatr", "Donatr", "All payment methods", "BIZ", "gift"), ("bitcoffee", "BitCoffee", "BTC only", "FANUS", "coin"),
        ("addresses", "Addresses", "Networks and checks", "APPS", "list")]:
        c, d = globals()[key], {}
        body = frame(d, 6, 6, 388, 112, c, 20, 18) + C(62, 62, 52, glow(d, "g", c, .28)) + P(star(62, 62, 38), c, 1.2, extra='opacity=".55"', inner=spin(62, 62, 40))
        big = slug in ("instagram", "whatsapp", "telegram", "card")
        body += icon(kind, c) + T(d, SERIF, 116, 58, name, 38 if big else 33, INK) + T(d, SANS, 116, 95 if big else 91, sub, 28 if big else 23, MUTED, maxw=262) + R(374, 46, 4, 32, c, rx=2)
        save(theme, f"btn-{slug}", 400, 124, f"{name}: {sub}", body, d)


def footer(theme):
    for name, w, h in (("footer", 1200, 150), ("footer-m", 600, 200)):
        d, cx = {}, w / 2
        body = glass(d, 1, 1, w - 2, h - 2, FANUS, 24)
        body += R(cx - min(300, cx - 14), 16, min(600, w - 28), h - 32, BG, extra='opacity=".86"', rx=20)
        if w > 600:
            body += T(d, SERIF, cx, 72, "Best Never Rest", 44, INK, "middle") + T(d, BOLD, cx, 114, "Strategy → Architecture → Product → Evidence", 21, FANUS, "middle")
        else:
            body += T(d, SERIF, cx, 86, "Best Never Rest", 52, INK, "middle") + T(d, BOLD, cx, 134, "Strategy → Architecture", 29, FANUS, "middle")
            body += T(d, BOLD, cx, 170, "→ Product → Evidence", 29, FANUS, "middle")
        body += corners(d, 1, 1, w - 2, h - 2, FANUS, 40) + inlay(1, 1, w - 2, h - 2, FANUS, 24)
        save(theme, name, w, h, "Best Never Rest. Strategy, architecture, product, evidence.", body, d)


# ---------------------------------------------------------------- collaboration band
def cta(theme):
    for name, w, h in (("cta", 1200, 156), ("cta-m", 600, 264)):
        d = {}
        body = frame(d, 2, 2, w - 4, h - 4, FANUS, 22, 34) + beam(2, 2, w - 4, h - 4, 22, FANUS, 6)
        ring = lambda x, y: "".join(C(x, y, 18, "none", FANUS, 1.5, inner=A("r", "24;58", 3, begin=i * 1.5) + A("opacity", ".8;0", 3, begin=i * 1.5)) for i in range(2))
        if w > 600:
            body += ring(92, 78) + lantern(d, FANUS, 92, 84, .72)
            body += T(d, SERIF, 178, 72, "Open to collaboration", 44, INK)
            body += T(d, SANS, 180, 116, "Code contributors · Research partners · Product collaborations", 24, MUTED)
            path = "M1040 56v40m-13-13l13 13l13-13"
            body += G(P(path, FANUS, 3), '<animateTransform attributeName="transform" type="translate" values="0 0;0 8;0 0" dur="1.8s" repeatCount="indefinite"/>')
            body += T(d, BOLD, 1040, 126, "say hello", 19, FANUS, "middle")
        else:
            body += ring(300, 58) + lantern(d, FANUS, 300, 63, .56)
            body += T(d, SERIF, 300, 142, "Open to collaboration", 42, INK, "middle")
            body += T(d, SANS, 300, 186, "Code contributors · Research partners", 25, MUTED, "middle")
            body += T(d, SANS, 300, 220, "Product collaborations", 25, MUTED, "middle")
        save(theme, name, w, h, "Open to collaboration: code contributors, research partners and product collaborations.", body, d)


# ---------------------------------------------------------------- featured: three iwan arches
ARCHES = [
    ("Notchly", "APPS", "apps", ("Your MacBook notch as a glass", "island: media, timers, clipboard."), "Released · macOS 14+"),
    ("Fānus Living Seal", "FANUS", "fanus", ("A research engine for honesty", "in conversations with AI."), "Python · tests run in CI"),
    ("ClearDesk", "APPS", "apps", ("One glass button hides and", "restores your desktop icons."), "Homebrew · macOS 13+"),
]


def arch(dx):
    """A pointed Persian arch; dx insets it for the inner inlay line."""
    return (f"M{12 + dx} {528 - dx}V{196 + dx * .4}C{12 + dx} {98 + dx} {88 + dx * .6} {76 + dx} 200 {30 + dx * 1.4}"
            f"C{312 - dx * .6} {76 + dx} {388 - dx} {98 + dx} {388 - dx} {196 + dx * .4}V{528 - dx}Z")


def featured(theme):
    for title, key, kind, lines, tag in ARCHES:
        c, d = globals()[key], {}
        d["in"] = f'<clipPath id="in"><path d="{arch(10)}"/></clipPath>'
        inside = R(0, 0, 400, 540, tiles(d, "t", c, 50, .15), rx=0) + f'<ellipse cx="200" cy="175" rx="190" ry="180" fill="{glow(d, "halo", c, .34)}"/>'
        inside += R(0, 300, 400, 240, grad(d, "floor", BG, BG, True, 0, 1), rx=0) + R(0, 352, 400, 188, BG, rx=0)
        inside += "".join(C(x, y, 1.8, c, extra='opacity=".2"', inner=A("opacity", ".2;1;.2", 2.5 + i % 3, begin=i * .41))
                          for i, (x, y) in enumerate([(74, 150), (110, 108), (156, 92), (262, 100), (312, 130), (336, 196), (62, 236), (338, 268), (200, 112)]))
        hub = lambda q, k: f"{200 + q * math.cos(math.pi * (1 + k / 8)):.1f} {222 + q * math.sin(math.pi * (1 + k / 8)):.1f}"
        for i in range(8):
            col = (c, BIZ, c, RES, c, APPS, c, FANUS)[i]
            inside += P(f"M{hub(122, i)}L{hub(196, i)}A196 196 0 0 1 {hub(196, i + 1)}L{hub(122, i + 1)}A122 122 0 0 0 {hub(122, i)}Z",
                        "#fff", 1, col, extra='fill-opacity=".22" stroke-opacity=".22"')
            inside += P(f"M{hub(122, i)}L{hub(159, i + .5)}L{hub(122, i + 1)}M{hub(196, i)}L{hub(159, i + .5)}L{hub(196, i + 1)}", c, 1, extra='stroke-opacity=".5"')
        if kind == "fanus":
            art = lantern(d, c, 200, 208, 1.38)
        else:
            scene = s_notchly if title == "Notchly" else s_cleardesk
            bezel = R(82, 0, 436, 192, "none", c, 24, 3.5) + P("M44 200H556L536 216H64Z", c, 3, PANEL) + P("M262 200h76l-8 7h-60Z", c, 1.5, BG)
            art = f'<g transform="translate(-10 138) scale(.7)">{scene(d, c)}{bezel}</g>'
        water = "".join(f'<ellipse cx="200" cy="316" rx="34" ry="4" fill="none" stroke="{c}" stroke-width="1.4">'
                        + A("rx", "34;165", 5, begin=i * 2.5) + A("ry", "4;17", 5, begin=i * 2.5) + A("opacity", ".75;0", 5, begin=i * 2.5) + "</ellipse>" for i in range(1))
        water += f'<ellipse cx="200" cy="316" rx="92" ry="9" fill="{glow(d, "pool", c, .5)}"/>'
        body = P(arch(0), "none", 0, BG) + G(inside + water + art, extra='clip-path="url(#in)"')
        body += P(arch(0), c, 2.4) + P(arch(10), "#fff" if BG[1] == "0" else c, 1.2, extra='stroke-opacity=".35"')
        body += P(arch(0), "#fff" if BG[1] == "0" else FANUS, 3.2, extra='pathLength="100" stroke-dasharray="10 90"', inner=A("stroke-dashoffset", "100;0", 7))
        body += badge(200, 38, 32, c, kind)
        body += T(d, SERIF, 200, 376, title, 37, INK, "middle", maxw=350)
        body += R(176, 392, 48, 3, c, rx=1.5)
        body += T(d, SANS, 200, 428, lines[0], 21, MUTED, "middle", maxw=350) + T(d, SANS, 200, 456, lines[1], 21, MUTED, "middle", maxw=350)
        w = BOLD.width(tag, 17) + 30
        body += gbox(200 - w / 2, 478, w, 30, c, 15) + T(d, BOLD, 200, 499, tag, 17, INK, "middle")
        slug = {"Notchly": "notchly", "ClearDesk": "cleardesk"}.get(title, "seal")
        save(theme, f"arch-{slug}", 400, 540, f"{title}. {' '.join(lines)}", body, d)


# ---------------------------------------------------------------- README is the source for the next two drawings
def section(title):
    return (ROOT / "README.md").read_text(encoding="utf-8").split(f"## {title}\n", 1)[1].split("\n## ", 1)[0]


def two_lines(text):
    words = text.split()
    cuts = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return min(cuts, key=lambda c: max(SERIF.width(c[0], 29), SERIF.width(c[1], 29)))


def principles(theme):
    """Five lanterns on one cord: the principles are the lights the work is done by."""
    names = [p.strip() for p in next(l for l in section("Principles").splitlines() if l.startswith("**")).strip("*").split("\u00b7")]

    def lamp(d, x, y, scale, hang, i):
        turn = C(x, y + 2, 92 * scale + 14, glow(d, "turn", "#FFC65C", .65), extra='opacity="0"',
                 inner=A("opacity", "0;1;0;0;0;0", 10, "0;.1;.22;.5;.8;1", 10 - 2 * i))
        sway = (f'<animateTransform attributeName="transform" type="rotate" values="-1.6 {x} {hang};1.6 {x} {hang};-1.6 {x} {hang}" '
                f'dur="{6 + i * .5}s" begin="-{i * 1.3}s" repeatCount="indefinite"/>')
        chain = P(f"M{x} {hang}V{y - 84 * scale:.0f}", FANUS, 1.8, extra='stroke-dasharray="1 5"')
        return turn + G(chain + lantern(d, FANUS, x, y, scale), sway)

    d = {}
    xs = [150, 375, 600, 825, 1050]
    body = frame(d, 2, 2, 1196, 396, FANUS, 24, 40)
    cord = "M36 38Q93 74 150 58" + "".join(f"Q{a + 112} 100 {a + 225} 58" for a in xs[:-1]) + "Q1107 74 1164 38"
    body += P(cord, FANUS, 2)
    for i, (x, y, name) in enumerate(zip(xs, (182, 200, 216, 200, 182), names)):
        body += lamp(d, x, y, .84, 58, i) + P(star(x, 58, 10), FANUS, 1.6, BG)
        a, b = two_lines(name)
        body += T(d, SERIF, x, 334, a, 29, INK, "middle", maxw=224) + T(d, SERIF, x, 370, b, 29, INK, "middle", maxw=224)
    label = "Principles: " + ", ".join(names) + "."
    save(theme, "principles", 1200, 400, label, body, d)
    d = {}
    body = frame(d, 2, 2, 596, 616, FANUS, 24, 36)
    for i, name in enumerate(names):
        y = 78 + i * 116
        body += lamp(d, 94, y, .58, y - 80 if i else 4, i) + T(d, SERIF, 176, y + 10, name, 31, INK, maxw=400)
    save(theme, "principles-m", 600, 620, label, body, d)


def scope_rows():
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in section("Technical scope").splitlines() if l.startswith("|")]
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
    rows, colors, kinds = scope_rows(), [APPS, BIZ, RES, FANUS], ["apps", "biz", "data", "research"]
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
            slab += R(x0, y, x1 - x0, h, BG, c, 0, 1.8) + R(x0, y, x1 - x0, h, c, rx=0, extra='fill-opacity=".06"')
            if base:  # section hatching marks the ground it all stands on
                d["hatch"] = f'<pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V12" stroke="{c}" stroke-opacity=".4" stroke-width="2"/></pattern>'
                slab += R(x0, y + h - 12, x1 - x0, 12, "url(#hatch)", rx=0)
            mid = y + (32 if phone else h / 2 - (8 if base else 0))
            mids.append(mid)
            if phone:
                slab += T(d, SERIF, x0 + 38, mid + 10, title, 30, INK, maxw=470)
                if base:
                    slab += T(d, SANS, x1 - 22, y + h - 24, "the foundation", 21, c, "end")
            else:
                lines = two_lines(title) if SERIF.width(title, 28) > 300 else (title,)
                for n, line in enumerate(lines):
                    slab += T(d, SERIF, x0 + 46, mid + 10 + (n - (len(lines) - 1) / 2) * 31, line, 28, INK, maxw=300)
                if base:
                    slab += T(d, SANS, x0 + 46, mid + 58, "the foundation", 19, c)
            top = y + (60 if phone else (h - len(chips) * 44 - (16 if base else 0)) / 2 + 4)
            for row, line in enumerate(chips):
                x = left
                for item, cw in line:
                    slab += gbox(x, top + row * 44, round(cw, 1), 36, c, 18) + T(d, BOLD, x + cw / 2, top + row * 44 + 25, item, size, INK, "middle")
                    x += cw + 10
            body += slab + badge(x0, round(mid), 24, c, kinds[i % 4])
            y += h + 26
        light = f"M{x0} {mids[-1]:.0f}V{mids[0]:.0f}"
        body = P(light, FANUS, 1.6, extra='stroke-dasharray="3 6"') + body
        body += go(light, 5, INK, 4.5)
        height = y + 2
        save(theme, name, w, height, label, frame(d, 2, 2, w - 4, height - 4, FANUS, 24, 36) + body, d)


# ---------------------------------------------------------------- release chips, refreshed weekly
RELEASED = [("notchly", "Notchly"), ("cleardesk", "ClearDesk"), ("vetro", "Vetro")]


def release_data(refresh):
    path = OUT / "releases.json"
    if refresh:
        data = {"checked": date.today().isoformat()}
        for repo, _ in RELEASED:
            base = f"https://github.com/aminshahsaheb/{repo}/releases"
            tag = urllib.request.urlopen(f"{base}/latest", timeout=30).geturl().rsplit("/tag/", 1)[1]
            feed = urllib.request.urlopen(f"{base}.atom", timeout=30).read().decode()
            entry = next(e for e in re.findall(r"<entry>.*?</entry>", feed, re.S) if f'/releases/tag/{tag}"' in e)
            data[repo] = {"tag": tag, "date": re.search(r"<updated>(\d{4}-\d\d-\d\d)", entry).group(1)}
        old = json.loads(path.read_text()) if path.exists() else {}
        recent = lambda d: {r: (date.fromisoformat(d["checked"]) - date.fromisoformat(d[r]["date"])).days <= 30 for r, _ in RELEASED}
        # only rewrite when a release or its "recent" light changes, so quiet weeks make no commit
        if any(old.get(r) != data[r] for r, _ in RELEASED) or recent(old) != recent(data):
            path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def release_chips(theme, data):
    for repo, title in RELEASED:
        tag, day = data[repo]["tag"], date.fromisoformat(data[repo]["date"])
        d = {}
        body = frame(d, 4, 4, 392, 96, APPS, 20, 16) + badge(54, 52, 30, APPS, "apps")
        body += T(d, SERIF, 98, 48, title, 31, INK) + T(d, SANS, 99, 80, f"released {day.day} {day:%b %Y}", 21, MUTED)
        body += T(d, BOLD, 370, 48, tag, 29, APPS, "end")
        if (date.fromisoformat(data["checked"]) - day).days <= 30:  # a live light for recent releases
            body += C(362, 73, 6, GREEN) + C(362, 73, 6, "none", GREEN, 2, inner=A("r", "6;16", 2.4) + A("opacity", ".9;0", 2.4))
        save(theme, f"release-{repo}", 400, 104, f"{title} latest release {tag}", body, d)


# ---------------------------------------------------------------- the thread between sections
def threads():
    """One transparent asset per colour, readable on light and dark pages alike."""
    for key, col, kind in (("gold", "#C28E22", "fanus"), ("blue", "#5A7BE8", "apps"), ("turq", "#1FA797", "biz"), ("coral", "#DC6656", "research")):
        globals().update(BG="#0B1526", PANEL="none")  # dark gem centre reads on both themes
        d = {}
        body = ""
        for x0, x1 in ((60, 548), (1140, 652)):
            d[f"f{x0}"] = (f'<linearGradient id="f{x0}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">'
                           f'<stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="1" stop-color="{col}"/></linearGradient>')
            body += R(min(x0, x1), 31, abs(x1 - x0), 2, f"url(#f{x0})", rx=1) + go(f"M{x0} 32H{x1}", 5, col, 3.5)
        body += P("M520 26l6 6l-6 6l-6-6Z", col, 1.6) + C(680, 32, 11, "none", col, 1.6) + P("M675 34l5-5l5 5", col, 2) + badge(600, 32, 28, col, kind)
        save("thread", f"thread-{key}", 1200, 64, "", body, d)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    releases = release_data("--releases" in sys.argv)
    for theme, palette in THEMES.items():
        globals().update(palette)
        hero(theme)
        banners(theme)
        system_map(theme)
        method(theme)
        buttons(theme)
        footer(theme)
        cta(theme)
        featured(theme)
        principles(theme)
        scope(theme)
        release_chips(theme, releases)
        for project in PROJECTS:
            card(theme, *project)
    threads()
    files = list(OUT.rglob("*.svg"))
    print(len(files), "files,", sum(f.stat().st_size for f in files) // 1024, "KB")
