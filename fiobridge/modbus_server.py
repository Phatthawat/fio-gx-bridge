"""Small threaded Modbus TCP server (FC 1,2,3,4,5,6,15,16) with a shared data store."""
import socket
import socketserver
import struct
import threading

CO, DI, HR, IR = "coil", "di", "hr", "ir"
SIZE = 65536


class DataStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.bits = {CO: bytearray(SIZE), DI: bytearray(SIZE)}
        self.regs = {HR: [0] * SIZE, IR: [0] * SIZE}

    def get(self, area, addr):
        with self.lock:
            return self.bits[area][addr] if area in self.bits else self.regs[area][addr]

    def set(self, area, addr, value):
        with self.lock:
            if area in self.bits:
                self.bits[area][addr] = 1 if value else 0
            else:
                self.regs[area][addr] = int(value) & 0xFFFF


def _exc(fc, code):
    return bytes([fc | 0x80, code])


def handle_pdu(store, pdu):
    fc = pdu[0]
    try:
        if fc in (1, 2, 3, 4):
            addr, cnt = struct.unpack_from(">HH", pdu, 1)
            limit = 2000 if fc <= 2 else 125
            if not 1 <= cnt <= limit:
                return _exc(fc, 3)
            if addr + cnt > SIZE:
                return _exc(fc, 2)
            with store.lock:
                if fc <= 2:
                    src = store.bits[CO if fc == 1 else DI][addr:addr + cnt]
                    out = bytearray((cnt + 7) // 8)
                    for i, b in enumerate(src):
                        if b:
                            out[i >> 3] |= 1 << (i & 7)
                    return bytes([fc, len(out)]) + out
                src = store.regs[HR if fc == 3 else IR][addr:addr + cnt]
                return bytes([fc, cnt * 2]) + struct.pack(f">{cnt}H", *src)
        if fc == 5:
            addr, val = struct.unpack_from(">HH", pdu, 1)
            if val not in (0, 0xFF00):
                return _exc(fc, 3)
            store.set(CO, addr, val == 0xFF00)
            return pdu[:5]
        if fc == 6:
            addr, val = struct.unpack_from(">HH", pdu, 1)
            store.set(HR, addr, val)
            return pdu[:5]
        if fc == 15:
            addr, cnt, nbytes = struct.unpack_from(">HHB", pdu, 1)
            if addr + cnt > SIZE or nbytes < (cnt + 7) // 8:
                return _exc(fc, 2)
            data = pdu[6:6 + nbytes]
            with store.lock:
                for i in range(cnt):
                    store.bits[CO][addr + i] = data[i >> 3] >> (i & 7) & 1
            return pdu[:5]
        if fc == 16:
            addr, cnt, nbytes = struct.unpack_from(">HHB", pdu, 1)
            if addr + cnt > SIZE or nbytes < cnt * 2:
                return _exc(fc, 2)
            vals = struct.unpack_from(f">{cnt}H", pdu, 6)
            with store.lock:
                store.regs[HR][addr:addr + cnt] = list(vals)
            return pdu[:5]
    except struct.error:
        return _exc(fc, 3)
    return _exc(fc, 1)


class _Handler(socketserver.BaseRequestHandler):
    def handle(self):
        srv = self.server
        srv.clients += 1
        sock = self.request
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        try:
            while not srv.stopping:
                hdr = self._recv(7)
                if hdr is None:
                    break
                tid, pid, length, uid = struct.unpack(">HHHB", hdr)
                pdu = self._recv(length - 1)
                if pdu is None:
                    break
                resp = handle_pdu(srv.store, pdu)
                sock.sendall(struct.pack(">HHHB", tid, pid, len(resp) + 1, uid) + resp)
                srv.requests += 1
        except OSError:
            pass
        finally:
            srv.clients -= 1

    def _recv(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.request.recv(n - len(buf))
            if not chunk:
                return None
            buf += chunk
        return buf


class ModbusServer(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, store, host="0.0.0.0", port=502):
        self.store, self.clients, self.requests, self.stopping = store, 0, 0, False
        super().__init__((host, port), _Handler)
        self.thread = None

    def start(self):
        self.thread = threading.Thread(target=self.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True)
        self.thread.start()

    def stop(self):
        self.stopping = True
        self.shutdown()
        self.server_close()
