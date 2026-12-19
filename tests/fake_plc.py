"""Fake SLMP 3E binary server (subset) emulating GX Simulator3 for tests."""
import socketserver
import struct
import threading


class FakePlc(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, port):
        self.dev = {}  # (code, number) -> value
        self.reject_writes = False  # emulate 'online change disabled' (end code 0x0055)
        self.lock = threading.Lock()
        super().__init__(("127.0.0.1", port), _H)
        threading.Thread(target=self.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()

    def get(self, code, n):
        with self.lock:
            return self.dev.get((code, n), 0)

    def set(self, code, n, v):
        with self.lock:
            self.dev[(code, n)] = v

    def close(self):
        self.shutdown()
        self.server_close()


class _H(socketserver.BaseRequestHandler):
    def recv(self, n):
        b = b""
        while len(b) < n:
            c = self.request.recv(n - len(b))
            if not c:
                raise ConnectionError
            b += c
        return b

    def handle(self):
        p = self.server
        try:
            while True:
                hdr = self.recv(9)
                body = self.recv(struct.unpack_from("<H", hdr, 7)[0])
                cmd, sub = struct.unpack_from("<HH", body, 2)
                d = body[6:]
                out, end = b"", 0
                if cmd in (0x1401, 0x1402) and p.reject_writes:
                    cmd, end = None, 0x0055
                if cmd == 0x0401:
                    start = int.from_bytes(d[0:3], "little")
                    code, cnt = d[3], struct.unpack_from("<H", d, 4)[0]
                    vals = [p.get(code, start + i) for i in range(cnt)]
                    if sub == 1:
                        vals += [0] * (cnt % 2)
                        out = bytes((vals[i] << 4) | vals[i + 1] for i in range(0, len(vals), 2))
                    else:
                        out = struct.pack(f"<{cnt}H", *[v & 0xFFFF for v in vals])
                elif cmd == 0x1402 and sub == 1:
                    for i in range(d[0]):
                        e = d[1 + i * 5: 6 + i * 5]
                        p.set(e[3], int.from_bytes(e[0:3], "little"), e[4])
                elif cmd == 0x1402 and sub == 0:
                    for i in range(d[0]):
                        e = d[2 + i * 6: 8 + i * 6]
                        p.set(e[3], int.from_bytes(e[0:3], "little"), struct.unpack_from("<h", e, 4)[0])
                resp = struct.pack("<H", end) + out
                self.request.sendall(b"\xD0\x00\x00\xFF\xFF\x03\x00" + struct.pack("<H", len(resp)) + resp)
        except (ConnectionError, OSError):
            pass
