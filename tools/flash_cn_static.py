import os, subprocess, sys, time

# Set FASTBOOT and IMG_DIR to your local paths before running.
# WARNING: This script flashes critical partitions and runs `fastboot -w`.
FB = os.environ.get('FASTBOOT', 'fastboot')
IMG = os.environ.get('IMG_DIR', './images_cn')

def run(args, allow_fail=False):
    p = subprocess.run([FB] + args, capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().replace('\n', ' | ')
    print(' '.join(args), '-> rc=', p.returncode, out[-160:], flush=True)
    if p.returncode != 0 and not allow_fail:
        print('FAILED', flush=True)
        sys.exit(1)
    return out

# switch back to bootloader
run(['reboot', 'bootloader'], True)
for _ in range(30):
    time.sleep(2)
    o = run(['getvar', 'is-userspace'], True)
    if 'is-userspace: no' in o:
        break
print('in bootloader', flush=True)

# get slot info
info = run(['getvar', 'all'])
has_slot = {}
exists = set()
for line in info.split(' | '):
    if 'has-slot:' in line:
        parts = line.split('has-slot:')[1].split(':')
        if len(parts) >= 2:
            has_slot[parts[0].strip()] = parts[-1].strip()
    if 'partition-size:' in line:
        exists.add(line.split('partition-size:')[1].split(':')[0].strip())

static = [
    'boot', 'recovery', 'dtbo', 'logo', 'modem', 'dsp', 'bluetooth',
    'aop', 'cmnlib', 'cmnlib64', 'devcfg', 'featenabler', 'imagefv',
    'keymaster', 'multiimgoem', 'qupfw', 'storsec', 'uefisecapp',
    'abl', 'hyp', 'tz', 'xbl', 'xbl_config',
    'mdm_oem_stanvbk', 'spunvm',
]
ok, denied = [], []
for name in static:
    f = os.path.join(IMG, name + '.img')
    if not os.path.exists(f):
        continue
    slot = has_slot.get(name, 'yes')
    if slot == 'no' or name in ('mdm_oem_stanvbk', 'spunvm'):
        parts = [name]
    else:
        parts = [name + '_a', name + '_b']
    for part in parts:
        o = run(['flash', part, f], True)
        if 'OKAY' in o and 'FAILED' not in o:
            ok.append(part)
        else:
            denied.append((part, o[-120:]))

# vbmeta last with verity disabled
for vb in ('vbmeta_system', 'vbmeta'):
    f = os.path.join(IMG, vb + '.img')
    for suf in ('_a', '_b'):
        run(['--disable-verity', '--disable-verification', 'flash', vb + suf, f], True)

print('=== OK:', len(ok), ok, flush=True)
print('=== DENIED:', len(denied), [d[0] for d in denied], flush=True)
run(['-w'], True)
run(['set_active', 'a'], True)
run(['reboot'], True)
print('REBOOT DONE', flush=True)
