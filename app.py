import json
import os
import sqlite3
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request

try:
    from PyQt5.QtCore import QPoint, Qt, QTimer, pyqtSignal, QObject
    from PyQt5.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
    from PyQt5.QtWidgets import (
        QAction,
        QApplication,
        QCheckBox,
        QComboBox,
        QDialog,
        QFrame,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QListWidget,
        QListWidgetItem,
        QMenu,
        QMessageBox,
        QPushButton,
        QSystemTrayIcon,
        QTabWidget,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )
except ModuleNotFoundError as exc:
    if exc.name == "PyQt5":
        print("Missing dependency: PyQt5")
        print("Install it with:")
        print(
            r"C:\Users\admin\PycharmProjects\pythonProject\venv\Scripts\python.exe "
            r"-m pip install -r D:\workspace\tr\python-tray-translator\requirements.txt"
        )
        sys.exit(1)
    raise


APP_NAME = "PythonTrayTranslator"
DEFAULT_BASE_URL = "https://api.minimaxi.com/anthropic/v1"
DEFAULT_MODEL = "MiniMax-M2.7-highspeed"
DEFAULT_PROMPT_TEMPLATE = (
    "Translate the following text from %%from%% to %%to%%. "
    "Return only the translation.\n\n%%text%%"
)

I18N = {
    "en": {
        "app_title": "Tray Translator",
        "settings": "Settings",
        "api_key": "API Key",
        "api_key_placeholder": "Leave empty to keep the saved key",
        "base_url": "Base URL",
        "model": "Model",
        "prompt_template": "Prompt Template",
        "prompt_help": "Prompt placeholders: %%text%% = text to translate, %%from%% = source language, %%to%% = target language.",
        "auto_copy": "Auto copy translation result",
        "start_at_login": "Start at login",
        "language": "Language",
        "cancel": "Cancel",
        "save": "Save",
        "input_placeholder": "Chinese -> English, English -> Chinese",
        "result": "Result",
        "result_placeholder": "Translation result appears here",
        "need_key": "Please configure API Key first",
        "ready": "Ready",
        "clear": "Clear",
        "translate": "Translate",
        "translate_copy": "Translate and copy",
        "history": "History",
        "clear_history": "Clear history",
        "drag_tip": "Drag here to move the window",
        "settings_saved": "Settings saved",
        "startup_failed": "Failed to update start-at-login setting",
        "input_cleared": "Input cleared",
        "enter_text": "Please enter Chinese or English",
        "translating": "Translating...",
        "done": "Done",
        "done_copied": "Done and copied",
        "no_history": "No history yet",
        "history_copy_tip": "Click to copy translation",
        "history_copied": "History translation copied",
        "history_cleared": "History cleared",
        "show_translator": "Show translator",
        "quit": "Quit",
        "tray_unavailable": "System tray is not available. The app window will still open.",
        "tray_message": "App is running. Click the tray icon to show or hide the translator.",
        "translate_tab": "Translate",
    },
    "zh": {
        "app_title": "托盘翻译",
        "settings": "设置",
        "api_key": "API Key",
        "api_key_placeholder": "留空表示不修改已保存的 Key",
        "base_url": "Base URL",
        "model": "模型",
        "prompt_template": "提示词模板",
        "prompt_help": "提示词占位符：%%text%% = 需要翻译的内容，%%from%% = 源语言，%%to%% = 目标语言。",
        "auto_copy": "翻译完成后自动复制结果",
        "start_at_login": "开机自动启动",
        "language": "界面语言",
        "cancel": "取消",
        "save": "保存",
        "input_placeholder": "输入中文翻成英文，输入英文翻成中文",
        "result": "结果",
        "result_placeholder": "翻译结果会显示在这里",
        "need_key": "请先配置 API Key",
        "ready": "就绪",
        "clear": "清空",
        "translate": "翻译",
        "translate_copy": "翻译并复制",
        "history": "历史",
        "clear_history": "清空历史",
        "drag_tip": "按住这里拖动窗口",
        "settings_saved": "设置已保存",
        "startup_failed": "开机自启动设置更新失败",
        "input_cleared": "输入已清空",
        "enter_text": "请输入中文或英文",
        "translating": "正在翻译...",
        "done": "完成",
        "done_copied": "已翻译并复制",
        "no_history": "暂无历史记录",
        "history_copy_tip": "点击复制译文",
        "history_copied": "历史译文已复制",
        "history_cleared": "历史记录已清空",
        "show_translator": "显示翻译",
        "quit": "退出",
        "tray_unavailable": "系统托盘不可用，但窗口仍会打开。",
        "tray_message": "应用正在运行，点击托盘图标可显示或隐藏翻译窗口。",
        "translate_tab": "翻译",
    },
}


