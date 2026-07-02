import os
import sys

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PyQt5.QtWidgets import QApplication


def make_icon():
    app = QApplication.instance() or QApplication(sys.argv)
    icon = QIcon()

    for size in (16, 24, 32, 48, 64, 128, 256):
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor("#237d6c"))
        painter.setPen(Qt.NoPen)

        margin = max(1, size // 16)
        radius = max(4, size // 4)
        painter.drawRoundedRect(margin, margin, size - margin * 2, size - margin * 2, radius, radius)

        painter.setPen(QColor("#ffffff"))
        font = QFont("Arial", max(8, int(size * 0.48)), QFont.Bold)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "T")
        painter.end()

        icon.addPixmap(pixmap)

    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir)
    output_path = os.path.join(output_dir, "tray_translator.ico")
    if not icon.actualSize(pixmap.size()).isValid():
        raise RuntimeError("Failed to create icon")
    if not icon.pixmap(256, 256).save(output_path, "ICO"):
        raise RuntimeError("Failed to save icon: {0}".format(output_path))
    print(output_path)
    app.quit()


if __name__ == "__main__":
    make_icon()
