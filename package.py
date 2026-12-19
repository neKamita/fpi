#!/usr/bin/env python3
"""Pack theme/ into an installable .vsix (a zip with a manifest), no vsce needed.

Install with:  code --install-extension orzu-icons-<version>.vsix   (or cursor --install-extension ...)
"""
import json
import os
import zipfile

import accents
from color_theme import STYLES, contributes as color_themes
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(ROOT, "theme")

PUBLISHER = os.environ.get("ORZU_PUBLISHER", "nekamita")  # Open VSX namespace is lowercase  # published as FPI; the local manual install keeps "local.orzu-icons"
DESCRIPTION = "Flat, bold file and folder icons with light-theme variants, plus 20 Material-style colour themes; folders and fonts follow the active theme"

pkg = json.load(open(os.path.join(THEME, "package.json")))
pkg.update({
    "name": "fpi", "displayName": "FPI - *uck Paid Icons",
    "main": "./extension.js",
    "activationEvents": ["onStartupFinished", "onCommand:fpi.selectTheme"],
    "contributes": {
        "iconThemes": [{"id": "fpi", "label": "FPI", "path": "./orzu-icons.json"}] + accents.contributes(STYLES),
        "themes": color_themes(),
        "commands": [{"command": "fpi.selectTheme", "title": "Select Color Theme", "category": "FPI"}],
        "configuration": {"title": "FPI", "properties": {
            "fpi.folderColors": {
                "type": "string", "enum": ["theme", "default", "off"], "default": "theme",
                "enumDescriptions": [
                    "Folders take the accent colour of the active FPI colour theme; with any other colour theme they keep the default FPI colours.",
                    "Always the default FPI folder colours: icons only, whatever the colour theme.",
                    "FPI never changes the icon theme; pick one yourself in Preferences: File Icon Theme.",
                ],
                "description": "How FPI folder icons follow the colour theme. Applies only while an FPI icon theme is selected.",
            },
            "fpi.fonts": {
                "type": "object", "default": {},
                "additionalProperties": {"anyOf": [
                    {"type": "string"},
                    {"type": "object", "properties": {"editor": {"type": "string"}, "terminal": {"type": "string"}}},
                ]},
                "markdownDescription": "Font per FPI colour theme, applied to the editor and the terminal while that theme is active; your own fonts come back when you switch to a theme without an entry. Keys are theme names; a High Contrast theme falls back to its base entry. The font must be installed. Example: `{\"FPI Teal\": \"JetBrains Mono\", \"FPI Clay\": {\"editor\": \"Space Grotesk\", \"terminal\": \"JetBrains Mono\"}}`",
            },
        }},
    },
    "publisher": PUBLISHER, "description": DESCRIPTION, "categories": ["Themes"],
    "keywords": ["icons", "icon theme", "file icons", "folder icons", "color theme", "material", "dark theme"], "license": "MIT",
    "icon": "images/logo.png",
    "repository": {"type": "git", "url": "https://github.com/neKamita/fpi"},
    "homepage": "https://github.com/neKamita/fpi#readme",
})
name, version, publisher = pkg["name"], pkg["version"], pkg["publisher"]
out = os.path.join(ROOT, f"{name}-{version}.vsix")

manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="{escape(name)}" Version="{escape(version)}" Publisher="{escape(publisher)}"/>
    <DisplayName>{escape(pkg.get("displayName", name))}</DisplayName>
    <Description xml:space="preserve">{escape(DESCRIPTION)}</Description>
    <Tags>icons,icon-theme,theme,color-theme</Tags>
    <Categories>Themes</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="{escape(pkg["engines"]["vscode"])}"/>
      <Property Id="Microsoft.VisualStudio.Services.Links.Source" Value="https://github.com/neKamita/fpi"/>
    </Properties>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.License" Path="extension/LICENSE.txt" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/images/logo.png" Addressable="true"/>
  </Assets>
</PackageManifest>
"""
content_types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json"/>
  <Default Extension=".svg" ContentType="image/svg+xml"/>
  <Default Extension=".txt" ContentType="text/plain"/>
  <Default Extension=".md" ContentType="text/markdown"/>
  <Default Extension=".png" ContentType="image/png"/>
  <Default Extension=".js" ContentType="application/javascript"/>
  <Default Extension=".vsixmanifest" ContentType="text/xml"/>
</Types>
"""

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("extension.vsixmanifest", manifest)
    z.writestr("[Content_Types].xml", content_types)
    z.writestr("extension/package.json", json.dumps(pkg, indent=1))
    z.write(os.path.join(ROOT, "README.md"), "extension/README.md")
    z.write(os.path.join(ROOT, "LICENSE"), "extension/LICENSE.txt")
    z.write(os.path.join(ROOT, "images", "logo.png"), "extension/images/logo.png")
    n = 4
    z.write(os.path.join(ROOT, "extension", "extension.js"), "extension/extension.js")
    n += 1
    for key, p in STYLES.items():
        for rel, data in accents.build(key, p["name"], p["accent"], bool(p.get("light"))):
            z.writestr("extension/" + rel, data)
            n += 1
    colors = os.path.join(ROOT, "color-themes")
    for f in sorted(os.listdir(colors)):
        z.write(os.path.join(colors, f), "extension/color-themes/" + f)
        n += 1
    for base, _, files in os.walk(THEME):
        for f in sorted(files):
            full = os.path.join(base, f)
            rel = os.path.relpath(full, THEME)
            if rel == "package.json":
                continue
            z.write(full, "extension/" + rel)
            n += 1
print(f"{out}: {n} files, {os.path.getsize(out) // 1024} KiB")
