"""A living astrolabe: every repository is a star, placed from its real git history."""

import json
import math
import subprocess
import tempfile
from datetime import date

from .activity import DATA, history, magnitude
from .materials import gbox
from .projects import PROJECTS
from .shapes import A, C, G, P, R, glow, spin
from .tokens import tone
from .typography import BOLD, SANS, T

# Who is built from, or serves, whom (the same relations the map draws).
LINKS = [("Fanus-Living-Seal", s) for s in ("fanus-app", "fanus-presence", "fanus-blueprint", "fanus-verify-prereg-eval")] + [
    ("cleardesk", "homebrew-tap"),
    ("btc-signal-lab", "btc-decision-engine"),
]
NAMES = {
    "notchly": "Notchly",
    "cleardesk": "ClearDesk",
    "vetro": "Vetro",
    "homebrew-tap": "Homebrew Tap",
    "Fanus-Living-Seal": "Fānus Living Seal",
    "fanus-app": "Fānus App",
    "fanus-presence": "Fānus Presence",
    "fanus-blueprint": "Fānus Blueprint",
    "fanus-verify-prereg-eval": "Verify Evaluation",
    "marketfa-platform": "MarketFa",
    "FCF": "FCF",
    "polity-lab": "Polity Lab",
    "chemistry-to-life": "Chemistry to Life",
    "tesla369": "Tesla 3-6-9",
    "btc-signal-lab": "BTC Signal Lab",
    "btc-decision-engine": "BTC Decision Engine",
}
SECTOR = {"APPS": -90, "FANUS": 0, "BIZ": 90, "RES": 180}  # screen degrees: top, right, bottom, left

# Stereographic projection, as on a real plate. Isfahan: home of the great Safavid astrolabe makers.
LATITUDE = math.radians(32.65)
TROPIC = math.radians(23.44)
CAPRICORN = 132
EQUATOR = CAPRICORN / math.tan((math.pi / 2 + TROPIC) / 2)
CANCER = EQUATOR * math.tan((math.pi / 2 - TROPIC) / 2)


