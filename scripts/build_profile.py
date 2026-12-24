"""Builds every animated SVG on the profile. Text is converted to paths, so
type renders identically on every device. Run: python scripts/build_profile.py"""
import math
import urllib.request
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parents[1] / "assets" / "v2"
FONTS = "https://raw.githubusercontent.com/google/fonts/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/"

# Palette: Persian tilework. One glaze per branch of work.
NIGHT, PANEL, LINE, IVORY, MUTED = "#0B1526", "#111F36", "#24375A", "#F3EEE2", "#9DAAC0"
LAPIS, GOLD, TURQ, CORAL = "#7596FF", "#E9B44C", "#3FC5B7", "#EC8070"


class Font:
    def __init__(self, path, key):
        local = Path("/tmp") / Path(path).name
        if not local.exists():
            urllib.request.urlretrieve(FONTS + path, local)
        f = TTFont(local)
        self.key, self.cmap, self.glyphs = key, f.getBestCmap(), f.getGlyphSet()
        self.upm = f["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upm

    def draw(self, defs, x, y, s, size, fill, anchor="start"):
        w = self.width(s, size)
        x -= w / 2 if anchor == "middle" else w if anchor == "end" else 0
        cur, uses = 0, []
        for c in s:
            name = self.cmap[ord(c)]
            gid = f"{self.key}{ord(c)}"
            if gid not in defs:
                pen = SVGPathPen(self.glyphs)
                self.glyphs[name].draw(pen)
                defs[gid] = f'<path id="{gid}" d="{pen.getCommands()}"/>'
            uses.append(f'<use href="#{gid}" x="{cur}"/>')
            cur += self.glyphs[name].width
        k = size / self.upm
        return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})">{"".join(uses)}</g>'


SERIF = Font("marcellus/Marcellus-Regular.ttf", "s")
SANS = Font("firasans/FiraSans-Regular.ttf", "r")
BOLD = Font("firasans/FiraSans-Medium.ttf", "m")


def svg(name, w, h, label, body, defs):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
        f'<defs>{"".join(defs.values())}</defs>{body}</svg>', encoding="utf-8")


def star(cx, cy, R, r, rot=0):
    """Eight-pointed star (two interlaced squares), the motif shared by every asset."""
    pts = [(R if i % 2 == 0 else r, math.radians(i * 22.5 + rot - 90)) for i in range(16)]
    return "M" + "L".join(f"{cx + d * math.cos(a):.1f} {cy + d * math.sin(a):.1f}" for d, a in pts) + "Z"


def frame(w, h, c):
    return (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="20" fill="{NIGHT}" stroke="{LINE}" stroke-width="2"/>'
            f'<path d="{star(w-34, 34, 15, 11)}" fill="none" stroke="{c}" stroke-width="1.5"/>')


def anim(tag, attr, values, dur, begin=0, extra=""):
    return f'<{tag} {extra}><animate attributeName="{attr}" values="{values}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></{tag}>'


def dot(x, y, r, c, values=None, dur=3, begin=0):
    a = f'cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"'
    return anim("circle", "opacity", values, dur, begin, a) if values else f"<circle {a}/>"


