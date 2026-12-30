"""The project list (single source of truth) and the project cards."""

from .activity import pulse
from .export import save
from .materials import badge, beam, frame, kind_of, pill, stage_back
from .scenes import (
    s_blueprint,
    s_cells,
    s_chat,
    s_cleardesk,
    s_engine,
    s_fcf,
    s_lantern,
    s_market,
    s_mod9,
    s_notchly,
    s_polity,
    s_prereg,
    s_presence,
    s_signal,
    s_tap,
    s_vetro,
)
from .shapes import A, R, grad
from .tokens import tone
from .typography import BOLD, FARSI, SANS, SERIF, T

# slug, title, branch, scene, two lines, stack, status
PROJECTS = [
    (
        "notchly",
        "Notchly",
        "APPS",
        s_notchly,
        "A glass island in the MacBook notch:",
        "media, timers, shelf, apps, clipboard.",
        "Swift · SwiftUI · AppKit",
        "Released",
    ),
    (
        "cleardesk",
        "ClearDesk",
        "APPS",
        s_cleardesk,
        "One floating glass button that hides",
        "and restores your desktop icons.",
        "Swift · AppKit",
        "Released",
    ),
    (
        "vetro",
        "Vetro",
        "APPS",
        s_vetro,
        "Trackpad edges as controls for volume,",
        "light and media. Based on Brink.",
        "Rust · Tauri",
        "Released",
    ),
    (
        "homebrew-tap",
        "Homebrew Tap",
        "APPS",
        s_tap,
        "The cask that installs ClearDesk",
        "with one brew command.",
        "Shell · Ruby cask",
        "Distribution",
    ),
    (
        "Fanus-Living-Seal",
        "Fānus Living Seal",
        "FANUS",
        s_lantern,
        "The canonical core: protocol, runtime,",
        "evidence-weighted memory, verify API.",
        "Python · FastAPI",
        "Core",
    ),
    (
        "fanus-app",
        "Fānus App",
        "FANUS",
        s_chat,
        "A quiet conversation interface",
        "with context that carries over.",
        "JavaScript · serverless",
        "Live",
    ),
    (
        "fanus-presence",
        "Fānus Presence",
        "FANUS",
        s_presence,
        "Public experience, runtime observation",
        "and the API gateway.",
        "TypeScript · Next.js",
        "Live",
    ),
    (
        "fanus-blueprint",
        "Fānus Blueprint",
        "FANUS",
        s_blueprint,
        "See and inspect the architecture.",
        "A window, not the engine.",
        "HTML · three.js",
        "Live",
    ),
    (
        "fanus-verify-prereg-eval",
        "Verify Evaluation",
        "FANUS",
        s_prereg,
        "Pre-registered, author-run test of",
        "Fānus Verify on external data.",
        "Python",
        "Published eval",
    ),
    (
        "marketfa-platform",
        "MarketFa",
        "BIZ",
        s_market,
        "One shared core, workspaces per",
        "industry. Iran-first business operations.",
        "TypeScript · NestJS · PostgreSQL",
        "In development",
    ),
    (
        "FCF",
        "FCF",
        "RES",
        s_fcf,
        "Commitments between people, orgs and",
        "AI agents without central authority.",
        "TLA+ · specification",
        "Research baseline",
    ),
    (
        "polity-lab",
        "Polity Lab",
        "RES",
        s_polity,
        "Legitimacy, succession and how",
        "institutions correct their errors.",
        "Comparative research",
        "Foundations",
    ),
    (
        "chemistry-to-life",
        "Chemistry to Life",
        "RES",
        s_cells,
        "How do parts become a whole?",
        "Claim ledger and tested calculations.",
        "Python",
        "In progress",
    ),
    (
        "tesla369",
        "Tesla 3-6-9",
        "RES",
        s_mod9,
        "An evidence-graded, bilingual audit of",
        "3-6-9, Vortex Math and the Rodin coil.",
        "Python",
        "Audit",
    ),
    (
        "btc-signal-lab",
        "BTC Signal Lab",
        "RES",
        s_signal,
        "Hypotheses on BTC movement, tested",
        "forward under written rules.",
        "Python · Pine Script",
        "Research",
    ),
    (
        "btc-decision-engine",
        "BTC Decision Engine",
        "RES",
        s_engine,
        "Deterministic BTC/USDT decision support",
        "on public data. Places no orders.",
        "Python · Streamlit",
        "Prototype",
    ),
]


WIDE = {"Fanus-Living-Seal", "marketfa-platform"}


def card(theme, slug, title, branch, scene, l1, l2, stack, status):
    c, d = getattr(tone, branch), {}
    side = (
        0.12
        if slug in ("notchly", "vetro", "fanus-app", "fanus-blueprint", "FCF", "chemistry-to-life", "btc-signal-lab")
        else 0.88
    )
    body = (
        frame(d, 8, 8, 584, 418, c, lx=side)
        + stage_back(d, c, 14, 14, 572, 206)
        + f'<g transform="translate(0 24)">{scene(d, c)}</g>'
    )
    body += R(36, 222, 528, 2, grad(d, "rule", c, c, False, 1, 0), rx=1)
    body += R(
        -60,
        221.5,
        46,
        3,
        grad(d, "glint", "#fff", "#fff", False, 0, 1),
        rx=1.5,
        inner=A("x", "36;518;600;600", 7, "0;.28;.281;1", round(len(slug) % 7 * 0.9, 1)),
    )
    body += (
        T(d, SERIF, 34, 266, title, 37, tone.INK)
        + T(d, SANS, 34, 300, l1, 22, tone.MUTED, maxw=532)
        + T(d, SANS, 34, 328, l2, 22, tone.MUTED, maxw=532)
    )
    body += T(d, BOLD, 34, 371, stack, 19, c, maxw=340) + pill(d, 566, 350, status, c)
    body += badge(548, 254, 23, c, kind_of(slug, branch))
    body += R(36, 388, 528, 1, tone.LINE, rx=0) + pulse(d, slug, 34, 414, 532, c)
    save(theme, f"card-{slug}", 600, 434, f"{title}. {l1} {l2} {status}.", body, d)
    if slug not in WIDE:
        return
    d = {}
    body = (
        frame(d, 8, 8, 1184, 344, c, 24, 40)
        + beam(8, 8, 1184, 344, 24, c, 10)
        + stage_back(d, c, 520, 14, 666, 332)
        + f'<g transform="translate(523 56) scale(1.1)">{scene(d, c)}</g>'
    )
    body += badge(66, 74, 25, c, kind_of(slug, branch)) + T(d, SERIF, 104, 92, title, 50, tone.INK) + R(46, 114, 120, 3, c, rx=1)
    body += T(d, SANS, 46, 164, l1, 27, tone.MUTED, maxw=490) + T(d, SANS, 46, 200, l2, 27, tone.MUTED, maxw=490)
    body += T(d, BOLD, 46, 248, stack, 21, c) + pill(d, 46 + BOLD.width(status, 19) + 30, 272, status, c)
    body += pulse(d, slug, 46, 336, 456, c)
    if slug == "Fanus-Living-Seal":
        body += T(d, FARSI, 104 + SERIF.width(title, 50) + 18, 92, "فانوس", 34, c)
    save(theme, f"wide-{slug}", 1200, 360, f"{title}. {l1} {l2} {status}.", body, d)
