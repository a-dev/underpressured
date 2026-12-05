#!/usr/bin/env python3
"""Capture localized window screenshots of the App Store build for the store and the site.

Usage:
    python3 scripts/store/capture.py <locale> [--appearance light|dark|both] [--skip-build] [--only NAME,...]

Writes docs/store/site/<locale>/<appearance>/NN-name.png (Retina, 2x). See docs/store/README.md.
The script builds the App Store target in Release with its own bundle ID and no sandbox, so it never
touches the settings of an installed Underpressured or of a Debug build. It drives the app with
System Events and needs Accessibility and Screen Recording permission for the app that runs it.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Three capture builds, each with its own bundle ID so none touches an installed Underpressured.
#   capture: App Store target without the sandbox, for most shots.
#   mas:     App Store target with the sandbox, for the folder access panel (12).
#   direct:  GitHub target with Sparkle, for the Updates section (15).
VARIANTS = {
    "capture": dict(scheme="UnderpressuredUpdaterFree", sandbox=False),
    "mas": dict(scheme="UnderpressuredUpdaterFree", sandbox=True),
    "direct": dict(scheme="Underpressured", sandbox=False),
}


def variant_paths(name: str) -> tuple[str, Path, Path]:
    suffix = "" if name == "capture" else f".{name}"
    derived = ROOT / f"build/DerivedData/store-capture{'-' + name if suffix else ''}"
    return (f"app.underpressured.Underpressured.capture{suffix}", derived,
            derived / "Build/Products/Release/Underpressured.app")


BUNDLE_ID, DERIVED, APP = variant_paths("capture")


def use_variant(name: str) -> None:
    global BUNDLE_ID, DERIVED, APP
    BUNDLE_ID, DERIVED, APP = variant_paths(name)
WORK = ROOT / "build/store/capture-work"
WINDOWS_TOOL = ROOT / "build/store/windows"
COLLECTION = ROOT / "tmp/collection"
PICTURES = Path.home() / "Pictures"
TRIP = PICTURES / "Trip photos"
MIXED = PICTURES / "More photos"
# HEIC copies of three Trip photos, in a folder with the same name so the access panel names "Trip photos".
# It lives under ~/Pictures so the panel shows Pictures rather than private folders.
SAMPLES = PICTURES / "Underpressured samples"
HEIC = SAMPLES / "Trip photos"
OWNED_MARKER = ".underpressured-capture"

# App language and region for each store locale. The region sets number and date formats.
LOCALES = {
    "en-US": ("en", "en_US"),
    "de-DE": ("de", "de_DE"),
    "es-ES": ("es", "es_ES"),
    "fr-FR": ("fr", "fr_FR"),
    "pt-BR": ("pt-BR", "pt_BR"),
    "ja": ("ja", "ja_JP"),
    "zh-Hans": ("zh-Hans", "zh_CN"),
    "ar-SA": ("ar", "ar_SA"),
}

# Window content size in points. At 2x this is 1760x880 px, the window slot in the Sketch frames.
WINDOW_W, WINDOW_H = 880, 440
POPOVER_W, POPOVER_H = 1140, 600

SHOTS = [
    "01-empty",
    "02-preset-web",
    "03-preset-popover",
    "04-processing",
    "05-finished",
    "06-finished-no-previews",
    "07-missing-output",
    "08-filter-failed",
    "09-replace-originals",
    "10-settings-general",
    "11-export-folder-menu",
    "12-grant-access",
    "13-conversion-hint",
    "14-settings-support",
    "15-settings-updates",
]


def run(*args: str, check: bool = True, capture: bool = False) -> str:
    result = subprocess.run(args, check=check, text=True, capture_output=capture)
    return result.stdout if capture else ""


def jxa(script: str) -> str:
    """Run JavaScript for Automation against System Events and return its result as text."""
    prelude = (
        "const se = Application('System Events');"
        f"const p = se.processes.whose({{bundleIdentifier: '{BUNDLE_ID}'}})[0];"
    )
    out = subprocess.run(["osascript", "-l", "JavaScript", "-e", prelude + script],
                         text=True, capture_output=True)
    if out.returncode != 0:
        raise RuntimeError(f"JXA failed: {out.stderr.strip()}\n{script}")
    return out.stdout.strip()


def defaults(*args: str) -> None:
    run("defaults", *args, check=False)


def build(name: str) -> None:
    config = VARIANTS[name]
    bundle_id, derived, _ = variant_paths(name)
    print(f"Building {config['scheme']} (Release, {bundle_id}, sandbox {'on' if config['sandbox'] else 'off'})…", flush=True)
    sandbox = ([f"CODE_SIGN_ENTITLEMENTS={ROOT / 'Config/UpdaterFree.entitlements'}", "ENABLE_APP_SANDBOX=YES"]
               if config["sandbox"] else
               [f"CODE_SIGN_ENTITLEMENTS={ROOT / 'scripts/store/capture.entitlements'}",
                "ENABLE_APP_SANDBOX=NO", "ENABLE_USER_SELECTED_FILES="])
    run("xcodebuild", "-project", str(ROOT / "Underpressured.xcodeproj"), "-scheme", config["scheme"],
        "-configuration", "Release", "-derivedDataPath", str(derived),
        "-destination", "platform=macOS,arch=arm64", "-skipPackageUpdates",
        "-disableAutomaticPackageResolution", "-quiet", "build",
        f"PRODUCT_BUNDLE_IDENTIFIER={bundle_id}", *sandbox,
        "CODE_SIGN_IDENTITY=-", "CODE_SIGN_STYLE=Manual")
    if name == "direct":
        # With the hardened runtime, library validation rejects Sparkle in an ad-hoc signed app
        # ("different Team IDs"). Re-sign the capture copy without it.
        run("codesign", "--force", "--deep", "--sign", "-", str(variant_paths(name)[2]))


def dismiss_crash_alerts() -> None:
    """Close "cannot be opened because of a problem" alerts left by earlier runs: region captures include them."""
    for _ in range(40):
        if not any(w["owner"] == "UserNotificationCenter" for w in all_windows()):
            return
        run("osascript", "-e", 'tell application "System Events" to tell process "UserNotificationCenter" '
            'to click button "Ignore" of window 1', check=False)
        time.sleep(0.3)


def build_windows_tool() -> None:
    source = ROOT / "scripts/store/windows.swift"
    if WINDOWS_TOOL.exists() and WINDOWS_TOOL.stat().st_mtime > source.stat().st_mtime:
        return
    WINDOWS_TOOL.parent.mkdir(parents=True, exist_ok=True)
    run("swiftc", "-O", str(source), "-o", str(WINDOWS_TOOL))


def prepare_folders() -> None:
    """Make sure ~/Pictures/Trip photos and ~/Pictures/More photos hold the sample images.

    The app reads these folders and never writes to them, because every run uses Export Copies.
    The script creates a folder only when it is missing and deletes only the folders it created.
    """
    source = COLLECTION / "Trip photos"
    if not TRIP.exists():
        shutil.copytree(source, TRIP)
        (TRIP / OWNED_MARKER).touch()
    elif sorted(p.name for p in TRIP.glob("*.jpg")) != sorted(p.name for p in source.glob("*.jpg")):
        sys.exit(f"{TRIP} exists but does not match {source}. Move it away and run again.")
    if MIXED.exists() and not (MIXED / OWNED_MARKER).exists():
        sys.exit(f"{MIXED} exists and was not made by this script. Move it away and run again.")
    shutil.rmtree(MIXED, ignore_errors=True)
    MIXED.mkdir(parents=True)
    (MIXED / OWNED_MARKER).touch()
    loose = sorted(COLLECTION.glob("*.jpg"))[:8]
    pets = sorted((COLLECTION / "cats & dogs").rglob("*.jpg"))
    for index, image in enumerate(loose + pets, start=1):
        shutil.copy2(image, MIXED / f"photo-{index:02}.jpg")
    # A file with a JPEG name and no image data makes one Failed row for the filter screenshot.
    (MIXED / "damaged.jpg").write_bytes(os.urandom(40_000))
    if SAMPLES.exists() and not (SAMPLES / OWNED_MARKER).exists():
        sys.exit(f"{SAMPLES} exists and was not made by this script. Move it away and run again.")
    if not HEIC.exists():
        HEIC.mkdir(parents=True)
        (SAMPLES / OWNED_MARKER).touch()
        for image in sorted(source.glob("*.jpg"))[:3]:
            run("sips", "-s", "format", "heic", str(image), "--out", str(HEIC / f"{image.stem}.heic"), capture=True)


def cleanup_folders() -> None:
    for folder in (MIXED, TRIP, SAMPLES):
        if (folder / OWNED_MARKER).exists():
            shutil.rmtree(folder, ignore_errors=True)


@contextlib.contextmanager
def system_appearance(dark: bool):
    """Switch the macOS appearance for the dark pass and always switch it back."""
    get = "tell application \"System Events\" to tell appearance preferences to get dark mode"
    before = run("osascript", "-e", get, capture=True).strip() == "true"
    def set_mode(value: bool) -> None:
        run("osascript", "-e",
            f"tell application \"System Events\" to tell appearance preferences to set dark mode to {str(value).lower()}")
    try:
        if before != dark:
            set_mode(dark)
            time.sleep(2)
        yield
    finally:
        if before != dark:
            set_mode(before)


def app_pid() -> int | None:
    out = run("pgrep", "-f", str(APP / "Contents/MacOS/Underpressured"), check=False, capture=True).split()
    return int(out[0]) if out else None


def quit_app() -> None:
    if app_pid() is None:
        return
    run("osascript", "-e", f'tell application id "{BUNDLE_ID}" to quit', check=False)
    for _ in range(50):
        if app_pid() is None:
            return
        time.sleep(0.1)
    # The quit confirmation appears while work is pending. Capture output is disposable.
    pid = app_pid()
    if pid:
        os.kill(pid, 9)
        time.sleep(0.5)


def windows() -> list[dict]:
    pid = app_pid()
    if pid is None:
        return []
    return json.loads(run(str(WINDOWS_TOOL), str(pid), capture=True) or "[]")


def all_windows() -> list[dict]:
    """Every process: the sandboxed open panel and popup menus are drawn by other processes."""
    return json.loads(run(str(WINDOWS_TOOL), "0", capture=True) or "[]")


def window_by_id(window_id: int) -> dict:
    for window in windows():
        if window["id"] == window_id:
            return window
    raise RuntimeError(f"Window {window_id} is gone.")


def resize_window(width: int, height: int) -> None:
    jxa(f"p.windows[0].size = [{width}, {height}];")
    time.sleep(1.0)


def main_window() -> dict:
    for _ in range(50):
        for window in windows():
            if window["layer"] == 0 and round(window["w"]) == WINDOW_W:
                return window
        time.sleep(0.2)
    raise RuntimeError("The main window did not appear.")


def reset_settings(locale: str, export_folder: Path) -> None:
    language, region = LOCALES[locale]
    defaults("delete", BUNDLE_ID)
    defaults("write", BUNDLE_ID, "AppleLanguages", "-array", language)
    defaults("write", BUNDLE_ID, "AppleLocale", region)
    defaults("write", BUNDLE_ID, "NSWindow Frame main", f"200 300 {WINDOW_W} {WINDOW_H} 0 0 1470 923 ")
    defaults("write", BUNDLE_ID, "app.underpressured.destination.kind", "exportFolder")
    defaults("write", BUNDLE_ID, "app.underpressured.destination.exportFolderPath", str(export_folder))
    defaults("write", BUNDLE_ID, "notificationsEnabled", "-bool", "false")
    defaults("write", BUNDLE_ID, "bouncesDockOnFinish", "-bool", "true")


def launch() -> dict:
    run("open", "-a", str(APP))
    window = main_window()
    focus()
    time.sleep(1.0)
    return window


def focus() -> None:
    jxa("p.frontmost = true;")
    time.sleep(0.3)


def keystroke(key: str, *modifiers: str) -> None:
    using = ", ".join(f"'{m} down'" for m in modifiers)
    jxa(f"se.keystroke('{key}', {{using: [{using}]}});")
    time.sleep(0.6)


def key_code(code: int) -> None:
    jxa(f"se.keyCode({code});")
    time.sleep(0.4)


def click_identifier(identifier: str) -> None:
    jxa(f"""
