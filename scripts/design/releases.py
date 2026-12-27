"""Release chips, refreshed weekly."""

import json
import re
import urllib.request
from datetime import date

from .export import save
from .materials import badge, frame
from .shapes import A, C
from .tokens import OUT, tone
from .typography import BOLD, SANS, SERIF, T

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

        def recent(d):
            return {r: (date.fromisoformat(d["checked"]) - date.fromisoformat(d[r]["date"])).days <= 30 for r, _ in RELEASED}

        # only rewrite when a release or its "recent" light changes, so quiet weeks make no commit
        if any(old.get(r) != data[r] for r, _ in RELEASED) or recent(old) != recent(data):
            path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def release_chips(theme, data):
    for repo, title in RELEASED:
        tag, day = data[repo]["tag"], date.fromisoformat(data[repo]["date"])
        d = {}
        body = frame(d, 4, 4, 392, 96, tone.APPS, 20, 16) + badge(54, 52, 30, tone.APPS, "apps")
        body += T(d, SERIF, 98, 48, title, 31, tone.INK) + T(d, SANS, 99, 80, f"released {day.day} {day:%b %Y}", 21, tone.MUTED)
        body += T(d, BOLD, 370, 48, tag, 29, tone.APPS, "end")
        if (date.fromisoformat(data["checked"]) - day).days <= 30:  # a live light for recent releases
            body += C(362, 73, 6, tone.GREEN) + C(
                362, 73, 6, "none", tone.GREEN, 2, inner=A("r", "6;16", 2.4) + A("opacity", ".9;0", 2.4)
            )
        save(theme, f"release-{repo}", 400, 104, f"{title} latest release {tag}", body, d)
