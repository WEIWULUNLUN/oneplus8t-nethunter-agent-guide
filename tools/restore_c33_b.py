import os, subprocess, time, math, sys

# Historical C.33 b-slot restore script from the实战 session.
# Set FASTBOOT, C33_ROOT, IMG_DIR, STATIC_IMG_DIR, SUPER_EMPTY to your local paths.
# WARNING: runs wipe-super and set_active b; confirm before use.
FB = os.environ.get('FASTBOOT', 'fastboot')
C33 = os.environ.get('C33_ROOT', './OnePlus8T')
IMG = os.environ.get('IMG_DIR', './images_c33_full')
STATIC = os.environ.get('STATIC_IMG_DIR', os.path.join(C33, 'images_c33'))
SUPER = os.environ.get('SUPER_EMPTY', './assets/super_empty_kebab.img')

def run(args, allow_fail=False):
    p = subprocess.run([FB] + args, capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().replace('\n', ' | ')
    print(' '.join(args), '->', out[-140:], flush=True)
    bad = ('FAILED' in out) or ('error:' in out.lower())
    if bad and not allow_fail:
        print('STOP ON FAILURE', flush=True)
        sys.exit(1)
    return out

def wait_userspace(want):
    for _ in range(30):
        o = run(['getvar', 'is-userspace'], True)
        if f'is-userspace: {want}' in o:
            return True
        time.sleep(2)
    return False

# 1. bootloader + wipe-super
run(['reboot', 'bootloader'], True)
if not wait_userspace('no'):
    print('Cannot reach bootloader', flush=True); sys.exit(1)
run(['wipe-super', SUPER])

# 2. fastbootd + create logical partitions
run(['reboot', 'fastboot'])
if not wait_userspace('yes'):
    print('Cannot reach fastbootd', flush=True); sys.exit(1)

parts = ['system', 'system_ext', 'product', 'odm', 'vendor',
         'my_product', 'my_engineering', 'my_stock', 'my_company',
         'my_carrier', 'my_region', 'my_heytap', 'my_preload',
         'my_manifest', 'my_bigball']
sizes = {}
for p in parts:
    f = os.path.join(IMG, p + '.img')
    if not os.path.exists(f):
        print('MISSING', f, flush=True); sys.exit(1)
    sizes[p] = os.path.getsize(f)

# system first (largest), rest after
order = ['system'] + [p for p in parts if p != 'system']
for p in order:
    run(['create-logical-partition', p + '_b', str(sizes[p])])
for p in order:
    run(['flash', p + '_b', os.path.join(IMG, p + '.img')])

# 3. bootloader static partitions
run(['reboot', 'bootloader'])
if not wait_userspace('no'):
    print('Cannot reach bootloader', flush=True); sys.exit(1)
run(['flash', 'boot_b', os.path.join(STATIC, 'boot.img')])
run(['flash', 'dtbo_b', os.path.join(STATIC, 'dtbo.img')])
run(['flash', 'recovery_b', os.path.join(STATIC, 'recovery.img')])
run(['--disable-verity', '--disable-verification', 'flash', 'vbmeta_b', os.path.join(STATIC, 'vbmeta.img')])
run(['--disable-verity', '--disable-verification', 'flash', 'vbmeta_system_b', os.path.join(STATIC, 'vbmeta_system.img')])
run(['set_active', 'b'])
run(['reboot'])
print('RESTORE COMPLETE', flush=True)
