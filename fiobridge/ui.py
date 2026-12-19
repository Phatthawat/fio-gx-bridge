"""PySide6 main window - VS Code style workbench (dark theme)."""
import json
import os
import sys
import time

from PySide6.QtCore import QObject, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QIcon, QKeySequence, QPainter, QPalette, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QFileDialog, QFormLayout, QFrame, QGridLayout, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QSpinBox,
    QStyle, QStyledItemDelegate, QTableWidget, QTableWidgetItem, QTabWidget, QToolBar, QToolButton, QVBoxLayout, QWidget)

from .bridge import DEFAULT_CFG, Bridge
from .slmp import parse_device
from .tags import Tag, auto_assign, load_csv

APP_NAME = "Factory I/O ⇄ GX Simulator3 Bridge"
FROZEN = getattr(sys, "frozen", False)  # PyInstaller build
APP_DIR = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.environ.get("APPDATA", APP_DIR), "FIOGXBridge") if FROZEN else APP_DIR
AUTOSAVE = os.path.join(DATA_DIR, "project.json")
COLS = ["En", "Live", "Name", "Direction", "Type", "Modbus", "PLC Device"]
C_EN, C_VAL, C_NAME, C_DIR, C_TYPE, C_MB, C_DEV = range(7)

# VS Code dark palette
BG, SIDE, ACT, LINE, TXT, MUTED, ACCENT = "#1e1e1e", "#252526", "#333333", "#333333", "#cccccc", "#8b8b8b", "#3794ff"
GREEN, ORANGE, RED, GREY = "#3fdc7c", "#f0b35b", "#e5534b", "#3a3f45"
SB_IDLE, SB_RUN, SB_FAULT = "#007acc", "#16825d", "#c42b1c"

STYLE = f"""
* {{ font-family: 'Segoe UI'; font-size: 10pt; color: {TXT}; }}
QMainWindow, QWidget#main, QTabWidget::pane, QTableWidget {{ background: {BG}; }}
QToolBar {{ background: {SIDE}; border: none; border-bottom: 1px solid {LINE}; spacing: 2px; padding: 3px 6px; }}
QToolBar QToolButton {{ background: transparent; border: none; padding: 4px 9px; border-radius: 4px; }}
QToolBar QToolButton:hover {{ background: #37373d; }}
QToolBar QToolButton:disabled {{ color: #6b6f76; }}
QFrame#activity {{ background: {ACT}; }}
QFrame#activity QToolButton {{ background: transparent; border: none; border-left: 2px solid transparent; }}
QFrame#activity QToolButton:checked {{ border-left: 2px solid {ACCENT}; }}
QFrame#activity QToolButton:hover {{ background: #3c3c3c; }}
QFrame#side {{ background: {SIDE}; border-right: 1px solid {LINE}; }}
QLabel#h {{ color: #bbbbbb; font-size: 8.5pt; font-weight: 600; letter-spacing: 1px; }}
QFrame#card {{ background: {BG}; border: 1px solid {LINE}; border-radius: 8px; }}
QLabel#cardTitle {{ font-size: 13pt; font-weight: 700; color: #ffffff; }}
QLabel#cardSub, QLabel#k {{ color: {MUTED}; font-size: 9pt; }}
QPushButton#start {{ background: #1f8a4c; border: none; border-radius: 8px; color: white;
  font-size: 14pt; font-weight: 800; min-height: 54px; }}
QPushButton#start:hover {{ background: #24a058; }}
QPushButton#start[running="true"] {{ background: #c42b1c; }}
QPushButton#start[running="true"]:hover {{ background: #d83a2a; }}
QPushButton#start:disabled {{ background: #3a3d41; color: #777; }}
QTabWidget::pane {{ border: none; border-top: 1px solid {LINE}; }}
QTabBar {{ background: {SIDE}; }}
QTabBar::tab {{ background: {SIDE}; color: {MUTED}; padding: 8px 18px; border: none; border-right: 1px solid {BG}; }}
QTabBar::tab:selected {{ background: {BG}; color: white; border-top: 1px solid {ACCENT}; }}
QTableWidget {{ border: none; gridline-color: transparent; selection-background-color: #04395e; }}
QTableWidget::item {{ border-bottom: 1px solid #2b2b2b; padding-left: 6px; }}
QHeaderView::section {{ background: {SIDE}; color: {MUTED}; border: none; border-bottom: 1px solid {LINE};
  padding: 7px 8px; font-size: 8.5pt; font-weight: 600; }}
QLineEdit, QSpinBox, QComboBox {{ background: #3c3c3c; border: 1px solid #3c3c3c; border-radius: 3px;
  padding: 4px 6px; min-height: 18px; }}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{ border-color: #007fd4; }}
QLineEdit:disabled, QSpinBox:disabled, QComboBox:disabled {{ color: #777; }}
QSpinBox {{ padding: 4px 6px; }}
QSpinBox::up-button, QSpinBox::down-button {{ width: 0; border: none; }}
QComboBox QAbstractItemView {{ background: {SIDE}; selection-background-color: #04395e; }}
QFrame#panel {{ background: {BG}; border-top: 1px solid #3c3c3c; }}
QPlainTextEdit {{ background: {BG}; border: none; font-family: Consolas; font-size: 9pt; color: #9da5b4; }}
QToolButton#ptab {{ background: transparent; border: none; color: {MUTED}; font-size: 8.5pt; font-weight: 600;
  padding: 6px 2px; }}
QToolButton#ptab:checked {{ color: white; border-bottom: 1px solid {ACCENT}; }}
QStatusBar {{ color: white; }}
QStatusBar QLabel {{ color: white; padding: 0 8px; font-size: 9pt; }}
QStatusBar::item {{ border: none; }}
QMenu {{ background: {SIDE}; border: 1px solid #454545; }}
QMenu::item {{ padding: 4px 20px; }}
QMenu::item:selected {{ background: #04395e; }}
QMessageBox {{ background: {SIDE}; }}
QTableCornerButton::section {{ background: {SIDE}; border: none; border-bottom: 1px solid {LINE}; }}
QScrollBar:vertical {{ background: transparent; width: 10px; }}
QScrollBar::handle:vertical {{ background: #4a4a4a; min-height: 30px; border-radius: 0; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
"""


