#!/usr/bin/env python3
"""Generate the FPI colour themes into color-themes/.

Four palettes and both syntax sets come from material.vim (MIT, Kai Cataldo): the Default,
Palenight, Darker and Ocean styles of the Material colour scheme. The other six palettes, the token
rules and the workbench mapping are this project's own.
"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "color-themes")

# Syntax colours: the Material dark set and the Material Lighter set (material.vim, MIT).
DARK_SYNTAX = {
    "red": "#ff5370", "orange": "#f78c6c", "yellow": "#ffcb6b", "green": "#c3e88d",
    "cyan": "#89ddff", "blue": "#82aaff", "paleblue": "#b2ccd6", "purple": "#c792ea",
    "brown": "#c17e70", "pink": "#f07178", "violet": "#bb80b3", "caret": "#ffcc00",
}
LIGHT_SYNTAX = {
    "red": "#e53935", "orange": "#f76d47", "yellow": "#d08b00", "green": "#7a9e3f",
    "cyan": "#2e9aa1", "blue": "#6182b8", "paleblue": "#8796b0", "purple": "#7c4dff",
    "brown": "#c17e70", "pink": "#e5484d", "violet": "#945eb8", "caret": "#272727",
}

# Teal, Palenight, Darker and Ocean backgrounds are the Material styles from material.vim;
# the other six palettes are this project's own. Each style has its own accent, which also
# colours the folders of its accent icon theme (accents.py).
STYLES = {
    "teal": {
        "name": "Teal", "accent": "#80cbc4", "bg": "#263238", "fg": "#eeffff", "comments": "#546e7a",
        "selection": "#2c3b41", "guides": "#37474f", "line_numbers": "#37474f",
        "line_highlight": "#1a2327", "invisibles": "#65738e",
    },
    "palenight": {
        "name": "Palenight", "accent": "#ab9df2", "bg": "#292d3e", "fg": "#a6accd", "comments": "#676e95",
        "selection": "#343b51", "guides": "#4e5579", "line_numbers": "#3a3f58",
        "line_highlight": "#1c1f2b", "invisibles": "#4e5579",
    },
    "darker": {
        "name": "Darker", "accent": "#ff8bc4", "bg": "#212121", "fg": "#eeffff", "comments": "#545454",
        "selection": "#2c2c2c", "guides": "#424242", "line_numbers": "#424242",
        "line_highlight": "#171717", "invisibles": "#65737e",
    },
    "ocean": {
        "name": "Ocean", "accent": "#82aaff", "bg": "#0f111a", "fg": "#8f93a2", "comments": "#464b5d",
        "selection": "#1f2233", "guides": "#3b3f51", "line_numbers": "#3b3f51",
        "line_highlight": "#0a0c12", "invisibles": "#80869e",
    },
    "forest": {
        "name": "Forest", "accent": "#8fd19e", "bg": "#1c2420", "fg": "#d5e0d8", "comments": "#5b6e63",
        "selection": "#26332c", "guides": "#34443b", "line_numbers": "#3b4c42",
        "line_highlight": "#151b18", "invisibles": "#4f6157",
    },
    "carbon": {
        "name": "Carbon", "accent": "#f07178", "bg": "#1a1a1d", "fg": "#e4e4e7", "comments": "#5c5c66",
        "selection": "#27272c", "guides": "#38383f", "line_numbers": "#3f3f47",
        "line_highlight": "#131315", "invisibles": "#55555e",
    },
    "slate": {
        "name": "Slate", "accent": "#89ddff", "bg": "#24272b", "fg": "#dfe3e8", "comments": "#636b75",
        "selection": "#2e3338", "guides": "#3d434a", "line_numbers": "#444b53",
        "line_highlight": "#1c1f22", "invisibles": "#59616b",
    },
    "clay": {
        "name": "Clay", "accent": "#e8a07a", "bg": "#2a2321", "fg": "#ecdcd4", "comments": "#7a6a63",
        "selection": "#372d2a", "guides": "#4a3d39", "line_numbers": "#54453f",
        "line_highlight": "#211b19", "invisibles": "#6b5a53",
    },
    "midnight": {
        "name": "Midnight", "accent": "#f2c572", "bg": "#1b2133", "fg": "#cdd6ee", "comments": "#5a6584",
        "selection": "#252d44", "guides": "#343e5a", "line_numbers": "#3b4663",
        "line_highlight": "#151a29", "invisibles": "#4f5a7a",
    },
    "dune": {
        "name": "Dune", "accent": "#94602f", "light": True, "bg": "#f4efe6", "fg": "#5b5148",
        "comments": "#a0937f", "selection": "#e6dccb", "guides": "#d6cbb8", "line_numbers": "#c4b8a4",
        "line_highlight": "#ece5d8", "invisibles": "#cfc4b1",
    },
}


def mix(a, b, t):
    """Blend hex colour a towards b by t (0..1)."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


