#!/usr/bin/env python3
"""Build the Orzu Icons theme from MIT-licensed sources (material-icon-theme, vscode-icons).

Rule: material-icon-theme supplies the file/folder mapping and base icons; where
vscode-icons has a more detailed icon with the same name, that one wins; extra
vscode-icons file types fill extensions material does not know.
"""
import json
import os
import shutil
from multiprocessing import get_context

from flat import flat
from folder import folder

# Which file icons sit on a rounded plate. Only a small group does (decision list derived
# from flow's own choices: names only); everything else is a bare, larger glyph.
BOLD = float(os.environ.get("ORZU_BOLD", "0.9"))  # glyph outline, in 1/32 of the icon width

PLATE_NAMES = {
    "javascript", "js", "js_official", "typescript", "ts", "ts_official",
    "mdx", "yaml", "yml", "toml", "npm", "image", "images", "faq", "hex", "liquid", "ocaml",
    "reason", "rescript", "lean", "vala", "fortran", "autohotkey",
}
# Brand hue (degrees, from the theme palette in flat.HUES) for languages whose source is grey or drifts
# to a wrong hue. Two-colour logos (python, julia, clojure) are left out on purpose: they keep both colours.
BLUE, YELLOW, GREEN, VIOLET, ROSE, ORANGE, TEAL, FUCHSIA, SKY = 217, 45, 142, 258, 349, 25, 173, 292, 199
BRAND = {
    "typescript": BLUE, "ts": BLUE, "typescript_official": BLUE, "javascript": YELLOW, "js": YELLOW,
    "rust": ORANGE, "elixir": VIOLET, "ruby": ROSE, "scala": ROSE, "haskell": VIOLET, "php": BLUE,
    "go": SKY, "go_gopher": SKY, "kotlin": VIOLET, "swift": ORANGE, "dart": SKY, "lua": BLUE,
    "erlang": ROSE, "r": BLUE, "zig": YELLOW, "nim": YELLOW, "ocaml": ORANGE, "fsharp": SKY,
    "vue": GREEN, "svelte": ORANGE, "astro": VIOLET, "c": BLUE, "cpp": BLUE, "csharp": VIOLET,
    "html": ORANGE, "css": BLUE, "sass": FUCHSIA, "scss": FUCHSIA, "less": BLUE, "java": ORANGE,
    "perl": SKY, "dlang": ROSE, "crystal": TEAL, "gleam": FUCHSIA, "v": SKY, "elm": SKY,
}

# Busy vscode-icons logos (paper sheets, many small parts) that turn to mush at 16 px; material's are simpler.
PREFER_MATERIAL = {"pdf", "zip"}  # docker/svg: material versions are shapeless blobs, keep vscode-icons

HEX_PLATE_NAMES = {"c", "cpp", "csharp", "cs", "c_sharp", "cplusplus"}


def stem(filename):
    name = filename[:-4].lower()
    for prefix in ("v_file_type_", "m_", "v_", "o_"):
        if name.startswith(prefix):
            name = name[len(prefix):]
            break
    return name.replace("-", "_")


ROOT = os.path.dirname(os.path.abspath(__file__))
MAT = os.path.join(ROOT, "vendor/vsix/material-icon-theme/extension")
VSI = os.path.join(ROOT, "vendor/vsix/vscode-icons/extension/icons")
FINAL = os.environ.get("ORZU_OUT") or os.path.join(ROOT, "theme")
# build into a side folder and swap at the end, so an interrupted build never leaves a half-styled theme
OUT = FINAL + ".building"
OWN = os.path.join(ROOT, "own")  # hand-drawn icons: own/<name>.svg
MAX_EXT_LEN = 6

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, "icons"))

mat = json.load(open(os.path.join(MAT, "dist/material-icons.json")))
vsi = {f[:-4] for f in os.listdir(VSI) if f.endswith(".svg")}
used = {}  # icon definition id -> svg file name inside theme/icons


def put(src, name):
    shutil.copyfile(src, os.path.join(OUT, "icons", name))
    return "./icons/" + name


