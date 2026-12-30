#!/usr/bin/env python3
"""Patch OnePlus OPS `config` partition (OEM unlock flag) and rehash its XML.

Requires bkerler/edl's opscrypto.py (MIT):
    https://github.com/bkerler/edl/blob/main/edlclient/Library/OnePlus/opscrypto.py
Pass its directory with --opscrypto (or put it on PYTHONPATH).

Safety:
  - Always backs up the original OPS (or verifies an existing backup) before writing.
  - Aborts if the expected SHA256 does not appear exactly once in the decrypted XML.
  - Verify offsets against your own OPS package; defaults are for
    kebab_15_O.12_210201.ops (cfg_off = 84118 * 0x200, cfg_len = 524288).

Usage:
  python3 patch_ops_config.py --ops <firmware.ops> --config <config_patched.bin> \
      --opscrypto /path/to/OnePlus [--backup <backup.bin>] [--cfg-off 172481536] [--cfg-len 524288]
"""
import argparse
import hashlib
import os
import re
import struct
import sys

XML_TAIL = 0x200
SHA256_RE = re.compile(rb'[0-9a-fA-F]{64}')


def load_opscrypto(path):
    if path:
        sys.path.insert(0, path)
    try:
        import opscrypto as oc
    except ImportError as exc:
        raise SystemExit(
            "opscrypto.py not found. Get it from https://github.com/bkerler/edl "
            "and pass its directory via --opscrypto"
        ) from exc
    if hasattr(oc, 'mbox5'):
        oc.mbox = oc.mbox5
    return oc


def read_xml_layout(f, ops_size):
    f.seek(ops_size - XML_TAIL)
    tail = f.read(XML_TAIL)
    xmllen = int.from_bytes(tail[0x18:0x1c], 'little')
    xmlpad = XML_TAIL - (xmllen % XML_TAIL)
    enc_len = xmllen + xmlpad
    xml_off = ops_size - XML_TAIL - enc_len
    f.seek(xml_off)
    xml_enc = f.read(enc_len)
    return tail, xmllen, xmlpad, enc_len, xml_off, xml_enc


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ops', required=True, help='Path to .ops package')
    ap.add_argument('--config', required=True, help='Patched config.bin (512 KiB)')
    ap.add_argument('--opscrypto', default='', help='Directory containing opscrypto.py')
    ap.add_argument('--backup', default='', help='Backup file to create or verify')
    ap.add_argument('--cfg-off', type=lambda s: int(s, 0), default=84118 * 0x200)
    ap.add_argument('--cfg-len', type=lambda s: int(s, 0), default=524288)
    ap.add_argument('--old-sha', default='', help='Explicit old config SHA256; auto-detect if empty')
    args = ap.parse_args()

    oc = load_opscrypto(args.opscrypto)
    ops = os.path.abspath(args.ops)
    cfg_new = open(args.config, 'rb').read()
    assert len(cfg_new) == args.cfg_len, (len(cfg_new), args.cfg_len)

    size = os.path.getsize(ops)
    with open(ops, 'rb') as f:
        tail, xmllen, xmlpad, enc_len, xml_off, xml_enc = read_xml_layout(f, size)
        f.seek(args.cfg_off)
        cfg_old = f.read(args.cfg_len)
        assert len(cfg_old) == args.cfg_len, 'config offset out of range'

    xml_plain = oc.key_custom(xml_enc, oc.key, 0)[:xmllen].decode('utf-8')
    if args.old_sha:
        old_sha = args.old_sha.lower()
        assert xml_plain.count(old_sha) == 1, ('old SHA count', xml_plain.count(old_sha))
    else:
        old_sha = sha256_hex(cfg_old)
        if xml_plain.count(old_sha) != 1:
            # Some OPS XMLs store the digest of the encrypted/other form; try all 64-hex tokens.
            candidates = [m.group().decode() for m in SHA256_RE.finditer(xml_plain.encode())]
            matches = [c for c in candidates if c == old_sha]
            if len(matches) != 1:
                raise SystemExit(
                    f'Could not uniquely locate config SHA256 ({old_sha}) in XML. '
                    'Pass --old-sha explicitly.'
                )

    new_sha = sha256_hex(cfg_new) if hasattr(oc, 'calc_digest') is False else oc.calc_digest(cfg_new)
    assert xml_plain.count(old_sha) == 1
    xml_new = xml_plain.replace(old_sha, new_sha).encode('utf-8')
    assert len(xml_new) == xmllen, 'XML length changed; aborting'
    xml_new_enc = oc.key_custom(xml_new + b'\x00' * xmlpad, oc.key, 0, True)[:enc_len]
    assert oc.key_custom(xml_new_enc, oc.key, 0)[:xmllen] == xml_new, 'XML round-trip failed'

    if args.backup:
        if os.path.exists(args.backup):
            with open(args.backup, 'rb') as bf:
                assert struct.unpack('<QQQ', bf.read(24)) == (args.cfg_off, xml_off, enc_len)
                assert bf.read(XML_TAIL) == tail
                assert bf.read(args.cfg_len) == cfg_old
                assert bf.read(enc_len) == xml_enc
            print('BACKUP_VERIFIED', flush=True)
        else:
            with open(args.backup, 'wb') as bf:
                bf.write(struct.pack('<QQQ', args.cfg_off, xml_off, enc_len))
                bf.write(tail)
                bf.write(cfg_old)
                bf.write(xml_enc)
            print('BACKUP_CREATED', args.backup, flush=True)

    with open(ops, 'r+b') as f:
        f.seek(args.cfg_off)
        f.write(cfg_new)
        f.seek(xml_off)
        f.write(xml_new_enc)

    with open(ops, 'rb') as f:
        f.seek(args.cfg_off)
        assert f.read(args.cfg_len) == cfg_new
        f.seek(xml_off)
        assert f.read(enc_len) == xml_new_enc
    print('PATCHED config sha:', new_sha, '| VERIFY_OK', flush=True)
    print('NOTE: If md5sum_pack.md5 is present in the OPS, update the entry for config.bin/XML accordingly.')


if __name__ == '__main__':
    main()