class _LogBus(QObject):
    msg = Signal(str)


def apply_dark(app):
    app.setStyle("Fusion")
    p = QPalette()
    for role, c in [(QPalette.Window, BG), (QPalette.WindowText, TXT), (QPalette.Base, BG),
                    (QPalette.AlternateBase, "#232323"), (QPalette.Text, TXT), (QPalette.Button, "#3c3c3c"),
                    (QPalette.ButtonText, TXT), (QPalette.Highlight, "#04395e"),
                    (QPalette.HighlightedText, "#ffffff"), (QPalette.ToolTipBase, SIDE),
                    (QPalette.ToolTipText, TXT), (QPalette.PlaceholderText, "#6b6f76")]:
        p.setColor(role, QColor(c))
    app.setPalette(p)
    app.setStyleSheet(STYLE)


def paint_led(p, rect, color, glow=True):
    """Glossy LED inside rect (QRectF)."""
    c = QColor(color)
    p.setRenderHint(QPainter.Antialiasing)
    if glow and color != GREY:
        g = QRadialGradient(rect.center(), rect.width() * 0.9)
        halo = QColor(c); halo.setAlpha(90)
        g.setColorAt(0.45, halo); g.setColorAt(1, QColor(0, 0, 0, 0))
        p.setPen(Qt.NoPen); p.setBrush(QBrush(g))
        p.drawEllipse(rect.adjusted(-rect.width() * .35, -rect.height() * .35, rect.width() * .35, rect.height() * .35))
    g = QRadialGradient(rect.center().x() - rect.width() * .15, rect.center().y() - rect.height() * .2, rect.width() * .7)
    g.setColorAt(0, c.lighter(135)); g.setColorAt(1, c.darker(115))
    p.setBrush(QBrush(g)); p.setPen(QPen(QColor(0, 0, 0, 90), 1))
    p.drawEllipse(rect)


def dot_icon(color, round_=False, size=14):
    pm = QPixmap(size * 2, size * 2)
    pm.setDevicePixelRatio(2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen); p.setBrush(QColor(color))
    r = QRectF(1, 1, size - 2, size - 2)
    p.drawEllipse(r) if round_ else p.drawRoundedRect(r, 3, 3)
    p.end()
    return QIcon(pm)


