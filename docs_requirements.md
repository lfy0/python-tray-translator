# Requirements And Stack

## Goal

Build a cross-platform tray translator:

- Windows: resident system tray app
- macOS: resident status bar app near battery/network icons
- Click icon to show a small input window
- Chinese input returns English meaning
- English input returns Chinese meaning
- Translation uses the user's AI API Key

## L1

| Requirement | Python implementation |
| --- | --- |
| Resident tray/status icon | PyQt5 `QSystemTrayIcon` |
| Click to show translator UI | Tray `activated` event |
| Configure AI Key | Local JSON settings |
| Hide when clicking elsewhere | Hide after focus leaves |

## L2

| Requirement | Python implementation |
| --- | --- |
| Start at login | Windows registry / macOS LaunchAgent |
| Global hotkey | `keyboard` or platform-native API |
| Local history | SQLite |

## Recommended Stack

Your current runtime is Python 3.7. Recommended stack:

```text
Python 3.7
PyQt5
urllib
sqlite3
JSON settings
PyInstaller
```

PySide6/PyQt6 are not recommended here because Python 3.7 is too old for current Qt bindings.

## Roadmap

1. Finish L1: tray, popup, settings, translation, hide-on-blur
2. Improve popup positioning on Windows and macOS
3. Add start-at-login option
4. Add configurable global hotkey
5. Add searchable/copyable/deletable history
6. Package Windows exe and macOS app
