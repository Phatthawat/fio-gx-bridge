"""One-page overview slide for YouTube (1920x1080) -> docs/promo/overview_slide_1920x1080.png
Run: .venv/Scripts/python docs/src/slide_gen.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import promo_gen as pg  # noqa: E402

EXTRA = """
.cols{display:grid;grid-template-columns:820px 1fr;gap:60px;height:100%}
.title{font-size:96px;font-weight:800;line-height:1;margin:22px 0 14px;letter-spacing:-.02em}
.title em{font-style:normal;color:#5aa9ff}
.box{background:#151c28;border:1px solid #2a3850;border-radius:18px;padding:24px 28px}
.lbl{font-size:18px;font-weight:700;letter-spacing:.14em;color:#7f8aa0;margin-bottom:14px}
.pb{display:grid;grid-template-columns:1fr 60px 1fr;align-items:center;gap:10px;font-size:22px;line-height:1.35}
.pb .x{color:#e5534b;font-weight:700}.pb .ok{color:#3fdc7c;font-weight:700}
.pb .arrow{font-size:40px;color:#5aa9ff;text-align:center}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.st{background:#151c28;border:1px solid #2a3850;border-radius:16px;padding:20px}
.st .n{width:46px;height:46px;border-radius:50%;background:#3794ff;color:#fff;font-weight:800;font-size:24px;
 display:flex;align-items:center;justify-content:center;margin-bottom:12px}
.st b{display:block;font-size:24px;margin-bottom:4px}.st span{color:#9aa6ba;font-size:18px;line-height:1.35}
.chips{display:grid;grid-template-columns:1fr 1fr;gap:12px 22px;font-size:21px}
.chips div{display:flex;gap:12px;align-items:center}
.chips i{font-style:normal;width:30px;height:30px;border-radius:50%;background:#3fdc7c;color:#0d1017;
 display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:17px;flex:none}
.right{display:flex;flex-direction:column;justify-content:center;gap:34px}
.leg{display:flex;gap:28px;font-size:19px;color:#aeb8c8}
.leg span{display:flex;align-items:center;gap:10px}
.dot{width:18px;height:18px;border-radius:50%;display:inline-block}
"""

BODY = """
<div class="wrap" style="--pad:70px 80px;--badge:24px;--flow:26px;--cta:28px;--foot:22px">
<div class="cols">
 <div style="display:flex;flex-direction:column;gap:26px">
  <div>
   <span class="badge">● ฟรี · OPEN SOURCE</span>
   <div class="title">FIO GX <em>Bridge</em></div>
   <div class="sub" style="font-size:30px">เชื่อม GX Simulator3 ⇄ Factory IO ผ่าน Modbus TCP<br>ฝึก PLC Mitsubishi ได้โดยไม่ต้องมี PLC จริง</div>
  </div>

  <div class="box"><div class="lbl">PROBLEM → SOLUTION</div>
   <div class="pb">
    <div><span class="x">✗</span> Factory IO ใช้ Modbus TCP<br><span class="x">✗</span> GX Simulator3 ใช้ SLMP<br><span style="color:#9aa6ba">ต่อกันตรง ๆ ไม่ได้</span></div>
    <div class="arrow">➜</div>
    <div><span class="ok">✓</span> Bridge แปลงให้อัตโนมัติ<br><span class="ok">✓</span> ค่าวิ่ง 2 ทางแบบ Real-time<br><span class="ok">✓</span> รอบการทำงาน &lt; 1 ms</div>
   </div></div>

  <div><div class="lbl">HOW IT WORKS · 3 ขั้นตอน</div>
   <div class="steps">
    <div class="st"><div class="n">1</div><b>Import Tags</b><span>โหลด CSV จาก Factory IO ได้ device X/Y/D อัตโนมัติ</span></div>
    <div class="st"><div class="n">2</div><b>กด START</b><span>ไฟ LED เป็นสีเขียว แปลว่าเชื่อมต่อแล้ว</span></div>
    <div class="st"><div class="n">3</div><b>เขียน Ladder</b><span>เขียนใน GX Works3 แล้วดูผลใน Factory IO ได้ทันที</span></div>
   </div></div>

  <div class="chips">
   <div><i>✓</i>รองรับ FX5 และ iQ-R / iQ-L</div><div><i>✓</i>ดูค่า Live + ไฟ LED</div>
   <div><i>✓</i>Bool / Int / Float</div><div><i>✓</i>ติดตั้งง่าย ไม่ต้องใช้ admin</div>
  </div>

  <div style="margin-top:auto">""" + pg.FOOT.replace("</div>", " · GitHub: Phatthawat</div>") + """</div>
 </div>

 <div class="right">
  <div style="display:flex;justify-content:center">""" + pg.FLOW + """</div>
  <div class="shot"><img src="%SHOT%"></div>
  <div class="leg" style="justify-content:center">
   <span><i class="dot" style="background:#3fdc7c"></i>Connected</span>
   <span><i class="dot" style="background:#f0b35b"></i>Waiting / Warning</span>
   <span><i class="dot" style="background:#e5534b"></i>Disconnected</span>
   <span><i class="dot" style="background:#007acc"></i>Stopped</span>
  </div>
 </div>
</div></div>"""

EXTRA += """
.hdr{display:flex;align-items:center;gap:26px;margin-bottom:34px}
.hdr .pg{width:76px;height:76px;border-radius:18px;background:#3794ff;color:#fff;font-size:40px;font-weight:800;
 display:flex;align-items:center;justify-content:center}
.hdr h2{font-size:58px;font-weight:800;line-height:1.1}.hdr h2 small{display:block;font-size:24px;color:#8a94a6;font-weight:600}
.slist{display:flex;flex-direction:column;gap:16px}
.srow{display:grid;grid-template-columns:52px 1fr;gap:18px;align-items:start;background:#151c28;border:1px solid #2a3850;
 border-radius:16px;padding:18px 22px}
.srow .n{width:52px;height:52px;border-radius:50%;background:#3794ff;color:#fff;font-weight:800;font-size:26px;
 display:flex;align-items:center;justify-content:center}
.srow > div > b{display:block;font-size:27px;margin:2px 0 4px}.srow span{font-size:21px;color:#9aa6ba;line-height:1.4}
.k{font-family:Consolas,monospace;background:#0f1622;border:1px solid #2f4060;border-radius:6px;padding:1px 9px;color:#9cdcfe}
.panel{background:#1e1e1e;border:1px solid #3a3a3a;border-radius:14px;overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.55)}
.panel .bar{background:#2d2d30;padding:12px 18px;font-size:19px;color:#aaa;display:flex;gap:10px;align-items:center}
.panel .bar i{width:13px;height:13px;border-radius:50%;display:inline-block}
.panel .crumb{padding:14px 20px;font-size:18px;color:#8a94a6;border-bottom:1px solid #333}
.panel table{width:100%;border-collapse:collapse;font-size:21px}
.panel td{padding:13px 20px;border-bottom:1px solid #2b2b2b}.panel td:first-child{color:#9aa6ba;width:46%}
.panel td:last-child{font-family:Consolas,monospace;color:#e8ecf3}
.panel tr.hl td{background:#163152}.panel tr.hl td:last-child{color:#5aa9ff;font-weight:700}
.warn{background:#2a2112;border:1px solid #6b4f1d;border-left:6px solid #f0b35b;border-radius:12px;padding:18px 22px;
 font-size:21px;line-height:1.45;color:#e9d6b0}
.warn b{color:#f0b35b}
.tgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.tc{background:#151c28;border:1px solid #2a3850;border-radius:18px;padding:32px 30px;display:flex;flex-direction:column;gap:16px;min-height:290px}
.tc .sym{display:flex;align-items:center;gap:14px;font-size:29px;font-weight:700}
.tc .sym .dot{width:24px;height:24px;flex:none;box-shadow:0 0 14px currentColor}
.tc .fix{font-size:23px;color:#aeb8c8;line-height:1.5}
.tc .fix b{color:#e8ecf3}
"""

FOOTER = '<div style="position:absolute;left:80px;right:80px;bottom:44px;display:flex;justify-content:space-between">' + \
    pg.FOOT + '<div class="foot">FIO GX Bridge 1.2.0 · Open Source (MIT)</div></div>'


def header(n, title, sub):
    return f'<div class="hdr"><div class="pg">{n}</div><h2>{title}<small>{sub}</small></h2></div>'


def steps(items):
    return '<div class="slist">' + "".join(
        f'<div class="srow"><div class="n">{i}</div><div><b>{t}</b><span>{d}</span></div></div>'
        for i, (t, d) in enumerate(items, 1)) + "</div>"


def panel(title, crumb, rows):
    trs = "".join(f'<tr class="{"hl" if hl else ""}"><td>{k}</td><td>{v}</td></tr>' for k, v, hl in rows)
    return (f'<div class="panel"><div class="bar"><i style="background:#e5534b"></i><i style="background:#f0b35b"></i>'
            f'<i style="background:#3fdc7c"></i>&nbsp;{title}</div><div class="crumb">{crumb}</div><table>{trs}</table></div>')


GX = """<div class="wrap" style="--pad:70px 80px;--foot:22px">""" + header(
    "1", "ตั้งค่า GX Works3", "เปิดให้ Bridge เขียนค่าเข้า PLC จำลองได้ (ทำครั้งเดียว)") + """
<div style="display:grid;grid-template-columns:1fr 820px;gap:60px">
 <div style="display:flex;flex-direction:column;gap:22px">""" + steps([
    ("เปิด Module Parameter", "Navigation → <span class='k'>Parameter</span> → CPU → <span class='k'>Module Parameter</span>"),
    ("ไปที่ Ethernet Port", "เลือก <span class='k'>Ethernet Port</span> → <span class='k'>Application Settings</span>"),
    ("เปิด Online Change", "ตั้งค่า <span class='k'>Online Change</span> เป็น <b style='color:#5aa9ff'>Enable All (SLMP)</b> แล้วกด Apply"),
    ("Start Simulation", "Write parameter ลง Simulator หรือปิดแล้วเปิด Simulation ใหม่ แล้วสั่ง <b>RUN</b>"),
]) + """
  <div class="warn"><b>⚠ ถ้าข้ามขั้นตอนนี้</b> PLC จะไม่ยอมให้เขียนค่า (SLMP end code <b>0x0055</b>)
   ไฟ GX Simulator3 จะเป็นสีส้ม และแถบสถานะด้านล่างจะเป็นสีแดง FAULT</div>
 </div>
 <div style="display:flex;flex-direction:column;justify-content:center;gap:28px">""" + panel(
    "Module Parameter", "Ethernet Port › Application Settings", [
        ("Communication Data Code", "Binary", False),
        ("Online Change", "Enable All (SLMP)", True),
        ("Simulation Port", "127.0.0.1 : 5511", False),
        ("CPU", "FX5 / iQ-R / iQ-L", False)]) + """
  <div class="leg" style="justify-content:center"><span><i class="dot" style="background:#3fdc7c"></i>ตั้งค่าถูกต้อง = ไฟเขียว</span>
   <span><i class="dot" style="background:#f0b35b"></i>write refused = ยังไม่ได้ตั้งค่า</span></div>
 </div>
</div>""" + FOOTER + "</div>"

FIO = """<div class="wrap" style="--pad:70px 80px;--foot:22px">""" + header(
    "2", "ตั้งค่า Factory IO", "Driver: Modbus TCP/IP Client → เชื่อมเข้า Bridge") + """
<div style="display:grid;grid-template-columns:1fr 820px;gap:60px">
 <div style="display:flex;flex-direction:column;gap:22px">""" + steps([
    ("เลือก Driver", "เมนู <span class='k'>File</span> → <span class='k'>Drivers</span> → เลือก <b>Modbus TCP/IP Client</b>"),
    ("ตั้งค่า Configuration", "ใส่ค่าตามตารางด้านขวา โดยค่าสำคัญคือ <b>Host</b>, <b>Port</b> และ <b>Read Digital = Inputs</b>"),
    ("จับคู่ Tag แล้ว Export CSV", "ลาก sensor/actuator ไปวางในช่อง I/O ของ driver แล้ว Export รายการ tag เป็นไฟล์ CSV"),
    ("Import ใน Bridge → START → Connect", "กด <b>Import Tags</b> แล้วกด <b style='color:#3fdc7c'>▶ START</b> ก่อน จากนั้นค่อยกด <b>Connect</b> ใน Factory IO"),
]) + """
  <div class="warn"><b>💡 Tip</b> ถ้ามี sensor แบบ Int/Float (เช่น Vision Sensor) ต้องตั้ง <b>Register Inputs</b> ให้ count ≥ 1
   ไม่อย่างนั้น Factory IO จะไม่ส่งค่ามา</div>
 </div>
 <div style="display:flex;flex-direction:column;justify-content:center">""" + panel(
    "Modbus TCP/IP Client · Configuration", "Drivers › Modbus TCP/IP Client", [
        ("Host", "127.0.0.1", True),
        ("Port", "502", True),
        ("Slave ID", "1 (any)", False),
        ("Read Digital", "Inputs", True),
        ("Read Register", "Input Registers", False),
        ("Digital Inputs / Outputs", "offset 0", False),
        ("Register Inputs", "offset 0 · count ≥ 1", True),
        ("Register Outputs", "offset 0", False)]) + """
 </div>
</div>""" + FOOTER + "</div>"


def tcard(color, sym, fix):
    return (f'<div class="tc"><div class="sym" style="color:{color}"><i class="dot" style="background:{color}"></i>'
            f'<span style="color:#e8ecf3">{sym}</span></div><div class="fix">{fix}</div></div>')


TROUBLE = """<div class="wrap" style="--pad:70px 80px;--foot:22px">""" + header(
    "3", "แก้ปัญหาที่พบบ่อย", "ดูสีไฟสถานะ แล้วเทียบกับการ์ดด้านล่าง") + """<div class="tgrid">""" + "".join([
    tcard("#f0b35b", "PLC: write refused",
          "SLMP end code <b>0x0055</b><br>→ ตั้งค่า <b>Online Change = Enable All (SLMP)</b> ใน GX Works3 แล้วเปิด Simulator ใหม่"),
    tcard("#e5534b", "PLC: disconnected",
          "GX Simulator3 ยังไม่เปิด หรือ port ไม่ตรง<br>→ สั่ง <b>Simulation Start</b> (127.0.0.1:5511) แล้ว Bridge จะเชื่อมต่อใหม่ให้เอง"),
    tcard("#f0b35b", "Factory IO: waiting",
          "Factory IO ยังไม่ได้ต่อเข้ามา<br>→ ตรวจ Host <b>127.0.0.1</b> Port <b>502</b> แล้วกด <b>Connect</b> ใน Factory IO"),
    tcard("#e5534b", "Cannot open Modbus port",
          "มีโปรแกรมอื่นใช้ port 502 อยู่<br>→ ปิดโปรแกรมนั้น หรือเปลี่ยน port ให้ตรงกันทั้งใน Bridge และ Factory IO"),
    tcard("#8a94a6", "ค่า Int ไม่เข้า PLC",
          "Register Inputs ใน Factory IO มี count = 0<br>→ ตั้ง count ≥ 1 และตรวจว่า device เป็น <b>D</b> (word)"),
    tcard("#e5534b", "ช่อง PLC Device สีแดง",
          "device ผิดรูปแบบหรือผิดประเภท<br>→ tag แบบ Bool ต้องใช้ X/Y/M และ Int ต้องใช้ D/W/R ตรวจ CPU ให้ตรง (FX5 = ฐาน 8)"),
]) + """</div>
 <div class="warn" style="margin-top:28px;font-size:23px"><b>💡 Open Source</b> ฟรี ไม่จำกัดเวลา · ซอร์สโค้ด MIT License บน <b>GitHub: Phatthawat</b></div>
""" + FOOTER + "</div>"

CREDIT = ('<div style="position:absolute;left:80px;bottom:44px">'  # same spot as slide footers
          + pg.FOOT.replace("</div>", " · GitHub: Phatthawat</div>") + "</div>")
BG_CLEAN = '<div class="wrap" style="--foot:22px">' + CREDIT + "</div>"
BG_TITLE = ('<div class="wrap" style="--foot:22px">'
            # same spot/size as the title on the overview slide (pad 70 + badge 49 + margin 22)
            '<div class="title" style="position:absolute;left:80px;top:141px;margin:0">FIO GX <em>Bridge</em></div>'
            + CREDIT + "</div>")

SLIDES = {
    "bg_clean_1920x1080": BG_CLEAN,
    "bg_title_1920x1080": BG_TITLE,
    "overview_slide_1920x1080": BODY,
    "slide2_gxworks3_setup_1920x1080": GX,
    "slide3_factoryio_setup_1920x1080": FIO,
    "slide4_troubleshooting_1920x1080": TROUBLE,
}

if __name__ == "__main__":
    pg.CSS += EXTRA
    pg.JOBS.clear()
    for name, body in SLIDES.items():
        pg.JOBS[name] = (1920, 1080, body)
    pg.main()
