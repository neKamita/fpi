<p align="center"><img src="https://raw.githubusercontent.com/neKamita/fpi/main/images/logo.png" width="128" alt="Freeloader logo"></p>

<h1 align="center">Freeloader - Icons & Themes</h1>

<p align="center">Free file and folder icons and 20 colour themes for VS Code and compatible editors
(VSCodium, Cursor, Windsurf). Folders take the colour of your theme. Formerly <b>FPI</b>.</p>

![Explorer in dark and light themes](https://raw.githubusercontent.com/neKamita/fpi/main/images/explorer.png)

## Features

- One hue per icon in three tones, bold rounded shapes, readable at 16 px.
- Folders: a coloured folder with a large badge and a cut-out gap around it; open folders tilt their front panel.
- Separate variants for light editor themes, so details stay visible on a white background.
- About 1,800 file extensions, 2,100 file names and 4,700 folder names.

## Files

![File icons](https://raw.githubusercontent.com/neKamita/fpi/main/images/files.png)

## Folders

Closed and open:

![Folder icons](https://raw.githubusercontent.com/neKamita/fpi/main/images/folders.png)

## Light themes

![File icons on a light theme](https://raw.githubusercontent.com/neKamita/fpi/main/images/files-light.png)

## Colour themes

Twenty colour themes ship with the icons: **Teal**, **Palenight**, **Darker**, **Ocean**, **Forest**,
**Carbon**, **Slate**, **Clay**, **Midnight** and the light **Dune**, each also in a **High Contrast**
version. Every theme has its own accent colour, used for tabs, badges and text selection
(the editor, the terminal and agent panels such as Claude Code).

![The ten colour themes with their accent folders](https://raw.githubusercontent.com/neKamita/fpi/main/images/themes.png)

High Contrast versions:

![The high-contrast colour themes](https://raw.githubusercontent.com/neKamita/fpi/main/images/themes-hc.png)

**Folders follow the theme.** With an FPI icon theme selected, picking an FPI colour theme switches the
icons to a set whose folders are painted in that theme's accent. With any other colour theme
the folders keep the default FPI colours. For the default colours everywhere (icons only), set
`"fpi.folderColors": "default"`; `"off"` stops FPI from changing the icon theme at all. To see the folders change while you browse the list,
use **FPI: Select Color Theme** from the command palette: the built-in theme picker only tells extensions
which theme you chose once you press Enter. The accent icon sets can also be picked by hand
(**Preferences: File Icon Theme**, e.g. **FPI Clay**).

**A font per theme.** Map theme names to fonts in `settings.json`; the font is applied to the editor and
the terminal while that theme is active, and your own fonts come back when you switch to a theme
without an entry. A High Contrast theme uses its base theme's entry. The fonts must be installed.

```json
"fpi.fonts": {
  "FPI Teal": "JetBrains Mono",
  "FPI Clay": { "editor": "Space Grotesk", "terminal": "JetBrains Mono" }
}
```

## Enable

Open the command palette, run **Preferences: File Icon Theme** and pick **Freeloader**.
For a colour theme, run **Preferences: Color Theme** and pick one of the **FPI** themes
(the colour themes, the settings and the commands keep the FPI name, so existing setups keep working).

## Credits

The file and folder mappings and the base artwork come from
[Material Icon Theme](https://github.com/material-extensions/vscode-material-icon-theme) and
[vscode-icons](https://github.com/vscode-icons/vscode-icons), both under the MIT license; their license
texts ship with the extension. The Teal, Palenight, Darker and Ocean palettes and the
syntax colours come from [material.vim](https://github.com/kaicataldo/material.vim) (MIT, Kai Cataldo). Every icon is restyled by this project's build scripts, and a set of icons
is drawn by hand. Product logos remain the trademarks of their owners.

## License

MIT