defs = {}
for key, d in mat["iconDefinitions"].items():
    base = os.path.basename(d["iconPath"])[:-4]
    pair = "file_type_" + base
    if base.startswith("folder-"):
        suffix = base[7:].removesuffix("-open").replace("-", "_")
        pair = "folder_type_" + suffix + ("_opened" if base.endswith("-open") else "")
    if pair in vsi and not base.startswith("folder") and base not in PREFER_MATERIAL:
        defs[key] = {"iconPath": put(os.path.join(VSI, pair + ".svg"), "v_" + pair + ".svg")}
    else:
        src = os.path.join(MAT, "icons", base + ".svg")
        own_folder = os.path.join(ROOT, "own_folders", base.removesuffix("-open") + ".svg")
        if base.startswith("folder-") and os.path.exists(own_folder):  # hand-made badge source (open and closed)
            src = own_folder
        if os.path.exists(src):
            defs[key] = {"iconPath": put(src, "m_" + base + ".svg")}

theme = {k: mat[k] for k in (
    "folderNames", "folderNamesExpanded", "fileExtensions", "fileNames",
    "languageIds", "file", "folder", "folderExpanded", "rootFolder",
    "rootFolderExpanded", "hidesExplorerArrows") if k in mat}

# extra file types from vscode-icons that material does not map
extra = 0
for name in sorted(vsi):
    if not name.startswith("file_type_"):
        continue
    ext = name[10:]
    if ext in theme["fileExtensions"] or "_" in ext or len(ext) > MAX_EXT_LEN:
        continue
    defs["x_" + ext] = {"iconPath": put(os.path.join(VSI, name + ".svg"), "v_" + name + ".svg")}
    theme["fileExtensions"][ext] = "x_" + ext
    extra += 1

# hand-drawn icons override anything with the same extension or name
own_n = 0
if os.path.isdir(OWN):
    for f in sorted(os.listdir(OWN)):
        if not f.endswith(".svg"):
            continue
        key = "own_" + f[:-4]
        defs[key] = {"iconPath": put(os.path.join(OWN, f), "o_" + f)}
        theme["fileExtensions"][f[:-4]] = key
        if f[:-4] in defs:  # same id as a material icon: replace it everywhere (file names, languages too)
            defs[f[:-4]] = defs[key]
        own_n += 1

# hand-drawn final folders (own_folders.py): copied as-is ("o_" prefix skips the restyle)
OWN_FOLDERS = os.path.join(ROOT, "own_folders_final")
if os.path.isdir(OWN_FOLDERS):
    for f in sorted(os.listdir(OWN_FOLDERS)):
        if f.endswith(".svg") and f[:-4] in defs:
            defs[f[:-4]] = {"iconPath": put(os.path.join(OWN_FOLDERS, f), "o_" + f)}

# material maps .pl to prolog; VS Code (and flow) treat .pl as perl
if "perl" in defs:
    theme["fileExtensions"]["pl"] = "perl"
if "diff" in defs:  # a .patch is a diff, not a git logo (flow agrees)
    theme["fileExtensions"]["patch"] = "diff"

# own_env_fix: the hand-drawn lock replaces the sliders icon on every env-style file
if "own_env" in defs:
    for section in ("fileExtensions", "fileNames"):
        for k, v in list(theme[section].items()):
            if v == "tune":
                theme[section][k] = "own_env"

theme["iconDefinitions"] = defs
# drop mappings that point at missing definitions
for section in ("folderNames", "folderNamesExpanded", "fileExtensions", "fileNames", "languageIds"):
    theme[section] = {k: v for k, v in theme[section].items() if v in defs}
for single in ("file", "folder", "folderExpanded", "rootFolder", "rootFolderExpanded"):
    if theme.get(single) not in defs:
        theme.pop(single, None)

json.dump(theme, open(os.path.join(OUT, "orzu-icons.json"), "w"), indent=1)
json.dump({
    "name": "orzu-icons", "displayName": "Orzu Icons", "version": "0.1.0",
    "publisher": "local", "engines": {"vscode": "^1.80.0"},
    "license": "MIT",
    "contributes": {"iconThemes": [{"id": "orzu-icons", "label": "Orzu Icons",
                                    "path": "./orzu-icons.json"}]},
}, open(os.path.join(OUT, "package.json"), "w"), indent=1)
for lic, d in (("material-icon-theme", MAT), ("vscode-icons", os.path.dirname(VSI))):
    shutil.copyfile(os.path.join(d, "LICENSE.txt"), os.path.join(OUT, "LICENSE-" + lic + ".txt"))

