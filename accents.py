#!/usr/bin/env python3
"""Accent icon themes: every folder body recoloured to a colour theme's accent, badges unchanged.

Used by package.py: it reads the built theme/ and yields extra files for the .vsix, so the repository
keeps one icon set and the accent copies exist only inside the package.
"""
import colorsys
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(ROOT, "theme")

# Folder bodies are drawn with these paths (folder.py and the hand-drawn own folders share them).
BODY = re.compile(r'<path d="(M3\.6 1h2\.2|M3\.6 5h8\.8|M4\.5 6\.2h9\.4)([^"]*)"([^>]*?)(/?)>')
FILL = re.compile(r'fill="#[0-9a-fA-F]{6}"')
STROKE = re.compile(r'stroke="#[0-9a-fA-F]{6}"')
LIGHT_K, LIGHT_B = 0.55, 0.14  # light-background rule from the base build: L' = 0.14 + 0.55 L


def tones(accent: str, light: bool) -> dict:
    """Back, front and edge colours for one accent; folder lightness follows the accent's own lightness."""
    r, g, b = (int(accent[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, lum, s = colorsys.rgb_to_hls(r, g, b)
    sat = min(max(s * 0.6, 0.25), 0.6)  # calmer than the accent itself, so badges stay the loudest part
    front = min(max(lum - 0.12, 0.45), 0.66)  # pastel accents give light folders, deep accents darker ones
    steps = {"back": front - 0.11, "front": front, "edge": front + 0.09}

    def col(lv: float) -> str:
        if light:
            lv = LIGHT_B + LIGHT_K * lv
        return "#" + "".join(f"{round(c * 255):02x}" for c in colorsys.hls_to_rgb(h, lv, sat))

    return {"M3.6 1h2.2": col(steps["back"]), "front": col(steps["front"]), "edge": col(steps["edge"])}


def recolor(svg: str, t: dict) -> str:
    def body(m: re.Match) -> str:
        head, rest, attrs, close = m.groups()
        if head == "M3.6 1h2.2":
            attrs = FILL.sub(f'fill="{t[head]}"', attrs)
        else:
            attrs = FILL.sub(f'fill="{t["front"]}"', attrs)
            attrs = STROKE.sub(f'stroke="{t["edge"]}"', attrs)
        return f'<path d="{head}{rest}"{attrs}{close}>'

    return BODY.sub(body, svg)


def is_folder(path: str) -> bool:
    return "folder" in os.path.basename(path)


def build(key: str, label: str, accent: str, light: bool):
    """Yield (zip path inside extension/, bytes) for one accent icon theme.

    The JSON sits in accents/, so base icons are referenced as ../icons/ and recoloured folders as ./<key>/.
    For a light colour theme the light-background folder copies are recoloured and used in both sections.
    """
    base = json.load(open(os.path.join(THEME, "orzu-icons.json")))
    t = tones(accent, light)
    defs, done = {}, {}
    for did, d in base["iconDefinitions"].items():
        rel = d["iconPath"][2:]  # "./icons/x.svg" -> "icons/x.svg"
        name = os.path.basename(rel)
        if not is_folder(name):
            defs[did] = {"iconPath": "../" + rel}
            continue
        lightbg = "_lightbg" in name
        src = name
        if light and not lightbg:  # light colour theme: start from the light-background copy when there is one
            alt = name[:-4] + "_lightbg.svg"
            if os.path.exists(os.path.join(THEME, "icons", alt)):
                src = alt
        if lightbg and not light:  # dark accent theme keeps the original light-background folders
            defs[did] = {"iconPath": "../" + rel}
            continue
        if src not in done:
            svg = open(os.path.join(THEME, "icons", src)).read()
            done[src] = recolor(svg, t)
            yield f"accents/{key}/{src}", done[src].encode()
        defs[did] = {"iconPath": f"./{key}/{src}"}
    theme = dict(base, iconDefinitions=defs)
    yield f"accents/{key}.json", json.dumps(theme, separators=(",", ":")).encode()


def contributes(styles: dict) -> list:
    return [{"id": f"fpi-{k}", "label": f"FPI {p['name']}", "path": f"./accents/{k}.json"}
            for k, p in styles.items()]
