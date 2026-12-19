#!/usr/bin/env python3
"""README images for the published theme: file grid, folders, light variants, an explorer mock.

Renders from theme/ (run build.py first) into images/. Needs rsvg-convert and ImageMagick.
"""
import json
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(ROOT, "theme")
OUT = os.path.join(ROOT, "images")
DARK, LIGHT, TEXT_D, TEXT_L = "#16161e", "#f3f3f3", "#c9cbd6", "#3b3d4a"
FONT = subprocess.run(["fc-match", "-f", "%{file}", "sans"], capture_output=True, text=True).stdout

t = json.load(open(os.path.join(THEME, "orzu-icons.json")))
defs = t["iconDefinitions"]


def icon(section, key, light=False):
    sec = (t.get("light", {}) if light else t).get(section, {})
    v = sec.get(key) or t[section].get(key)
    return os.path.join(THEME, defs[v]["iconPath"][2:]) if v else None


FILES = [("fileExtensions", e) for e in (
    "ts", "tsx", "js", "jsx", "json", "md", "mdx", "html", "css", "scss", "vue", "svelte", "astro", "py", "go",
    "rs", "java", "kt", "swift", "dart", "rb", "php", "c", "cpp", "cs", "lua", "sh", "sql", "graphql", "prisma",
    "yaml", "toml", "xml", "svg", "png", "pdf", "zip", "lock", "log", "env")]
FILES += [("fileNames", n) for n in ("package.json", "dockerfile", ".gitignore", "vite.config.ts",
                                     "tsconfig.json", ".prettierrc", ".editorconfig", "jest.config.js")]
FOLDERS = ("src", "components", "lib", "api", "assets", "public", "test", "docs", "config", "scripts", "utils",
           "hooks", "styles", "images", "node_modules", ".git", ".github", ".vscode", "dist", "database",
           "server", "python", "docker", "i18n")


def render(path, size, bg, out):
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-b", bg, path, "-o", out], check=True)


def grid(items, name, light=False, cols=12):
    bg, fg = (LIGHT, TEXT_L) if light else (DARK, TEXT_D)
    with tempfile.TemporaryDirectory() as tmp:
        cells = []
        for i, (sec, key) in enumerate(items):
            p = icon(sec, key, light)
            if not p:
                continue
            ic, cell = f"{tmp}/{i}i.png", f"{tmp}/{i}.png"
            render(p, 48, bg, ic)
            label = ("." + key) if sec == "fileExtensions" else {"dockerfile": "Dockerfile"}.get(key, key)
            subprocess.run(["magick", ic, "-background", bg, "-gravity", "center", "-extent", "104x56",
                            "-gravity", "south", "-fill", fg, "-font", FONT, "-pointsize", "13",
                            "-splice", "0x22", "-annotate", "+0+3", label[:14], cell], check=True)
            cells.append(cell)
        subprocess.run(["magick", "montage", *cells, "-tile", f"{cols}x", "-geometry", "+6+8",
                        "-background", bg, os.path.join(OUT, name)], check=True)


def folders(name):
    with tempfile.TemporaryDirectory() as tmp:
        cells = []
        for i, key in enumerate(FOLDERS):
            pair = []
            for j, sec in enumerate(("folderNames", "folderNamesExpanded")):
                p = icon(sec, key)
                if p:
                    pair.append(f"{tmp}/{i}_{j}.png")
                    render(p, 48, DARK, pair[-1])
            if len(pair) < 2:
                continue
            cell = f"{tmp}/{i}.png"
            subprocess.run(["magick", pair[0], pair[1], "-background", DARK, "-splice", "8x0", "+append",
                            "-gravity", "center", "-extent", "176x56", "-gravity", "south", "-fill", TEXT_D,
                            "-font", FONT, "-pointsize", "12", "-splice", "0x22", "-annotate", "+0+3", key, cell],
                           check=True)
            cells.append(cell)
        subprocess.run(["magick", "montage", *cells, "-tile", "8x", "-geometry", "+8+8", "-background", DARK,
                        os.path.join(OUT, name)], check=True)


TREE = [  # (depth, section, key, label)
    (0, "folderNamesExpanded", "src", "src"),
    (1, "folderNamesExpanded", "components", "components"),
    (2, "fileExtensions", "tsx", "Button.tsx"),
    (2, "fileExtensions", "tsx", "Header.tsx"),
    (1, "folderNames", "hooks", "hooks"),
    (1, "folderNames", "styles", "styles"),
    (1, "fileExtensions", "ts", "main.ts"),
    (1, "fileExtensions", "css", "index.css"),
    (0, "folderNames", "public", "public"),
    (0, "folderNames", "test", "test"),
    (0, "folderNames", ".github", ".github"),
    (0, "fileNames", ".gitignore", ".gitignore"),
    (0, "fileNames", "dockerfile", "Dockerfile"),
    (0, "fileNames", "package.json", "package.json"),
    (0, "fileNames", "tsconfig.json", "tsconfig.json"),
    (0, "fileNames", "vite.config.ts", "vite.config.ts"),
    (0, "fileExtensions", "md", "README.md"),
    (0, "fileExtensions", "env", ".env"),
]


def explorer(name, light=False):
    bg, fg = (LIGHT, TEXT_L) if light else ("#1b1b24", TEXT_D)
    with tempfile.TemporaryDirectory() as tmp:
        rows = []
        for i, (depth, sec, key, label) in enumerate(TREE):
            p = icon(sec, key, light)
            ic, row = f"{tmp}/{i}i.png", f"{tmp}/{i}.png"
            render(p, 32, bg, ic)
            subprocess.run(["magick", "-size", "520x44", f"xc:{bg}", ic, "-geometry", f"+{24 + depth * 32}+6",
                            "-composite", "-fill", fg, "-font", FONT, "-pointsize", "21", "-annotate",
                            f"+{68 + depth * 32}+30", label, row], check=True)
            rows.append(row)
        subprocess.run(["magick", *rows, "-append", "-bordercolor", bg, "-border", "0x14",
                        os.path.join(OUT, name)], check=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    grid(FILES, "files.png")
    grid(FILES, "files-light.png", light=True)
    folders("folders.png")
    explorer("explorer-dark.png")
    explorer("explorer-light.png", light=True)
    subprocess.run(["magick", os.path.join(OUT, "explorer-dark.png"), os.path.join(OUT, "explorer-light.png"),
                    "+append", os.path.join(OUT, "explorer.png")], check=True)
    for f in ("explorer-dark.png", "explorer-light.png"):
        os.remove(os.path.join(OUT, f))
    print("images:", sorted(os.listdir(OUT)))
