// FPI runtime: when an FPI colour theme becomes active, switch to the matching accent icon theme
// and, if the user mapped one, to that theme's font. Plain JavaScript, no dependencies.
const vscode = require("vscode");

const BASE_ICONS = "fpi";
const SAVED = "fpi.savedFonts"; // the user's own global font values, kept while a mapped theme is active
const APPLIED = "fpi.appliedFonts"; // what FPI last wrote, to tell it apart from a manual change

/** colour theme label -> accent icon theme id, read from this extension's package.json */
function themeMap(pkg) {
  const icons = new Set((pkg.contributes.iconThemes || []).map((t) => t.id));
  const map = new Map();
  for (const t of pkg.contributes.themes || []) {
    const m = /fpi-([a-z0-9-]+?)(?:-hc)?\.json$/.exec(t.path);
    if (m && icons.has(`fpi-${m[1]}`)) map.set(t.label, `fpi-${m[1]}`);
  }
  return map;
}

function activeThemeLabel() {
  const wb = vscode.workspace.getConfiguration("workbench");
  const auto = vscode.workspace.getConfiguration("window").get("autoDetectColorScheme");
  if (auto) {
    const K = vscode.ColorThemeKind;
    const key = {
      [K.Light]: "preferredLightColorTheme",
      [K.Dark]: "preferredDarkColorTheme",
      [K.HighContrast]: "preferredHighContrastColorTheme",
      [K.HighContrastLight]: "preferredHighContrastLightColorTheme",
    }[vscode.window.activeColorTheme.kind];
    return wb.get(key || "preferredDarkColorTheme");
  }
  return wb.get("colorTheme");
}