def tr(settings, key):
    language = settings.get("language") or "en"
    return I18N.get(language, I18N["en"]).get(key, I18N["en"].get(key, key))


def app_data_dir():
    if sys.platform == "win32":
        root = os.environ.get("APPDATA") or os.path.expanduser("~")
        path = os.path.join(root, APP_NAME)
    elif sys.platform == "darwin":
        path = os.path.expanduser("~/Library/Application Support/" + APP_NAME)
    else:
        path = os.path.expanduser("~/.config/" + APP_NAME)
    if not os.path.isdir(path):
        os.makedirs(path)
    return path


def app_launch_command():
    if getattr(sys, "frozen", False):
        return '"{0}"'.format(sys.executable)
    script_path = os.path.abspath(__file__)
    return '"{0}" "{1}"'.format(sys.executable, script_path)


def set_start_at_login(enabled):
    if sys.platform == "win32":
        try:
            import winreg

            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
                if enabled:
                    winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, app_launch_command())
                else:
                    try:
                        winreg.DeleteValue(key, APP_NAME)
                    except FileNotFoundError:
                        pass
            return True
        except Exception:
            traceback.print_exc()
            return False

    if sys.platform == "darwin":
        try:
            launch_agents = os.path.expanduser("~/Library/LaunchAgents")
            if not os.path.isdir(launch_agents):
                os.makedirs(launch_agents)
            plist_path = os.path.join(launch_agents, "com.pythontraytranslator.app.plist")
            if enabled:
                program_args = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(__file__)]
                args_xml = "\n".join(["        <string>{0}</string>".format(arg) for arg in program_args])
                content = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.pythontraytranslator.app</string>
    <key>ProgramArguments</key>
    <array>
{0}
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
""".format(args_xml)
                with open(plist_path, "w", encoding="utf-8") as f:
                    f.write(content)
            elif os.path.exists(plist_path):
                os.remove(plist_path)
            return True
        except Exception:
            traceback.print_exc()
            return False

    return False


def make_tray_icon():
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QColor("#237d6c"))
    painter.setPen(Qt.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 14, 14)

    painter.setPen(QColor("#ffffff"))
    font = QFont("Arial", 27, QFont.Bold)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignCenter, "T")
    painter.end()
    return QIcon(pixmap)


class SettingsStore(object):
    def __init__(self):
        self.path = os.path.join(app_data_dir(), "settings.json")

    def load(self):
        default = {
            "api_key": "",
            "base_url": DEFAULT_BASE_URL,
            "model": DEFAULT_MODEL,
            "prompt_template": DEFAULT_PROMPT_TEMPLATE,
            "window_x": None,
            "window_y": None,
            "language": "en",
            "auto_copy": False,
            "start_at_login": False,
            "global_shortcut": "ctrl+alt+t",
        }
        if not os.path.exists(self.path):
            return default
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            default.update(data)
        except Exception:
            pass
        if not default.get("base_url"):
            default["base_url"] = DEFAULT_BASE_URL
        if not default.get("model"):
            default["model"] = DEFAULT_MODEL
        if not default.get("prompt_template"):
            default["prompt_template"] = DEFAULT_PROMPT_TEMPLATE
        if default.get("language") not in ("en", "zh"):
            default["language"] = "en"
        return default

    def save(self, settings):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)


class HistoryStore(object):
    def __init__(self):
        self.path = os.path.join(app_data_dir(), "history.sqlite3")
        self._ensure()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _ensure(self):
        conn = self._connect()
        try:
            conn.execute(
                """
                create table if not exists history (
                    id integer primary key autoincrement,
                    source text not null,
                    target text not null,
                    direction text not null,
                    created_at integer not null
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def add(self, source, target, direction):
        conn = self._connect()
        try:
            conn.execute(
                "insert into history(source, target, direction, created_at) values (?, ?, ?, ?)",
                (source, target, direction, int(time.time())),
            )
            conn.execute(
                "delete from history where id not in (select id from history order by id desc limit 100)"
            )
            conn.commit()
        finally:
            conn.close()

    def list_recent(self, limit=20):
        conn = self._connect()
        try:
            return conn.execute(
                "select source, target, direction, created_at from history order by id desc limit ?",
                (limit,),
            ).fetchall()
        finally:
            conn.close()

    def clear(self):
        conn = self._connect()
        try:
            conn.execute("delete from history")
            conn.commit()
        finally:
            conn.close()


class TranslatorClient(object):
    def translate(self, text, settings):
        source = text.strip()
        if not source:
            raise ValueError("Please enter text to translate.")
        if not settings.get("api_key"):
            raise ValueError("Please configure your AI API Key first.")

        direction = "zh_to_en" if self._has_chinese(source) else "en_to_zh"
        if direction == "zh_to_en":
            from_lang = "Chinese"
            to_lang = "English"
        else:
            from_lang = "English"
            to_lang = "Chinese"

        prompt = self._build_prompt(source, from_lang, to_lang, settings)

        base_url = (settings.get("base_url") or DEFAULT_BASE_URL).strip().rstrip("/")
        if "/anthropic/" in base_url or base_url.endswith("/anthropic/v1"):
            result = self._translate_anthropic(prompt, settings, base_url)
            return result, direction

        result = self._translate_openai(prompt, settings, base_url)
        return result, direction

    def _build_prompt(self, source, from_lang, to_lang, settings):
        template = settings.get("prompt_template") or DEFAULT_PROMPT_TEMPLATE
        return (
            template.replace("%%text%%", source)
            .replace("%%from%%", from_lang)
            .replace("%%to%%", to_lang)
        )

    def _translate_openai(self, prompt, settings, base_url):
        url = base_url
        if not url.endswith("/chat/completions"):
            url += "/chat/completions"

        payload = {
            "model": settings.get("model") or DEFAULT_MODEL,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": "You are a precise translation engine."},
                {"role": "user", "content": prompt},
            ],
        }
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Authorization": "Bearer " + settings["api_key"],
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "ignore")
            raise RuntimeError("AI service error {0}: {1}".format(exc.code, detail))
        except Exception as exc:
            raise RuntimeError("AI request failed: {0}".format(exc))

        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError("AI returned no translation.")
        result = choices[0].get("message", {}).get("content", "").strip()
        if not result:
            raise RuntimeError("AI returned an empty translation.")
        return result

    def _translate_anthropic(self, prompt, settings, base_url):
        url = base_url
        if not url.endswith("/messages"):
            url += "/messages"

        payload = {
            "model": settings.get("model") or DEFAULT_MODEL,
            "max_tokens": 2048,
            "temperature": 0.2,
            "system": "You are a precise translation engine.",
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        }
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Authorization": "Bearer " + settings["api_key"],
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "ignore")
            raise RuntimeError("AI service error {0}: {1}".format(exc.code, detail))
        except Exception as exc:
            raise RuntimeError("AI request failed: {0}".format(exc))

        content = data.get("content")
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    parts.append(item.get("text", ""))
            result = "\n".join([part.strip() for part in parts if part.strip()])
        elif isinstance(content, str):
            result = content.strip()
        else:
            result = ""

        if not result:
            raise RuntimeError("AI returned an empty translation.")
        return result

    def _has_chinese(self, text):
        for ch in text:
            if "\u4e00" <= ch <= "\u9fff":
                return True
        return False


