import sys, os, json, time, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

# usage: python download_range_direct.py <out_path> <size> <url> [referer]
path, size_s, url = sys.argv[1:4]
referer = sys.argv[4] if len(sys.argv) > 4 else ''
size = int(size_s)
chunk = 2 * 1024 * 1024
workers = 20
state_path = path + '.ranges'
opener = urllib.request.build_opener()
HDR = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'}
if referer:
    HDR['Referer'] = referer
print('URL', url[:120], flush=True)

blocks = []
p = 0
while p < size:
    e = min(p + chunk, size) - 1
    blocks.append((p, e))
    p = e + 1

done = set()
if os.path.exists(state_path):
    try:
        done = set(json.load(open(state_path)))
    except Exception:
        done = set()
if not os.path.exists(path) or os.path.getsize(path) != size:
    with open(path, 'wb') as f:
        f.truncate(size)
    done = set()
todo = [(i, a, b) for i, (a, b) in enumerate(blocks) if i not in done]
print(f'START total_blocks={len(blocks)} done={len(done)} todo={len(todo)}', flush=True)

lock = threading.Lock()
t0 = time.time()
base_bytes = len(done) * chunk
bytes_done = [0]


def report(final=False):
    cur = base_bytes + bytes_done[0]
    pct = min(100.0, cur / size * 100)
    el = max(0.001, time.time() - t0)
    spd = bytes_done[0] / el / 1048576
    line = f'PROGRESS {pct:6.2f}%  {cur/1048576:8.1f}/{size/1048576:.1f} MiB  {spd:5.2f} MiB/s  blocks {len(done)}/{len(blocks)}'
    print(line, flush=True)
    if final:
        with open(path + '.progress', 'w') as f:
            f.write(line + '\nFINISHED')


def fetch(item):
    i, a, b = item
    for attempt in range(6):
        try:
            h = dict(HDR)
            h['Range'] = f'bytes={a}-{b}'
            req = urllib.request.Request(url, headers=h)
            with opener.open(req, timeout=60) as resp:
                data = resp.read()
            if len(data) != b - a + 1:
                raise IOError(f'short read {len(data)} != {b-a+1}')
            with open(path, 'r+b') as f:
                f.seek(a)
                f.write(data)
            with lock:
                done.add(i)
                bytes_done[0] += len(data)
                json.dump(sorted(done), open(state_path, 'w'))
                if len(done) % 5 == 0 or len(done) == len(blocks):
                    report(len(done) == len(blocks))
            return
        except Exception as e:
            if attempt == 5:
                raise RuntimeError(f'block {i} failed: {e}')
            time.sleep(1 + attempt)


with ThreadPoolExecutor(max_workers=workers) as ex:
    futs = [ex.submit(fetch, it) for it in todo]
    for f in as_completed(futs):
        f.result()
report(True)
print('ALL DONE', os.path.getsize(path), flush=True)
