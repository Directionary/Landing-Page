#!/usr/bin/env python3
"""Remove the pre-launch notice from every page and from styles.css.

Run from the repository root:  python3 prelaunch/remove-notice.py
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent.parent
HTML = re.compile(r"[ \t]*<!-- prelaunch:start -->.*?<!-- prelaunch:end -->\n", re.S)
CSS = re.compile(r"\n?/\* prelaunch:start \*/.*?/\* prelaunch:end \*/\n", re.S)

pages = sorted(
    path
    for path in root.rglob("*.html")
    if not any(
        part in {".git", "node_modules"} or part.startswith(".")
        for part in path.relative_to(root).parts
    )
)

for path in [*pages, root / "styles.css"]:
    old = path.read_text(encoding="utf-8")
    new = (CSS if path.suffix == ".css" else HTML).sub("", old)
    if new != old:
        path.write_text(new, encoding="utf-8")
        print("removed notice:", path.relative_to(root))
