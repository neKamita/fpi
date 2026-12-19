#!/usr/bin/env python3
"""README images for the colour themes: an editor mock per theme with its accent folders.

Writes images/themes.png (the ten styles) and images/themes-hc.png (their high-contrast versions).
Renders from theme/ and color-themes/ (run build.py and color_theme.py first). Needs rsvg-convert and ImageMagick.
"""
import json
import os
import shutil
import subprocess
import tempfile
from xml.sax.saxutils import escape

import accents
from color_theme import STYLES, build, high_contrast, label

ROOT = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(ROOT, "theme")
OUT = os.path.join(ROOT, "images")
W, H, SIDE, ROW = 640, 360, 200, 24
CH = 7.8  # width of one 13 px monospace character
MONO = "JetBrainsMono Nerd Font, JetBrains Mono, DejaVu Sans Mono, monospace"
SANS = "Inter, DejaVu Sans, sans-serif"

icons = json.load(open(os.path.join(THEME, "orzu-icons.json")))
defs = icons["iconDefinitions"]

# (depth, kind, name, open)
TREE = [
    (0, "folder", "src", True), (1, "folder", "components", False), (1, "file", "app.tsx", False),
    (1, "file", "theme.ts", False), (1, "file", "styles.css", False), (0, "folder", "test", False),
    (0, "folder", ".github", False), (0, "file", "package.json", False), (0, "file", "README.md", False),
    (0, "file", "Dockerfile", False), (0, "file", ".gitignore", False),
]
CODE = [  # (scope, text) runs per line
    [("keyword", "import "), ("punctuation", "{ "), ("variable", "useState"), ("punctuation", " } "),
     ("keyword", "from "), ("string", "'react'")],
    [],
    [("comment", "// folders take the theme's accent")],
    [("keyword", "export function "), ("entity.name.function", "Explorer"), ("punctuation", "("),
     ("variable.parameter", "props"), ("punctuation", ": "), ("entity.name.type", "Props"), ("punctuation", ") {")],
    [("plain", "  "), ("keyword", "const "), ("punctuation", "["), ("variable", "open"), ("punctuation", ", "),
     ("variable", "setOpen"), ("punctuation", "] "), ("keyword.operator", "= "), ("entity.name.function", "useState"),
     ("punctuation", "("), ("constant.language", "true"), ("punctuation", ")")],
    [("plain", "  "), ("keyword", "return "), ("punctuation", "<"), ("entity.name.tag", "Tree "),
     ("entity.other.attribute-name", "depth"), ("keyword.operator", "="), ("punctuation", "{"),
     ("constant.numeric", "2"), ("punctuation", "} />")],
    [("punctuation", "}")],
]


def icon_path(kind, name, opened, light):
    """Base icon file for a tree entry (light-background copy when light)."""
    sec = icons.get("light", {}) if light else icons
    if kind == "folder":
        key = "folderNamesExpanded" if opened else "folderNames"
        did = sec.get(key, {}).get(name) or icons[key].get(name)
        did = did or (sec.get("folderExpanded" if opened else "folder") or icons["folderExpanded" if opened else "folder"])
    else:
        low = name.lower()
        did = sec.get("fileNames", {}).get(low) or icons["fileNames"].get(low)
        ext = low.rsplit(".", 1)[-1]
        did = did or sec.get("fileExtensions", {}).get(ext) or icons["fileExtensions"].get(ext) or icons["file"]
    return os.path.join(THEME, defs[did]["iconPath"][2:])


def accent_icon(path, accent, light, tmp):
    """Recolour a folder icon to the accent, the same way the packaged accent icon themes do."""
    out = os.path.join(tmp, f"{accent[1:]}_{int(light)}_{os.path.basename(path)}")
    if not os.path.exists(out):
        with open(out, "w") as f:
            f.write(accents.recolor(open(path).read(), accents.tones(accent, light)))
    return out


def local(path, tmp):
    """rsvg-convert only loads images next to the SVG it renders: copy the icon into the temp folder."""
    out = os.path.join(tmp, os.path.basename(path))
    if not os.path.exists(out):
        shutil.copyfile(path, out)
    return out


def scopes(theme):
    found = {}
    for rule in theme["tokenColors"]:
        for sc in rule["scope"]:
            found.setdefault(sc, rule["settings"].get("foreground"))
    return found


