"""Repository history (assets/v3/sky.json) and the small marks drawn from it: the same star, everywhere."""

import json
import math
from datetime import date

from .shapes import C, P, glow, go
from .tokens import OUT, tone
from .typography import SANS, T

DATA = OUT / "sky.json"


def history():
    return json.loads(DATA.read_text(encoding="utf-8"))


def magnitude(commits):
    """Star radius on a logarithmic scale, shared by the astrolabe, cards, banners and footer."""
    logs = [math.log(r["commits"]) for r in history()["repos"].values()]
    return 4.4 + 7.2 * (math.log(commits) - min(logs)) / ((max(logs) - min(logs)) or 1)


def gem(d, x, y, r, colour, recent, beat=0):
    """One star: a lit bead, breathing if the repository was touched this week."""
    out = ""
    if recent:
        breathe = f'<animate attributeName="opacity" values="1;.3;1" dur="3s" begin="-{beat}s" repeatCount="indefinite"/>'
        out += C(x, y, round(r * 2.4, 1), glow(d, f"s{colour[1:]}", colour, 0.8), inner=breathe)
    return (
        out
        + C(x, y, round(r, 1), colour, "#fff", 1, 'stroke-opacity=".55"')
        + C(x - r * 0.3, y - r * 0.3, round(r * 0.3, 1), "#fff")
    )


def recent(slug):
    data = history()
    return (date.fromisoformat(data["checked"]) - date.fromisoformat(data["repos"][slug]["last"])).days <= 7


def pulse(d, slug, x, y, width, colour, short=False):
    """A card's heartbeat: its star, commit count, and weekly commits on the time axis every card shares."""
    repo = history()["repos"][slug]
    day = date.fromisoformat(repo["last"])
    word = "commit" if repo["commits"] == 1 else "commits"
    out = gem(d, x + 10, y - 6, magnitude(repo["commits"]) * 0.8, colour, recent(slug))
    text = f"{repo['commits']:,} {word}" + ("" if short else f" · updated {day.day} {day:%b}")
    room = 160 if short else 318
    out += T(d, SANS, x + 30, y, text, 19, tone.MUTED, maxw=room - 34)
    weeks = repo["weeks"]
    left, base, top = x + room, y + 3, 26
    step = (width - room) / max(1, len(weeks) - 1)
    peak = math.sqrt(max(weeks)) or 1
    points = [(left + i * step, base - top * math.sqrt(n) / peak) for i, n in enumerate(weeks)]
    line = "M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in points)
    out += P(f"{line}L{points[-1][0]:.1f} {base}L{left} {base}Z", "none", 0, colour, 'fill-opacity=".22"')
    out += P(f"M{left} {base}H{points[-1][0]:.1f}", colour, 1, extra='stroke-opacity=".35"') + P(line, colour, 1.6)
    return out + go(line, 6, tone.INK, 2.6, round(len(slug) % 6 * 0.8, 1))


def constellation(d, slugs, x, y, width, height, colour):
    """A branch's own stars, joined in order; newer work sits higher."""
    data = history()
    checked = date.fromisoformat(data["checked"])
    points = []
    for i, slug in enumerate(slugs):
        repo = data["repos"][slug]
        age = min(1, math.log1p((checked - date.fromisoformat(repo["last"])).days) / math.log1p(100))
        px = x + width / 2 if len(slugs) == 1 else x + i * width / (len(slugs) - 1)
        py = y + height * (0.12 + 0.76 * (age if len(slugs) > 1 else 0.5)) + (6 if i % 2 else -6)
        points.append((round(px, 1), round(py, 1), magnitude(repo["commits"]) * 0.85, slug))
    out = ""
    if len(points) == 1:
        px, py = points[0][:2]
        out += "".join(
            C(px, py, r, "none", colour, 1, f'stroke-opacity="{o}" stroke-dasharray="2 5"') for r, o in ((22, 0.7), (38, 0.4))
        )
    else:
        line = "M" + "L".join(f"{px} {py}" for px, py, *_ in points)
        out += P(line, colour, 1.2, extra='stroke-opacity=".5" stroke-dasharray="3 5"') + go(line, 7, tone.INK, 2.4)
    for n, (px, py, r, slug) in enumerate(points):
        out += gem(d, px, py, r, colour, recent(slug), n * 0.6)
    return out
