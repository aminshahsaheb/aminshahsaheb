"""Fails if the profile is broken: missing images, dead repository links, or a
wallet address that differs from the reviewed one, or a project status that
no longer matches the one drawn on its card. Change ADDRESSES only when you
have changed a wallet on purpose and checked every character."""
import ast
import hashlib
import re
import sys
import time
import urllib.request
from pathlib import Path

from Crypto.Hash import keccak

ROOT = Path(__file__).resolve().parents[1]
ADDRESSES = {
    "1ELzAYTXoqFDLeaxY6H6uTfDLCxfxNZZ3q",          # BTC
    "TXkBPbL4JmF8bMAgSyYyybqK9XGS947Qq9",          # USDT TRC-20
    "0x6c0c71E9EeF8800D448126aE29eb754312ec3fbB",  # BNB and USDT BEP-20
}
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
errors = []


def checksum_ok(a):
    if a.startswith("0x"):
        h = keccak.new(digest_bits=256, data=a[2:].lower().encode()).hexdigest()
        return a[2:] == "".join(c.upper() if int(h[i], 16) >= 8 else c for i, c in enumerate(a[2:].lower()))
    n = 0
    for c in a:
        n = n * 58 + B58.index(c)
    raw = n.to_bytes(25, "big")
    return hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4] == raw[-4:]


text = "".join((ROOT / f).read_text(encoding="utf-8") for f in ("README.md", "SUPPORT.md"))
found = set(re.findall(r"(?<![\w])(?:1[1-9A-HJ-NP-Za-km-z]{25,34}|T[1-9A-HJ-NP-Za-km-z]{33}|0x[0-9a-fA-F]{40})(?![\w])", text))
errors += [f"unreviewed wallet address: {a}" for a in found - ADDRESSES]
errors += [f"reviewed address missing: {a}" for a in ADDRESSES - found]
errors += [f"bad checksum: {a}" for a in ADDRESSES if not checksum_ok(a)]
for ref in set(re.findall(r'(?:src|srcset)="(assets/[^"]+)"', text)):
    if not (ROOT / ref).is_file():
        errors.append(f"missing image: {ref}")
for repo in set(re.findall(r"https://github\.com/aminshahsaheb/([A-Za-z0-9_-]+)", text)):
    for attempt in range(3):  # retry, so one slow reply does not fail the run
        try:
            urllib.request.urlopen(f"https://github.com/aminshahsaheb/{repo}", timeout=30)
            break
        except Exception as exc:  # any failure to open a linked repository is a finding
            if attempt == 2:
                errors.append(f"repository link fails: {repo} ({exc})")
            else:
                time.sleep(10)
# one source of truth: the status in design/projects.py must match the README text
source = ast.parse((ROOT / "scripts/design/projects.py").read_text(encoding="utf-8"))
projects = next(n.value for n in source.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PROJECTS")
for row in projects.elts:
    slug, status = row.elts[0].value, row.elts[-1].value
    link = re.escape(f"https://github.com/aminshahsaheb/{slug}")
    table = re.search(rf"^\| \[[^\]]+\]\({link}\) \|[^|]*\| ([^|]+?) \|$", text, re.M)
    if table and table.group(1) != status:
        errors.append(f"{slug}: table says '{table.group(1)}', card says '{status}'")
    for said in re.findall(rf'(?:card|wide)-{re.escape(slug)}\.svg" width="[^"]*" alt="[^"]*Status: ([^."]+)\.', text):
        if said != status:
            errors.append(f"{slug}: image description says '{said}', card says '{status}'")
# each animated image needs a motion-free copy, each phone layout needs to be wired in
for block in re.findall(r"<picture>.*?</picture>", text):
    image = re.search(r'<img src="(assets/[^"]+)\.svg"', block)
    if not image:
        continue
    wide = (ROOT / f"{image.group(1)}.svg").read_text(encoding="utf-8")
    sources = re.findall(r'<source media="([^"]+)" srcset="([^"]+)">', block)
    if "<animate" in wide and not any("reduced-motion" in m and "max-width" not in m for m, _ in sources):
        errors.append(f"no reduced-motion source: {image.group(1)}")
    for media, ref in sources:
        if "reduced-motion" in media and "<animate" in (ROOT / ref).read_text(encoding="utf-8"):
            errors.append(f"reduced-motion source still moves: {ref}")
    if (ROOT / f"{image.group(1)}-m.svg").is_file() and not any("max-width" in m for m, _ in sources):
        errors.append(f"phone layout not wired: {image.group(1)}")
print("\n".join(errors) or f"ok: {len(found)} addresses, images, repository links, project statuses and image sources verified")
sys.exit(1 if errors else 0)
