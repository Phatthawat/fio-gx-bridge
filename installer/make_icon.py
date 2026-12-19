"""Draws the app icon (two linked blocks + arrows) and saves installer/app.ico."""
import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath, QPen

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.ico")


def draw(size):
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    s = size / 256
    p.setBrush(QColor("#1e2532")); p.setPen(Qt.NoPen)
    p.drawRoundedRect(QRectF(8 * s, 8 * s, 240 * s, 240 * s), 48 * s, 48 * s)
    p.setBrush(QColor("#2f6fd6")); p.drawRoundedRect(QRectF(34 * s, 70 * s, 70 * s, 116 * s), 14 * s, 14 * s)
    p.setBrush(QColor("#f0a33a")); p.drawRoundedRect(QRectF(152 * s, 70 * s, 70 * s, 116 * s), 14 * s, 14 * s)
    pen = QPen(QColor("#e8ecf3"), 12 * s, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen); p.setBrush(Qt.NoBrush)
    for y, d in ((108, 1), (148, -1)):
        x0, x1 = (112, 144) if d > 0 else (144, 112)
        path = QPainterPath(QPointF(x0 * s, y * s)); path.lineTo(x1 * s, y * s)
        path.moveTo((x1 - 12 * d) * s, (y - 12) * s); path.lineTo(x1 * s, y * s); path.lineTo((x1 - 12 * d) * s, (y + 12) * s)
        p.drawPath(path)
    p.end()
    return img


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    ok = draw(256).save(OUT, "ICO")
    print("icon", OUT, ok)