const all = p.windows[0].entireContents();
const hit = all.find(e => {{ try {{ return e.attributes.byName('AXIdentifier').value() === '{identifier}'; }} catch (x) {{ return false; }} }});
if (!hit) throw new Error('No element with identifier {identifier}');
hit.click();
""")
    time.sleep(0.8)


def click_radio(index: int) -> None:
    jxa(f"p.windows[0].entireContents().filter(e => e.role() === 'AXRadioButton')[{index}].click();")
    time.sleep(0.8)


def scroll_list_to_end() -> None:
    jxa("""
const areas = p.windows[0].entireContents().filter(e => e.role() === 'AXScrollArea');
const list = areas[areas.length - 1];
const bar = list.scrollBars().find(b => b.orientation() === 'AXVerticalOrientation');
if (!bar) throw new Error('No vertical scroll bar');
bar.value = 1;
""")
    # A lazy list grows as it scrolls, so one jump can stop short of the last row.
    for _ in range(4):
        time.sleep(0.8)
        jxa("""
const areas = p.windows[0].entireContents().filter(e => e.role() === 'AXScrollArea');
areas[areas.length - 1].scrollBars().find(b => b.orientation() === 'AXVerticalOrientation').value = 1;
""")
    time.sleep(2.0)


def open_folder(folder: Path) -> None:
    """Add a folder with File > Open. Open With from Finder is not used: see README, Known issues."""
    focus()
    keystroke("o", "command")
    time.sleep(0.6)
    keystroke("g", "command", "shift")
    jxa(f"se.keystroke({json.dumps(str(folder))});")
    time.sleep(0.5)
    key_code(36)
    time.sleep(1.0)
    key_code(36)


def edit_active_preset() -> None:
    """Choose Presets > Edit Active Preset…, found by position because the menu names are localized."""
    jxa("""