# restyle every icon: flat two-tone, bold glyph; files get a rounded plate, folders do not
def restyle(f):
    p = os.path.join(OUT, "icons", f)
    if f.startswith("o_"):  # hand-drawn icons are already in the final style
        return None
    try:
        text = open(p, encoding="utf-8").read()
        if "folder" in f:
            styled = folder(text, opened=f.endswith("-open.svg"), bold=BOLD)
        else:
            name = stem(f)
            styled = flat(text, plate=name in PLATE_NAMES or name in HEX_PLATE_NAMES, bold=BOLD,
                          plate_shape="hex" if name in HEX_PLATE_NAMES else "rect", brand=BRAND.get(name))
    except Exception as e:  # keep the original icon if it cannot be parsed
        return (f, str(e)[:60])
    open(p, "w", encoding="utf-8").write(styled)
    return None


with get_context("fork").Pool() as pool:  # fork: workers reuse the loaded state, no re-run of this script
    failed = [r for r in pool.imap_unordered(restyle, os.listdir(os.path.join(OUT, "icons")), chunksize=8) if r]
print("restyle failed:", len(failed), failed[:5])
bad_folders = [f for f, _ in failed if "folder" in f]
if bad_folders:
    raise SystemExit(f"folder restyle failed for {len(bad_folders)} icons, theme left unchanged: {bad_folders[:5]}")


# light editor themes: a translucent plate lets the light background wash out the light letters, so every
# plate icon gets a "_light" copy with a solid, darker plate; the theme's "light" section points at those
def light_copy(text):
    import colorsys as cs
    import xml.etree.ElementTree as ET2
    ET2.register_namespace("", "http://www.w3.org/2000/svg")
    root = ET2.fromstring(text)
    hit = False
    for el in root.iter():
        if el.get("fill-opacity") in ("0.4", ".4") or el.get("opacity") == "0.4":
            fill = el.get("fill", "")
            if fill.startswith("#") and len(fill) == 7:
                r, g, b = (int(fill[i:i + 2], 16) / 255 for i in (1, 3, 5))
                h, l, s = cs.rgb_to_hls(r, g, b)
                el.set("fill", "#%02x%02x%02x" % tuple(round(c * 255) for c in cs.hls_to_rgb(h, 0.30, min(s, 0.7))))
            for a in ("fill-opacity", "opacity", "stroke", "stroke-opacity"):
                el.attrib.pop(a, None)
            hit = True
    return ET2.tostring(root, encoding="unicode") if hit else None


light_defs = {}
for key, dv in list(defs.items()):
    name = dv["iconPath"][len("./icons/"):]
    if "folder" in name or name.endswith("_light.svg"):
        continue
    p = os.path.join(OUT, "icons", name)
    lt = light_copy(open(p, encoding="utf-8").read()) if os.path.exists(p) else None
    if lt:
        lname = name[:-4] + "_lightbg.svg"
        with open(os.path.join(OUT, "icons", lname), "w", encoding="utf-8") as fh:
            fh.write(lt)
        light_defs[key] = key + "_lightbg"
        defs[key + "_lightbg"] = {"iconPath": "./icons/" + lname}
if light_defs:
    light = theme.setdefault("light", {})
    for section in ("fileExtensions", "fileNames", "languageIds"):
        sec = light.setdefault(section, {})
        for k, v in theme[section].items():
            if v in light_defs and k not in sec:
                sec[k] = light_defs[v]
    if theme.get("file") in light_defs:
        light["file"] = light_defs[theme["file"]]
    theme["iconDefinitions"] = defs
    json.dump(theme, open(os.path.join(OUT, "orzu-icons.json"), "w"), indent=1)
print("light plate copies:", len(light_defs))

svgs = os.listdir(os.path.join(OUT, "icons"))
print(f"definitions={len(defs)} svg_files={len(svgs)} extra_vsicons_ext={extra} own={own_n}")
print({s: len(theme[s]) for s in ("fileExtensions", "fileNames", "folderNames", "languageIds")})
shutil.rmtree(FINAL, ignore_errors=True)
os.replace(OUT, FINAL)
