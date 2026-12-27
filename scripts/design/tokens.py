"""Palette, paths and the shared geometry constant."""

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


OUT = ROOT / "assets" / "v3"


FONTS = "https://raw.githubusercontent.com/google/fonts/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/"


# Persian tile glazes: night glaze for dark mode, porcelain for light mode.
THEMES = {
    "dark": dict(
        BG="#0B1526",
        PANEL="#111F36",
        LINE="#263A60",
        INK="#F3EEE2",
        MUTED="#9DAAC0",
        APPS="#7B9AFF",
        FANUS="#E9B44C",
        BIZ="#3FC5B7",
        RES="#EC8070",
        PINK="#E58AB8",
        GREEN="#63C794",
    ),
    "light": dict(
        BG="#F8FAFD",
        PANEL="#EAF0F9",
        LINE="#C9D5E9",
        INK="#0F1D3A",
        MUTED="#4C5B78",
        APPS="#3457C9",
        FANUS="#8C5D05",
        BIZ="#0C7A6F",
        RES="#B94434",
        PINK="#B03E75",
        GREEN="#1F7A4B",
    ),
}


K = math.cos(math.pi / 4) / math.cos(math.pi / 8)  # exact inner radius of two interlaced squares


class Tone:
    """The colours of the theme being built: tone.BG, tone.INK, ..."""

    def use(self, **colours):
        self.__dict__.update(colours)


tone = Tone()
