# 📥 Downloads Cleaner: a Fenn plugin

Your Downloads folder by age (fresh, forgotten, expired), with cleanup to the Recycle Bin and sorting by type.

*[Leer en español](README.es.md)*

Plugin for the [Fenn](https://fenn.click) notch (Windows). Plugin id: `vd-descargas`.

## What it does

It groups everything in Downloads by when you downloaded it or last opened it:

- 🟢 **Fresh**: less than 7 days.
- 🟡 **Forgotten**: from 7 days up to the limit.
- 🔴 **Expired**: more than 30 days (configurable: 14, 30, 60 or 90).

Each group shows how many items it has and **how much it weighs** (folders count too).

- **Click** a fresh or forgotten file to open it.
- **Double click** an expired one to send it to the **Recycle Bin**.
- **"Expired to Recycle Bin"**: cleans them all at once (with confirmation).
- **"Sort by type"**: moves loose files into `Images`, `Videos`, `Music`, `Documents`,
  `Archives`, `Installers`, `Code` and `Other` (Spanish names on a Spanish interface). It skips anything
  still downloading, and **↺** puts it all back.
- The tile tells you how many GB of expired files you have.

## Details

- It never deletes anything permanently: everything goes to the **Recycle Bin**.
- It finds your real Downloads folder even if you moved it to another drive.

## Language

The interface is in **English** and **Spanish**. It follows your Windows display language
(Spanish if Windows is in Spanish, English otherwise), and you can switch it any time with the
**English / Español** chips at the bottom of the plugin's page.

## Requirements

- Windows 10 or 11 with [Fenn](https://fenn.click) 0.6 or later.
- [Python 3.8+](https://www.python.org/downloads/windows/) available as `python` on the PATH.
- Nothing else: it only uses Python's standard library.

## Install

**From Fenn (recommended)**

1. In Fenn, open **Plugins** and choose to install from a GitHub link.
2. Paste this repository's address: `https://github.com/adrielmajo/fenn-descargas-caducadas`.
3. Accept the notice: plugins run with your permissions, like any program.

**By hand**

1. Download the ZIP of the latest version (**Releases**) or click **Code → Download ZIP**.
2. Copy the folder to `%APPDATA%\Fenn\plugins\vd-descargas` (the folder must be named `vd-descargas`).
3. Fenn picks it up within a few seconds. If not, restart Fenn.

To uninstall, delete `%APPDATA%\Fenn\plugins\vd-descargas` and its data in `%APPDATA%\Fenn\plugin-data\vd-descargas`.

## Files

| File | What for |
|---|---|
| `LICENSE` | GNU GPL v3.0 |
| `README.es.md` | This document in Spanish |
| `README.md` | This document |
| `THIRD-PARTY-NOTICES.txt` | MIT license of the `fenn.py` SDK |
| `fenn.py` | Fenn's Python plugin SDK (MIT) |
| `i18n.py` | English / Spanish interface texts |
| `main.py` | The plugin (logic and notch views) |
| `plugin.toml` | Manifest Fenn reads (name, icon, command, size) |
| `win.py` | Windows helpers with ctypes (windows, idle time, clipboard, Recycle Bin) |

## Privacy

Everything stays on your PC. No network connections.

## License

Code under **GNU GPL v3.0** (see [LICENSE](LICENSE)). `fenn.py` is Fenn's plugin SDK,
distributed under the MIT license (see [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)).

Unofficial plugin: not affiliated with Fenn or its authors.
