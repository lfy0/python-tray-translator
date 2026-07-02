# Python Tray Translator

Python + PyQt5 cross-platform tray translator prototype.

## Stack

- UI and tray: PyQt5
- AI request: Python standard library `urllib`
- Settings: local JSON
- History: SQLite
- Global hotkey: `keyboard`
- Packaging: PyInstaller

This project targets your current Python 3.7 environment. PySide6/PyQt6 are not recommended for this old runtime, so the app uses PyQt5.

## Install

For your current PyCharm virtualenv:

```bat
cd /d D:\workspace\tr\python-tray-translator
install_venv_deps.bat
```

Manual install:

```bat
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m pip install -r requirements.txt
```

If pip tries to build `PyQt5-sip` from source and asks for Microsoft Visual C++ Build Tools, use:

```bat
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
```

## Run

```bat
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe D:\workspace\tr\python-tray-translator\app.py
```

## Features

- L1: System tray / macOS status bar resident app
- L1: Click tray icon to show translator window
- L1: First popup opens centered; after dragging, it reopens at the saved position
- L1: Drag the top area of the frameless window to move it
- L1: Rounded outer window border and rounded inner controls
- L1: Configure AI API Key, Base URL, model, and prompt template
- L1: Switch app text between English and Chinese in settings
- L1: Hide window after focus leaves; `Esc` also hides it
- L2: Optional start at login setting, disabled by default
- Input button: `Clear` clears the source text
- Translation buttons: `T+C` means translate and copy, `T` means translate only
- Prompt placeholders: `%%text%%` is source text, `%%from%%` is source language, `%%to%%` is target language
- L2: Local SQLite translation history; click a history item to copy its translation
- L2: Global hotkey, default `Ctrl+Alt+T`

## AI API

The app supports two compatible API styles.

MiniMax Anthropic-compatible default:

```text
Base URL: https://api.minimaxi.com/anthropic/v1
Model: MiniMax-M2.7-highspeed
POST {base_url}/messages
```

OpenAI-compatible:

```text
POST {base_url}/chat/completions
Authorization: Bearer {api_key}
```

You can change Base URL and Model in settings.

## Package

### Build Installer

Recommended Windows release flow:

1. PyInstaller builds `TrayTranslator.exe`
2. Inno Setup packages it into an installer
3. The installer lets users choose the install directory
4. The installer shows the runtime data/cache directory

Install Inno Setup 6 first:

```text
https://jrsoftware.org/isinfo.php
```

Make sure this file exists after installation:

```text
C:\Program Files (x86)\Inno Setup 6\ISCC.exe
```

Then run:

```bat
cd /d D:\workspace\tr\python-tray-translator
build_installer.bat
```

The build script generates `assets\tray_translator.ico` from the same green `T` design used by the tray icon. PyInstaller embeds that icon into the exe, and Inno Setup uses the same exe icon for Start Menu and desktop shortcuts.

The build script also normalizes the Inno Setup script as UTF-8 with BOM so the Chinese installer text displays correctly.

If Inno Setup is installed in a custom location, pass the compiler path manually:

```bat
set "ISCC_EXE=D:\Tools\Inno Setup 6\ISCC.exe"
build_installer.bat
```

Installer output:

```text
D:\workspace\tr\python-tray-translator\installer-output\TrayTranslatorSetup.exe
```

Installer script:

```text
D:\workspace\tr\python-tray-translator\installer\TrayTranslator.iss
```

During installation, users can choose the install directory. The default install directory is:

```text
C:\Program Files\Tray Translator\
```

Because the installer uses current-user privileges, Windows may also choose the per-user Program Files location depending on system policy:

```text
C:\Users\<user>\AppData\Local\Programs\Tray Translator\
```

### Build Portable Exe Only

Install packaging dependency first:

```bat
cd /d D:\workspace\tr\python-tray-translator
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m pip install pyinstaller==5.13.2
```

Build a single exe:

```bat
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe make_icon.py
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m PyInstaller --noconsole --onefile --clean --name TrayTranslator --icon assets\tray_translator.ico app.py
```

Build output:

```text
D:\workspace\tr\python-tray-translator\dist\TrayTranslator.exe
```

PyInstaller intermediate files:

```text
D:\workspace\tr\python-tray-translator\build\
D:\workspace\tr\python-tray-translator\TrayTranslator.spec
```

If you want a folder-style build instead of one single exe, remove `--onefile`:

```bat
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe make_icon.py
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m PyInstaller --noconsole --clean --name TrayTranslator --icon assets\tray_translator.ico app.py
```

Folder-style output:

```text
D:\workspace\tr\python-tray-translator\dist\TrayTranslator\
```

## Runtime Data

The app stores user settings and history under Windows `%APPDATA%`:

```text
C:\Users\admin\AppData\Roaming\PythonTrayTranslator\
```

Files:

```text
C:\Users\admin\AppData\Roaming\PythonTrayTranslator\settings.json
C:\Users\admin\AppData\Roaming\PythonTrayTranslator\history.sqlite3
```

For a `--onefile` build, Windows extracts temporary runtime files under `%TEMP%` while the app is running, but your real app data still stays in `%APPDATA%\PythonTrayTranslator`.

The Inno Setup installer displays this runtime data directory during installation. It does not delete this directory on uninstall, so user settings and translation history can survive reinstalling.

## Start At Login

The setting is disabled by default. If enabled in Settings, Windows stores the startup command here:

```text
HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
Name: PythonTrayTranslator
```

For a packaged exe, the value points to the current `TrayTranslator.exe`. For source-mode development, it points to your Python interpreter plus `app.py`.