const bar = p.menuBars[0];
const menus = bar.menuBarItems();
let target = null;
for (const item of menus) {
  let items = [];
  try { items = item.menus[0].menuItems(); } catch (x) { continue; }
  if (items.length && items[0].attributes.byName('AXMenuItemCmdChar').value() === '1'
      && items[0].attributes.byName('AXMenuItemCmdModifiers').value() === 0) { target = items; break; }
}
if (!target) throw new Error('Presets menu not found');
const presetCount = target.filter(i => { try { return /^[1-9]$/.test(i.attributes.byName('AXMenuItemCmdChar').value()); } catch (x) { return false; } }).length;
target[presetCount + 2].click();
""")
    time.sleep(1.2)


def capture(window: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    run("screencapture", "-o", "-x", f"-l{window['id']}", str(path))


def capture_region(bounds: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    region = f"{round(bounds['x'])},{round(bounds['y'])},{round(bounds['w'])},{round(bounds['h'])}"
    run("screencapture", "-x", f"-R{region}", str(path))


def capture_with_popover(window: dict, path: Path) -> None:
    """Capture the screen under the main window, so the popover shows, with the window's own corner mask."""
    capture(window, path)
    region = WORK / "region.png"
    bounds = f"{round(window['x'])},{round(window['y'])},{round(window['w'])},{round(window['h'])}"
    run("screencapture", "-x", f"-R{bounds}", str(region))
    run("magick", str(region), str(path), "-compose", "CopyOpacity", "-composite", str(path))


