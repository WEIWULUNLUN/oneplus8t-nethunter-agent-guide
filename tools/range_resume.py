import sys, os, json, time, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

path, url, size_s, start_s = sys.argv[1:5]
size, start = int(size_s), int(start_s)
chunk = 2 * 1024 * 1024
workers = 16
max_seconds = 480
state_path = path + '.ranges'

proxy = urllib.request.ProxyHandler({'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'})
opener = urllib.request.build_opener(proxy)

blocks = []
p = start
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
todo = [(i, a, b) for i, (a, b) in enumerate(blocks) if i not in done]
print(f'START total_blocks={len(blocks)} done={len(done)} todo={len(todo)} remaining={(len(todo)*chunk)/1048576:.1f} MiB', flush=True)

lock = threading.Lock()
t0 = time.time()
base_bytes = len(done) * chunk
bytes_done = [0]
log_path = os.environ.get('PROGRESS_LOG', path + '.progress')


def report(final=False):
    cur = base_bytes + bytes_done[0]
    total = start + len(blocks) * chunk - start
    total = min(size - start, len(blocks) * chunk)
    pct = min(100.0, cur / total * 100)
    el = max(0.001, time.time() - t0)
    spd = bytes_done[0] / el / 1048576
    line = f'PROGRESS {pct:6.2f}%  {cur/1048576:8.1f}/{total/1048576:.1f} MiB  {spd:5.2f} MiB/s  blocks {len(done)}/{len(blocks)}'
    print(line, flush=True)
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write(line + ('\nFINISHED' if final else ''))


def fetch(item):
    i, a, b = item
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={'Range': f'bytes={a}-{b}', 'User-Agent': 'Mozilla/5.0'})
            with opener.open(req, timeout=60) as r:
                data = r.read()
            expected = b - a + 1
            if len(data) != expected:
                raise IOError(f'short read {len(data)} != {expected}')
            with open(path, 'r+b') as f:
                f.seek(a)
                f.write(data)
            return i, expected, None
        except Exception as e:
            err = str(e)
            time.sleep(2 + attempt * 2)
    return i, 0, err


with ThreadPoolExecutor(max_workers=workers) as ex:
    futs = [ex.submit(fetch, it) for it in todo]
    last_report = t0
    for fut in as_completed(futs):
        i, n, err = fut.result()
        with lock:
            if err:
                print(f'FAIL block {i}: {err}', flush=True)
            else:
                done.add(i)
                bytes_done[0] += n
                with open(state_path, 'w') as f:
                    json.dump(sorted(done), f)
            if time.time() - last_report >= 5 or err:
                report()
                last_report = time.time()
            if time.time() - t0 > max_seconds:
                print('TIME_LIMIT reached, will resume next run', flush=True)
                break

report(final=(len(done) == len(blocks)))
print(f'DONE blocks={len(done)}/{len(blocks)}', flush=True)