def alpha(c, a):
    return c + f"{round(a * 255):02x}"


def syntax(p):
    return LIGHT_SYNTAX if p.get("light") else DARK_SYNTAX


def high_contrast(p):
    """Deeper background, brighter text and comments, stronger guides."""
    q = dict(p, name=p["name"] + " High Contrast")
    far, near = ("#ffffff", "#000000") if p.get("light") else ("#000000", "#ffffff")
    q["bg"] = mix(p["bg"], far, 0.40)
    q["line_highlight"] = mix(p["line_highlight"], far, 0.40)
    q["fg"] = mix(p["fg"], near, 0.35)
    q["comments"] = mix(p["comments"], p["fg"], 0.30)
    q["guides"] = mix(p["guides"], p["fg"], 0.15)
    q["line_numbers"] = mix(p["line_numbers"], p["fg"], 0.25)
    q["selection"] = mix(p["selection"], p["accent"], 0.15)
    return q


def variants():
    """(file key, palette) for every colour theme: each style and its high-contrast version."""
    for key, p in STYLES.items():
        yield key, p
        yield key + "-hc", high_contrast(p)


def workbench(p):
    s = syntax(p)
    bg, fg, acc = p["bg"], p["fg"], p["accent"]
    shade = "#ffffff" if p.get("light") else "#000000"
    dark = mix(bg, shade, 0.18 if not p.get("light") else 0.5)  # inputs, peek views
    raised = mix(bg, "#ffffff" if not p.get("light") else "#000000", 0.04)  # dropdowns, widgets
    border = mix(bg, "#000000", 0.30 if not p.get("light") else 0.10)
    muted = mix(fg, bg, 0.45)
    on_acc = "#ffffff" if p.get("light") else mix(bg, "#000000", 0.35)  # text on solid accent
    return {
        "focusBorder": alpha(acc, 0.0),
        "foreground": fg, "descriptionForeground": muted, "errorForeground": s["red"],
        "widget.shadow": "#00000040", "selection.background": alpha(acc, 0.35),
        "terminal.selectionBackground": alpha(acc, 0.35), "terminal.inactiveSelectionBackground": alpha(acc, 0.20),
        "terminal.selectionForeground": fg,
        "textLink.foreground": acc, "textLink.activeForeground": acc,
        # Solid accent buttons: agent panels (Claude Code) take their accent from button.background
        "button.background": acc, "button.foreground": on_acc, "button.hoverBackground": mix(acc, fg, 0.15),
        "button.secondaryBackground": alpha(acc, 0.15), "button.secondaryForeground": acc,
        "button.secondaryHoverBackground": alpha(acc, 0.25),
        "chat.slashCommandBackground": alpha(acc, 0.18), "chat.slashCommandForeground": acc,
        "sideBarActivityBarTop.border": alpha(border, 0.6), "sash.hoverBorder": alpha(acc, 0.6),
        "textPreformat.foreground": acc, "textPreformat.background": alpha(fg, 0.06),
        "textCodeBlock.background": dark, "textBlockQuote.border": alpha(acc, 0.5),
        "charts.foreground": fg, "charts.red": s["red"], "charts.blue": s["blue"], "charts.yellow": s["yellow"],
        "charts.orange": s["orange"], "charts.green": s["green"], "charts.purple": s["purple"],
        "toolbar.hoverBackground": alpha(fg, 0.08),
        "badge.background": alpha(acc, 0.25), "badge.foreground": acc,
        "progressBar.background": acc,
        "input.background": dark, "input.border": alpha(fg, 0.08), "input.foreground": fg,
        "input.placeholderForeground": muted, "inputOption.activeBorder": acc,
        "inputValidation.errorBorder": s["red"],
        "dropdown.background": raised, "dropdown.border": alpha(fg, 0.08),
        "list.activeSelectionBackground": alpha(acc, 0.15), "list.activeSelectionForeground": acc,
        "list.inactiveSelectionBackground": alpha(fg, 0.06), "list.inactiveSelectionForeground": fg,
        "list.hoverBackground": alpha(fg, 0.04), "list.hoverForeground": fg,
        "list.focusBackground": alpha(acc, 0.12), "list.focusForeground": acc,
        "list.highlightForeground": acc, "list.focusOutline": alpha(acc, 0.0),
        "list.errorForeground": s["red"], "list.warningForeground": s["yellow"],
        "tree.indentGuidesStroke": p["guides"],
        "activityBar.background": bg, "activityBar.border": alpha(border, 0.6),
        "activityBar.foreground": fg, "activityBar.inactiveForeground": muted,
        "activityBar.activeBorder": acc, "activityBarBadge.background": acc,
        "activityBarBadge.foreground": mix(bg, "#000000", 0.3) if not p.get("light") else "#ffffff",
        "sideBar.background": bg, "sideBar.border": alpha(border, 0.6), "sideBar.foreground": muted,
        "sideBarTitle.foreground": fg, "sideBarSectionHeader.background": bg,
        "sideBarSectionHeader.foreground": fg, "sideBarSectionHeader.border": alpha(border, 0.6),
        "editorGroup.border": alpha(border, 0.6), "editorGroupHeader.tabsBackground": bg,
        "editorGroupHeader.tabsBorder": alpha(border, 0.6),
        "tab.activeBackground": bg, "tab.activeForeground": fg, "tab.activeBorder": acc,
        "tab.inactiveBackground": bg, "tab.inactiveForeground": muted, "tab.border": bg,
        "tab.unfocusedActiveBorder": muted, "tab.hoverBackground": alpha(fg, 0.04),
        "editor.background": bg, "editor.foreground": fg,
        "editorLineNumber.foreground": mix(p["line_numbers"], fg, 0.15),
        "editorLineNumber.activeForeground": mix(fg, bg, 0.25),
        "editorCursor.foreground": s["caret"],
        "editor.selectionBackground": alpha(acc, 0.28),
        "editor.selectionHighlightBackground": alpha(s["caret"], 0.12),
        "editor.inactiveSelectionBackground": alpha(acc, 0.15),
        "editor.wordHighlightBackground": alpha(s["pink"], 0.18),
        "editor.wordHighlightStrongBackground": alpha(s["green"], 0.18),
        "editor.findMatchBackground": alpha(acc, 0.35), "editor.findMatchBorder": acc,
        "editor.findMatchHighlightBackground": alpha(acc, 0.18),
        "editor.lineHighlightBackground": alpha(p["line_highlight"], 0.55),
        "editor.lineHighlightBorder": alpha(p["line_highlight"], 0.0),
        "editor.rangeHighlightBackground": alpha(fg, 0.05),
        "editorWhitespace.foreground": alpha(p["invisibles"], 0.5),
        "editorIndentGuide.background1": alpha(p["guides"], 0.6),
        "editorIndentGuide.activeBackground1": mix(p["guides"], fg, 0.3),
        "editorRuler.foreground": p["guides"],
        "editorBracketMatch.background": alpha(fg, 0.08), "editorBracketMatch.border": alpha(s["caret"], 0.5),
        "editorBracketHighlight.foreground1": s["yellow"], "editorBracketHighlight.foreground2": s["purple"],
        "editorBracketHighlight.foreground3": s["cyan"], "editorBracketHighlight.foreground4": s["green"],
        "editorError.foreground": s["red"], "editorWarning.foreground": s["yellow"],
        "editorInfo.foreground": s["blue"],
        "editorGutter.addedBackground": s["green"], "editorGutter.modifiedBackground": s["blue"],
        "editorGutter.deletedBackground": s["red"],
        "editorWidget.background": raised, "editorWidget.border": alpha(fg, 0.08),
        "editorSuggestWidget.background": raised, "editorSuggestWidget.border": alpha(fg, 0.08),
        "editorSuggestWidget.selectedBackground": alpha(acc, 0.15),
        "editorSuggestWidget.highlightForeground": acc,
        "editorHoverWidget.background": raised, "editorHoverWidget.border": alpha(fg, 0.08),
        "peekView.border": alpha(acc, 0.4), "peekViewEditor.background": dark,
        "peekViewResult.background": dark, "peekViewTitle.background": dark,
        "diffEditor.insertedTextBackground": alpha(s["green"], 0.12),
        "diffEditor.removedTextBackground": alpha(s["red"], 0.14),
        "scrollbarSlider.background": alpha(fg, 0.10), "scrollbarSlider.hoverBackground": alpha(fg, 0.18),
        "scrollbarSlider.activeBackground": alpha(acc, 0.35), "scrollbar.shadow": "#00000000",
        "minimap.selectionHighlight": alpha(acc, 0.4),
        "panel.background": bg, "panel.border": alpha(border, 0.6),
        "panelTitle.activeBorder": acc, "panelTitle.activeForeground": fg,
        "panelTitle.inactiveForeground": muted,
        "statusBar.background": bg, "statusBar.foreground": muted, "statusBar.border": alpha(border, 0.6),
        "statusBar.debuggingBackground": s["purple"], "statusBar.debuggingForeground": "#ffffff" if p.get("light") else bg,
        "statusBar.noFolderBackground": bg, "statusBarItem.hoverBackground": alpha(fg, 0.06),
        "statusBarItem.remoteBackground": alpha(acc, 0.20), "statusBarItem.remoteForeground": acc,
        "titleBar.activeBackground": bg, "titleBar.activeForeground": fg,
        "titleBar.inactiveBackground": bg, "titleBar.inactiveForeground": muted,
        "titleBar.border": alpha(border, 0.6),
        "menu.background": raised, "menu.foreground": fg, "menu.selectionBackground": alpha(acc, 0.15),
        "menu.selectionForeground": acc, "menu.separatorBackground": alpha(fg, 0.08),
        "quickInput.background": raised, "quickInputList.focusBackground": alpha(acc, 0.15),
        "pickerGroup.foreground": acc, "pickerGroup.border": alpha(fg, 0.08),
        "notifications.background": raised, "notifications.border": alpha(fg, 0.08),
        "terminal.background": bg, "terminal.foreground": fg, "terminalCursor.foreground": s["caret"],
        "terminal.ansiBlack": mix(bg, "#000000", 0.3) if not p.get("light") else fg, "terminal.ansiBrightBlack": p["comments"],
        "terminal.ansiRed": s["red"], "terminal.ansiBrightRed": s["pink"],
        "terminal.ansiGreen": s["green"], "terminal.ansiBrightGreen": s["green"],
        "terminal.ansiYellow": s["yellow"], "terminal.ansiBrightYellow": s["yellow"],
        "terminal.ansiBlue": s["blue"], "terminal.ansiBrightBlue": s["blue"],
        "terminal.ansiMagenta": s["purple"], "terminal.ansiBrightMagenta": s["purple"],
        "terminal.ansiCyan": s["cyan"], "terminal.ansiBrightCyan": s["cyan"],
        "terminal.ansiWhite": fg if not p.get("light") else p["guides"], "terminal.ansiBrightWhite": "#ffffff" if not p.get("light") else p["line_numbers"],
        "gitDecoration.modifiedResourceForeground": s["blue"],
        "gitDecoration.untrackedResourceForeground": s["green"],
        "gitDecoration.deletedResourceForeground": s["red"],
        "gitDecoration.conflictingResourceForeground": s["yellow"],
        "gitDecoration.ignoredResourceForeground": muted,
        "breadcrumb.foreground": muted, "breadcrumb.focusForeground": fg,
        "breadcrumb.activeSelectionForeground": acc,
        "settings.headerForeground": acc, "settings.modifiedItemIndicator": acc,
    }


