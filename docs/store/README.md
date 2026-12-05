# Mac App Store listing

This folder holds the Mac App Store text, the store screenshots and the site screenshots for every language.
English (`en-US`) is the source. The other languages are `de-DE`, `es-ES`, `fr-FR`, `pt-BR`, `ja`, `zh-Hans` and `ar-SA`.

| Path | Contents | Edited by |
| --- | --- | --- |
| `metadata.md` | Version, copyright, categories, URLs and App Review notes. The same in every language. The upload skips the review notes. | Hand |
| `<locale>/listing.md` | Name, subtitle, promotional text, description, keywords and What's New. | Hand |
| `<locale>/captions.md` | Headline and subtitle for each of the 7 store screenshots. | Hand |
| `screenshots/<locale>/` | The 7 store screenshots, exported from Sketch at 2880×1800. fastlane uploads this folder. | Sketch export |
| `site/<locale>/{light,dark}/` | 10 plain window captures for the site. The light set is also the input for the Sketch frames. | `capture.py` |
| `apple-listing.md` | All listings in one file, with character counts. | `store.py generate` |

Do not edit `apple-listing.md` or anything in `build/store/`. Generate them.

## Text

Each source file uses level-two headings (`## Name`) as field names, and the text below a heading is the value.
Keep the headings unchanged, because the scripts find fields by heading.
Write keywords on one line, separated by commas with no spaces. Don't repeat the app name in them.

Limits: name and subtitle 30 characters, promotional text 170, description and What's New 4000, keywords 100.
Caption limits are a first filter only: headline 34, subtitle 80, the `06 facts` line 90. A full-width (CJK) character counts as 2.
The Sketch frame is the real test of whether a caption fits.

Translations follow the app's terms. See [translations](../translations.md). Do not translate `Underpressured`, JPEG, PNG or other format names.
Run each translated text through the humanizer skill for its language:
`humanizer` (en-US), `humanizer-de`, `humanizer-es`, `humaniseur-fr`, `humanizer-pt-br`, `humanizer-ja`, `humanizer-zh` and `humanizer-ar-msa`.

```bash
python3 scripts/store/store.py check --locale de-DE --text-only
```

```bash
python3 scripts/store/store.py generate
```

```bash
python3 scripts/store/store.py check
```

`check` without `--locale` also checks the screenshots of every language and that `apple-listing.md` is current.

## Screenshots

### Capture the app

```bash
python3 scripts/store/capture.py de-DE
```

The script builds the App Store target in Release with the bundle ID `app.underpressured.Underpressured.capture`, the display name Underpressured and no sandbox.
So it never reads or changes the settings of an installed Underpressured or of a Debug build, and the Settings window has no Developer section.
It sets the app language and region, opens sample folders with File › Open, and captures 15 windows in light and then in dark appearance.
Two more builds cover what the main build can't show:

- `…capture.mas`: the App Store target with the sandbox, for the folder access panel (`12-grant-access`). The sandbox keeps preferences in the app container, so the script sets the language with launch arguments and the window size and destination through the UI.
- `…capture.direct`: the GitHub target with Sparkle, for the Updates section (`15-settings-updates`). The script re-signs it ad-hoc without the hardened runtime, because library validation rejects the Sparkle framework in an ad-hoc signed app.

The script builds only the variants that the selected shots need.
Captures are 2x: the main window is 1760×880 px, the size of the window slot in the Sketch frames.

Before the first run:

- Allow the app that runs the script (Terminal or Claude) in System Settings › Privacy & Security › **Accessibility** and **Screen Recording**.
- Close other windows over the left half of the main display. The preset popover capture reads that area of the screen.

What the script changes on your Mac, and undoes:

- The dark pass switches the macOS appearance to Dark, then switches it back, even if the script fails. Use `--appearance light` to skip it.
- It reads `~/Pictures/Trip photos`. If the folder is missing, the script copies it from `tmp/collection/Trip photos` and deletes it at the end. If the folder exists with other files, the script stops.
- It creates `~/Pictures/More photos` with 10 sample photos and one damaged file, and deletes it at the end.
- It creates `~/Pictures/Underpressured samples/Trip photos` with HEIC copies of three Trip photos, and deletes it at the end. The access panel then shows a folder named Trip photos in icon view, with the sidebar hidden, so it shows none of your own folders.
- Results go to `build/store/capture-work/`, because every run uses Export Copies. The source photos never change.

Options: `--appearance light|dark|both`, `--skip-build` to reuse the last build, `--only 05-finished,07-missing-output` to keep only some shots (the script still runs every step).

