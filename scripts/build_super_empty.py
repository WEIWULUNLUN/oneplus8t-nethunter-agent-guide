#!/usr/bin/env python3
"""Build an empty Android liblp `super` sparse image (Virtual A/B device).

Used with `fastboot wipe-super <out.img>` to rebuild broken super metadata.
Defaults match OnePlus 8T (kebab): 7 GiB super, 4096-byte blocks, 3 metadata slots.

HARD GATE: `fastboot wipe-super` erases dynamic partition tables. Confirm with the user first.
"""
import argparse
import hashlib
import struct

BS = 4096
META = 65536
SLOTS = 3
GEOM_OFF = 4096
FIRST_LOGICAL_SECTOR = 2048  # 1 MiB


def sha(b):
    return hashlib.sha256(b).digest()


def build(total):
    pri_meta = GEOM_OFF + 2 * BS
    bak_meta = pri_meta + META * SLOTS

    geom = bytearray(52)
    struct.pack_into('<II', geom, 0, 0x616c4467, 52)
    struct.pack_into('<III', geom, 40, META, SLOTS, BS)
    geom[8:40] = sha(bytes(geom[:8]) + bytes(32) + geom[40:52])
    geom = bytes(geom)

    grp = bytearray(48)
    grp[:7] = b'default'
    struct.pack_into('<IQ', grp, 36, 0, 0)

    bd = bytearray(64)
    struct.pack_into('<QIIQ', bd, 0, FIRST_LOGICAL_SECTOR, 1048576, 0, total)
    bd[24:29] = b'super'

    tables = bytes(grp) + bytes(bd)
    hdr = bytearray(256)
    struct.pack_into('<IHHI', hdr, 0, 0x414C5030, 10, 2, 256)
    struct.pack_into('<I', hdr, 44, len(tables))
    hdr[48:80] = sha(tables)
    for i, (o, n, s) in enumerate([(0, 0, 52), (0, 0, 24), (0, 1, 48), (48, 1, 64)]):
        struct.pack_into('<III', hdr, 80 + i * 12, o, n, s)
    struct.pack_into('<I', hdr, 128, 1)  # VIRTUAL_AB_DEVICE
    h2 = bytearray(hdr)
    h2[12:44] = bytes(32)
    hdr[12:44] = sha(bytes(h2))
    meta = bytes(hdr) + tables

    regions = {}

    def put(off, data):
        assert off % BS == 0
        for i in range(0, len(data), BS):
            regions[off // BS + i // BS] = data[i:i + BS].ljust(BS, b'\0')

    put(GEOM_OFF, geom)
    put(GEOM_OFF + BS, geom)
    for s in range(SLOTS):
        put(pri_meta + s * META, meta)
        put(bak_meta + s * META, meta)

    maxb = total // BS
    chunks = []
    cur = 0
    for b in range(maxb + 1):
        if b in regions:
            if b > cur:
                rem = b - cur
                while rem > 0:
                    n = min(rem, 65535)
                    chunks.append(struct.pack('<HHII', 0xCAC3, 0, n, 0))
                    rem -= n
            d = regions[b]
            chunks.append(struct.pack('<HHII', 0xCAC1, 0, 1, len(d)) + d)
            cur = b + 1
    if cur < maxb:
        rem = maxb - cur
        while rem > 0:
            n = min(rem, 65535)
            chunks.append(struct.pack('<HHII', 0xCAC3, 0, n, 0))
            rem -= n
    hdr_sp = struct.pack('<IIIIIIII', 0xED26FF3A, 1, 0, 28, 12, BS, maxb, len(chunks))
    return hdr_sp + b''.join(chunks), maxb, len(chunks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--total', type=lambda s: int(s, 0), default=0x1C0000000,
                    help='super partition size in bytes (default 0x1C0000000 = 7 GiB)')
    ap.add_argument('--out', default='super_empty.img')
    args = ap.parse_args()
    out, maxb, nchunks = build(args.total)
    with open(args.out, 'wb') as f:
        f.write(out)
    print(f'wrote {args.out}: {len(out)} bytes, {maxb} blocks, {nchunks} chunks')


if __name__ == '__main__':
    main()
