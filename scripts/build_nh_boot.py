#!/usr/bin/env python3
"""Offline builder: NetHunter kernel + existing Magisk ramdisk boot image.

Only manipulates boot image bytes on the PC; never touches /system on the phone.
Usage:
  python3 build_nh_boot.py <orig_boot.img> <kernel-nethunter.zip or Image.gz-dtb> <out.img>
"""
import struct
import sys
import zipfile
import zlib

MAGIC = b'ANDROID!'


def align(x, page):
    return ((x + page - 1) // page) * page


def parse_boot(data):
    assert data[:8] == MAGIC, 'not an Android boot image'
    (magic_lo, magic_hi, kernel_size, kernel_addr, ramdisk_size, ramdisk_addr,
     second_size, second_addr, tags_addr, page_size, header_version,
     os_version) = struct.unpack_from('<12I', data, 0)
    name = data[48:64]
    cmdline = data[64:576]
    _id = data[576:584]
    extra_cmdline = data[584:1608]
    off = page_size
    kernel = data[off:off + kernel_size]
    off += align(kernel_size, page_size)
    ramdisk = data[off:off + ramdisk_size]
    off += align(ramdisk_size, page_size)
    second = data[off:off + second_size]
    off += align(second_size, page_size)
    dtb = data[off:] if header_version >= 2 else b''
    return dict(page_size=page_size, header_version=header_version,
                kernel_addr=kernel_addr, ramdisk_addr=ramdisk_addr,
                second_addr=second_addr, tags_addr=tags_addr,
                os_version=os_version, name=name, cmdline=cmdline,
                _id=_id, extra_cmdline=extra_cmdline,
                kernel=kernel, ramdisk=ramdisk, second=second, dtb=dtb)


def build_boot(h, kernel, ramdisk, dtb=b''):
    page = h['page_size']
    assert page == 4096
    out = bytearray(page)
    struct.pack_into('<12I', out, 0,
                     struct.unpack('<I', MAGIC[:4])[0], struct.unpack('<I', MAGIC[4:])[0],
                     len(kernel), h['kernel_addr'],
                     len(ramdisk), h['ramdisk_addr'],
                     len(h['second']), h['second_addr'],
                     h['tags_addr'], page, h['header_version'], h['os_version'])
    out[48:64] = h['name']
    out[64:576] = h['cmdline']
    out[576:584] = h['_id']
    out[584:1608] = h['extra_cmdline']

    def append(blob):
        out.extend(blob)
        out.extend(b'\x00' * (align(len(blob), page) - len(blob)))

    append(kernel)
    append(ramdisk)
    append(h['second'])
    if h['header_version'] >= 2 and dtb:
        out.extend(dtb)
    return bytes(out)


def split_image_gz_dtb(data):
    o = zlib.decompressobj(16 + zlib.MAX_WBITS)
    kernel = o.decompress(data) + o.flush()
    dtb = o.unused_data
    assert dtb.startswith(b'\xd0\x0d\xfe\xed'), 'dtb magic missing'
    return kernel, dtb


def main():
    if len(sys.argv) != 4:
        raise SystemExit('Usage: build_nh_boot.py <orig_boot.img> <kernel.zip|Image.gz-dtb> <out.img>')
    orig_path, nh_src, out_path = sys.argv[1:4]
    orig = open(orig_path, 'rb').read()
    h = parse_boot(orig)
    print('orig: kernel=%d ramdisk=%d dtb=%d page=%d hdr_ver=%d'
          % (len(h['kernel']), len(h['ramdisk']), len(h['dtb']), h['page_size'], h['header_version']))

    data = zipfile.ZipFile(nh_src).read('Image.gz-dtb') if nh_src.lower().endswith('.zip') else open(nh_src, 'rb').read()
    kernel, dtb = split_image_gz_dtb(data)
    print('nh: kernel=%d dtb=%d' % (len(kernel), len(dtb)))

    # AnyKernel3 Magisk compatibility hexpatch
    old, new = b'skp_initramfs\x00', b'want_initramfs\x00'
    cnt = kernel.count(old)
    if cnt:
        kernel = kernel.replace(old, new)
        print('magisk hexpatch applied:', cnt, 'occurrence(s)')
    else:
        print('WARNING: skp_initramfs not found; Magisk may still work if ramdisk is preserved')

    new_boot = build_boot(h, kernel, h['ramdisk'], dtb)
    open(out_path, 'wb').write(new_boot)
    print('wrote', out_path, len(new_boot))


if __name__ == '__main__':
    main()