class AppSignals(QObject):
    translated = pyqtSignal(str, str, str, bool)
    failed = pyqtSignal(str)
    toggle_requested = pyqtSignal()
    settings_changed = pyqtSignal()


class SettingsDialog(QDialog):
    def __init__(self, settings, parent=None):
        super(SettingsDialog, self).__init__(parent)
        self.settings = dict(settings)
        self.resize(540, 460)
        self.setWindowTitle(tr(self.settings, "settings"))

        self.api_key = QLineEdit()
        self.api_key.setEchoMode(QLineEdit.Password)
        self.api_key.setPlaceholderText(tr(self.settings, "api_key_placeholder"))

        self.base_url = QLineEdit(self.settings.get("base_url") or DEFAULT_BASE_URL)
        self.base_url.setPlaceholderText("MiniMax: https://api.minimaxi.com/anthropic/v1")
        self.model = QLineEdit(self.settings.get("model") or DEFAULT_MODEL)
        self.model.setPlaceholderText("MiniMax-M2.7-highspeed")
        self.auto_copy = QCheckBox(tr(self.settings, "auto_copy"))
        self.auto_copy.setChecked(bool(self.settings.get("auto_copy")))
        self.start_at_login = QCheckBox(tr(self.settings, "start_at_login"))
        self.start_at_login.setChecked(bool(self.settings.get("start_at_login")))
        self.language = QComboBox()
        self.language.addItem("English", "en")
        self.language.addItem("中文", "zh")
        index = self.language.findData(self.settings.get("language") or "en")
        self.language.setCurrentIndex(max(0, index))
        self.prompt_template = QTextEdit()
        self.prompt_template.setPlainText(self.settings.get("prompt_template") or DEFAULT_PROMPT_TEMPLATE)
        self.prompt_template.setFixedHeight(120)

        prompt_help = QLabel(tr(self.settings, "prompt_help"))
        prompt_help.setWordWrap(True)

        form = QVBoxLayout()
        form.addWidget(QLabel(tr(self.settings, "language")))
        form.addWidget(self.language)
        form.addWidget(QLabel(tr(self.settings, "api_key")))
        form.addWidget(self.api_key)
        form.addWidget(QLabel(tr(self.settings, "base_url")))
        form.addWidget(self.base_url)
        form.addWidget(QLabel(tr(self.settings, "model")))
        form.addWidget(self.model)
        form.addWidget(QLabel(tr(self.settings, "prompt_template")))
        form.addWidget(prompt_help)
        form.addWidget(self.prompt_template)
        form.addWidget(self.auto_copy)
        form.addWidget(self.start_at_login)

        buttons = QHBoxLayout()
        cancel = QPushButton(tr(self.settings, "cancel"))
        save = QPushButton(tr(self.settings, "save"))
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.accept)
        buttons.addStretch(1)
        buttons.addWidget(cancel)
        buttons.addWidget(save)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addLayout(buttons)

    def values(self):
        if self.api_key.text().strip():
            self.settings["api_key"] = self.api_key.text().strip()
        self.settings["base_url"] = self.base_url.text().strip() or DEFAULT_BASE_URL
        self.settings["model"] = self.model.text().strip() or DEFAULT_MODEL
        self.settings["prompt_template"] = self.prompt_template.toPlainText().strip() or DEFAULT_PROMPT_TEMPLATE
        self.settings["language"] = self.language.currentData() or "en"
        self.settings["auto_copy"] = self.auto_copy.isChecked()
        self.settings["start_at_login"] = self.start_at_login.isChecked()
        return self.settings


