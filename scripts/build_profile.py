"""Builds all profile artwork: dark + light themes, desktop + phone layouts.
The design system lives in scripts/design/ and is described in DESIGN.md.
Run: pip install fonttools uharfbuzz && python scripts/build_profile.py"""

import sys

from design.featured import featured
from design.foundations import principles, scope
from design.header import cta, hero
from design.projects import PROJECTS, card
from design.releases import release_chips, release_data
from design.sections import banners, buttons, footer, method, system_map, threads
from design.tokens import OUT, THEMES, tone

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    releases = release_data("--releases" in sys.argv)
    for theme, palette in THEMES.items():
        tone.use(**palette)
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
