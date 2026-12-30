"""Original OPS config patch used in the实战 session (kebab_15_O.12_210201.ops).
Parameterized version: ../scripts/patch_ops_config.py
Set OPS_PATH / CONFIG_PATCHED / BACKUP_PATH env vars; opscrypto.py is in this directory.
"""
import sys, os, hashlib, struct
sys.argv = ['opscrypto.py', 'decrypt', 'dummy']
sys.path.insert(0, os.environ.get('OPSCRYPTO_DIR', os.path.dirname(os.path.abspath(__file__))))
import opscrypto as oc
oc.mbox = oc.mbox5

ops = os.environ.get('OPS_PATH', './kebab_15_O.12_210201.ops')
patched = os.environ.get('CONFIG_PATCHED', './assets/config_patched.bin')
backup = os.environ.get('BACKUP_PATH', './assets/ops_patch_backup.bin')
sz = os.path.getsize(ops)
cfg_off = 84118 * 0x200
cfg_len = 524288

with open(ops, 'rb') as f:
    f.seek(sz - 0x200)
    hdr = f.read(0x200)
    xmllen = int.from_bytes(hdr[0x18:0x1c], 'little')
    xmlpad = 0x200 - (xmllen % 0x200)
    xml_off = sz - 0x200 - (xmllen + xmlpad)
    xml_enc_len = xmllen + xmlpad
    f.seek(xml_off)
    xml_enc = f.read(xml_enc_len)
    f.seek(cfg_off)
    cfg_old = f.read(cfg_len)

with open(backup, 'rb') as bf:
    b_cfg_off, b_xml_off, b_xml_enc_len = struct.unpack('<QQQ', bf.read(24))
    assert (b_cfg_off, b_xml_off, b_xml_enc_len) == (cfg_off, xml_off, xml_enc_len)
    assert bf.read(0x200) == hdr
    assert bf.read(cfg_len) == cfg_old
    assert bf.read(xml_enc_len) == xml_enc
print('BACKUP_VERIFIED', flush=True)

xml_plain = oc.key_custom(xml_enc, oc.key, 0)[:xmllen].decode('utf-8')
old_sha = '07854d2fef297a06ba81685e660c332de36d5d18d546927d30daad6d7fda1541'
new_sha = oc.calc_digest(patched)
assert xml_plain.count(old_sha) == 1, ('SHA count', xml_plain.count(old_sha))
xml_new = xml_plain.replace(old_sha, new_sha).encode('utf-8')
assert len(xml_new) == xmllen
xml_new_padded = xml_new + b'\x00' * xmlpad
xml_new_enc = oc.key_custom(xml_new_padded, oc.key, 0, True)[:xml_enc_len]
assert len(xml_new_enc) == xml_enc_len
assert oc.key_custom(xml_new_enc, oc.key, 0)[:xmllen] == xml_new
cfg_new = open(patched, 'rb').read()
assert len(cfg_new) == cfg_len

with open(ops, 'r+b') as f:
    f.seek(cfg_off)
    f.write(cfg_new)
    f.seek(xml_off)
    f.write(xml_new_enc)
print('PATCHED config.bin sha:', new_sha, flush=True)

with open(ops, 'rb') as f:
    f.seek(cfg_off)
    assert f.read(cfg_len) == cfg_new
    f.seek(xml_off)
    assert f.read(xml_enc_len) == xml_new_enc
print('VERIFY_OK', flush=True)