/** "JetBrains Mono" -> "'JetBrains Mono', monospace"; a list or a quoted name is kept as written */
function fontFamily(value) {
  if (typeof value !== "string" || !value.trim()) return undefined;
  const v = value.trim();
  return /[,'"]/.test(v) ? v : `'${v}', monospace`;
}

/** fpi.fonts entry for a theme: exact label first, then the label without " High Contrast" */
function fontEntry(label) {
  const fonts = vscode.workspace.getConfiguration("fpi").get("fonts") || {};
  const entry = fonts[label] ?? fonts[String(label).replace(/ High Contrast$/, "")];
  if (entry === undefined || entry === null) return undefined;
  let out;
  if (typeof entry === "string") out = { editor: fontFamily(entry), terminal: fontFamily(entry) };
  else if (typeof entry === "object") out = { editor: fontFamily(entry.editor), terminal: fontFamily(entry.terminal) };
  return out && (out.editor || out.terminal) ? out : undefined;
}

const FONT_KEYS = [
  ["editor", "fontFamily", "editor"],
  ["terminal.integrated", "fontFamily", "terminal"],
];

function globalValue(section, key) {
  return vscode.workspace.getConfiguration(section).inspect(key)?.globalValue;
}

/** The icon theme FPI wants for a colour theme label, or undefined when it should not touch it. */
function iconTarget(map, label) {
  const mode = vscode.workspace.getConfiguration("fpi").get("folderColors", "theme");
  if (mode === "off") return undefined;
  const current = vscode.workspace.getConfiguration("workbench").get("iconTheme");
  if (current !== BASE_ICONS && !String(current).startsWith("fpi-")) return undefined; // another icon theme
  // "default": plain FPI folders everywhere; "theme": accent folders on FPI colour themes, plain elsewhere
  const target = (mode === "theme" && map.get(label)) || BASE_ICONS;
  return current === target ? undefined : target;
}

async function syncIcons(map, label) {
  const target = iconTarget(map, label);
  if (target) await vscode.workspace.getConfiguration("workbench").update("iconTheme", target, vscode.ConfigurationTarget.Global);
}

/**
 * Per slot (editor, terminal): write the mapped font, or give the user's own value back.
 * SAVED holds the user's value for each slot FPI has taken over, APPLIED what FPI wrote there.
 * A slot whose current value no longer matches APPLIED was changed by hand: FPI lets go of it.
 * State is stored before the settings are written, so an interrupted run never loses the user's value.
 */
async function syncFonts(state, label) {
  const entry = fontEntry(label) || {};
  const saved = { ...(state.get(SAVED) || {}) };
  const applied = { ...(state.get(APPLIED) || {}) };
  const writes = [];
  for (const [section, key, slot] of FONT_KEYS) {
    const current = globalValue(section, key);
    const want = entry[slot];
    if (slot in applied && current !== applied[slot]) { // changed by hand: keep the user's choice
      delete applied[slot];
      delete saved[slot];
      continue;
    }
    if (want) {
      if (!(slot in saved)) saved[slot] = current ?? null;
      applied[slot] = want;
      if (current !== want) writes.push([section, key, want]);
    } else if (slot in applied) {
      writes.push([section, key, saved[slot] === null ? undefined : saved[slot]]);
      delete applied[slot];
      delete saved[slot];
    }
  }
  await state.update(SAVED, Object.keys(saved).length ? saved : undefined);
  await state.update(APPLIED, Object.keys(applied).length ? applied : undefined);
  for (const [section, key, value] of writes) {
    try {
      await vscode.workspace.getConfiguration(section).update(key, value, vscode.ConfigurationTarget.Global);
    } catch (err) {
      console.error(`[fpi] could not set ${section}.${key}:`, err);
    }
  }
}

/**
 * "FPI: Select Color Theme": like the built-in picker, but previewing a theme writes the setting,
 * so the icon theme and fonts follow while you move through the list. Escape restores the start.
 * (The built-in picker only reports the theme's kind while previewing, so it cannot drive the icons.)
 */
async function selectTheme(pkg, map) {
  const themes = pkg.contributes.themes || [];
  const auto = vscode.workspace.getConfiguration("window").get("autoDetectColorScheme");
  const keyFor = (t) => (!auto ? "colorTheme" : t.uiTheme === "vs" ? "preferredLightColorTheme" : "preferredDarkColorTheme");
  const wb = () => vscode.workspace.getConfiguration("workbench");
  const start = {};
  for (const k of ["colorTheme", "preferredLightColorTheme", "preferredDarkColorTheme", "iconTheme"]) start[k] = wb().inspect(k)?.globalValue;

  const groups = [
    ["Dark", themes.filter((t) => t.uiTheme !== "vs" && !t.label.endsWith("High Contrast"))],
    ["Dark High Contrast", themes.filter((t) => t.uiTheme !== "vs" && t.label.endsWith("High Contrast"))],
    ["Light", themes.filter((t) => t.uiTheme === "vs")],
  ];
  const items = [];
  for (const [name, list] of groups) {
    if (!list.length) continue;
    items.push({ label: name, kind: vscode.QuickPickItemKind.Separator });
    for (const t of list) items.push({ label: t.label, theme: t });
  }
  const qp = vscode.window.createQuickPick();
  qp.title = "FPI: Select Color Theme";
  qp.placeholder = "Folders and fonts follow the theme while you browse; Enter keeps it, Escape goes back";
  qp.items = items;
  const current = activeThemeLabel();
  const active = items.find((it) => it.theme && it.label === current);
  if (active) qp.activeItems = [active];

  let accepted = false;
  let pending = Promise.resolve();
  const apply = (t) => {
    const icons = iconTarget(map, t.label);
    pending = pending.then(() => Promise.all([
      wb().update(keyFor(t), t.label, vscode.ConfigurationTarget.Global),
      icons && wb().update("iconTheme", icons, vscode.ConfigurationTarget.Global),
    ]))
      .catch((err) => console.error("[fpi] preview failed:", err));
  };
  qp.onDidChangeActive(([it]) => { if (it && it.theme) apply(it.theme); });
  qp.onDidAccept(() => {
    const [it] = qp.selectedItems;
    if (it && it.theme) { accepted = true; apply(it.theme); }
    qp.hide();
  });
  qp.onDidHide(async () => {
    qp.dispose();
    if (accepted) return;
    await pending;
    for (const [k, v] of Object.entries(start)) {
      if (wb().inspect(k)?.globalValue !== v) await wb().update(k, v, vscode.ConfigurationTarget.Global);
    }
  });
  qp.show();
}

function activate(context) {
  const map = themeMap(context.extension.packageJSON);
  let queue = Promise.resolve();
  let timer;
  const sync = () => { // the active-theme event trails the setting change: coalesce it briefly
    clearTimeout(timer);
    timer = setTimeout(run, 50);
  };
  const run = () => {
    queue = queue
      .then(async () => {
        const label = activeThemeLabel();
        await syncIcons(map, label);
        await syncFonts(context.globalState, label);
      })
      .catch((err) => console.error("[fpi] theme sync failed:", err));
  };
  context.subscriptions.push(
    vscode.workspace.onDidChangeConfiguration((e) => {
      if (
        e.affectsConfiguration("workbench.colorTheme") ||
        e.affectsConfiguration("workbench.preferredDarkColorTheme") ||
        e.affectsConfiguration("workbench.preferredLightColorTheme") ||
        e.affectsConfiguration("workbench.preferredHighContrastColorTheme") ||
        e.affectsConfiguration("workbench.preferredHighContrastLightColorTheme") ||
        e.affectsConfiguration("window.autoDetectColorScheme") ||
        e.affectsConfiguration("fpi")
      ) run(); // a setting change is acted on at once; the queue keeps runs in order
    }),
    vscode.window.onDidChangeActiveColorTheme(sync),
    vscode.commands.registerCommand("fpi.selectTheme", () => selectTheme(context.extension.packageJSON, map)),
    { dispose: () => clearTimeout(timer) },
  );
  run();
}

function deactivate() {}

module.exports = { activate, deactivate };
