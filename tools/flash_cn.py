import os, subprocess, sys, time, re

# Set FASTBOOT and IMG_DIR to your local paths before running.
FB = os.environ.get('FASTBOOT', 'fastboot')
IMG = os.environ.get('IMG_DIR', './images_cn')
dyn = [
    ('system', 1697644544),
    ('system_ext', 1293942784),
    ('product', 491782144),
    ('odm', 35651584),
    ('vendor', 1552941056),
    ('oem_cust1', 1073741824),
    ('oem_cust2', 314572800),
]

def run(args, allow_fail=False):
    p = subprocess.run([FB] + args, capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().replace('\n', ' | ')
    print(' '.join(args), '-> rc=', p.returncode, out[-180:], flush=True)
    if p.returncode != 0 and not allow_fail:
        print('FAILED', flush=True)
        sys.exit(1)
    return out

def userspace():
    o = run(['getvar', 'is-userspace'], True)
    return 'is-userspace: yes' in o or 'is-userspace:yes' in o

assert userspace(), 'not in fastbotd'
o = run(['getvar', 'all'])
existing = []
for line in o.split(' | '):
    if 'is-logical:' in line and ':yes' in line:
        name = line.split('is-logical:')[1].split(':')[0].strip()
        existing.append(name)
existing = sorted(set(existing))
print('existing logical:', existing, flush=True)
for p in existing:
    run(['delete-logical-partition', p], True)

if not userspace():
    run(['reboot', 'fastboot'], True)
    for _ in range(90):
        time.sleep(2)
        try:
            if userspace():
                break
        except Exception:
            pass

for name, size in dyn:
    run(['create-logical-partition', name + '_a', str(size)])
for name, size in dyn:
    run(['flash', name + '_a', os.path.join(IMG, name + '.img')])
print('DYNAMIC CN FLASH DONE', flush=True)
