# FIO GX Bridge

Connects **Factory I/O** to **Mitsubishi GX Simulator3** (GX Works3), so you can practise PLC programming on a 3D factory without real hardware.

เชื่อม Factory I/O กับ GX Simulator3 ผ่าน Modbus TCP ↔ SLMP เพื่อฝึกเขียนโปรแกรม PLC Mitsubishi กับโรงงานจำลอง 3 มิติ ฟรีและเปิดซอร์ส (MIT)

```
Factory I/O                    FIO GX Bridge                     GX Works3
Modbus TCP/IP Client ──502──▶  Modbus server ⇄ SLMP client ──5511──▶ GX Simulator3
```

GX Simulator3 has no Modbus support, so the bridge translates Modbus TCP to SLMP (MC protocol 3E binary).

![UI](docs/screenshots/ui_running.png)

## Features
- Imports the tag CSV that Factory I/O exports, and auto-assigns PLC devices (FX5 octal X/Y, or iQ-R hex X/Y).
- Live monitor of every tag. Status LEDs for Factory I/O and the PLC.
- Sensors are written only when they change. Actuators are batch-read every scan. Reconnects automatically.
- No time limit and no registration.

## Requirements
- Windows 10/11 x64
- Factory I/O with the **Modbus TCP/IP Client** driver (Modbus & OPC edition or Ultimate)
- GX Works3 with GX Simulator3 (FX5 / iQ-R)

## Install
- **Installer:** download `FIOGXBridge_Setup_<version>.exe` from Releases.
- **From source:**
  ```
  py -3.12 -m venv .venv
  .venv\Scripts\python -m pip install -r requirements.txt
  .venv\Scripts\python main.py
  ```

## Setup
1. **GX Works3:** go to Module Parameter → Ethernet Port → Application Settings, and set Online Change to **Enable All (SLMP)**. Write the parameters, then start GX Simulator3. If you skip this, writes fail with SLMP end code `0x0055`.
2. **Factory I/O:** set Drivers to **Modbus TCP/IP Client**, Host `127.0.0.1`, Port `502`, Read Digital = **Inputs**. Set Register Inputs to a count of at least 1 if you use Int sensors. Export the tags (Tag Export → CSV).
3. **FIO GX Bridge:** Import Tags → pick the CSV → Auto Assign (or edit devices) → **START**. Then click Connect in Factory I/O.

| Factory I/O tag | Modbus | Default PLC device |
|---|---|---|
| Sensor (Bool) | Coil N | `X` |
| Actuator (Bool) | Input N | `Y` |
| Sensor (Int/Float) | Holding Register N | `D` |
| Actuator (Int/Float) | Input Register N | `D` |

Int and Float values travel as one 16-bit word. For Float, use the driver's Scale setting.

The full guide (Thai and English) is in [`docs/User_Guide.pdf`](docs/User_Guide.pdf).

## Development
- Test: `.venv\Scripts\python tests\test_e2e.py` (pymodbus stands in for Factory I/O, and a fake PLC stands in for GX Simulator3).
- Build the installer: `powershell -ExecutionPolicy Bypass -File installer\build.ps1` (needs PyInstaller and Inno Setup 6).
- Code layout: `fiobridge/` holds `modbus_server.py`, `slmp.py`, `bridge.py`, `tags.py`, and `ui.py`. See `CLAUDE.md` and `docs/UI_DESIGN.md`.

Issues and pull requests are welcome.

## License
[MIT](LICENSE) © 2026 Palmmie (YouTube: Palmmie Automation)

Factory I/O is a trademark of Real Games. GX Works3 and MELSEC are trademarks of Mitsubishi Electric. This project is not affiliated with either company.
