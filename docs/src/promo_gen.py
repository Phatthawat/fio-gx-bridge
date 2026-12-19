"""Render social-media promo images to docs/promo/ (QtWebEngine, so Thai text shapes correctly).
Run: .venv/Scripts/python docs/src/promo_gen.py"""
import os
import sys

from PySide6.QtCore import QTimer, QUrl, Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "promo")
SHOT = QUrl.fromLocalFile(os.path.join(ROOT, "docs", "screenshots", "ui_running.png")).toString()

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;background:#0d1017}
body{overflow:hidden;font-family:'Leelawadee UI','Segoe UI',sans-serif;color:#e8ecf3}
.wrap{position:absolute;inset:0;padding:var(--pad);
 background:radial-gradient(120% 90% at 85% 0%,#1f3a63 0%,#121722 55%,#0d1017 100%)}
.badge{display:inline-flex;align-items:center;gap:.5em;font-weight:700;color:#0d1017;background:#3fdc7c;
 border-radius:999px;padding:.35em .9em;font-size:var(--badge)}
h1{font-weight:800;line-height:1.12;letter-spacing:-.01em;font-size:var(--h1);margin:.35em 0 .25em}
h1 em{font-style:normal;color:#5aa9ff}
.sub{color:#aeb8c8;font-size:var(--sub);line-height:1.4}
.flow{display:flex;align-items:center;gap:.6em;font-weight:700;font-size:var(--flow);margin:.7em 0}
.flow span{background:#1b2433;border:1px solid #33435e;border-radius:.45em;padding:.3em .7em}
.flow b{color:#5aa9ff}
.feats{display:grid;gap:.55em;font-size:var(--feat)}
.feats div{display:flex;gap:.55em;align-items:center}
.feats i{font-style:normal;width:1.35em;height:1.35em;border-radius:50%;background:#3fdc7c;color:#0d1017;
 display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:.8em;flex:none}
.shot{border-radius:14px;overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.6),0 0 0 1px #2c3a52}
.shot img{display:block;width:100%}
.cta{display:inline-block;background:#3794ff;color:#fff;font-weight:800;border-radius:.5em;padding:.45em 1em;
 font-size:var(--cta);box-shadow:0 8px 24px #3794ff55}
.foot{color:#8a94a6;font-size:var(--foot)}
.foot b{color:#e8ecf3}
"""

FEATS = """<div class="feats">
<div><i>✓</i>Import tag จาก Factory IO (CSV) ได้ทันที</div>
<div><i>✓</i>กำหนด X / Y / D ให้อัตโนมัติ (FX5 · iQ-R)</div>
<div><i>✓</i>ดูค่าแบบ Live พร้อมไฟ LED สถานะ</div>
<div><i>✓</i>ไม่ต้องเขียนโค้ด ไม่ต้องมี PLC จริง</div></div>"""
FLOW = '<div class="flow"><span>Factory IO</span><b>⇄</b><span>Bridge</span><b>⇄</b><span>GX Simulator3</span></div>'
FOOT = '<div class="foot"><b>Created by Palmmie</b> · YouTube: Palmmie Automation</div>'
H1 = "ฝึก PLC Mitsubishi<br>กับ <em>Factory IO</em> ได้ทันที"

JOBS = {
    # Facebook / LinkedIn link post 1200x630
    "facebook_post_1200x630": (1200, 630, """
<div class="wrap" style="--pad:48px 52px;--badge:18px;--h1:50px;--sub:21px;--flow:17px;--feat:19px;--cta:22px;--foot:15px">
 <div style="width:540px"><span class="badge">● ฟรี · OPEN SOURCE</span><h1>""" + H1 + """</h1>
 <div class="sub">เชื่อม GX Simulator3 กับ Factory IO ผ่าน Modbus TCP</div>""" + FLOW + FEATS + """</div>
 <div class="shot" style="position:absolute;right:-90px;top:70px;width:640px">""" + '<img src="%SHOT%">' + """</div>
 <div style="position:absolute;left:52px;bottom:40px;display:flex;gap:22px;align-items:center">
 <span class="cta">ดาวน์โหลดทดลองใช้ฟรี</span>""" + FOOT + """</div></div>"""),
    # Instagram / Facebook square 1080x1080
    "square_post_1080x1080": (1080, 1080, """
<div class="wrap" style="--pad:70px;--badge:24px;--h1:72px;--sub:28px;--flow:24px;--feat:27px;--cta:30px;--foot:22px;text-align:center">
 <span class="badge">● ฟรี · OPEN SOURCE</span><h1>""" + H1 + """</h1>
 <div class="sub">เชื่อม GX Simulator3 ⇄ Factory IO ไม่ต้องเขียนโค้ด</div>
 <div class="shot" style="margin:34px auto 0;width:720px">""" + '<img src="%SHOT%">' + """</div>
 <div style="position:absolute;left:0;right:0;bottom:64px;display:flex;flex-direction:column;align-items:center;gap:20px">
 <span class="cta">ดาวน์โหลดทดลองใช้ฟรี</span>""" + FOOT + """</div></div>"""),
    # YouTube thumbnail 1280x720
    "youtube_thumbnail_1280x720": (1280, 720, """
<div class="wrap" style="--pad:56px 60px;--badge:24px;--h1:78px;--sub:28px;--flow:22px;--feat:22px;--cta:26px;--foot:18px">
 <span class="badge">● ฟรี!</span>
 <h1 style="width:640px">GX Works3<br>⇄ <em>Factory IO</em><br><span style="color:#3fdc7c">ต่อได้ใน 1 นาที</span></h1>
 <div class="shot" style="position:absolute;right:-120px;top:120px;width:720px;transform:rotate(-3deg)">""" + '<img src="%SHOT%">' + """</div>
 <div style="position:absolute;left:60px;bottom:52px">""" + FOOT + """</div></div>"""),
    # TikTok / Reels / Shorts cover 1080x1920
    "tiktok_reels_1080x1920": (1080, 1920, """
<div class="wrap" style="--pad:120px 80px;--badge:30px;--h1:92px;--sub:36px;--flow:32px;--feat:32px;--cta:40px;--foot:28px;text-align:center">
 <span class="badge">● ฟรี · OPEN SOURCE</span><h1>""" + H1 + """</h1>
 <div class="sub">ไม่ต้องมี PLC จริง · ไม่ต้องเขียนโค้ด</div>
 <div style="display:flex;justify-content:center">""" + FLOW + """</div>
 <div class="shot" style="margin:36px 0 44px">""" + '<img src="%SHOT%">' + """</div>
 <div style="display:inline-block;text-align:left">""" + FEATS + """</div>
 <div style="position:absolute;left:0;right:0;bottom:130px;display:flex;flex-direction:column;align-items:center;gap:28px">
 <span class="cta">ลิงก์ดาวน์โหลดที่ Bio</span>""" + FOOT + """</div></div>"""),
}


def main():
    app = QApplication(sys.argv)
    os.makedirs(OUT, exist_ok=True)
    jobs = list(JOBS.items())
    view = QWebEngineView()
    view.setAttribute(Qt.WA_DontShowOnScreen)
    view.show()

    def nxt():
        if not jobs:
            app.quit()
            return
        name, (w, h, body) = jobs.pop(0)
        view.setFixedSize(w, h)

        def done(_ok):
            view.loadFinished.disconnect()
            QTimer.singleShot(600, lambda: (view.grab().save(os.path.join(OUT, name + ".png")), print("saved", name), nxt()))

        view.loadFinished.connect(done)
        html = f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body>{body.replace('%SHOT%', SHOT)}</body>"
        view.setHtml(html, QUrl.fromLocalFile(OUT + os.sep))

    QTimer.singleShot(0, nxt)
    app.exec()


if __name__ == "__main__":
    main()
