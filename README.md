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

Install packaging dependency first:

```bat
cd /d D:\workspace\tr\python-tray-translator
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m pip install pyinstaller==5.13.2
```

Build a single exe:

```bat
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m PyInstaller --noconsole --onefile --clean --name TrayTranslator app.py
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
C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe -m PyInstaller --noconsole --clean --name TrayTranslator app.py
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
