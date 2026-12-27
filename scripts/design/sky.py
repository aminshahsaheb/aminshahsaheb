"""A living astrolabe: every repository is a star, placed from its real git history."""

import json
import math
import subprocess
import tempfile
from datetime import date

from .projects import PROJECTS
from .shapes import A, C, G, P, glow, spin
from .tokens import OUT, tone

DATA = OUT / "sky.json"
# Who is built from, or serves, whom (the same relations the map draws).
LINKS = [("Fanus-Living-Seal", s) for s in ("fanus-app", "fanus-presence", "fanus-blueprint", "fanus-verify-prereg-eval")] + [
    ("cleardesk", "homebrew-tap"),
    ("btc-signal-lab", "btc-decision-engine"),
]
SECTOR = {"APPS": -90, "FANUS": 0, "BIZ": 90, "RES": 180}  # screen degrees: top, right, bottom, left

# Stereographic projection, as on a real plate. Isfahan: home of the great Safavid astrolabe makers.
LATITUDE = math.radians(32.65)
TROPIC = math.radians(23.44)
CAPRICORN = 132
EQUATOR = CAPRICORN / math.tan((math.pi / 2 + TROPIC) / 2)
CANCER = EQUATOR * math.tan((math.pi / 2 - TROPIC) / 2)


def refresh():
    """Read commit counts and last-commit dates from every project (history only, no file contents)."""
    repos = {}
    with tempfile.TemporaryDirectory() as tmp:
        for slug, *_ in PROJECTS:
            folder = f"{tmp}/{slug}"
            url = f"https://github.com/aminshahsaheb/{slug}.git"
            subprocess.run(["git", "clone", "-q", "--bare", "--filter=tree:0", url, folder], check=True)

            def git(*args):
                return subprocess.run(["git", "-C", folder, *args], check=True, capture_output=True, text=True).stdout.strip()

            repos[slug] = {"commits": int(git("rev-list", "--count", "HEAD")), "last": git("log", "-1", "--format=%cs")}
    old = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    if old.get("repos") != repos:  # nothing moved, nothing to commit
        DATA.write_text(json.dumps({"checked": date.today().isoformat(), "repos": repos}, indent=1) + "\n", encoding="utf-8")


def stars(cx, cy):
    """slug -> (x, y, size, colour, days since last commit). Nearer the pole means touched more recently."""
    data = json.loads(DATA.read_text(encoding="utf-8"))
    checked = date.fromisoformat(data["checked"])
    logs = [math.log(r["commits"]) for r in data["repos"].values()]
    low, span = min(logs), (max(logs) - min(logs)) or 1
    out = {}
    for branch, centre in SECTOR.items():
        members = [p[0] for p in PROJECTS if p[2] == branch and p[0] in data["repos"]]
        for i, slug in enumerate(members):
            repo = data["repos"][slug]
            days = max(0, (checked - date.fromisoformat(repo["last"])).days)
            radius = 62 + 56 * min(1, math.log1p(days) / math.log1p(60)) + (-9 if i % 2 else 9)
            angle = math.radians(centre - 38 + 76 * (i + 0.5) / len(members))
            size = 4.4 + 7.2 * (math.log(repo["commits"]) - low) / span
            out[slug] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle), size, getattr(tone, branch), days)
    return out


def circle(x, y, r, colour, width=1.0, opacity=0.5, dash=""):
    extra = f'stroke-opacity="{opacity}"' + (f' stroke-dasharray="{dash}"' if dash else "")
    return C(x, y, round(r, 1), "none", colour, width, extra)


