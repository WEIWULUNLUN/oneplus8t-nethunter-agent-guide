import serial, struct, time, sys

# usage: python sahara_probe.py COM75
PORT = sys.argv[1] if len(sys.argv) > 1 else 'COM<your-9008-port>'
s = serial.Serial(PORT, 115200, timeout=1)
print('OPEN', s.is_open, flush=True)

def send_cmd(cmd, payload=b''):
    pkt = struct.pack('<II', cmd, 8 + len(payload)) + payload
    s.write(pkt)
    s.flush()
    print('TX', pkt[:48].hex(' '), flush=True)

t0 = time.time()
buf = b''
try:
    while time.time() - t0 < 20:
        d = s.read(4096)
        if d:
            buf += d
            print('RX', len(d), d[:64].hex(' '), flush=True)
            while len(buf) >= 8:
                cmd, length = struct.unpack_from('<II', buf, 0)
                if length < 8 or length > 0x100000:
                    print('BAD HDR, resync', flush=True)
                    buf = buf[1:]
                    continue
                if len(buf) < length:
                    break
                body = buf[8:length]
                buf = buf[length:]
                print('PKT cmd=0x%x len=%d body=%s' % (cmd, length, body[:48].hex(' ')), flush=True)
                if cmd == 0x01:  # HELLO
                    ver, compat, mode = struct.unpack_from('<III', body, 0)
                    print('  HELLO ver=%d compat=%d mode=%d' % (ver, compat, mode), flush=True)
                    send_cmd(0x02, struct.pack('<III', ver, compat, mode))
                elif cmd == 0x03:
                    print('  READ_DATA', flush=True)
                elif cmd == 0x05:
                    print('  DATA', flush=True)
                elif cmd == 0x06:
                    print('  END_OF_IMAGE', flush=True)
        else:
            pass
finally:
    s.close()
print('DONE', flush=True)