class TranslatorWindow(QWidget):
    def __init__(self, settings_store, history_store, signals):
        super(TranslatorWindow, self).__init__()
        self.settings_store = settings_store
        self.history_store = history_store
        self.signals = signals
        self.client = TranslatorClient()
        self.settings = self.settings_store.load()
        self._drag_start = None

        flags = Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_ShowWithoutActivating, False)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.resize(480, 520)

        self.input = QTextEdit()
        self.input.setFixedHeight(120)

        self.result = QTextEdit()
        self.result.setReadOnly(True)

        self.status = QLabel()

        self.clear_input_btn = QPushButton()
        self.clear_input_btn.clicked.connect(self.clear_input)
        self.translate_btn = QPushButton("T")
        self.translate_btn.setFixedWidth(58)
        self.translate_btn.clicked.connect(self.translate)
        self.translate_copy_btn = QPushButton("T+C")
        self.translate_copy_btn.setFixedWidth(58)
        self.translate_copy_btn.clicked.connect(self.translate_and_copy)
        self.settings_btn = QPushButton()
        self.settings_btn.clicked.connect(self.open_settings)
        action_bar = QHBoxLayout()
        action_bar.addWidget(self.settings_btn)
        action_bar.addWidget(self.clear_input_btn)
        action_bar.addStretch(1)
        action_bar.addWidget(self.translate_copy_btn)
        action_bar.addWidget(self.translate_btn)

        self.history_list = QListWidget()
        self.history_list.itemClicked.connect(self.copy_history_item)

        self.tabs = QTabWidget()
        translate_tab = QWidget()
        translate_layout = QVBoxLayout(translate_tab)
        translate_layout.addWidget(self.input)
        translate_layout.addLayout(action_bar)
        self.result_label = QLabel()
        translate_layout.addWidget(self.result_label)
        translate_layout.addWidget(self.result)
        translate_layout.addWidget(self.status)

        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        self.clear_history_btn = QPushButton()
        self.clear_history_btn.clicked.connect(self.clear_history)
        history_layout.addWidget(self.clear_history_btn)
        history_layout.addWidget(self.history_list)
        history_layout.addStretch(1)

        self.tabs.addTab(translate_tab, "")
        self.tabs.addTab(history_tab, "")

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        frame = QFrame()
        frame.setObjectName("card")
        frame_layout = QVBoxLayout(frame)
        self.title = QLabel()
        self.title.setObjectName("title")
        frame_layout.addWidget(self.title)
        frame_layout.addWidget(self.tabs)
        root.addWidget(frame)

        self.setStyleSheet(
            """
            TranslatorWindow { background: transparent; }
            QWidget { font-family: "Microsoft YaHei", "Segoe UI"; font-size: 13px; }
            #card { background: #f8faf7; border: 1px solid #d8e0dc; border-radius: 10px; }
            #title { font-size: 18px; font-weight: 700; color: #17231f; }
            QTextEdit, QLineEdit, QListWidget { background: white; border: 1px solid #ccd8d2; border-radius: 8px; padding: 8px; }
            QPushButton { background: #237d6c; color: white; border: 0; border-radius: 6px; padding: 7px 12px; }
            QPushButton:hover { background: #176d5e; }
            """
        )

        self.signals.translated.connect(self.on_translated)
        self.signals.failed.connect(self.on_failed)
        self.apply_language()
        self.refresh_history()

    def show_translator(self):
        saved_x = self.settings.get("window_x")
        saved_y = self.settings.get("window_y")
        if isinstance(saved_x, int) and isinstance(saved_y, int):
            desktop = QApplication.desktop().availableGeometry()
            max_x = desktop.right() - self.width()
            max_y = desktop.bottom() - self.height()
            x = min(max(saved_x, desktop.left()), max_x)
            y = min(max(saved_y, desktop.top()), max_y)
            self.move(x, y)
        else:
            self.move_to_screen_center()
        self.show()
        self.raise_()
        self.activateWindow()
        self.input.setFocus()

    def move_to_screen_center(self):
        desktop = QApplication.desktop().availableGeometry()
        x = desktop.left() + (desktop.width() - self.width()) // 2
        y = desktop.top() + (desktop.height() - self.height()) // 2
        self.move(max(0, x), max(0, y))

    def focusOutEvent(self, event):
        self.request_hide_if_unfocused()
        super(TranslatorWindow, self).focusOutEvent(event)

    def request_hide_if_unfocused(self, delay=180):
        QTimer.singleShot(delay, self.hide_if_unfocused)

    def hide_if_unfocused(self):
        if not self.isVisible():
            return
        if QApplication.activeModalWidget() is not None:
            return
        if QApplication.activePopupWidget() is not None:
            return

        active = QApplication.activeWindow()
        app_is_active = QApplication.applicationState() == Qt.ApplicationActive
        if app_is_active and active == self:
            return
        if isinstance(active, QDialog):
            return
        self.hide()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.hide()
            return
        super(TranslatorWindow, self).keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and event.pos().y() <= 64:
            self._drag_start = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
            return
        super(TranslatorWindow, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_start is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_start)
            event.accept()
            return
        super(TranslatorWindow, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._drag_start is not None:
            self.save_window_position()
        self._drag_start = None
        super(TranslatorWindow, self).mouseReleaseEvent(event)

    def save_window_position(self):
        self.settings["window_x"] = self.x()
        self.settings["window_y"] = self.y()
        self.settings_store.save(self.settings)

    def apply_language(self):
        self.title.setText(tr(self.settings, "app_title"))
        self.title.setToolTip(tr(self.settings, "drag_tip"))
        self.input.setPlaceholderText(tr(self.settings, "input_placeholder"))
        self.result.setPlaceholderText(tr(self.settings, "result_placeholder"))
        self.settings_btn.setText(tr(self.settings, "settings"))
        self.clear_input_btn.setText(tr(self.settings, "clear"))
        self.translate_btn.setToolTip(tr(self.settings, "translate"))
        self.translate_copy_btn.setToolTip(tr(self.settings, "translate_copy"))
        self.result_label.setText(tr(self.settings, "result"))
        self.clear_history_btn.setText(tr(self.settings, "clear_history"))
        self.tabs.setTabText(0, tr(self.settings, "translate_tab"))
        self.tabs.setTabText(1, tr(self.settings, "history"))
        if self.settings.get("api_key"):
            self.status.setText(tr(self.settings, "ready"))
        else:
            self.status.setText(tr(self.settings, "need_key"))
        self.refresh_history()

    def open_settings(self):
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec_() == QDialog.Accepted:
            new_settings = dialog.values()
            start_at_login_enabled = bool(new_settings.get("start_at_login"))
            startup_synced = set_start_at_login(start_at_login_enabled)
            if not startup_synced:
                new_settings["start_at_login"] = False
            self.settings = new_settings
            self.settings_store.save(self.settings)
            self.apply_language()
            if startup_synced or not start_at_login_enabled:
                self.status.setText(tr(self.settings, "settings_saved"))
            else:
                self.status.setText(tr(self.settings, "startup_failed"))
            self.signals.settings_changed.emit()

    def translate(self):
        self.start_translation(copy_after=False)

    def translate_and_copy(self):
        self.start_translation(copy_after=True)

    def clear_input(self):
        self.input.clear()
        self.status.setText(tr(self.settings, "input_cleared"))
        self.input.setFocus()

    def start_translation(self, copy_after):
        text = self.input.toPlainText().strip()
        if not text:
            self.status.setText(tr(self.settings, "enter_text"))
            return
        self.status.setText(tr(self.settings, "translating"))
        self.set_translate_buttons_enabled(False)
        worker = threading.Thread(target=self._translate_worker, args=(text, copy_after))
        worker.daemon = True
        worker.start()

    def _translate_worker(self, text, copy_after):
        try:
            result, direction = self.client.translate(text, self.settings)
            self.signals.translated.emit(text, result, direction, copy_after)
        except Exception as exc:
            traceback.print_exc()
            self.signals.failed.emit(str(exc))

    def on_translated(self, source, target, direction, copy_after):
        self.result.setPlainText(target)
        self.status.setText(tr(self.settings, "done"))
        self.history_store.add(source, target, direction)
        if copy_after or self.settings.get("auto_copy"):
            QApplication.clipboard().setText(target)
            self.status.setText(tr(self.settings, "done_copied"))
        self.set_translate_buttons_enabled(True)
        self.refresh_history()

    def on_failed(self, message):
        self.status.setText(message)
        self.set_translate_buttons_enabled(True)

    def set_translate_buttons_enabled(self, enabled):
        self.translate_btn.setEnabled(enabled)
        self.translate_copy_btn.setEnabled(enabled)

    def refresh_history(self):
        self.history_list.clear()
        rows = self.history_store.list_recent()
        if not rows:
            item = QListWidgetItem(tr(self.settings, "no_history"))
            item.setFlags(Qt.NoItemFlags)
            self.history_list.addItem(item)
            return
        for source, target, direction, created_at in rows:
            label = "ZH -> EN" if direction == "zh_to_en" else "EN -> ZH"
            item = QListWidgetItem("[{0}] {1}\n{2}".format(label, source, target))
            item.setData(Qt.UserRole, target)
            item.setToolTip(tr(self.settings, "history_copy_tip"))
            self.history_list.addItem(item)

    def copy_history_item(self, item):
        target = item.data(Qt.UserRole)
        if target:
            QApplication.clipboard().setText(target)
            self.status.setText(tr(self.settings, "history_copied"))

    def clear_history(self):
        self.history_store.clear()
        self.refresh_history()
        self.status.setText(tr(self.settings, "history_cleared"))


class TrayTranslatorApp(object):
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.app.setWindowIcon(make_tray_icon())
        self.signals = AppSignals()
        self.settings_store = SettingsStore()
        self.history_store = HistoryStore()
        self.window = TranslatorWindow(self.settings_store, self.history_store, self.signals)
        self.signals.toggle_requested.connect(self.toggle_window)
        self.signals.settings_changed.connect(self.apply_language)
        self.app.applicationStateChanged.connect(self.on_application_state_changed)
        self.app.focusChanged.connect(self.on_focus_changed)
        self.tray = None
        self.tray = self._create_tray()
        self.sync_startup_setting()
        self._register_shortcut()

        QTimer.singleShot(300, self.show_first_window)

    def _create_tray(self):
        settings = self.settings_store.load()
        if not QSystemTrayIcon.isSystemTrayAvailable():
            QMessageBox.warning(None, tr(settings, "app_title"), tr(settings, "tray_unavailable"))
            return None

        tray = QSystemTrayIcon(make_tray_icon())
        tray.setToolTip(tr(settings, "app_title"))

        menu = QMenu()
        self.show_action = QAction(menu)
        self.settings_action = QAction(menu)
        self.quit_action = QAction(menu)
        self.show_action.triggered.connect(self.toggle_window)
        self.settings_action.triggered.connect(self.window.open_settings)
        self.quit_action.triggered.connect(self.app.quit)
        menu.addAction(self.show_action)
        menu.addAction(self.settings_action)
        menu.addSeparator()
        menu.addAction(self.quit_action)
        tray.setContextMenu(menu)
        tray.activated.connect(self._on_tray_activated)
        tray.show()
        self.apply_language()
        return tray

    def apply_language(self):
        settings = self.settings_store.load()
        if self.tray is not None:
            self.tray.setToolTip(tr(settings, "app_title"))
        if hasattr(self, "show_action"):
            self.show_action.setText(tr(settings, "show_translator"))
            self.settings_action.setText(tr(settings, "settings"))
            self.quit_action.setText(tr(settings, "quit"))

    def sync_startup_setting(self):
        settings = self.settings_store.load()
        if settings.get("start_at_login"):
            set_start_at_login(True)

    def _on_tray_activated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.toggle_window()

    def on_application_state_changed(self, state):
        if state != Qt.ApplicationActive:
            self.window.request_hide_if_unfocused(220)

    def on_focus_changed(self, old, now):
        if now is None:
            self.window.request_hide_if_unfocused(220)

    def _register_shortcut(self):
        try:
            import keyboard

            settings = self.settings_store.load()
            shortcut = settings.get("global_shortcut") or "ctrl+alt+t"
            keyboard.add_hotkey(shortcut, lambda: self.signals.toggle_requested.emit())
        except Exception:
            pass

    def show_first_window(self):
        self.window.show_translator()
        if self.tray is not None and QSystemTrayIcon.supportsMessages():
            settings = self.settings_store.load()
            self.tray.showMessage(
                tr(settings, "app_title"),
                tr(settings, "tray_message"),
                QSystemTrayIcon.Information,
                2500,
            )

    def toggle_window(self):
        if self.window.isVisible():
            self.window.hide()
        else:
            self.window.show_translator()

    def run(self):
        return self.app.exec_()


def main():
    app = TrayTranslatorApp()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
