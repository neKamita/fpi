#!/usr/bin/env python3
"""Pack theme/ into an installable .vsix (a zip with a manifest), no vsce needed.

Install with:  code --install-extension orzu-icons-<version>.vsix   (or cursor --install-extension ...)
"""
import json
import os
import zipfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(ROOT, "theme")

PUBLISHER = os.environ.get("ORZU_PUBLISHER", "nekamita")  # Open VSX namespace is lowercase  # published as FPI; the local manual install keeps "local.orzu-icons"
DESCRIPTION = "Flat, bold file and folder icons with light-theme variants"

pkg = json.load(open(os.path.join(THEME, "package.json")))
pkg.update({
    "name": "fpi", "displayName": "FPI - *uck Paid Icons",
    "contributes": {"iconThemes": [{"id": "fpi", "label": "FPI", "path": "./orzu-icons.json"}]},
    "publisher": PUBLISHER, "description": DESCRIPTION, "categories": ["Themes"],
    "keywords": ["icons", "icon theme", "file icons", "folder icons"], "license": "MIT",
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
    <Tags>icons,icon-theme,theme</Tags>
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
    for base, _, files in os.walk(THEME):
        for f in sorted(files):
            full = os.path.join(base, f)
            rel = os.path.relpath(full, THEME)
            if rel == "package.json":
                continue
            z.write(full, "extension/" + rel)
            n += 1
print(f"{out}: {n} files, {os.path.getsize(out) // 1024} KiB")
