# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Rule
- ใช้ Token ให้น่อยที่สุด

## Commands
- Setup: `py -3.12 -m venv .venv && .venv/Scripts/python -m pip install -r requirements.txt`
- Run app: `.venv/Scripts/python main.py`
- Test (run after every change): `.venv/Scripts/python tests/test_e2e.py`. It uses pymodbus as a stand-in for Factory I/O and `tests/fake_plc.py` as a fake GX Simulator3. No pytest.
- Build installer: `powershell -ExecutionPolicy Bypass -File installer\build.ps1`. It runs PyInstaller (onedir) to make `dist\FIOGXBridge\`, then Inno Setup (`installer\setup.iss`, per-user, no admin) to make `dist\FIOGXBridge_Setup_<ver>.exe`. Bump the version in `setup.iss`.
- User guide PDF: edit `docs/src/guide.html`, then run `.venv/Scripts/python docs/src/topdf.py <abs guide.html> <abs docs/User_Guide.pdf>` (QtWebEngine handles Thai shaping correctly). The installer ships it as `User_Guide.pdf`.

## Architecture
Factory I/O (Modbus TCP/IP **Client** driver) → `fiobridge` (Modbus **server** + SLMP client) → GX Simulator3 (SLMP 3E binary, `127.0.0.1:5511`). GX Sim3 has no Modbus, so the bridge translates between the two.
- `modbus_server.py`: hand-written threaded server (FC 1/2/3/4/5/6/15/16) with a `DataStore` of 64K coils/DI/HR/IR.
- `slmp.py`: 3E binary client, using batch read (0x0401) and random write (0x1402). `parse_device` reads X/Y numbers in octal (FX5) or hex (iQ-R), depending on `xy_base`.
- `bridge.py`: worker thread. Sensors (`Type=Input`, Factory I/O writes Coil/HR) are pushed to the PLC **only when they change**. `last` is committed only after a successful write, so a failed write is retried on the next scan. A failed write does not stop that scan's reads. Actuators (`Type=Output`, Factory I/O reads DI/IR or Coil/HR) are read in contiguous groups every scan. The thread reconnects automatically.
- `tags.py`: CSV import. The Address column is in Factory I/O format: `Input N` = Discrete Input, `Coil N`, `Input Reg N` / `Input Register N`, `Holding Reg N` / `Holding Register N` (Factory I/O exports the short form). Int and Float values travel as one 16-bit word.
- `ui.py`: PySide6, built in code (no .ui files). VS Code–style workbench, documented in **`docs/UI_DESIGN.md`**. Read it before changing the UI.
  - Layout: toolbar, activity bar, side panel (status cards + START/STOP + Runtime), Tags/Settings tabs, collapsible Log panel, and a status bar whose colour shows the overall state.
  - Colour tokens and `STYLE` live at the top of the file. The LIVE column and Direction pill are painted by `CellDelegate`, and the live state is stored in `Qt.UserRole`.
  - While running, config inputs and the Open/Import/Auto actions are disabled. On close it autosaves to `project.json`.

- In the frozen app, `project.json` lives in `%APPDATA%\FIOGXBridge`, and the icon is loaded from `sys._MEIPASS`.

## Gotchas
- SLMP end code **0x0055** means GX Sim3 refuses writes in RUN. Fix it in GX Works3: Module Parameter → Ethernet Port → Application Settings → Online Change = Enable All (SLMP).
- Factory I/O driver setting: Read Digital = Inputs. Register Inputs must have a count ≥ 1, or Factory I/O sends no register values.
