"""Bridge engine: Modbus TCP server (for Factory I/O) <-> SLMP client (GX Simulator3)."""
import threading
import time

from .modbus_server import DataStore, ModbusServer
from .slmp import SlmpClient, SlmpError, parse_device

DEFAULT_CFG = {"mb_host": "0.0.0.0", "mb_port": 502, "slmp_host": "127.0.0.1",
               "slmp_port": 5511, "xy_base": 8, "scan_ms": 20}


def _s16(v):
    return v - 0x10000 if v >= 0x8000 else v


def _groups(items, max_gap=16, max_len=900):
    """items: [(number, payload)] sorted -> [(start, count, [(number, payload)])]."""
    out = []
    for n, p in sorted(items, key=lambda x: x[0]):
        if out and n - out[-1][0] < max_len and n - (out[-1][0] + out[-1][1]) <= max_gap:
            s, _, lst = out[-1]
            out[-1] = (s, max(out[-1][1], n - s + 1), lst + [(n, p)])
        else:
            out.append((n, 1, [(n, p)]))
    return out


class Bridge:
    def __init__(self, tags, cfg, log=print):
        self.tags, self.cfg, self.log = tags, {**DEFAULT_CFG, **cfg}, log
        self.store = DataStore()
        self.values = {}          # tag index -> current value
        self.errors = {}          # tag index -> message
        self.plc_ok = False
        self.write_error = None
        self.cycle_ms = 0.0
        self.server = None
        self._stop = threading.Event()
        self._thread = None
        self._last_err = None

    @property
    def fio_clients(self):
        return self.server.clients if self.server else 0

    def _compile(self):
        self.to_plc, self.from_plc = [], {}
        self.errors.clear()
        for i, t in enumerate(self.tags):
            if not t.enabled:
                continue
            try:
                code, n, is_bit = parse_device(t.device, self.cfg["xy_base"])
            except ValueError as e:
                self.errors[i] = str(e)
                continue
            if is_bit != t.is_bit:
                self.errors[i] = f"{'bit' if t.is_bit else 'word'} tag needs a {'bit' if t.is_bit else 'word'} device"
                continue
            if t.to_plc:
                self.to_plc.append((i, t, code, n, is_bit))
            else:
                self.from_plc.setdefault((code, is_bit), []).append((n, (i, t)))
        self.read_plan = [(code, is_bit, g) for (code, is_bit), items in self.from_plc.items()
                          for g in _groups(items)]
        for i, msg in self.errors.items():
            self.log(f"[skip] {self.tags[i].name}: {msg}")

    def start(self):
        self._compile()
        self.server = ModbusServer(self.store, self.cfg["mb_host"], int(self.cfg["mb_port"]))
        self.server.start()
        self.log(f"Modbus server listening on {self.cfg['mb_host']}:{self.cfg['mb_port']}")
        self.plc = SlmpClient(self.cfg["slmp_host"], int(self.cfg["slmp_port"]))
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(3)
        if self.server:
            self.server.stop()
            self.server = None
        self.plc.close()
        self.plc_ok = False
        self.log("Bridge stopped")

    def _err(self, msg):
        if msg != self._last_err:
            self.log(msg)
            self._last_err = msg

    def _run(self):
        last, next_try = {}, 0.0
        scan = max(1, int(self.cfg["scan_ms"])) / 1000
        while not self._stop.is_set():
            t0 = time.perf_counter()
            if not self.plc.connected:
                self.plc_ok = False
                if t0 >= next_try:
                    try:
                        self.plc.connect()
                        self.plc.read_bits(0x91, 400, 1)  # SM400 probe
                        self.plc_ok, last = True, {}
                        self._last_err = None
                        self.log(f"Connected to PLC {self.cfg['slmp_host']}:{self.cfg['slmp_port']}")
                    except (OSError, ConnectionError, SlmpError) as e:
                        self.plc.close()
                        self._err(f"PLC connect failed: {e} (retrying)")
                        next_try = t0 + 2
            if self.plc.connected:
                try:
                    self._cycle(last)
                    self.plc_ok = True
                except (OSError, ConnectionError) as e:
                    self.plc_ok = False
                    self._err(f"PLC connection lost: {e}")
                    next_try = time.perf_counter() + 1
                except SlmpError as e:
                    self._err(f"PLC error: {e}")
            self.cycle_ms = (time.perf_counter() - t0) * 1000
            self._stop.wait(max(0.0, scan - (time.perf_counter() - t0)))

    def _cycle(self, last):
        bits, words, changed = [], [], {}
        for i, t, code, n, is_bit in self.to_plc:
            v = self.store.get(t.area, t.address)
            self.values[i] = v if is_bit else _s16(v)
            if last.get(i) != v:
                (bits if is_bit else words).append((code, n, v))
                changed[i] = v
        try:
            if bits:
                self.plc.write_bits(bits)
            if words:
                self.plc.write_words(words)
            last.update(changed)  # commit only after success -> failed writes retry next scan
            self.write_error = None
        except SlmpError as e:
            hint = (" -> PLC refuses writes in RUN: enable 'Online Change (SLMP)' in GX Works3 "
                    "Module Parameter > Ethernet Port, then write parameters / restart simulator") \
                if "0x0055" in str(e) else ""
            self.write_error = str(e)
            self._err(f"PLC write failed: {e}{hint}")
        for code, is_bit, (start, count, items) in self.read_plan:
            data = (self.plc.read_bits if is_bit else self.plc.read_words)(code, start, count)
            for n, (i, t) in items:
                v = data[n - start]
                self.store.set(t.area, t.address, v)
                self.values[i] = v
