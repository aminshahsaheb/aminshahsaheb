"""Fonts, and text drawn as paths so it looks the same everywhere."""

import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from .tokens import FONTS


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