def refresh():
    """Read commit counts and last-commit dates from every project (history only, no file contents)."""
    repos, days, history_of = {}, [], {}
    with tempfile.TemporaryDirectory() as tmp:
        for slug, *_ in PROJECTS:
            folder = f"{tmp}/{slug}"
            url = f"https://github.com/aminshahsaheb/{slug}.git"
            subprocess.run(["git", "clone", "-q", "--bare", "--filter=tree:0", url, folder], check=True)

            def git(*args):
                return subprocess.run(["git", "-C", folder, *args], check=True, capture_output=True, text=True).stdout.strip()

            mine = [date.fromisoformat(x) for x in git("log", "--format=%cs").split()]
            days += mine
            history_of[slug] = mine
            repos[slug] = {"commits": int(git("rev-list", "--count", "HEAD")), "last": git("log", "-1", "--format=%cs")}
    old = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    first, weeks = min(days), {}
    for day in days:
        weeks[(day - first).days // 7] = weeks.get((day - first).days // 7, 0) + 1
    weekly = [weeks.get(i, 0) for i in range((date.today() - first).days // 7 + 1)]
    for slug, mine in history_of.items():
        counts = [0] * len(weekly)
        for day in mine:
            counts[min((day - first).days // 7, len(counts) - 1)] += 1
        repos[slug]["weeks"] = counts
    if old.get("repos") != repos or "weeks" not in old:  # nothing moved, nothing to commit
        data = {"checked": date.today().isoformat(), "first": first.isoformat(), "weeks": weekly, "repos": repos}
        DATA.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


def stars(cx, cy):
    """slug -> (x, y, size, colour, days since last commit). Nearer the pole means touched more recently."""
    data = json.loads(DATA.read_text(encoding="utf-8"))
    checked = date.fromisoformat(data["checked"])
    out = {}
    for branch, centre in SECTOR.items():
        members = [p[0] for p in PROJECTS if p[2] == branch and p[0] in data["repos"]]
        for i, slug in enumerate(members):
            repo = data["repos"][slug]
            days = max(0, (checked - date.fromisoformat(repo["last"])).days)
            radius = 62 + 56 * min(1, math.log1p(days) / math.log1p(60)) + (-9 if i % 2 else 9)
            angle = math.radians(centre - 38 + 76 * (i + 0.5) / len(members))
            size = magnitude(repo["commits"])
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


def ring(cx, cy):
    """Outer ring: one bar per week of real commits, clockwise from the top, since the first commit."""
    weeks = history()["weeks"]
    peak, step = math.sqrt(max(weeks)), math.tau / len(weeks)
    out = circle(cx, cy, 165, tone.FANUS, 0.7, 0.35) + circle(cx, cy, 189, tone.FANUS, 0.7, 0.35)
    for i, count in enumerate(weeks):
        a0, a1 = i * step - math.pi / 2 + 0.012, (i + 1) * step - math.pi / 2 - 0.012
        outer = 166 + max(1.5, 23 * math.sqrt(count) / peak)
        colour = tone.FANUS if i < len(weeks) - 1 else tone.BIZ
        points = [(166, a0), (outer, a0), (outer, a1), (166, a1)]
        out += P(
            "M" + "L".join(f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}" for r, a in points) + "Z",
            "none",
            0,
            colour,
            f'fill-opacity="{0.35 + 0.6 * math.sqrt(count) / peak:.2f}"',
        )
    return out


def readout(d, slug, x, y, above, k, opacity):
    """Glass tag beside the loupe: repository, commit count, last commit. Sized to stay readable."""
    repo = history()["repos"][slug]
    day = date.fromisoformat(repo["last"])
    title, sub = NAMES[slug], f"{repo['commits']:,} commit{'s' if repo['commits'] != 1 else ''} · {day.day} {day:%b}"
    big, small = 13.5 / k, 11.6 / k
    w, h = max(BOLD.width(title, big), SANS.width(sub, small)) + 22, big + small + 18
    top = y - h if above else y
    tag = gbox(round(x - w / 2, 1), round(top, 1), round(w, 1), round(h, 1), tone.FANUS, 10)
    tag += R(round(x - w / 2, 1), round(top, 1), round(w, 1), round(h, 1), tone.BG, rx=10, extra='fill-opacity=".55"')
    tag += T(d, BOLD, round(x, 1), round(top + big + 5, 1), title, big, tone.INK, "middle")
    tag += T(d, SANS, round(x, 1), round(top + big + small + 10, 1), sub, small, tone.MUTED, "middle")
    return G(tag, opacity, f'opacity="{1 if opacity == "" else 0}"')


def instrument(d, cx, cy, found, live=True):
    """Plate, turning alidade, relations and one star per repository."""
    out = plate(d, cx, cy)
    rule = P(f"M{cx - 154} {cy - 2.5}H{cx + 154}l8 2.5l-8 2.5H{cx - 154}l-8-2.5Z", tone.FANUS, 1, extra='stroke-opacity=".55"')
    rule += "".join(circle(cx + s * 126, cy, 6, tone.FANUS, 1.4, 0.8) for s in (-1, 1))
    out += G(rule, spin(cx, cy, 90)) if live else G(rule)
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
        if days <= 7 and live:  # touched this week: it twinkles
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


def loupe(d, cx, cy, found, k):
    """A liquid-glass loupe that reads the sky star by star, magnifying each and naming it."""
    zoom, radius = 1.8, 40
    order = sorted(found, key=lambda slug: math.atan2(found[slug][1] - cy, found[slug][0] - cx))
    start = order.index("Fanus-Living-Seal")  # the first frame reads the biggest star
    order = order[start:] + order[:start]
    n, dur = len(order), round(len(order) * 2.4, 1)
    path, times = [], []
    for i, slug in enumerate(order):  # glide in, then rest on the star
        path += [found[slug][:2], found[slug][:2]]
        times += [i / n, (i + 0.68) / n]
    path.append(path[0])
    times.append(1)
    times = ";".join(f"{t:.4f}" for t in times)
    xs, ys = ";".join(f"{x:.1f}" for x, _ in path), ";".join(f"{y:.1f}" for _, y in path)
    shift = [((1 - zoom) * x, (1 - zoom) * y) for x, y in path]  # keeps the point under the lens fixed while scaling
    x0, y0 = path[0]

    def ride():
        return A("cx", xs, dur, times) + A("cy", ys, dur, times)

    def glide(points):
        values = ";".join(f"{x:.1f} {y:.1f}" for x, y in points)
        return (
            f'<animateTransform attributeName="transform" type="translate" values="{values}" keyTimes="{times}" '
            f'dur="{dur}s" repeatCount="indefinite"/>'
        )

    d["lensclip"] = f'<clipPath id="lensclip"><circle cx="{x0:.1f}" cy="{y0:.1f}" r="{radius}">{ride()}</circle></clipPath>'
    magnified = G(instrument(d, cx, cy, found, live=False), extra=f'transform="scale({zoom})"')
    inside = R(cx - 200, cy - 200, 400, 400, tone.BG, rx=0)
    inside += G(magnified, glide(shift), f'transform="translate({shift[0][0]:.1f} {shift[0][1]:.1f})"')
    out = ""
    glass = C(x0, y0 + 5, radius + 2, "#000", extra='opacity=".32"')
    inner = G(inside, extra='clip-path="url(#lensclip)"')
    d["lensrim"] = (
        '<linearGradient id="lensrim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/>'
        f'<stop offset=".45" stop-color="{tone.FANUS}" stop-opacity=".5"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>'
    )
    rims = ""
    for r, colour, width, extra in (
        (radius, "url(#lensrim)", 4, ""),
        (radius + 3, "#59D8FF", 1, 'stroke-opacity=".45"'),
        (radius - 3, "#FF77C2", 1, 'stroke-opacity=".35"'),
    ):
        rims += C(x0, y0, r, "none", colour, width, extra)
    shine = (
        f"M{x0 - radius * 0.7:.1f} {y0 - radius * 0.25:.1f}A{radius * 0.75} {radius * 0.75} 0 0 1 "
        f"{x0 - radius * 0.1:.1f} {y0 - radius * 0.73:.1f}"
    )
    drift = glide([(x - x0, y - y0) for x, y in path])
    out += G(glass, drift) + inner + G(rims + P(shine, "#fff", 3.5, extra='stroke-opacity=".7"'), drift)
    for i, slug in enumerate(order):  # each tag shows only while the lens rests on its star
        x, y = found[slug][:2]
        above = y > cy
        a, b = i / n, (i + 0.68) / n
        if i == 0:
            show = A("opacity", "1;1;0;0;1", dur, f"0;{b:.4f};{b + 0.004:.4f};0.9960;1")
        else:
            show = A("opacity", "0;0;1;1;0;0", dur, f"0;{a - 0.004:.4f};{a:.4f};{b:.4f};{b + 0.004:.4f};1")
        tag = readout(d, slug, x + (cx - x) * 0.95, y - radius - 6 if above else y + radius + 6, above, k, show)
        out += tag.replace('opacity="0"', 'opacity="1"', 1) if i == 0 else tag
    return out


def sky(d, cx, cy):
    """The instrument without the loupe; returns the stars so the caller can lay the loupe on top."""
    found = stars(cx, cy)
    return ring(cx, cy) + instrument(d, cx, cy, found), found
