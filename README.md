# Do Something

Fullscreen fake-busy hacker workspace. Covers every monitor. Type a seed
phrase and the hex of that phrase scrambles the colors, the copy, the
shapes, the radar contacts, and the IP ranges.

Move the mouse or press a key to quit.

![Do Something icon](share/icon.svg)

![Do Something — System Check seed](share/screenshot.png)

## Quick start

### Linux (AppImage)

Download `Do_Something-x86_64.AppImage` from
[Releases](https://github.com/dedrixG/do-something/releases), then:

```bash
chmod +x Do_Something-x86_64.AppImage
./Do_Something-x86_64.AppImage
```

`chmod +x` is normal on Linux: browsers save a regular file, not a program.

### Windows

Download `DoSomething.exe` from
[Releases](https://github.com/dedrixG/do-something/releases) and double-click.
`DoSomething-windows.zip` on the same page is a bundled Windows build.

To install as a screensaver, use `DoSomething.scr` from the same release:
right-click → **Install**. Windows then calls:

| Flag | Meaning |
| --- | --- |
| `/s` | Fullscreen. Uses the saved seed, or `System Check` when none is saved. Does not ask. |
| no flag | Seed prompt, then fullscreen. The answer is saved. |
| `/c` | Seed prompt (saved for next time) |
| `/p <HWND>` | Preview (ignored; exits) |

`--seed` and `--smoke` leave the saved seed alone.

The build is unsigned. SmartScreen may show “Windows protected your PC” —
**More info → Run anyway**. That is expected for a hobby release.

## Seeds

A normal launch opens a **SEED** prompt. `/s` does not: it uses the saved seed, or `System Check`. Examples:

- `System Check` — teal/gold, pyramids, `25.11.*`, `system-check.local`
- `Bed time` — purple/green, needles, `51.193.*`, radar `BED-…`

Same phrase always produces the same world. Skip the prompt with
`--seed "Bed time"`.

The default look is still the seed-generated palette. The seed prompt
also offers **Seed** and **Dedrix** chips. Dedrix uses the Dedrix Lab
palette (obsidian, royal purple, violet, gold) with card panels, a Start
button, and status badges. Pass `--theme dedrix` to skip the chips, or
`--theme seed` to keep the generated look. `/s` reuses the saved theme
when one exists.

## From source

Needs Python 3.10+ and [PySide6](https://pypi.org/project/PySide6/).
PySide6 comes from pip (`pip install -r requirements.txt`) on every
non-Fedora system. `dnf install python3-pyside6` is the Fedora shortcut.

```bash
git clone https://github.com/dedrixG/do-something.git
cd do-something
```

### Linux (dnf)

```bash
sudo dnf install python3-pyside6
chmod +x start.sh
./start.sh
```

### pip

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python do_something.py
```

### Windows (PowerShell or cmd)

Python 3.10 or newer, from <https://www.python.org/downloads/windows/>
or `winget install Python.Python.3.13`. Tick "Add python to PATH", or
use the `py` launcher.

```bat
git clone https://github.com/dedrixG/do-something.git
cd do-something
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python do_something.py
```

`start.bat` does the same (venv, install, run) and passes flags through.
In PowerShell, run `.\start.bat` (PowerShell does not search the current directory).

Useful flags:

```bash
./start.sh --seed "System Check"   # skip the prompt
./start.sh --theme dedrix          # optional Dedrix look
./start.sh --windowed              # one window, not every monitor
./start.sh --dump-screens
./start.sh --version
```

Windows exe:

```bat
DoSomething.exe --seed "System Check"
DoSomething.exe --windowed
DoSomething.exe --dump-screens
DoSomething.exe --version
```

Windows from source:

```bat
.venv\Scripts\python do_something.py --seed "System Check"
start.bat --seed "System Check"
start.bat --windowed
start.bat --dump-screens
start.bat --version
```

Quit: move the mouse, click, or press a key (Esc always works).

## Remote sessions

When the machine is used remotely, the local screens can keep showing Do Something
while you work on a separate (for example virtual) output:

- `--skip-screens PATTERNS` leaves matching screens uncovered. Default `Virtual-*`
  (KDE virtual outputs). Also `$DO_SOMETHING_SKIP_SCREENS`; pass `''` to cover all.
- `--stream-lock` starts locked: no input quits it, not even Esc.
- On Linux/macOS, `SIGUSR1` locks and `SIGUSR2` unlocks a running instance. A
  process that supports this writes `$XDG_RUNTIME_DIR/do-something/<pid>.lockable`;
  older builds have no handler and SIGUSR1 would end them, so check for the marker
  before signalling.

## Packaging

```bash
# Linux AppImage (x86_64)
./scripts/build-appimage.sh

# Windows .exe / .scr (on Windows)
scripts\build-windows.bat
```

GitHub Actions builds both on `v*` tags and publishes a Release.
Releases are built from `v*` tags, so the newest tagged build may not
include features on main.

## License

MIT
