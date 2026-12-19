# FIO GX Bridge — UI Design (v1.1, "VS Code Workbench")

Chosen from 3 mockups (`docs/mockups/A_workbench.png`, `B_status_hero.png`, `C_hmi_tiles.png`).
The implementation is in `fiobridge/ui.py`. Screenshots of the real app are in `docs/screenshots/`.

## Goals
- **Users:** students and PLC engineers practising with Factory I/O.
- **Main task:** press START, then watch tag values update live.
- **Style:** modern minimal, VS Code–like (reference: Mech-Vision). Dark with a blue accent.

Priorities, in order:
1. Connection status readable from across the room
2. Live tag table with LED-style ON/OFF
3. A big START/STOP button
4. A log that can be collapsed

## Layout

```
┌ Toolbar: Open · Save | Import Tags · Auto Assign | About ........ "FIO GX Bridge — Open Source" ┐
├──┬──────────────────┬───────────────────────────────────────────────────────────────────────┤
│A │ CONNECTION       │ [Tags (n)] [Settings]                                                   │
│c │ ┌──────────────┐ │  EN  LIVE     NAME                DIRECTION   TYPE  MODBUS    PLC DEVICE │
│t │ │● Factory I/O │ │  ☑   ● ON     Belt Conveyor       PLC → FIO   Bool  Input 0   Y0         │
│i │ └──────────────┘ │  ☑   ○ OFF    ...                                                        │
│v │ ┌──────────────┐ │                                                                         │
│i │ │● GX Sim3     │ │                                                                         │
│t │ └──────────────┘ ├─────────────────────────────────────────────────────────────────────────┤
│y │ [ ■  STOP     ]  │ LOG   PROBLEMS n                                          ⌄ COLLAPSE    │
│  │ RUNTIME          │ 14:40:42  Connected to PLC 127.0.0.1:5511                               │
├──┴──────────────────┴─────────────────────────────────────────────────────────────────────────┤
│ ● RUNNING   FIO ✓   PLC ✓                                                     Created by Palmmie│
└───────────────────────────────────────────────────────────────────────────────────────────────┘
```

| Region | Widget | Notes |
|---|---|---|
| Toolbar | `QToolBar` + `dot_icon()` | Coloured dot icons. The title sits on the right. Open/Import/Auto are disabled while running. |
| Activity bar (48 px) | `QFrame#activity` + `outline_icon()` | Tags tab, Settings tab, Log toggle. The checked button gets a 2 px accent border on the left. |
| Side panel (290 px) | `QFrame#side` | 2 status cards (`Led` 26 px), the START/STOP button (54 px tall), and the Runtime grid (Scan, Cycle, CPU). |
| Main | `QTabWidget` (documentMode) | **Tags** = `QTableWidget` with `CellDelegate`. **Settings** = forms for Modbus, GX Sim3, and scan time. |
| Bottom panel | `QFrame#panel` | LOG and PROBLEMS counter tabs. Collapse hides `logw`. Right-click → Clear Log. |
| Status bar | `QStatusBar` | The whole bar is recoloured by overall state. "Created by Palmmie" sit on the right. |

## Colour tokens (top of `ui.py`)

| Token | Hex | Use |
|---|---|---|
| `BG` | `#1e1e1e` | editor / table background |
| `SIDE` | `#252526` | toolbar, side panel, headers |
| `ACT` | `#333333` | activity bar |
| `TXT` / `MUTED` | `#cccccc` / `#8b8b8b` | text / labels |
| `ACCENT` | `#3794ff` | selected tab, activity indicator, links |
| `GREEN` | `#3fdc7c` | LED on / connected |
| `ORANGE` | `#f0b35b` | waiting, write refused, warnings, FIO→PLC pill |
| `RED` | `#e5534b` | disconnected / error |
| `GREY` | `#3a3f45` | LED off / stopped |
| `SB_IDLE` / `SB_RUN` / `SB_FAULT` | `#007acc` / `#16825d` / `#c42b1c` | status bar background |

The START button is green `#1f8a4c` when stopped and red `#c42b1c` when running (QSS property `running="true"`).

## State mapping

| State | Card LED | Status bar |
|---|---|---|
| Stopped | grey, "stopped" | blue `■ STOPPED` |
| Running, Factory I/O not connected | FIO orange, "waiting for client" | green if the PLC is OK |
| Running, PLC disconnected | PLC red | red `▲ RUNNING · FAULT` |
| Running, PLC refuses writes (0x0055) | PLC orange, "write refused" | red `▲ RUNNING · FAULT` |
| Running, all OK | both green | green `● RUNNING` |

## Components
- **`paint_led(painter, rect, color)`**: a glossy radial-gradient LED with a soft halo. Used by `Led` (status cards) and by `CellDelegate` (the LIVE column).
- **`CellDelegate`**: draws the LIVE column (12 px LED plus a bold ON/OFF, or the Int value in Consolas `#9cdcfe`) and the Direction pill (`#173a52`/`#6fc3df` for PLC→FIO, `#4d3a1a`/`#f0b35b` for FIO→PLC). Live state is stored in `Qt.UserRole` (`"on"`, `"off"`, `"err"`, or `None`).
- **Log colouring**: lines containing warn/skip/failed/error/lost/refuse are orange and add 1 to PROBLEMS. Lines starting with "Connected" or "Modbus server" are green.

## Typography
- Segoe UI 10 pt. Section headers are 8.5 pt semibold uppercase (`QLabel#h`). Card titles are 13 pt bold.
- Consolas for the Modbus address, PLC device, values, and log.

## Rules for future changes
- Keep the tokens in one place: the constants at the top of `ui.py` and the `STYLE` f-string.
- Any new status must be visible in **both** the card LED and the status-bar colour.
- Disable config inputs while running.
