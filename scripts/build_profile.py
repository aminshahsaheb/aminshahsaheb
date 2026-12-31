"""Builds all profile artwork: dark + light themes, desktop + phone layouts.
The design system lives in scripts/design/ and is described in DESIGN.md.
Run: pip install fonttools uharfbuzz && python scripts/build_profile.py"""

import sys

from design.featured import doors, featured
from design.foundations import principles, scope
from design.header import cta, hero
from design.projects import PROJECTS, card
from design.releases import release_chips, release_data
from design.sections import banners, buttons, footer, method, system_map, threads
from design.sky import refresh as refresh_sky
from design.tokens import OUT, THEMES, tone

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if "--releases" in sys.argv:  # weekly job: re-read releases and repository history
        refresh_sky()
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
        doors(theme)
        principles(theme)
        scope(theme)
        release_chips(theme, releases)
        for project in PROJECTS:
            card(theme, *project)
    threads()
    files = list(OUT.rglob("*.svg"))
    print(len(files), "files,", sum(f.stat().st_size for f in files) // 1024, "KB")
