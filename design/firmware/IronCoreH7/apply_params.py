#!/usr/bin/env python3
"""Write a NAME,VALUE .param file to an ArduPilot board over USB and read every value back.

Usage: python3 apply_params.py MiniHawk_IronCoreH7.param [/dev/cu.usbmodem101]
Close QGroundControl first (it holds the USB port). The board must be disarmed.
Settings the board doesn't know yet (e.g. Q_TILT_* before Q_ENABLE takes effect) are retried after a reboot,
up to 3 reboots. Plain Python, no extra packages: MAVLink v1 out, v1/v2 in.
"""
import glob, os, struct, sys, termios, time

def x25(data, crc=0xFFFF):
    for c in data:
        t = (c ^ (crc & 0xFF)) & 0xFF
        t = (t ^ (t << 4)) & 0xFF
        crc = ((crc >> 8) ^ (t << 8) ^ (t << 3) ^ (t >> 4)) & 0xFFFF
    return crc

assert x25(b"123456789") == 0x6F91, "CRC self-check failed"  # CRC-16/MCRF4XX check value

CRC_EXTRA = {23: 168, 76: 152}  # PARAM_SET, COMMAND_LONG
seq = 0

def frame(msgid, payload):
    global seq
    hdr = bytes([len(payload), seq & 0xFF, 255, 190, msgid])
    seq += 1
    crc = x25(bytes([CRC_EXTRA[msgid]]), x25(hdr + payload))
    return b"\xfe" + hdr + payload + struct.pack("<H", crc)

def read_params_file(path):
    out = []
    for line in open(path):
        line = line.split("#")[0].strip()
        if line:
            name, val = line.split(",")
            assert len(name.strip()) <= 16, name
            out.append((name.strip(), float(val)))
    return out

class Link:
    def __init__(self, port):
        self.fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        a = termios.tcgetattr(self.fd)
        a[0] = a[1] = a[3] = 0
        a[2] |= termios.CLOCAL | termios.CREAD
        a[4] = a[5] = termios.B115200
        termios.tcsetattr(self.fd, termios.TCSANOW, a)
        self.buf = b""

    def close(self):
        os.close(self.fd)

    def send(self, data):
        os.write(self.fd, data)

    def messages(self, timeout):
        """Yield (msgid, payload) until timeout seconds pass."""
        end = time.time() + timeout
        while time.time() < end:
            try:
                self.buf += os.read(self.fd, 4096)
            except BlockingIOError:
                time.sleep(0.01)
            while True:
                i1, i2 = self.buf.find(b"\xfe"), self.buf.find(b"\xfd")
                starts = [i for i in (i1, i2) if i >= 0]
                if not starts:
                    self.buf = b""
                    break
                i = min(starts)
                b = self.buf[i:]
                if b[0] == 0xFD:
                    if len(b) < 10 or len(b) < 12 + b[1] + (13 if b[2] & 1 else 0):
                        self.buf = b; break
                    L = b[1]; mid = b[7] | b[8] << 8 | b[9] << 16; p = b[10:10 + L]
                    self.buf = b[12 + L + (13 if b[2] & 1 else 0):]
                else:
                    if len(b) < 8 or len(b) < 8 + b[1]:
                        self.buf = b; break
                    L = b[1]; mid = b[5]; p = b[6:6 + L]
                    self.buf = b[8 + L:]
                yield mid, p

def wait_heartbeat(link, timeout=10):
    for mid, p in link.messages(timeout):
        if mid == 0 and len(p) >= 7:
            p = p + bytes(9 - len(p))
            return p[6] & 128  # armed flag
    raise SystemExit("No heartbeat from the board. Is QGroundControl closed and the board plugged in?")

def set_param(link, name, value):
    """Returns the value the board reports, or None if it doesn't know the name."""
    pl = struct.pack("<fBB16sB", value, 1, 1, name.encode(), 9)
    for _ in range(3):
        link.send(frame(23, pl))
        for mid, p in link.messages(1.0):
            if mid == 22:
                p = p + bytes(25 - len(p))
                v, _, _, pid, _ = struct.unpack("<fHH16sB", p[:25])
                if pid.rstrip(b"\0").decode(errors="replace") == name:
                    return v
    return None

def reboot(link):
    link.send(frame(76, struct.pack("<7fHBBB", 1, 0, 0, 0, 0, 0, 0, 246, 1, 1, 0)))
    link.close()
    time.sleep(2)
    for _ in range(40):
        ports = glob.glob("/dev/cu.usbmodem*")
        if ports:
            time.sleep(1.5)
            try:
                return Link(ports[0])
            except OSError:
                pass
        time.sleep(0.5)
    raise SystemExit("Board did not come back after reboot.")

def main():
    params = read_params_file(sys.argv[1])
    port = sys.argv[2] if len(sys.argv) > 2 else (glob.glob("/dev/cu.usbmodem*") or [None])[0]
    if not port:
        raise SystemExit("No /dev/cu.usbmodem* port found.")
    link = Link(port)
    if wait_heartbeat(link):
        raise SystemExit("Board is ARMED. Disarm it first.")
    pending, done = params, {}
    for rnd in range(4):
        missing = []
        for name, val in pending:
            got = set_param(link, name, val)
            if got is None:
                missing.append((name, val))
            else:
                done[name] = (val, got)
        print(f"pass {rnd + 1}: {len(pending) - len(missing)} set, {len(missing)} not known yet")
        pending = missing
        link = reboot(link)  # always reboot: frame, tilt and PWM-type changes need it
        wait_heartbeat(link, 20)
        if not pending:
            break
    bad = {n: v for n, v in done.items() if abs(v[0] - v[1]) > 1e-3 * max(1, abs(v[0]))}
    print(f"\n{len(done)} of {len(params)} settings confirmed by read-back.")
    for n, (want, got) in bad.items():
        print(f"  MISMATCH {n}: wanted {want}, board has {got}")
    for n, v in pending:
        print(f"  NOT SET {n} (board doesn't know this name)")
    link.close()
    sys.exit(1 if bad or pending else 0)

if __name__ == "__main__":
    main()