def mock(p, tmp):
    t = build(p)
    c, tok, light = t["colors"], scopes(t), bool(p.get("light"))
    side_fg, muted = c["sideBar.foreground"], c["tab.inactiveForeground"]
    parts = [
        f'<rect width="{W}" height="{H}" fill="{c["editor.background"]}"/>',
        f'<rect width="{SIDE}" height="{H}" fill="{c["sideBar.background"]}"/>',
        f'<rect x="{SIDE}" width="1" height="{H}" fill="{c["sideBar.border"]}"/>',
        f'<text x="14" y="24" font-family="{SANS}" font-size="11" font-weight="700" letter-spacing="1" '
        f'fill="{c["sideBarTitle.foreground"]}">EXPLORER</text>',
    ]
    y = 38
    for depth, kind, name, opened in TREE:
        path = icon_path(kind, name, opened, light)
        path = accent_icon(path, p["accent"], light, tmp) if kind == "folder" else local(path, tmp)
        x = 14 + depth * 14
        if name == "app.tsx":
            parts.append(f'<rect x="1" y="{y}" width="{SIDE - 2}" height="{ROW}" fill="{c["list.activeSelectionBackground"]}"/>')
        fg = c["list.activeSelectionForeground"] if name == "app.tsx" else side_fg
        parts.append(f'<image href="{path}" x="{x}" y="{y + 4}" width="16" height="16"/>')
        parts.append(f'<text x="{x + 24}" y="{y + 17}" font-family="{SANS}" font-size="13" fill="{fg}">{escape(name)}</text>')
        y += ROW
    # tabs
    parts.append(f'<rect x="{SIDE + 1}" width="{W - SIDE}" height="34" fill="{c["editorGroupHeader.tabsBackground"]}"/>')
    tsx = local(icon_path("file", "app.tsx", False, light), tmp)
    parts.append(f'<rect x="{SIDE + 1}" width="120" height="34" fill="{c["tab.activeBackground"]}"/>')
    parts.append(f'<rect x="{SIDE + 1}" y="32" width="120" height="2" fill="{c["tab.activeBorder"]}"/>')
    parts.append(f'<image href="{tsx}" x="{SIDE + 12}" y="9" width="16" height="16"/>')
    parts.append(f'<text x="{SIDE + 34}" y="22" font-family="{SANS}" font-size="13" fill="{c["tab.activeForeground"]}">app.tsx</text>')
    parts.append(f'<text x="{SIDE + 140}" y="22" font-family="{SANS}" font-size="13" fill="{muted}">theme.ts</text>')
    # code
    sel_line = 4
    for i, runs in enumerate(CODE):
        ly = 62 + i * 22
        if i == sel_line:
            parts.append(f'<rect x="{SIDE + 44 + 2 * CH}" y="{ly - 15}" width="{37 * CH}" height="20" fill="{c["editor.selectionBackground"]}"/>')
        parts.append(f'<text x="{SIDE + 30}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="12" '
                     f'fill="{c["editorLineNumber.foreground"]}">{i + 1}</text>')
        spans = "".join(f'<tspan fill="{tok.get(sc, c["editor.foreground"])}">{escape(txt)}</tspan>' for sc, txt in runs)
        parts.append(f'<text x="{SIDE + 44}" y="{ly}" font-family="{MONO}" font-size="13" xml:space="preserve">{spans}</text>')
    # terminal panel with an agent prompt
    ty = 236
    parts.append(f'<rect x="{SIDE + 1}" y="{ty}" width="{W - SIDE}" height="{H - ty - 22}" fill="{c["panel.background"]}"/>')
    parts.append(f'<rect x="{SIDE + 1}" y="{ty}" width="{W - SIDE}" height="1" fill="{c["panel.border"]}"/>')
    parts.append(f'<text x="{SIDE + 14}" y="{ty + 22}" font-family="{SANS}" font-size="11" font-weight="700" '
                 f'fill="{c["panelTitle.activeForeground"]}">TERMINAL</text>')
    parts.append(f'<rect x="{SIDE + 14}" y="{ty + 28}" width="62" height="2" fill="{c["panelTitle.activeBorder"]}"/>')
    parts.append(f'<rect x="{SIDE + 14 + 8 * CH}" y="{ty + 46}" width="{25 * CH}" height="19" fill="{c["terminal.selectionBackground"]}"/>')
    parts.append(f'<text x="{SIDE + 14}" y="{ty + 60}" font-family="{MONO}" font-size="13" xml:space="preserve">'
                 f'<tspan fill="{c["terminal.ansiGreen"]}">~/app</tspan><tspan fill="{c["terminal.foreground"]}"> $ claude '
                 f'"rename the theme"</tspan></text>')
    parts.append(f'<text x="{SIDE + 14}" y="{ty + 84}" font-family="{MONO}" font-size="13" xml:space="preserve">'
                 f'<tspan fill="{c["terminal.ansiCyan"]}">●</tspan><tspan fill="{c["terminal.foreground"]}"> Done: 3 files changed</tspan></text>')
    # status bar
    parts.append(f'<rect y="{H - 22}" width="{W}" height="22" fill="{c["statusBar.background"]}"/>')
    parts.append(f'<rect y="{H - 22}" width="{W}" height="1" fill="{c["statusBar.border"]}"/>')
    parts.append(f'<rect x="0" y="{H - 22}" width="{len(label(p)) * 7 + 24}" height="22" fill="{c["button.background"]}"/>')
    parts.append(f'<text x="12" y="{H - 7}" font-family="{SANS}" font-size="12" font-weight="600" '
                 f'fill="{c["button.foreground"]}">{escape(label(p))}</text>')
    parts.append(f'<text x="{W - 12}" y="{H - 7}" text-anchor="end" font-family="{SANS}" font-size="12" '
                 f'fill="{c["statusBar.foreground"]}">TypeScript React   UTF-8</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{"".join(parts)}</svg>'


def sheet(palettes, name, tmp):
    tiles = []
    for i, p in enumerate(palettes):
        svg, png = os.path.join(tmp, f"{name}{i}.svg"), os.path.join(tmp, f"{name}{i}.png")
        with open(svg, "w") as f:
            f.write(mock(p, tmp))
        subprocess.run(["rsvg-convert", "-z", "1.5", svg, "-o", png], check=True)
        tiles.append(png)
    subprocess.run(["magick", "montage", *tiles, "-tile", "2x", "-geometry", "+10+10", "-background", "#0d0d12",
                    "-strip", "-define", "png:compression-level=9", os.path.join(OUT, name)], check=True)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        sheet(list(STYLES.values()), "themes.png", tmp)
        sheet([high_contrast(p) for p in STYLES.values()], "themes-hc.png", tmp)
    for n in ("themes.png", "themes-hc.png"):
        print(n, os.path.getsize(os.path.join(OUT, n)) // 1024, "KiB")


if __name__ == "__main__":
    main()
