"""Writing SVG files and their motion-free copies."""

import re
import xml.etree.ElementTree as ET

from .tokens import OUT

SVG_NS = "http://www.w3.org/2000/svg"


ET.register_namespace("", SVG_NS)


def still(svg):
    """Motion-free copy for people who ask their system to reduce motion: every
    animated attribute takes its first value and travelling dots are removed."""
    root = ET.fromstring(svg)
    for parent in list(root.iter()):
        for el in list(parent):
            motion = el.find(f"{{{SVG_NS}}}animateMotion")
            if motion is not None and el.tag.endswith("circle") and el.get("cx") is None:
                parent.remove(el)
                continue
            for kid in list(el):
                if kid.tag == f"{{{SVG_NS}}}animate":
                    el.set(kid.get("attributeName"), kid.get("values").split(";")[0])
                elif kid.tag == f"{{{SVG_NS}}}animateMotion":
                    x, y = re.match(r"M([\d.]+)[ ,]([\d.]+)", kid.get("path")).groups()
                    el.set("transform", f"translate({x} {y})")
                elif kid.tag != f"{{{SVG_NS}}}animateTransform":
                    continue
                el.remove(kid)
    return ET.tostring(root, encoding="unicode")


def save(theme, name, w, h, label, body, d):
    (OUT / theme).mkdir(parents=True, exist_ok=True)
    svg = (
        f'<svg xmlns="{SVG_NS}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
        f"<defs>{''.join(d.values())}</defs>{body}</svg>"
    )
    (OUT / theme / f"{name}.svg").write_text(svg, encoding="utf-8")
    copy = OUT / theme / f"{name}-still.svg"
    if "<animate" in svg:
        copy.write_text(still(svg), encoding="utf-8")