def wait_until_idle(folder: Path, expected_min: int, timeout: float = 120) -> None:
    """Wait until the export folder stops growing. Failed images write no file."""
    start, last, stable_since = time.time(), -1, time.time()
    while time.time() - start < timeout:
        count = sum(1 for p in folder.rglob("*") if p.is_file() and not p.name.startswith("."))
        if count != last:
            last, stable_since = count, time.time()
        elif count >= expected_min and time.time() - stable_since > 3:
            time.sleep(1)
            return
        time.sleep(0.3)
    raise RuntimeError(f"Processing did not finish within {timeout} s ({last} files written).")


def open_menu(identifier: str) -> subprocess.Popen:
    """Press a menu button. System Events can wait until the menu closes, so do not wait for it."""
    script = (f"const p = Application('System Events').processes.whose({{bundleIdentifier: '{BUNDLE_ID}'}})[0];"
              f"p.windows[0].entireContents().find(e => {{ try {{ return e.attributes.byName('AXIdentifier').value() === '{identifier}'; }} catch (x) {{ return false; }} }}).click();")
    proc = subprocess.Popen(["osascript", "-l", "JavaScript", "-e", script],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    return proc


def open_settings() -> dict:
    before = {w["id"] for w in windows()}
    keystroke(",", "command")
    time.sleep(1.5)
    settings = [w for w in windows() if w["id"] not in before and w["layer"] == 0]
    if not settings:
        raise RuntimeError("The Settings window did not appear.")
    return settings[0]


def shooter(locale: str, appearance: str, only: set[str], written: list[Path]):
    out_dir = ROOT / "docs/store/site" / locale / appearance
    def shot(name: str, window: dict, popover: bool = False) -> None:
        if only and name not in only:
            return
        path = out_dir / f"{name}.png"
        (capture_with_popover if popover else capture)(window, path)
        written.append(path)
        print(f"  {path.relative_to(ROOT)}", flush=True)
    return shot


MAIN_SHOTS = [name for name in SHOTS if name not in ("12-grant-access", "15-settings-updates")]


def capture_pass(locale: str, appearance: str, only: set[str]) -> list[Path]:
    use_variant("capture")
    out_dir = ROOT / "docs/store/site" / locale / appearance
    export = WORK / f"{locale}-{appearance}" / "Optimized"
    shutil.rmtree(export.parent, ignore_errors=True)
    export.mkdir(parents=True)
    want = lambda name: not only or name in only
    written: list[Path] = []
    def shot(name: str, window: dict, popover: bool = False) -> None:
        if not want(name):
            return
        path = out_dir / f"{name}.png"
        (capture_with_popover if popover else capture)(window, path)
        written.append(path)
        print(f"  {path.relative_to(ROOT)}", flush=True)

    quit_app()
    reset_settings(locale, export)
    window = launch()
    shot("01-empty", window)

    keystroke("2", "command")
    shot("02-preset-web", window)

    # The popover is taller than the main window, so this shot uses a 1140x600 pt window
    # (2280x1200 px, the image slot in Sketch frame 4).
    keystroke("4", "command")
    resize_window(POPOVER_W, POPOVER_H)
    edit_active_preset()
    shot("03-preset-popover", window_by_id(window["id"]), popover=True)
    key_code(53)
    resize_window(WINDOW_W, WINDOW_H)
    keystroke("1", "command")

    open_folder(TRIP)
    time.sleep(1.3)
    shot("04-processing", window)
    trip_count = len(list(TRIP.glob("*.jpg")))
    wait_until_idle(export, trip_count)
    shot("05-finished", window)

    defaults("write", BUNDLE_ID, "showsRowPreviews", "-bool", "false")
    time.sleep(1.5)
    shot("06-finished-no-previews", window)
    defaults("write", BUNDLE_ID, "showsRowPreviews", "-bool", "true")
    time.sleep(1.5)

    # Rows load their thumbnail once, when they first appear. Delete the last output, then scroll to it.
    outputs = sorted(p for p in export.rglob("*.jpg"))
    if outputs:
        outputs[-1].unlink()
    scroll_list_to_end()
    shot("07-missing-output", window)

    click_identifier("clear-history")
    open_folder(MIXED)
    readable = len([p for p in MIXED.glob("*.jpg") if p.name != "damaged.jpg"])
    wait_until_idle(export, trip_count - 1 + readable)
    click_identifier("outcome-filter-failed")
    shot("08-filter-failed", window)

    click_identifier("clear-history")
    click_radio(0)
    shot("09-replace-originals", window)
    click_radio(1)

    if want("11-export-folder-menu"):
        menu = open_menu("export-folder")
        shot("11-export-folder-menu", window_by_id(window["id"]), popover=True)
        key_code(53)
        menu.kill()
        time.sleep(0.5)

    # The Web preset keeps the original format, and the app cannot write HEIC, so every row is skipped.
    if want("13-conversion-hint"):
        keystroke("2", "command")
        open_folder(HEIC)
        time.sleep(4)
        shot("13-conversion-hint", window)
        click_identifier("clear-history")
        keystroke("1", "command")

    if want("10-settings-general") or want("14-settings-support"):
        settings = open_settings()
        shot("10-settings-general", settings)
        jxa("p.windows[0].toolbars[0].buttons[1].click();")
        time.sleep(1.0)
        shot("14-settings-support", window_by_id(settings["id"]))
    quit_app()
    return written


def mas_pass(locale: str, appearance: str, only: set[str]) -> list[Path]:
    """Shot 12: the sandboxed build asks for the folder of a dropped HEIC file before it writes a JPEG beside it.

    The sandbox keeps preferences in the app container, so the language comes from launch arguments and
    the window size and destination are set through the UI.
    """
    use_variant("mas")
    written: list[Path] = []
    shot = shooter(locale, appearance, only, written)
    language, region = LOCALES[locale]
    quit_app()
    run("open", "-a", str(APP), "--args", "-AppleLanguages", f"({language})", "-AppleLocale", region)
    for _ in range(50):
        if any(w["layer"] == 0 and w["w"] > 400 for w in windows()):
            break
        time.sleep(0.2)
    focus()
    resize_window(WINDOW_W, WINDOW_H)
    keystroke("1", "command")
    click_radio(0)
    before = {w["id"] for w in all_windows()}
    open_folder(sorted(HEIC.glob("*.heic"))[0])
    panel = None
    for _ in range(50):
        new = [w for w in all_windows() if w["id"] not in before and w["layer"] == 0 and w["h"] > 200]
        if new:
            panel = new[0]
            break
        time.sleep(0.2)
    if panel is None:
        raise RuntimeError("The folder access panel did not appear.")
    time.sleep(1.0)
    # Icon view and no sidebar, so the panel shows only the sample folder and none of the user's folders.
    # The panel remembers both. The sidebar is the window's only outline, so toggle it only when it shows.
    keystroke("1", "command")
    if jxa("p.windows[0].entireContents().some(e => { try { return e.role() === 'AXOutline'; } catch (x) { return false; } })") == "true":
        keystroke("s", "command", "control")
    time.sleep(1.0)
    panel = next((w for w in all_windows() if w["id"] == panel["id"]), panel)
    shot("12-grant-access", panel)
    key_code(53)
    quit_app()
    return written


def direct_pass(locale: str, appearance: str, only: set[str]) -> list[Path]:
    """Shot 15: Settings > General in the GitHub build, scrolled to the Updates section."""
    use_variant("direct")
    written: list[Path] = []
    shot = shooter(locale, appearance, only, written)
    quit_app()
    reset_settings(locale, WORK / f"{locale}-{appearance}-direct")
    # Automatic checks on, with a recent check time so Sparkle does not check at launch.
    defaults("write", BUNDLE_ID, "SUEnableAutomaticChecks", "-bool", "true")
    defaults("write", BUNDLE_ID, "SUHasLaunchedBefore", "-bool", "true")
    defaults("write", BUNDLE_ID, "SULastCheckTime", "-date", time.strftime("%Y-%m-%d %H:%M:%S +0000", time.gmtime()))
    launch()
    settings = open_settings()
    jxa("""
const area = p.windows[0].entireContents().find(e => e.role() === 'AXScrollArea');
area.scrollBars().find(b => b.orientation() === 'AXVerticalOrientation').value = 1;
""")
    time.sleep(1.0)
    shot("15-settings-updates", window_by_id(settings["id"]))
    quit_app()
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("locale", choices=sorted(LOCALES))
    parser.add_argument("--appearance", choices=["light", "dark", "both"], default="both")
    parser.add_argument("--skip-build", action="store_true", help="Reuse the last capture build.")
    parser.add_argument("--only", default="", help=f"Comma-separated shot names: {', '.join(SHOTS)}")
    args = parser.parse_args()
    only = {name for name in args.only.split(",") if name}
    if unknown := only - set(SHOTS):
        parser.error(f"Unknown shots: {', '.join(sorted(unknown))}")

    passes = [(capture_pass, "capture", set(MAIN_SHOTS)), (mas_pass, "mas", {"12-grant-access"}),
              (direct_pass, "direct", {"15-settings-updates"})]
    passes = [entry for entry in passes if not only or only & entry[2]]
    for _, variant, _ in passes:
        if not args.skip_build or not variant_paths(variant)[2].exists():
            build(variant)
    build_windows_tool()
    dismiss_crash_alerts()
    prepare_folders()
    appearances = ["light", "dark"] if args.appearance == "both" else [args.appearance]
    written: list[Path] = []
    try:
        for appearance in appearances:
            print(f"{args.locale} {appearance}:", flush=True)
            with system_appearance(appearance == "dark"):
                for capture_variant, _, _ in passes:
                    written += capture_variant(args.locale, appearance, only)
    finally:
        for variant in VARIANTS:
            use_variant(variant)
            quit_app()
            defaults("delete", BUNDLE_ID)
        cleanup_folders()
    print(f"Wrote {len(written)} screenshots.")


if __name__ == "__main__":
    main()
