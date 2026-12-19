"""Factory I/O tag model + CSV import."""
import csv
import re
from dataclasses import dataclass, asdict

from .modbus_server import CO, DI, HR, IR
from .slmp import format_device

# Factory I/O address text -> Modbus area
AREA_LABEL = {DI: "Input", CO: "Coil", IR: "Input Reg", HR: "Holding Reg"}
# accepts "Input Reg 0", "Input Register 0", "Holding Reg 0", "Input 0", "Discrete Input 0", "Coil 0"
_ADDR_RE = re.compile(r"^\s*(?:(input\s*reg(?:ister)?)|(holding\s*reg(?:ister)?)|((?:discrete\s*)?input)|(coil))"
                      r"\s*(\d+)\s*$", re.I)


@dataclass
class Tag:
    name: str
    fio_type: str      # "Input" = sensor (FIO -> PLC), "Output" = actuator (PLC -> FIO)
    data_type: str     # Bool / Int / Float
    area: str          # coil / di / hr / ir
    address: int
    device: str = ""   # PLC device, e.g. X0, Y10, D100
    enabled: bool = True

    @property
    def to_plc(self):
        return self.fio_type.lower() == "input"

    @property
    def is_bit(self):
        return self.area in (CO, DI)

    @property
    def modbus_text(self):
        return f"{AREA_LABEL[self.area]} {self.address}"

    def to_dict(self):
        return asdict(self)


def parse_address(text):
    m = _ADDR_RE.match(text or "")
    if not m:
        raise ValueError(f"unknown address {text!r}")
    area = (IR, HR, DI, CO)[[i for i in range(4) if m.group(i + 1)][0]]
    return area, int(m.group(5))


def load_csv(path):
    """Returns (tags, warnings)."""
    tags, warns = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            try:
                area, addr = parse_address(row.get("address", ""))
            except ValueError as e:
                warns.append(f"line {i}: {e}")
                continue
            ftype = row.get("type", "").capitalize()
            if ftype not in ("Input", "Output"):  # infer: FIO writes coil/HR, reads DI/IR
                ftype = "Input" if area in (CO, HR) else "Output"
            tags.append(Tag(row.get("name", f"Tag{i}"), ftype, row.get("data type", "Bool") or "Bool", area, addr))
    seen = {}
    for t in tags:
        key = (t.fio_type, t.area, t.address)
        if key in seen:
            warns.append(f"'{t.name}' and '{seen[key]}' share {t.modbus_text}")
        seen[key] = t.name
    names = [t.name for t in tags]
    for n in sorted({n for n in names if names.count(n) > 1}):
        warns.append(f"duplicate tag name '{n}'")
    return tags, warns


def auto_assign(tags, xy_base=8, sensor_reg_start=100, actuator_reg_start=200, only_empty=False):
    """Sensors bit -> X<addr>, actuators bit -> Y<addr>, registers -> D."""
    for t in tags:
        if only_empty and t.device:
            continue
        if t.is_bit:
            t.device = format_device("X" if t.to_plc else "Y", t.address, xy_base)
        else:
            t.device = f"D{(sensor_reg_start if t.to_plc else actuator_reg_start) + t.address}"
