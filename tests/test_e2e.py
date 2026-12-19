"""End-to-end: pymodbus client (as Factory I/O) <-> Bridge <-> fake GX Simulator3.
Run: .venv/Scripts/python tests/test_e2e.py"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pymodbus.client import ModbusTcpClient  # noqa: E402

from fake_plc import FakePlc  # noqa: E402
from fiobridge.bridge import Bridge  # noqa: E402
from fiobridge.slmp import parse_device  # noqa: E402
from fiobridge.tags import Tag, auto_assign, load_csv  # noqa: E402

X, Y, D = 0x9C, 0x9D, 0xA8


def wait(cond, t=2.0):
    end = time.time() + t
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return False


def main():
    tags, warns = load_csv(os.path.join(ROOT, "Tags_CV_SORTER_Modbus TCP_IP Client.csv"))
    assert len(tags) == 5 and all(t.area == "di" and not t.to_plc for t in tags), tags
    assert any("duplicate" in w for w in warns), warns
    from fiobridge.tags import parse_address
    assert [parse_address(s) for s in ("Holding Reg 0", "Input Register 3", "Input Reg 1", "Coil 2", "Input 4")] \
        == [("hr", 0), ("ir", 3), ("ir", 1), ("coil", 2), ("di", 4)]
    t2, w2 = load_csv(os.path.join(ROOT, "Tags_CV_SORTER_Modbus TCP_IP Client_2026-11-29-01-12-10.csv"))
    assert len(t2) == 6 and t2[5].area == "hr" and t2[5].to_plc and not any("line" in w for w in w2), (t2, w2)
    tags += [Tag("Sensor A", "Input", "Bool", "coil", 10),
             Tag("Level", "Input", "Int", "hr", 0),
             Tag("Speed", "Output", "Float", "ir", 2)]
    auto_assign(tags, xy_base=8)
    assert [t.device for t in tags] == ["Y0", "Y1", "Y3", "Y5", "Y6", "X12", "D100", "D202"], [t.device for t in tags]
    assert parse_device("X17", 8)[1] == 15 and parse_device("X1F", 16)[1] == 31

    plc = FakePlc(15511)
    br = Bridge(tags, {"mb_host": "127.0.0.1", "mb_port": 15020, "slmp_port": 15511, "scan_ms": 10})
    br.start()
    cl = ModbusTcpClient("127.0.0.1", port=15020)
    try:
        assert wait(lambda: br.plc_ok), "bridge did not connect to PLC"
        assert cl.connect()
        # PLC -> FIO (actuators)
        plc.set(Y, 0, 1); plc.set(Y, 6, 1); plc.set(D, 202, -5)
        assert wait(lambda: cl.read_discrete_inputs(0, 8, slave=1).bits[:8] == [1, 0, 0, 0, 0, 0, 1, 0])
        assert wait(lambda: cl.read_input_registers(2, 1, slave=1).registers[0] == 0xFFFB)
        # FIO -> PLC (sensors)
        cl.write_coils(10, [True], slave=1)
        cl.write_registers(0, [1234], slave=1)
        assert wait(lambda: plc.get(X, 0o12) == 1 and plc.get(D, 100) == 1234)
        cl.write_coil(10, False, slave=1)
        assert wait(lambda: plc.get(X, 0o12) == 0)
        # PLC refuses writes in RUN -> bridge keeps reading and retries the write later
        plc.reject_writes = True
        cl.write_registers(0, [555], slave=1)
        assert wait(lambda: br.write_error and "0x0055" in br.write_error)
        plc.set(Y, 1, 1)
        assert wait(lambda: cl.read_discrete_inputs(1, 1, slave=1).bits[0])
        plc.reject_writes = False
        assert wait(lambda: plc.get(D, 100) == 555 and br.write_error is None)
        assert br.fio_clients == 1
        print(f"PASS  (cycle {br.cycle_ms:.2f} ms)")
    finally:
        cl.close()
        br.stop()
        plc.close()


if __name__ == "__main__":
    main()