def box(x, y, w, h, c, rx=8, fill="none", sw=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'


def path(d, c, sw=2, extra=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'


def travel(d, c, dur, begin=0, r=6):
    return f'<circle r="{r}" fill="{c}"><animateMotion path="{d}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></circle>'


def draw_on(d, c, dur=5, sw=3):
    return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" pathLength="100" stroke-dasharray="100">'
            f'<animate attributeName="stroke-dashoffset" values="0;0;100;0" keyTimes="0;.45;.46;1" dur="{dur}s" repeatCount="indefinite"/></path>')


# ---- one illustration per project, drawn in a 600 x 180 stage ----------------
def a_notchly(c, t):
    grow = lambda attr, v: f'<animate attributeName="{attr}" values="{v}" keyTimes="0;.6;.75;.9;1" dur="5s" repeatCount="indefinite"/>'
    island = (f'<rect y="12" rx="18" fill="#000" stroke="{c}" stroke-width="2" x="240" width="120" height="30">'
              f'{grow("x","150;150;240;240;150")}{grow("width","300;300;120;120;300")}{grow("height","110;110;30;30;110")}</rect>')
    inner = f'<g>{"".join(box(190+i*58, 66, 40, 40, "none", 10, col) for i, col in enumerate([LAPIS, CORAL, GOLD, TURQ]))}' \
            f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.55;.62;.95;1" dur="5s" repeatCount="indefinite"/></g>'
    return box(90, 12, 420, 154, LINE, 14) + island + inner


def a_cleardesk(c, t):
    icons = "".join(box(80 + i * 62, 28 + j * 66, 34, 42, c, 6) for i in range(5) for j in range(2))
    return (anim("g", "opacity", "1;1;0;0;1", 4).replace("</g>", icons + "</g>")
            + f'<circle cx="465" cy="92" r="46" fill="{c}" opacity=".25"/>'
            + anim("circle", "r", "30;30;38;30;30", 4, 0, f'cx="465" cy="92" r="30" fill="{c}"')
            + path("M446 92q19-22 38 0q-19 22-38 0z", IVORY, 3) + dot(465, 92, 6, IVORY))


def a_vetro(c, t):
    edges = [(215, 14, 170, 8, "#B48CFF"), (447, 42, 8, 100, "#5AA9FF"), (215, 162, 170, 8, "#FF7FB0"), (145, 42, 8, 100, "#F5C45A")]
    glow = "".join(anim("rect", "opacity", ".15;1;.15;.15;.15", 4.8, i * 1.2, f'x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{col}" opacity=".15"')
                   for i, (x, y, w, h, col) in enumerate(edges))
    return box(140, 10, 320, 164, LINE, 24, PANEL) + glow + travel("M451 135V50V135", IVORY, 3, r=11)


def a_tap(c, t):
    cask = f'<g>{box(405, 66, 74, 62, c, 10, PANEL)}{path("M405 88h74M442 66v22", c)}' \
           f'<animateTransform attributeName="transform" type="translate" values="0 -40;0 14;0 14" keyTimes="0;.4;1" dur="3.5s" repeatCount="indefinite"/></g>'
    return (box(70, 40, 270, 104, LINE, 12, PANEL) + dot(92, 60, 5, CORAL) + dot(110, 60, 5, GOLD) + dot(128, 60, 5, TURQ)
            + BOLD.draw(t, 92, 112, "brew install cleardesk", 22, IVORY) + path("M350 92h42m-12-10 12 10-12 10", c, 3) + cask)


def a_lantern(c, t):
    halo = anim("circle", "r", "58;82;58", 4, 0, f'cx="300" cy="90" r="58" fill="{c}" opacity=".12"')
    spin = (f'<g>{path(star(300, 90, 62, 46), c, 2)}<animateTransform attributeName="transform" type="rotate" '
            f'from="0 300 90" to="360 300 90" dur="40s" repeatCount="indefinite"/></g>')
    return halo + spin + path(star(300, 90, 34, 24, 22.5), IVORY, 1.5) + dot(300, 90, 11, c, "1;.45;1", 4)


def a_chat(c, t):
    return (box(130, 24, 230, 52, LINE, 22, PANEL) + path("M156 50h150", MUTED, 6)
            + box(240, 96, 230, 58, c, 24, PANEL) + "".join(dot(325 + i * 30, 125, 7, c, ".2;1;.2", 1.4, i * .25) for i in range(3)))


def a_presence(c, t):
    rings = "".join(f'<circle cx="300" cy="90" r="12" fill="none" stroke="{c}" stroke-width="2">'
                    f'<animate attributeName="r" values="12;150" dur="4.5s" begin="{i*1.5}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="1;0" dur="4.5s" begin="{i*1.5}s" repeatCount="indefinite"/></circle>' for i in range(3))
    return rings + dot(300, 90, 11, c)


def a_blueprint(c, t):
    grid = "".join(path(f"M{x} 12V170", LINE, 1) for x in range(120, 500, 36)) + "".join(path(f"M110 {y}H490", LINE, 1) for y in range(20, 170, 30))
    return grid + draw_on("M156 50h108v60H156zM264 80h72M336 50h108v60H336zM390 110v40H210v-40", c)


def a_prereg(c, t):
    grid = "".join(dot(196 + i % 20 * 11, 36 + i // 20 * 24, 4, LINE if i != 47 else c) for i in range(100))
    ring = anim("circle", "r", "7;15;7", 2, 0, f'cx="273" cy="84" r="9" fill="none" stroke="{c}" stroke-width="2"')
    return grid + ring + BOLD.draw(t, 300, 166, "1 of 100 flagged", 20, IVORY, "middle")


def a_market(c, t):
    spots = [(130, 36), (130, 144), (470, 36), (470, 144)]
    wires = "".join(path(f"M300 90L{x} {y}", LINE) + travel(f"M300 90L{x} {y}", c, 2.8, i * .7, 5) for i, (x, y) in enumerate(spots))
    mods = "".join(box(x - 42, y - 22, 84, 44, c, 8, PANEL) for x, y in spots)
    return wires + mods + box(250, 56, 100, 68, c, 12, PANEL) + BOLD.draw(t, 300, 97, "core", 22, IVORY, "middle")


def a_signal(c, t):
    line = "M80 130L120 112L150 124L190 80L225 96L262 62L300 90L338 74L372 110L410 70L448 84L520 36"
    return (path("M80 160H520", LINE) + path("M338 18V160", GOLD, 2, 'stroke-dasharray="6 7"') + draw_on(line, c, 6)
            + BOLD.draw(t, 346, 32, "registered first", 17, GOLD))


def a_engine(c, t):
    out = ""
    for i, word in enumerate(["data valid", "risk check", "journal"]):
        y = 24 + i * 52
        out += box(150, y, 300, 40, LINE, 10, PANEL) + SANS.draw(t, 170, y + 27, word, 19, IVORY)
        out += anim("path", "opacity", "0;1;1;0", 4.5, i * .5, f'd="M408 {y+21}l8 8 16-17" fill="none" stroke="{c}" stroke-width="4" opacity="0"')
    return out


def a_fcf(c, t):
    a, b, d = (170, 140), (300, 36), (430, 140)
    loop = f"M{a[0]} {a[1]}L{b[0]} {b[1]}L{d[0]} {d[1]}Z"
    return path(loop, LINE, 3) + "".join(box(x - 24, y - 24, 48, 48, c, 24, PANEL) for x, y in (a, b, d)) + travel(loop, c, 5, r=9)


def a_polity(c, t):
    cols = "".join(path(f"M{x} 62V142", c, 14) for x in (200, 250, 300, 350, 400))
    baton = "".join(dot(x, 42, 7, c, ".15;1;.15;.15;.15", 5, i) for i, x in enumerate((200, 250, 300, 350, 400)))
    return path("M170 62H430M170 146H430M150 164H450", IVORY, 3) + cols + baton


def a_cells(c, t):
    import random
    rnd = random.Random(7)
    out = ""
    for i in range(22):
        sx, sy = rnd.randint(90, 510), rnd.randint(14, 166)
        r, ang = 44 * math.sqrt(rnd.random()), rnd.random() * 6.283
        tx, ty = 300 + r * math.cos(ang), 90 + r * math.sin(ang)
        out += (f'<circle r="5" fill="{c if i % 4 else IVORY}"><animate attributeName="cx" values="{sx};{tx:.0f};{tx:.0f};{sx}" keyTimes="0;.4;.8;1" dur="7s" repeatCount="indefinite"/>'
                f'<animate attributeName="cy" values="{sy};{ty:.0f};{ty:.0f};{sy}" keyTimes="0;.4;.8;1" dur="7s" repeatCount="indefinite"/></circle>')
    return out + anim("circle", "opacity", "0;0;1;1;0", 7, 0, f'cx="300" cy="90" r="62" fill="none" stroke="{c}" stroke-width="3" opacity="0"')


def a_mod9(c, t):
    p = {n: (300 + 70 * math.sin(n * math.tau / 9), 92 - 70 * math.cos(n * math.tau / 9)) for n in range(1, 10)}
    line = lambda seq: "M" + "L".join(f"{p[n][0]:.1f} {p[n][1]:.1f}" for n in seq)
    nums = "".join(dot(*p[n], 11, PANEL) + BOLD.draw(t, p[n][0], p[n][1] + 6, str(n), 17, IVORY, "middle") for n in p)
    return draw_on(line([1, 2, 4, 8, 7, 5, 1]), c, 7, 2) + path(line([3, 6]), GOLD) + nums


# slug, title, colour, art, two description lines, stack, status
PROJECTS = [
    ("notchly", "Notchly", LAPIS, a_notchly, "A glass island in the MacBook notch:", "media, timers, shelf, apps, clipboard.", "Swift, SwiftUI, AppKit", "Released"),
    ("cleardesk", "ClearDesk", LAPIS, a_cleardesk, "One floating glass button that hides", "and restores your desktop icons.", "Swift, AppKit", "Released"),
    ("vetro", "Vetro", LAPIS, a_vetro, "Trackpad edges as controls for volume,", "light and media. Based on Brink.", "Rust, Tauri", "Released"),
    ("homebrew-tap", "Homebrew Tap", LAPIS, a_tap, "The cask that installs ClearDesk", "with one brew command.", "Shell, Ruby cask", "Distribution"),
    ("Fanus-Living-Seal", "Fānus Living Seal", GOLD, a_lantern, "The canonical core: protocol, runtime,", "evidence-weighted memory, verify API.", "Python, FastAPI", "Core"),
    ("fanus-app", "Fānus App", GOLD, a_chat, "A quiet conversation interface", "with context that carries over.", "JavaScript, serverless", "Live"),
    ("fanus-presence", "Fānus Presence", GOLD, a_presence, "Public experience, runtime observation", "and the API gateway.", "TypeScript, Next.js", "Live"),
    ("fanus-blueprint", "Fānus Blueprint", GOLD, a_blueprint, "See and inspect the architecture.", "A window, not the engine.", "HTML, three.js", "Live"),
    ("fanus-verify-prereg-eval", "Verify Evaluation", GOLD, a_prereg, "Pre-registered, author-run test of", "Fānus Verify on external data.", "Python", "Negative result"),
    ("marketfa-platform", "MarketFa", TURQ, a_market, "One shared core, workspaces per", "industry. Iran-first business operations.", "TypeScript, NestJS, PostgreSQL", "In development"),
    ("FCF", "FCF", CORAL, a_fcf, "Commitments between people, orgs and", "AI agents without central authority.", "TLA+, specification", "Research baseline"),
    ("polity-lab", "Polity Lab", CORAL, a_polity, "Legitimacy, succession and how", "institutions correct their errors.", "Comparative research", "Foundations"),
    ("chemistry-to-life", "Chemistry to Life", CORAL, a_cells, "How do parts become a whole?", "Claim ledger and tested calculations.", "Python", "In progress"),
    ("tesla369", "Tesla 3-6-9", CORAL, a_mod9, "An evidence-graded, bilingual audit of", "3-6-9, Vortex Math and the Rodin coil.", "Python", "Audit"),
    ("btc-signal-lab", "BTC Signal Lab", CORAL, a_signal, "Hypotheses on BTC movement, tested", "forward under written rules.", "Python, Pine Script", "No validated edge"),
    ("btc-decision-engine", "BTC Decision Engine", CORAL, a_engine, "Deterministic BTC/USDT decision support", "on public data. Places no orders.", "Python, Streamlit", "Not validated"),
]


def card(slug, title, c, art, l1, l2, stack, status):
    d = {}
    pill = BOLD.width(status, 20) + 28
    body = (frame(600, 390, c) + f'<g transform="translate(0 16)">{art(c, d)}</g>'
            + path("M32 214H568", LINE, 1.5) + SERIF.draw(d, 32, 260, title, 38, IVORY)
            + SANS.draw(d, 32, 295, l1, 23, MUTED) + SANS.draw(d, 32, 323, l2, 23, MUTED)
            + SANS.draw(d, 32, 364, stack, 19, c)
            + box(568 - pill, 342, pill, 32, c, 16, "none", 1.5) + BOLD.draw(d, 568 - pill / 2, 365, status, 20, IVORY, "middle"))
    svg(f"card-{slug}.svg", 600, 390, f"{title}. {l1} {l2} {status}.", body, d)


def hero():
    d = {}
    cx, cy = 915, 240
    lattice = "".join(path(star(x, y, 40, 29), LINE, 1, 'opacity=".35"') for x in range(40, 1240, 80) for y in range(0, 500, 80))
    fade = (f'<linearGradient id="f"><stop offset=".35" stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT}" stop-opacity=".25"/></linearGradient>')
    d["f"] = fade
    nodes = [(cx, cy - 165, LAPIS, "Native apps", "middle", cx, 46), (cx + 165, cy, GOLD, "Human–AI", "middle", cx + 184, cy + 48),
             (cx, cy + 165, TURQ, "Business", "middle", cx, 446), (cx - 165, cy, CORAL, "Research", "middle", cx - 184, cy + 48)]
    net = "".join(path(f"M{cx} {cy}L{x} {y}", col, 2) + travel(f"M{x} {y}L{cx} {cy}", col, 3, i * .75)
                  + dot(x, y, 13, col) + BOLD.draw(d, tx, ty, lab, 24, IVORY, a) for i, (x, y, col, lab, a, tx, ty) in enumerate(nodes))
    rot = lambda to, dur: f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{to} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>'
    core = (f'<circle cx="{cx}" cy="{cy}" r="165" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
            f'<g>{path(star(cx, cy, 112, 83), GOLD, 1.5)}{rot(360, 90)}</g>'
            f'<g>{path(star(cx, cy, 74, 55, 22.5), TURQ, 1.5)}{rot(-360, 60)}</g>')
    body = (f'<clipPath id="k"><rect width="1200" height="480" rx="24"/></clipPath><g clip-path="url(#k)"><rect width="1200" height="480" fill="{NIGHT}"/>'
            f'{lattice}<rect width="1200" height="480" fill="url(#f)"/></g>' + core + net + dot(cx, cy, 16, IVORY, "1;.5;1", 4)
            + SERIF.draw(d, 68, 168, "Amin Shahsaheb", 74, IVORY)
            + BOLD.draw(d, 70, 216, "Systems builder, product engineer, researcher", 27, GOLD)
            + SERIF.draw(d, 70, 310, "Build with intent. Verify with care.", 36, IVORY)
            + SANS.draw(d, 70, 356, "Useful software, inspectable systems", 25, MUTED)
            + SANS.draw(d, 70, 388, "and reproducible evidence.", 25, MUTED))
    svg("hero.svg", 1200, 480, "Amin Shahsaheb. Build with intent. Verify with care.", body, d)


def system_map():
    d = {}
    cols = [("Native apps", LAPIS, ["Notchly", "ClearDesk", "Vetro"]), ("Human–AI", GOLD, ["Living Seal (core)", "Fānus App", "Presence", "Blueprint", "Verify Evaluation"]),
            ("Business", TURQ, ["MarketFa"]), ("Research", CORAL, ["FCF", "Polity Lab", "Chemistry to Life", "Tesla 3-6-9", "BTC Signal Lab", "BTC Decision Engine"])]
    body = f'<rect x="1" y="1" width="1198" height="588" rx="24" fill="{NIGHT}" stroke="{LINE}" stroke-width="2"/>'
    body += SERIF.draw(d, 600, 56, "Four branches, one method", 34, IVORY, "middle")
    body += path("M600 76V100M150 122V100H1050V122M450 100V122M750 100V122", LINE, 2)
    for i, (name, c, items) in enumerate(cols):
        x = 150 + i * 300
        body += box(x - 130, 122, 260, 54, c, 27, PANEL) + BOLD.draw(d, x, 157, name, 27, IVORY, "middle")
        end = 186 + len(items) * 54
        body += path(f"M{x-122} 176V{end-32}", c, 2) + travel(f"M{x-122} 176V{end-32}", c, 3 + i * .4)
        for j, item in enumerate(items):
            y = 196 + j * 54
            body += path(f"M{x-122} {y+22}h16", c) + box(x - 106, y, 236, 44, LINE, 10, PANEL) + SANS.draw(d, x + 12, y + 29, item, 21, IVORY, "middle")
        if name == "Native apps":
            body += SANS.draw(d, x, 390, "ClearDesk ships through", 20, MUTED, "middle") + SANS.draw(d, x, 418, "the Homebrew Tap", 20, MUTED, "middle")
        if name == "Business":
            body += SANS.draw(d, x, 284, "Multi-tenant core", 20, MUTED, "middle") + SANS.draw(d, x, 312, "Industry workspaces", 20, MUTED, "middle")
    body += path("M40 528H1160", LINE, 1.5) + BOLD.draw(d, 600, 564, "Understand, frame, design, build, verify", 25, GOLD, "middle")
    svg("map.svg", 1200, 590, "Map of 16 projects in four branches: native apps, human-AI, business and research.", body, d)


def method():
    d = {}
    body = f'<rect x="1" y="1" width="1198" height="178" rx="24" fill="{NIGHT}" stroke="{LINE}" stroke-width="2"/>'
    body += path("M130 72H1070", LINE, 3) + travel("M130 72H1070", IVORY, 7.5, r=8)
    for i, (n, sub, c) in enumerate([("Understand", "the real need", LAPIS), ("Frame", "scope and limits", GOLD), ("Design", "roles and structure", TURQ),
                                      ("Build", "in testable steps", CORAL), ("Verify", "record evidence", GOLD)]):
        x = 130 + i * 235
        body += f'<path d="{star(x, 72, 34, 25)}" fill="{PANEL}" stroke="{c}" stroke-width="2"/>' + BOLD.draw(d, x, 81, str(i + 1), 25, IVORY, "middle")
        body += SERIF.draw(d, x, 138, n, 27, IVORY, "middle") + SANS.draw(d, x, 164, sub, 18, MUTED, "middle")
    svg("method.svg", 1200, 180, "Method: understand, frame, design, build, verify.", body, d)


def contacts():
    for slug, name, handle, c in [("instagram", "Instagram", "@Amin_shahsaheb", "#E17BB0"), ("whatsapp", "WhatsApp", "+98 919 881 8465", "#5BBE85"),
                                  ("telegram", "Telegram", "@Kingsaheb", "#68AEE1"), ("card", "Digital card", "biokart.ir", GOLD)]:
        d = {}
        body = (f'<rect x="1" y="1" width="398" height="118" rx="20" fill="{NIGHT}" stroke="{c}" stroke-width="2"/>'
                f'<g>{path(star(58, 60, 28, 21), c, 2)}<animateTransform attributeName="transform" type="rotate" from="0 58 60" to="360 58 60" dur="30s" repeatCount="indefinite"/></g>'
                + dot(58, 60, 7, c, "1;.3;1", 3) + SERIF.draw(d, 106, 55, name, 34, IVORY) + SANS.draw(d, 106, 90, handle, 24, MUTED))
        svg(f"contact-{slug}.svg", 400, 120, f"{name} {handle}", body, d)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    hero()
    system_map()
    method()
    contacts()
    for project in PROJECTS:
        card(*project)
    print(len(list(OUT.glob("*.svg"))), "files,", sum(f.stat().st_size for f in OUT.glob("*.svg")), "bytes")
