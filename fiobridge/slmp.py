"""Minimal SLMP (MC protocol) 3E binary client for GX Simulator3 / MELSEC."""
import re
import socket
import struct
import threading

# device -> (binary code, is_bit, number base) ; X/Y base is set by numbering mode
DEVICES = {
    "X": (0x9C, True, None), "Y": (0x9D, True, None),
    "M": (0x90, True, 10), "L": (0x92, True, 10), "F": (0x93, True, 10),
    "B": (0xA0, True, 16), "SM": (0x91, True, 10),
    "D": (0xA8, False, 10), "W": (0xB4, False, 16), "R": (0xAF, False, 10),
    "ZR": (0xB0, False, 10), "SD": (0xA9, False, 10),
}
_DEV_RE = re.compile(r"^(SM|SD|ZR|X|Y|M|L|F|B|D|W|R)([0-9A-F]+)$")


class SlmpError(Exception):
    pass


def parse_device(text, xy_base=8):
    """'X10' -> (code, number, is_bit). xy_base 8 = FX5 (octal), 16 = iQ-R (hex)."""
    m = _DEV_RE.match(text.strip().upper())
    if not m:
        raise ValueError(f"bad device: {text!r}")
    name, num = m.groups()
    code, is_bit, base = DEVICES[name]
    try:
        n = int(num, base or xy_base)
    except ValueError:
        raise ValueError(f"bad device number: {text!r}") from None
    return code, n, is_bit


def format_device(name, n, xy_base=8):
    base = DEVICES[name][2] or xy_base
    return name + {8: f"{n:o}", 10: str(n), 16: f"{n:X}"}[base]


class SlmpClient:
    def __init__(self, host="127.0.0.1", port=5511, timeout=2.0):
        self.host, self.port, self.timeout = host, port, timeout
        self.sock = None
        self.lock = threading.Lock()

    @property
    def connected(self):
        return self.sock is not None

    def connect(self):
        self.close()
        s = socket.create_connection((self.host, self.port), self.timeout)
        s.settimeout(self.timeout)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock = s

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None

    def _recv(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("SLMP connection closed")
            buf += chunk
        return buf

    def request(self, cmd, sub, data=b""):
        body = struct.pack("<HHH", 0x0010, cmd, sub) + data  # timer 4s
        frame = struct.pack("<HBBHBH", 0x0050, 0x00, 0xFF, 0x03FF, 0x00, len(body)) + body
        with self.lock:
            if not self.sock:
                raise ConnectionError("not connected")
            try:
                self.sock.sendall(frame)
                hdr = self._recv(9)
                if hdr[0:2] != b"\xD0\x00":
                    raise SlmpError(f"bad response header {hdr.hex()}")
                length = struct.unpack_from("<H", hdr, 7)[0]
                resp = self._recv(length)
            except (OSError, ConnectionError):
                self.close()
                raise
        end = struct.unpack_from("<H", resp, 0)[0]
        if end:
            raise SlmpError(f"SLMP end code 0x{end:04X}")
        return resp[2:]

    # --- batch read / random write ---
    def read_bits(self, code, start, count):
        d = self.request(0x0401, 0x0001, struct.pack("<I", start)[:3] + bytes([code]) + struct.pack("<H", count))
        out = []
        for b in d:
            out += [b >> 4 & 1, b & 1]
        return out[:count]

    def read_words(self, code, start, count):
        d = self.request(0x0401, 0x0000, struct.pack("<I", start)[:3] + bytes([code]) + struct.pack("<H", count))
        return list(struct.unpack(f"<{count}h", d[: count * 2]))

    def write_bits(self, points):
        """points: [(code, number, 0/1)], max 188 per request."""
        for i in range(0, len(points), 188):
            chunk = points[i:i + 188]
            data = bytes([len(chunk)]) + b"".join(
                struct.pack("<I", n)[:3] + bytes([c, 1 if v else 0]) for c, n, v in chunk)
            self.request(0x1402, 0x0001, data)

    def write_words(self, points):
        """points: [(code, number, int16)], max 160 per request."""
        for i in range(0, len(points), 160):
            chunk = points[i:i + 160]
            data = bytes([len(chunk), 0]) + b"".join(
                struct.pack("<I", n)[:3] + bytes([c]) + struct.pack("<H", v & 0xFFFF) for c, n, v in chunk)
            self.request(0x1402, 0x0000, data)