def plate(d, cx, cy):
    """The engraved brass plate: limb, tropics, ecliptic and the almucantars of altitude."""
    brass = tone.FANUS
    out = C(cx, cy, 150, glow(d, "brass", brass, 0.2))
    for side in (-1, 1):  # the kursi: the throne a real astrolabe hangs from
        out += P(
            f"M{cx + side * 76} {cy - 141}C{cx + side * 62} {cy - 171} {cx + side * 40} {cy - 155} {cx + side * 36} {cy - 170}"
            f"Q{cx + side * 33} {cy - 181} {cx + side * 19} {cy - 174}",
            brass,
            2,
            extra='stroke-opacity=".9"',
        )
        out += C(cx + side * 36, cy - 170, 2.4, brass)
    out += circle(cx, cy, 160, brass, 1.6, 0.8) + circle(cx, cy, 149, brass, 1, 0.55)
    ticks = ""
    for i in range(120):
        a, inner = math.radians(i * 3), 149 if i % 10 else 143
        ticks += f"M{cx + inner * math.cos(a):.1f} {cy + inner * math.sin(a):.1f}L{cx + 160 * math.cos(a):.1f} {cy + 160 * math.sin(a):.1f}"
    out += P(ticks, brass, 0.8, extra='stroke-opacity=".6"')
    out += (
        circle(cx, cy, CAPRICORN, brass, 1, 0.55)
        + circle(cx, cy, EQUATOR, brass, 0.8, 0.4, "2 4")
        + circle(cx, cy, CANCER, brass, 0.8, 0.4)
    )
    d["plate"] = f'<clipPath id="plate"><circle cx="{cx}" cy="{cy}" r="{CAPRICORN}"/></clipPath>'
    arcs = ""
    for altitude in (0, 12, 24, 36, 48, 60, 72):
        a = math.radians(altitude)
        k = EQUATOR / (math.sin(LATITUDE) + math.sin(a))
        arcs += circle(
            cx, cy - k * math.cos(LATITUDE), k * math.cos(a), tone.BIZ, 1.4 if not altitude else 0.8, 0.6 if not altitude else 0.3
        )
    arcs += P(
        f"M{cx} {cy - CAPRICORN}V{cy + CAPRICORN}M{cx - CAPRICORN} {cy}H{cx + CAPRICORN}",
        brass,
        0.7,
        extra='stroke-opacity=".35"',
    )
    out += G(arcs, extra='clip-path="url(#plate)"')
    offset, radius = (CAPRICORN - CANCER) / 2, (CAPRICORN + CANCER) / 2  # the ecliptic touches both tropics
    signs = ""
    for i in range(12):
        a = math.radians(i * 30 + 15)
        x, y = cx + radius * math.cos(a), cy - offset + radius * math.sin(a)
        signs += f"M{x:.1f} {y:.1f}l{-8 * math.cos(a):.1f} {-8 * math.sin(a):.1f}"
    out += circle(cx, cy - offset, radius, brass, 3, 0.75) + circle(cx, cy - offset, radius - 8, brass, 0.8, 0.5)
    return out + P(signs, brass, 1.4, extra='stroke-opacity=".8"')


def sky(d, cx, cy):
    """The plate, the alidade (sighting rule) that turns, and one star per repository."""
    found = stars(cx, cy)
    out = plate(d, cx, cy)
    rule = P(f"M{cx - 154} {cy - 2.5}H{cx + 154}l8 2.5l-8 2.5H{cx - 154}l-8-2.5Z", tone.FANUS, 1, extra='stroke-opacity=".55"')
    rule += "".join(circle(cx + s * 126, cy, 6, tone.FANUS, 1.4, 0.8) for s in (-1, 1))
    out += G(rule, spin(cx, cy, 90))
    for a, b in LINKS:
        if a in found and b in found:
            (x1, y1, _, colour, _), (x2, y2, *_) = found[a], found[b]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            out += P(
                f"M{x1:.1f} {y1:.1f}Q{mx + (mx - cx) * 0.25:.1f} {my + (my - cy) * 0.25:.1f} {x2:.1f} {y2:.1f}",
                colour,
                1,
                extra='stroke-opacity=".6"',
            )
    for n, (x, y, size, colour, days) in enumerate(found.values()):
        ux, uy = (x - cx) / math.hypot(x - cx, y - cy), (y - cy) / math.hypot(x - cx, y - cy)
        bx, by = x - ux * 17, y - uy * 17  # the little flame-shaped pointer of a real rete
        out += P(
            f"M{bx:.1f} {by:.1f}Q{(bx + x) / 2 - uy * 7:.1f} {(by + y) / 2 + ux * 7:.1f} {x:.1f} {y:.1f}"
            f"Q{(bx + x) / 2 - uy * 1:.1f} {(by + y) / 2 + ux * 1:.1f} {bx:.1f} {by:.1f}Z",
            tone.FANUS,
            0.8,
            tone.FANUS,
            'fill-opacity=".45"',
        )
        if days <= 7:  # touched this week: it twinkles
            out += C(
                x,
                y,
                round(size * 2.5, 1),
                glow(d, f"s{colour[1:]}", colour, 0.85),
                inner=A("opacity", "1;.25;1", 2.6 + n % 4 * 0.5, begin=n % 5 * 0.45),
            )
        out += C(x, y, round(size, 1), colour, "#fff", 1, 'stroke-opacity=".55"') + C(
            x - size * 0.3, y - size * 0.3, round(size * 0.3, 1), "#fff"
        )
    return out