def outline_icon(kind, size=24):
    pm = QPixmap(size * 2, size * 2)
    pm.setDevicePixelRatio(2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(TXT), 1.8)); p.setBrush(Qt.NoBrush)
    if kind == "tags":
        for y in (6, 12, 18):
            p.drawEllipse(QRectF(3, y - 2, 4, 4)); p.drawLine(10, y, 21, y)
    elif kind == "settings":
        p.drawEllipse(QRectF(7, 7, 10, 10))
        for a in range(0, 360, 45):
            p.save(); p.translate(12, 12); p.rotate(a); p.drawLine(0, -8, 0, -11); p.restore()
    else:  # log
        p.drawRoundedRect(QRectF(3, 4, 18, 16), 2, 2); p.drawLine(7, 10, 10, 12); p.drawLine(10, 12, 7, 14)
        p.drawLine(12, 15, 17, 15)
    p.end()
    return QIcon(pm)


class Led(QWidget):
    def __init__(self, size=26):
        super().__init__()
        self.setFixedSize(size + 12, size + 12)
        self.color = GREY

    def set(self, color):
        if color != self.color:
            self.color = color
            self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        paint_led(p, QRectF(6, 6, self.width() - 12, self.height() - 12), self.color)


class CellDelegate(QStyledItemDelegate):
    """Paints the Live column (LED + ON/OFF or value) and the Direction pill."""

    def paint(self, p, opt, idx):
        col = idx.column()
        if col not in (C_VAL, C_DIR):
            return super().paint(p, opt, idx)
        self.initStyleOption(opt, idx)
        opt.text = ""
        opt.widget.style().drawControl(QStyle.CE_ItemViewItem, opt, p, opt.widget)
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = opt.rect
        if col == C_VAL:
            state = idx.data(Qt.UserRole)
            txt = idx.data() or ""
            if state in ("on", "off", "err"):
                color = {"on": GREEN, "off": GREY, "err": RED}[state]
                paint_led(p, QRectF(r.x() + 10, r.center().y() - 6, 12, 12), color)
                f = p.font(); f.setBold(True); p.setFont(f)
                p.setPen(QColor({"on": GREEN, "off": "#6b6f76", "err": RED}[state]))
                p.drawText(r.adjusted(30, 0, 0, 0), Qt.AlignVCenter, txt)
            else:
                f = p.font(); f.setFamily("Consolas"); p.setFont(f)
                p.setPen(QColor("#9cdcfe" if txt not in ("", "-") else "#6b6f76"))
                p.drawText(r.adjusted(10, 0, 0, 0), Qt.AlignVCenter, txt or "-")
        else:
            to_plc = idx.data(Qt.UserRole)
            txt = "FIO → PLC" if to_plc else "PLC → FIO"
            f = p.font(); f.setPointSizeF(8.5); f.setBold(True); p.setFont(f)
            w = p.fontMetrics().horizontalAdvance(txt) + 14
            pill = QRectF(r.x() + 8, r.center().y() - 10, w, 20)
            p.setPen(Qt.NoPen); p.setBrush(QColor("#4d3a1a" if to_plc else "#173a52"))
            p.drawRoundedRect(pill, 3, 3)
            p.setPen(QColor(ORANGE if to_plc else "#6fc3df"))
            p.drawText(pill, Qt.AlignCenter, txt)
        p.restore()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._problems = 0
        self.setWindowTitle(APP_NAME)
        self.resize(1280, 800)
        self.tags, self.bridge = [], None
        self.bus = _LogBus()
        self.bus.msg.connect(self._append_log)
        self._build()
        self._load_project(AUTOSAVE, quiet=True)
        self.timer = QTimer(self, interval=100, timeout=self._refresh)
        self._set_status()

    # ---------- layout ----------
    def _build(self):
        self._build_toolbar()
        root = QWidget(objectName="main")
        h = QHBoxLayout(root)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        h.addWidget(self._build_activity())
        h.addWidget(self._build_side())
        h.addWidget(self._build_main(), 1)
        self.setCentralWidget(root)
        self._build_statusbar()

    def _build_toolbar(self):
        tb = QToolBar("Project", movable=False)
        tb.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        tb.setIconSize(QSize(14, 14))
        self.addToolBar(tb)
        self.act_open = tb.addAction(dot_icon("#c09553"), "Open", lambda: self._load_project(None))
        self.act_save = tb.addAction(dot_icon("#4a8fd8"), "Save", self._save_as)
        self.act_open.setShortcut(QKeySequence.Open)
        self.act_save.setShortcut(QKeySequence.Save)
        tb.addSeparator()
        self.btn_import = tb.addAction(dot_icon("#7aa874"), "Import Tags", self._import)
        self.btn_auto = tb.addAction(dot_icon("#9a7fd1"), "Auto Assign", self._auto)
        tb.addSeparator()
        tb.addAction(dot_icon(ACCENT, True), "About", self._about)
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        tb.addWidget(spacer)
        t = QLabel("FIO GX Bridge — Open Source  ")
        t.setStyleSheet(f"color:{MUTED}; font-size:9pt;")
        tb.addWidget(t)

    def _build_activity(self):
        bar = QFrame(objectName="activity")
        bar.setFixedWidth(48)
        v = QVBoxLayout(bar)
        v.setContentsMargins(0, 6, 0, 0)
        v.setSpacing(2)
        self.act_btns = []
        for kind, tip in (("tags", "Tags"), ("settings", "Settings"), ("log", "Toggle Log")):
            b = QToolButton(icon=outline_icon(kind), toolTip=tip, checkable=True)
            b.setIconSize(QSize(24, 24))
            b.setFixedSize(48, 44)
            v.addWidget(b)
            self.act_btns.append(b)
        v.addStretch()
        self.act_btns[0].clicked.connect(lambda: self.tabs.setCurrentIndex(0))
        self.act_btns[1].clicked.connect(lambda: self.tabs.setCurrentIndex(1))
        self.act_btns[2].clicked.connect(lambda: self._set_log_open(not self.logw.isVisible()))
        return bar

    def _card(self, title):
        card = QFrame(objectName="card")
        g = QHBoxLayout(card)
        g.setContentsMargins(10, 10, 12, 10)
        led = Led(26)
        g.addWidget(led)
        txt = QVBoxLayout()
        txt.setSpacing(0)
        t = QLabel(title, objectName="cardTitle")
        sub = QLabel("stopped", objectName="cardSub")
        txt.addWidget(t)
        txt.addWidget(sub)
        g.addLayout(txt, 1)
        return card, led, sub

    def _build_side(self):
        side = QFrame(objectName="side")
        side.setFixedWidth(290)
        v = QVBoxLayout(side)
        v.setContentsMargins(14, 12, 14, 12)
        v.setSpacing(10)
        v.addWidget(QLabel("CONNECTION", objectName="h"))
        c1, self.led_fio, self.st_fio = self._card("Factory I/O")
        c2, self.led_plc, self.st_plc = self._card("GX Simulator3")
        v.addWidget(c1)
        v.addWidget(c2)
        self.btn_start = QPushButton("▶  START", objectName="start", clicked=self._toggle)
        self.btn_start.setCursor(Qt.PointingHandCursor)
        v.addSpacing(6)
        v.addWidget(self.btn_start)
        v.addSpacing(10)
        v.addWidget(QLabel("RUNTIME", objectName="h"))
        g = QGridLayout()
        g.setHorizontalSpacing(16)
        g.setVerticalSpacing(8)
        self.st_scan, self.st_cycle, self.st_cpu = QLabel(), QLabel("-"), QLabel()
        for r, (k, w) in enumerate((("Scan", self.st_scan), ("Cycle", self.st_cycle),
                                    ("CPU", self.st_cpu))):
            g.addWidget(QLabel(k, objectName="k"), r, 0)
            g.addWidget(w, r, 1)
        g.setColumnStretch(1, 1)
        v.addLayout(g)
        v.addStretch()
        return side

    def _build_main(self):
        main = QWidget(objectName="main")
        v = QVBoxLayout(main)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.tabs = QTabWidget(documentMode=True)
        self.table = QTableWidget(0, len(COLS))
        self.table.setHorizontalHeaderLabels([c.upper() for c in COLS])
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(34)
        self.table.verticalHeader().setStyleSheet(f"QHeaderView::section{{color:#666;background:{BG};border:none;"
                                                  "border-bottom:1px solid #2b2b2b;padding:0 6px;}}")
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setItemDelegate(CellDelegate(self.table))
        hh = self.table.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        hh.setHighlightSections(False)
        hh.setSectionResizeMode(QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(C_NAME, QHeaderView.Stretch)
        hh.setMinimumSectionSize(60)
        self.table.itemChanged.connect(self._item_changed)
        self.tabs.addTab(self.table, "Tags (0)")
        self.tabs.addTab(self._build_settings(), "Settings")
        self.tabs.currentChanged.connect(self._sync_activity)
        v.addWidget(self.tabs, 1)
        v.addWidget(self._build_panel())
        self._sync_activity(0)
        return main

    def _build_settings(self):
        w = QWidget(objectName="main")
        outer = QVBoxLayout(w)
        outer.setContentsMargins(24, 18, 24, 18)
        self.mb_host = QLineEdit(DEFAULT_CFG["mb_host"])
        self.mb_port = self._spin(1, 65535, DEFAULT_CFG["mb_port"])
        self.plc_host = QLineEdit(DEFAULT_CFG["slmp_host"])
        self.plc_port = self._spin(1, 65535, DEFAULT_CFG["slmp_port"])
        self.cpu = QComboBox()
        self.cpu.addItem("FX5 (X/Y octal)", 8)
        self.cpu.addItem("iQ-R / iQ-L (X/Y hex)", 16)
        self.scan = self._spin(1, 1000, DEFAULT_CFG["scan_ms"], " ms")
        for title, rows in (("MODBUS TCP SERVER  ·  Factory I/O connects here",
                             (("Listen IP", self.mb_host), ("Port", self.mb_port))),
                            ("GX SIMULATOR3  ·  SLMP 3E binary",
                             (("Host", self.plc_host), ("Port", self.plc_port), ("CPU", self.cpu))),
                            ("RUNTIME", (("Scan time", self.scan),))):
            outer.addWidget(QLabel(title, objectName="h"))
            f = QFormLayout()
            f.setContentsMargins(0, 4, 0, 18)
            f.setHorizontalSpacing(24)
            f.setVerticalSpacing(8)
            for k, wid in rows:
                wid.setMaximumWidth(320)
                lab = QLabel(k, objectName="k")
                lab.setFixedWidth(80)
                f.addRow(lab, wid)
            outer.addLayout(f)
        outer.addStretch()
        self.cpu.currentIndexChanged.connect(self._cfg_changed)
        self.scan.valueChanged.connect(self._cfg_changed)
        self._cfg_changed()
        return w

    def _build_panel(self):
        self.panel = QFrame(objectName="panel")
        v = QVBoxLayout(self.panel)
        v.setContentsMargins(14, 0, 10, 4)
        v.setSpacing(0)
        hdr = QHBoxLayout()
        hdr.setSpacing(18)
        self.pt_log = QToolButton(text="LOG", objectName="ptab", checkable=True, checked=True)
        self.pt_prob = QToolButton(text="PROBLEMS 0", objectName="ptab")
        self.pt_toggle = QToolButton(text="⌄  COLLAPSE", objectName="ptab")
        self.pt_log.clicked.connect(lambda: self._set_log_open(True))
        self.pt_toggle.clicked.connect(lambda: self._set_log_open(not self.logw.isVisible()))
        hdr.addWidget(self.pt_log)
        hdr.addWidget(self.pt_prob)
        hdr.addStretch()
        hdr.addWidget(self.pt_toggle)
        v.addLayout(hdr)
        self.logw = QPlainTextEdit(readOnly=True)
        self.logw.setMaximumBlockCount(2000)
        self.logw.setFixedHeight(130)
        self.logw.setContextMenuPolicy(Qt.CustomContextMenu)
        self.logw.customContextMenuRequested.connect(self._log_menu)
        v.addWidget(self.logw)
        return self.panel

    def _build_statusbar(self):
        sb = self.statusBar()
        sb.setSizeGripEnabled(False)
        self.sb_state, self.sb_fio, self.sb_plc = QLabel(), QLabel(), QLabel()
        for w in (self.sb_state, self.sb_fio, self.sb_plc):
            sb.addWidget(w)
        credit = QLabel("Created by Palmmie")
        credit.setStyleSheet("color: rgba(255,255,255,170);")
        sb.addPermanentWidget(credit)

    # ---------- small UI helpers ----------
    def _sync_activity(self, i):
        self.act_btns[0].setChecked(i == 0)
        self.act_btns[1].setChecked(i == 1)

    def _set_log_open(self, on):
        self.logw.setVisible(on)
        self.pt_toggle.setText("⌄  COLLAPSE" if on else "⌃  EXPAND")
        self.act_btns[2].setChecked(on)

    def _cfg_changed(self):
        self.st_scan.setText(f"{self.scan.value()} ms")
        self.st_cpu.setText("FX5 (octal)" if self.cpu.currentData() == 8 else "iQ-R (hex)")
        for r in range(len(self.tags)):
            self._validate_row(r)

    def _about(self):
        box = QMessageBox(self)
        box.setWindowTitle("About")
        box.setTextFormat(Qt.RichText)
        box.setTextInteractionFlags(Qt.TextBrowserInteraction)  # clickable links
        box.setText(f"<h3>{APP_NAME}</h3>Create by Palmmie<br>"
                    f"Youtube: <a style='color:{ACCENT}' href='https://www.youtube.com/@ensudiochannel5264'>Palmmie Automation</a>"
                    "<br>Github: Phatthawat")
        box.exec()

    def _log_menu(self, pos):
        m = self.logw.createStandardContextMenu()
        m.addSeparator()
        m.addAction("Clear Log", self._clear_log)
        m.exec(self.logw.mapToGlobal(pos))

    def _clear_log(self):
        self.logw.clear()
        self._problems = 0
        self.pt_prob.setText("PROBLEMS 0")

    @staticmethod
    def _spin(lo, hi, v, suffix=""):
        s = QSpinBox()
        s.setRange(lo, hi)
        s.setValue(v)
        s.setSuffix(suffix)
        return s

    # ---------- helpers ----------
    def log(self, msg):  # thread-safe
        self.bus.msg.emit(msg)

    def _append_log(self, msg):
        low = msg.lower()
        bad = any(k in low for k in ("[warn]", "[skip]", "failed", "error", "lost", "refuse"))
        color = ORANGE if bad else (GREEN if low.startswith(("connected", "modbus server")) else "#9da5b4")
        if bad:
            self._problems += 1
            self.pt_prob.setText(f"PROBLEMS {self._problems}")
        safe = msg.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.logw.appendHtml(f"<span style='color:#6b6f76'>{time.strftime('%H:%M:%S')}</span>&nbsp;&nbsp;"
                             f"<span style='color:{color}'>{safe}</span>")

    def _cfg(self):
        return {"mb_host": self.mb_host.text().strip(), "mb_port": self.mb_port.value(),
                "slmp_host": self.plc_host.text().strip(), "slmp_port": self.plc_port.value(),
                "xy_base": self.cpu.currentData(), "scan_ms": self.scan.value()}

    def _set_cfg(self, c):
        c = {**DEFAULT_CFG, **c}
        self.mb_host.setText(c["mb_host"]); self.mb_port.setValue(int(c["mb_port"]))
        self.plc_host.setText(c["slmp_host"]); self.plc_port.setValue(int(c["slmp_port"]))
        self.cpu.setCurrentIndex(max(0, self.cpu.findData(int(c["xy_base"]))))
        self.scan.setValue(int(c["scan_ms"]))

    def _fill_table(self):
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.tags))
        ro = Qt.ItemIsSelectable | Qt.ItemIsEnabled
        mono = QColor("#aaaaaa")
        for r, t in enumerate(self.tags):
            en = QTableWidgetItem()
            en.setFlags(ro | Qt.ItemIsUserCheckable)
            en.setCheckState(Qt.Checked if t.enabled else Qt.Unchecked)
            live = QTableWidgetItem("-")
            direc = QTableWidgetItem()
            direc.setData(Qt.UserRole, t.to_plc)
            cells = [en, live, QTableWidgetItem(t.name), direc, QTableWidgetItem(t.data_type),
                     QTableWidgetItem(t.modbus_text), QTableWidgetItem(t.device)]
            for c, it in enumerate(cells):
                if c not in (C_EN, C_NAME, C_DEV):
                    it.setFlags(ro)
                self.table.setItem(r, c, it)
            cells[C_NAME].setForeground(QColor("#e0e0e0"))
            cells[C_TYPE].setForeground(QColor("#999999"))
            cells[C_MB].setForeground(mono)
            cells[C_DEV].setForeground(QColor("#dcdcaa"))
            for c in (C_MB, C_DEV):
                f = cells[c].font(); f.setFamily("Consolas"); cells[c].setFont(f)
            self._validate_row(r)
        hh = self.table.horizontalHeader()
        for c, extra in ((C_TYPE, 24), (C_MB, 32), (C_DEV, 40)):
            hh.setSectionResizeMode(c, QHeaderView.Fixed)
            self.table.setColumnWidth(c, max(self.table.sizeHintForColumn(c), hh.sectionSizeHint(c)) + extra)
        for c, wd in ((C_EN, 50), (C_VAL, 90), (C_DIR, 120)):
            hh.setSectionResizeMode(c, QHeaderView.Fixed)
            self.table.setColumnWidth(c, wd)
        self.tabs.setTabText(0, f"Tags ({len(self.tags)})")
        self.table.blockSignals(False)

    def _validate_row(self, r):
        t, it = self.tags[r], self.table.item(r, C_DEV)
        try:
            ok = parse_device(t.device, self.cpu.currentData())[2] == t.is_bit
            tip = "" if ok else f"needs a {'bit' if t.is_bit else 'word'} device"
        except ValueError as e:
            ok, tip = False, str(e)
        it.setBackground(QColor(0, 0, 0, 0) if ok else QColor("#5a1d1d"))
        it.setToolTip(tip)

    def _item_changed(self, it):
        r, c = it.row(), it.column()
        t = self.tags[r]
        if c == C_EN:
            t.enabled = it.checkState() == Qt.Checked
        elif c == C_NAME:
            t.name = it.text().strip()
        elif c == C_DEV:
            t.device = it.text().strip().upper()
            self.table.blockSignals(True)
            it.setText(t.device)
            self._validate_row(r)
            self.table.blockSignals(False)

    def _set_status(self):
        b = self.bridge
        n = b.fio_clients if b else 0
        fio_ok = bool(b and n)
        self.led_fio.set(GREEN if fio_ok else (ORANGE if b else GREY))
        self.st_fio.setText(f"{n} client(s) · :{self.mb_port.value()}" if fio_ok
                            else (f"waiting for client · :{self.mb_port.value()}" if b else "stopped"))
        plc_ok = bool(b and b.plc_ok)
        warn = bool(plc_ok and b.write_error)
        self.led_plc.set(ORANGE if warn else GREEN if plc_ok else (RED if b else GREY))
        addr = f"{self.plc_host.text()}:{self.plc_port.value()}"
        self.st_plc.setText("write refused · see log" if warn else f"connected · {addr}" if plc_ok
                            else (f"disconnected · {addr}" if b else "stopped"))
        self.st_plc.setToolTip(b.write_error if warn else "")
        # status bar colour = overall state
        if not b:
            bg, state = SB_IDLE, "■  STOPPED"
        elif plc_ok and not warn:
            bg, state = SB_RUN, "●  RUNNING"
        else:
            bg, state = SB_FAULT, "▲  RUNNING · FAULT"
        self.statusBar().setStyleSheet(f"QStatusBar{{background:{bg};}}")
        self.sb_state.setText(state)
        self.sb_fio.setText(f"FIO {'✓' if fio_ok else '✗'}" if b else "")
        self.sb_plc.setText(f"PLC {'✓' if plc_ok and not warn else '✗'}" if b else "")

    # ---------- actions ----------
    def _import(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import Factory I/O tags", APP_DIR, "CSV (*.csv)")
        if not path:
            return
        try:
            tags, warns = load_csv(path)
        except Exception as e:  # noqa: BLE001
            QMessageBox.critical(self, "Import failed", str(e))
            return
        old = {(t.name, t.area, t.address): t.device for t in self.tags}
        for t in tags:
            t.device = old.get((t.name, t.area, t.address), "")
        auto_assign(tags, self.cpu.currentData(), only_empty=True)
        self.tags = tags
        self._fill_table()
        self.log(f"Imported {len(tags)} tags from {os.path.basename(path)}")
        for w in warns:
            self.log(f"[warn] {w}")

    def _auto(self):
        if self.tags and QMessageBox.question(
                self, "Auto assign", "Overwrite all PLC devices?\n(sensors → X, actuators → Y, registers → D100/D200)"
        ) == QMessageBox.Yes:
            auto_assign(self.tags, self.cpu.currentData())
            self._fill_table()

    def _toggle(self):
        if self.bridge:
            self.timer.stop()
            self.bridge.stop()
            self.bridge = None
            self._running(False)
            return
        bad = [t.name for i, t in enumerate(self.tags) if t.enabled and self.table.item(i, C_DEV).toolTip()]
        if bad:
            self.log(f"[warn] {len(bad)} tag(s) with invalid device will be skipped")
        b = Bridge(self.tags, self._cfg(), self.log)
        try:
            b.start()
        except OSError as e:
            QMessageBox.critical(self, "Start failed", f"Cannot open Modbus port: {e}")
            return
        self.bridge = b
        self._running(True)
        self.timer.start()

    def _running(self, on):
        for w in (self.btn_import, self.btn_auto, self.act_open, self.mb_host, self.mb_port,
                  self.plc_host, self.plc_port, self.cpu, self.scan):
            w.setEnabled(not on)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers if on else QAbstractItemView.AllEditTriggers)
        self.btn_start.setText("■  STOP" if on else "▶  START")
        self.btn_start.setProperty("running", on)
        self.btn_start.style().unpolish(self.btn_start)
        self.btn_start.style().polish(self.btn_start)
        if not on:
            self.st_cycle.setText("-")
            self.table.blockSignals(True)
            for r in range(self.table.rowCount()):
                it = self.table.item(r, C_VAL)
                it.setText("-")
                it.setData(Qt.UserRole, None)
            self.table.blockSignals(False)
        self._set_status()

    def _refresh(self):
        b = self.bridge
        if not b:
            return
        self._set_status()
        self.st_cycle.setText(f"{b.cycle_ms:.1f} ms")
        self.table.blockSignals(True)
        for i, t in enumerate(self.tags):
            it = self.table.item(i, C_VAL)
            v = b.values.get(i)
            if v is None:
                txt, state = ("ERR", "err") if i in b.errors else ("-", None)
            elif t.is_bit:
                txt, state = ("ON", "on") if v else ("OFF", "off")
            else:
                txt, state = str(v), None
            if it.text() != txt or it.data(Qt.UserRole) != state:
                it.setText(txt)
                it.setData(Qt.UserRole, state)
        self.table.blockSignals(False)

    # ---------- project ----------
    def _project(self):
        return {"config": self._cfg(), "tags": [t.to_dict() for t in self.tags]}

    def _save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._project(), f, indent=2, ensure_ascii=False)

    def _save_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save project", APP_DIR, "Bridge project (*.json)")
        if path:
            self._save(path)
            self.log(f"Saved {path}")

    def _load_project(self, path, quiet=False):
        if path is None:
            path, _ = QFileDialog.getOpenFileName(self, "Open project", APP_DIR, "Bridge project (*.json)")
        if not path or not os.path.exists(path):
            return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self._set_cfg(data.get("config", {}))
            self.tags = [Tag(**t) for t in data.get("tags", [])]
        except Exception as e:  # noqa: BLE001
            if not quiet:
                QMessageBox.critical(self, "Open failed", str(e))
            return
        self._fill_table()
        self.log(f"Loaded {os.path.basename(path)} ({len(self.tags)} tags)")

    def closeEvent(self, e):
        if self.bridge:
            self.bridge.stop()
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            self._save(AUTOSAVE)
        except OSError:
            pass
        super().closeEvent(e)


def run():
    app = QApplication(sys.argv)
    apply_dark(app)
    ico = os.path.join(sys._MEIPASS, "app.ico") if FROZEN else os.path.join(APP_DIR, "installer", "app.ico")
    if os.path.exists(ico):
        app.setWindowIcon(QIcon(ico))
    w = MainWindow()
    w.show()
    return app.exec()
