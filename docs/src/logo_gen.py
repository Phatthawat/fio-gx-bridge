"""Export logo PNGs (transparent) to docs/promo/logo/. Uses the app icon drawing from installer/make_icon.py.
Run: .venv/Scripts/python docs/src/logo_gen.py"""
import os
import sys

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QGuiApplication, QImage, QPainter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "installer"))
from make_icon import draw  # noqa: E402

OUT = os.path.join(ROOT, "docs", "promo", "logo")


def wordmark(text_color, h=400):
    icon = draw(h)
    f = QFont("Segoe UI", 1)
    f.setPixelSize(int(h * 0.42))
    f.setWeight(QFont.ExtraBold)
    fm = QFontMetrics(f)
    parts = [("FIO GX ", text_color), ("Bridge", "#3794ff")]
    tw = sum(fm.horizontalAdvance(t) for t, _ in parts)
    gap = int(h * 0.12)
    img = QImage(h + gap + tw + int(h * 0.05), h, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    p.drawImage(0, 0, icon)
    p.setFont(f)
    x = h + gap
    for t, c in parts:
        p.setPen(QColor(c))
        p.drawText(QRectF(x, 0, fm.horizontalAdvance(t) + 4, h), Qt.AlignVCenter | Qt.AlignLeft, t)
        x += fm.horizontalAdvance(t)
    p.end()
    return img


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    os.makedirs(OUT, exist_ok=True)
    out = {
        "fio_gx_bridge_icon_1024.png": draw(1024),
        "fio_gx_bridge_logo_dark_bg.png": wordmark("#e8ecf3"),
        "fio_gx_bridge_logo_light_bg.png": wordmark("#1d2330"),
    }
    for name, img in out.items():
        img.save(os.path.join(OUT, name))
        print("saved", name, img.width(), img.height())