def tokens(p):
    s = syntax(p)

    def rule(scope, fg=None, style=None):
        st = {}
        if fg:
            st["foreground"] = fg
        if style is not None:
            st["fontStyle"] = style
        return {"scope": scope, "settings": st}

    return [
        rule(["comment", "punctuation.definition.comment", "string.quoted.docstring"], p["comments"], "italic"),
        rule(["string", "string.quoted", "constant.other.symbol", "markup.inline.raw"], s["green"]),
        rule(["constant.character.escape", "string.regexp", "constant.other.character-class.regexp"], s["cyan"]),
        rule(["constant.numeric", "constant.language", "constant.character", "support.constant"], s["orange"]),
        rule(["keyword", "storage.type", "storage.modifier", "keyword.control"], s["purple"]),
        rule(["keyword.operator", "punctuation.accessor", "punctuation.separator.key-value",
              "storage.type.function.arrow"], s["cyan"]),
        rule(["punctuation", "meta.brace", "punctuation.definition.tag"], s["cyan"]),
        rule(["variable", "meta.definition.variable.name", "support.variable"], p["fg"]),
        rule(["variable.parameter", "meta.parameter"], s["orange"], "italic"),
        rule(["variable.language", "variable.language.this", "variable.language.self"], s["pink"], "italic"),
        rule(["variable.other.property", "variable.other.object.property", "meta.object-literal.key",
              "support.type.property-name"], s["paleblue"]),
        rule(["entity.name.function", "support.function", "meta.function-call",
              "variable.function"], s["blue"]),
        rule(["entity.name.type", "entity.name.class", "support.class", "support.type",
              "entity.other.inherited-class", "entity.name.namespace"], s["yellow"]),
        rule(["entity.name.tag", "meta.tag.sgml"], s["pink"]),
        rule(["entity.other.attribute-name"], s["purple"], "italic"),
        rule(["entity.other.attribute-name.class.css", "entity.other.attribute-name.id.css"], s["yellow"], ""),
        rule(["support.type.property-name.css", "support.type.vendored.property-name.css"], s["paleblue"]),
        rule(["keyword.other.unit", "constant.other.color"], s["orange"]),
        rule(["entity.name.decorator", "meta.decorator", "punctuation.decorator"], s["blue"], "italic"),
        rule(["invalid", "invalid.illegal"], s["red"]),
        rule(["markup.heading", "entity.name.section"], s["blue"], "bold"),
        rule(["markup.bold"], s["yellow"], "bold"),
        rule(["markup.italic"], s["purple"], "italic"),
        rule(["markup.underline.link", "string.other.link"], s["cyan"]),
        rule(["markup.inserted"], s["green"]),
        rule(["markup.deleted"], s["red"]),
        rule(["markup.changed"], s["blue"]),
        rule(["markup.quote"], p["comments"], "italic"),
        rule(["markup.list punctuation.definition.list.begin"], s["cyan"]),
        rule(["support.type.property-name.json"], s["yellow"]),
        rule(["source.json meta.structure.dictionary.json support.type.property-name.json"], s["purple"]),
        rule(["entity.name.tag.yaml"], s["pink"]),
    ]


def label(p):
    return "FPI " + p["name"]


def build(p):
    s = syntax(p)
    return {
        "$schema": "vscode://schemas/color-theme",
        "name": label(p),
        "type": "light" if p.get("light") else "dark",
        "semanticHighlighting": True,
        "colors": workbench(p),
        "tokenColors": tokens(p),
        "semanticTokenColors": {
            "parameter": {"foreground": s["orange"], "italic": True},
            "property": s["paleblue"],
            "enumMember": s["orange"],
            "variable.defaultLibrary": s["yellow"],
        },
    }


def contributes():
    """The "themes" entries for package.json, relative to the extension root."""
    return [{"label": label(p), "uiTheme": "vs" if p.get("light") else "vs-dark",
             "path": f"./color-themes/fpi-{k}.json"} for k, p in variants()]


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):  # drop themes that no longer exist
        if f.startswith("fpi-") and f.endswith(".json"):
            os.remove(os.path.join(OUT, f))
    n = 0
    for key, p in variants():
        with open(os.path.join(OUT, f"fpi-{key}.json"), "w") as f:
            json.dump(build(p), f, indent=1)
            f.write("\n")
        n += 1
    print(f"{n} colour themes -> {OUT}")


if __name__ == "__main__":
    main()