| Capture | Shows |
| --- | --- |
| `01-empty` | Empty window, Balanced JPEG, Export Copies |
| `02-preset-web` | Web preset active (⌘2) |
| `03-preset-popover` | Screenshots PNG preset editor (Presets › Edit Active Preset…), in a 2280×1200 px window so the popover fits |
| `04-processing` | `Trip photos` while it runs |
| `05-finished` | Finished batch with previews and total savings |
| `06-finished-no-previews` | The same batch with Settings › File List previews off |
| `07-missing-output` | Last row's output deleted: the "no longer available" icon |
| `08-filter-failed` | `More photos` with the Failed filter on |
| `09-replace-originals` | Replace Originals with Move original to Trash |
| `10-settings-general` | Settings › General: Notifications (Dock bounce, background-only) and File List |
| `11-export-folder-menu` | Export Copies with the Export folder menu open |
| `12-grant-access` | Sandboxed build: Balanced JPEG, Replace Originals, one HEIC file opened, and the panel that asks for access to its folder |
| `13-conversion-hint` | Web preset (Original output) with three HEIC files skipped: "Can't write HEIC yet" |
| `14-settings-support` | Settings › Support with every link |
| `15-settings-updates` | GitHub build: Settings › General scrolled to Updates, with automatic checks on |

Known issues:

- Open With and folders passed to `open -a` currently close the main window on this branch, so the script uses File › Open.
- Notifications stay off during capture, so macOS asks for no permission. `10-settings-general` shows the notification toggle off.

### Build the store frames in Sketch

`underpressured.sketch` has one page per language: `MAS` for en-US and `MAS · <locale>` for the others.
`MAS 1.1 (archive)` keeps the 1.1 frames. Don't change it.

| Frame | Window image (from `site/<locale>/light/`) | Captions |
| --- | --- | --- |
| `1 · Savings` | `05-finished` | `01 headline`, `01 subtitle` |
| `2 · Presets` | `01-empty` | `02 …` |
| `3 · Drop a folder` | `01-empty` | `03 …` (the `Trip photos` folder label stays in English) |
| `4 · Preset editor` | `03-preset-popover` (layer `Screenshot popover`, 2280×1200) | `04 …` |
| `5 · Replace or export` | `01-empty` | `05 …` |
| `6 · Free. Private. Native.` | No window. App icon. | `06 headline`, `06 subtitle`, `06 facts` |
| `7 · Previews` | `05-finished`, enlarged 1.4× | `07 …` |

For a new language, duplicate the `MAS` page, rename it `MAS · <locale>`, replace each `Screenshot` image and each text layer, and move the highlight outlines in frames 2 and 5 to fit the localized controls.
The headline font, Cherry Bomb One, has Latin glyphs only. For `ja`, `zh-Hans` and `ar-SA`, set the headline to Hiragino Sans W8, PingFang SC Semibold or SF Arabic Heavy, and the subtitle to Hiragino Sans W6, PingFang SC Medium or SF Arabic Semibold. Keep the layout centered, and don't mirror it for Arabic.
Check every frame with a Sketch screenshot: no clipped, overflowing or hyphenated text.

Export each frame at 1x into `screenshots/<locale>/` with the names from `store.py` (`01-savings` … `07-previews`).
A tested Sketch script for one frame. Replace `<REPO>` with the absolute path of your checkout, because Sketch needs an absolute output path:

```javascript
const sketch = require('sketch');
const doc = sketch.getSelectedDocument();
const frame = sketch.find('#<FRAME-ID>', doc)[0];
sketch.export(frame, { formats: 'png', scales: '1', output: '<REPO>/docs/store/screenshots/<locale>', filename: '07-previews.png', overwriting: true });
console.log(JSON.stringify({ ok: true }));
```

## Upload at release time

Not run yet. Do these steps when version 1.2.0 is in App Store Connect.

The upload uses [fastlane deliver](https://docs.fastlane.tools/actions/deliver/). It updates only the public fields of the version: the listing text, URLs, copyright, categories and screenshots. It does not upload a build, change App Review information or the release type, or submit for review.

1. In App Store Connect, create the macOS version from `metadata.md` (1.2.0) and select its build.
2. Make an App Store Connect API key (Users and Access › Integrations). Make the fastlane key file from it in an ignored or external folder, with mode `0600`. fastlane needs the key text in the `key` field. It does not read a key path from this file.

   ```bash
   umask 077 && python3 -I -c 'import json,sys; json.dump({"key_id": sys.argv[1], "issuer_id": sys.argv[2], "key": open(sys.argv[3]).read()}, open(sys.argv[4], "w"))' KEYID ISSUER-ID /absolute/path/AuthKey_KEYID.p8 /absolute/path/asc-key.json
   ```

3. Check and print the command without uploading:

   ```bash
   python3 scripts/store/store.py upload --api-key-json /absolute/path/asc-key.json --dry-run
   ```

4. Upload:

   ```bash
   python3 scripts/store/store.py upload --api-key-json /absolute/path/asc-key.json
   ```

   Add `--skip-screenshots` to upload text only. The upload stops if `check` finds a problem in the text or the store screenshots. The site captures are not uploaded, so they do not stop it.
5. In App Store Connect, fill in App Review Information: the contact, and the notes from `metadata.md`. Choose the release type. Check every language, then submit for review there.
