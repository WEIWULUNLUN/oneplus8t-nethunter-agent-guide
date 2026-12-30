import sys, os, time, threading, json, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

path, url, start_s, end_s = sys.argv[1:5]
start, end = int(start_s), int(end_s)
chunk = 2 * 1024 * 1024
workers = 20
proxy = urllib.request.ProxyHandler({'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'})
opener = urllib.request.build_opener(proxy)

blocks = []
p = start
while p <= end:
    b = min(p + chunk - 1, end)
    blocks.append((p, b))
    p = b + 1

print(f'VERIFY_RANGE {start}..{end} blocks={len(blocks)} ({(end-start+1)/1048576:.1f} MiB)', flush=True)
t0 = time.time()
lock = threading.Lock()
stat = {'done': 0, 'same': 0, 'fixed': 0, 'fail': 0, 'bytes': 0}
state_path = path + '.vstate'
state = {}
if os.path.exists(state_path):
    try:
        state = json.load(open(state_path))
    except Exception:
        state = {}
blocks = [it for it in blocks if f'{it[0]}-{it[1]}' not in state]
print(f'SKIP_DONE remaining={len(blocks)}', flush=True)


def check(item):
    a, b = item
    exp = b - a + 1
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'Range': f'bytes={a}-{b}', 'User-Agent': 'Mozilla/5.0'})
            with opener.open(req, timeout=60) as r:
                data = r.read()
            if len(data) != exp:
                raise IOError('short')
            with open(path, 'r+b') as f:
                f.seek(a)
                old = f.read(exp)
                if old == data:
                    with lock:
                        state[f'{a}-{b}'] = 1
                    return 0, a
                f.seek(a)
                f.write(data)
                with lock:
                    state[f'{a}-{b}'] = 1
                return 1, a
        except Exception:
            time.sleep(2 + attempt * 2)
    return -1, a


with ThreadPoolExecutor(max_workers=workers) as ex:
    futs = [ex.submit(check, it) for it in blocks]
    for fut in as_completed(futs):
        r, off = fut.result()
        with lock:
            stat['done'] += 1
            if r == 0:
                stat['same'] += 1
            elif r == 1:
                stat['fixed'] += 1
            else:
                stat['fail'] += 1
                print(f'FAIL_BLOCK offset={off}', flush=True)
            stat['bytes'] += chunk
            if stat['done'] % 8 == 0 or stat['done'] == len(blocks):
                el = max(0.001, time.time() - t0)
                sp = stat['bytes'] / el / 1048576
                print(f'VERIFY {stat["done"]}/{len(blocks)} same={stat["same"]} fixed={stat["fixed"]} fail={stat["fail"]} {sp:.2f} MiB/s', flush=True)
        with open(state_path, 'w') as sf:
            json.dump(state, sf)

import zlib
c = 0
with open(path, 'rb') as f:
    f.seek(3761)
    left = 1559518892
    while left:
        b = f.read(min(4 * 1024 * 1024, left))
        if not b:
            break
        c = zlib.crc32(b, c)
        left -= len(b)
print('CRC32 payload.bin:', f'{c & 0xffffffff:08x}', 'expected fdeea13f', flush=True)
