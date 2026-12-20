#!/usr/bin/env python3
"""Rebuild the project cards in README.md.

Add, remove or reorder projects in projects.json, then run:  python3 build.py
Uses only the Python standard library.
"""
import json, re
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
CARDS = ROOT / "assets/cards"
USER = "akupheaws"
W = 415
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
THEME = {
    "light": dict(bg="#ffffff", edge="#d1d9e0", link="#0969da", text="#59636e"),
    "dark": dict(bg="#0d1117", edge="#3d444d", link="#4493f8", text="#9198a1"),
}
LANG = {"HCL": "#844fba", "Python": "#3572a5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6",
        "Java": "#b07219", "HTML": "#e34c26", "Shell": "#89e051", "PHP": "#4f5d95", "Go": "#00add8"}
ICON = "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"
NARROW = {c: w for w, cs in {222: "ijl'", 278: " .,:;/ftI!", 333: "r-()", 500: "cksvxyzJ", 722: "wCDHNRU",
                             833: "mM", 667: "ABEKPSVXY", 778: "GOQ", 944: "W"}.items() for c in cs}


def width(s, size):
    return sum(NARROW.get(c, 556) for c in s) * size / 1000 * 1.1


def wrap(parts, size, first, rest):
    lines = [""]
    for part in parts:
        if lines[-1] and width((lines[-1] + part).rstrip(), size) > (first if len(lines) == 1 else rest):
            lines.append("")
        lines[-1] += part
    return [l.strip() for l in lines]


def layout(p):
    name = wrap(re.findall(r"[^-]+-*", p["repo"]), 14.6, W - 56, W - 34)
    pill_below = (40 if len(name) == 1 else 16) + width(name[-1], 14.6) + 58 > W - 14
    text = wrap(re.findall(r"\S+\s*", p["text"]), 12.5, W - 34, W - 34)
    title_rows = len(name) + pill_below
    return name, pill_below, text, 18 + title_rows * 21 + 8 + len(text) * 18 + 34


def card(p, h, mode):
    t = THEME[mode]
    name, pill_below, text, _ = layout(p)
    b = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h+10}" viewBox="0 0 {W} {h+10}" font-family="{FONT}" role="img">'
         f'<title>{escape(p["repo"])}</title>'
         f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="6" fill="{t["bg"]}" stroke="{t["edge"]}"/>'
         f'<path transform="translate(16 17)" d="{ICON}" fill="{t["text"]}"/>']
    for i, s in enumerate(name):
        b.append(f'<text x="{16 if i else 40}" y="{30+i*21}" font-size="14" font-weight="600" fill="{t["link"]}">{escape(s)}')
        b.append("</text>")
    row = len(name) - 1 + pill_below
    x = 16 if pill_below else (40 if len(name) == 1 else 16) + width(name[-1], 14.6) + 8
    y = 16 + row * 21
    b.append(f'<rect x="{x:.1f}" y="{y+.5}" width="48" height="19" rx="9.5" fill="none" stroke="{t["edge"]}"/>'
             f'<text x="{x+24:.1f}" y="{y+14}" font-size="12" font-weight="500" text-anchor="middle" fill="{t["text"]}">Public</text>')
    top = 30 + (row + 1) * 21 + 4
    for i, s in enumerate(text):
        b.append(f'<text x="16" y="{top+i*18}" font-size="12.5" fill="{t["text"]}">{escape(s)}</text>')
    b.append(f'<circle cx="22" cy="{h-20}" r="6" fill="{LANG[p["language"]]}"/>'
             f'<text x="32" y="{h-16}" font-size="12" fill="{t["text"]}">{p["language"]}</text></svg>')
    return "".join(b)


def main():
    projects = json.loads((ROOT / "projects.json").read_text())
    CARDS.mkdir(parents=True, exist_ok=True)
    for old in CARDS.glob("*.svg"):
        old.unlink()
    out = ["## 📌 Featured Projects\n", '<p align="center">']
    for i in range(0, len(projects), 2):
        pair = projects[i:i + 2]
        h = max(layout(p)[3] for p in pair)  # both cards in a row share a height
        for p in pair:
            base = f'assets/cards/{p["repo"].lower().strip("-")}'
            for mode in THEME:
                (ROOT / f"{base}-{mode}.svg").write_text(card(p, h, mode))
            alt = escape(f'{p["repo"]}. {p["text"]}')
            out.append(f'<a href="https://github.com/{USER}/{p["repo"]}"><picture>'
                       f'<source media="(prefers-color-scheme: dark)" srcset="{base}-dark.svg">'
                       f'<img src="{base}-light.svg" width="{W}" alt="{alt}"></picture></a>')
    out.append("</p>\n")
    readme = ROOT / "README.md"
    start, end = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"
    head, rest = readme.read_text().split(start)
    readme.write_text(head + start + "\n" + "\n".join(out) + end + rest.split(end)[1])
    print(f"{len(projects)} projects written")


if __name__ == "__main__":
    main()
