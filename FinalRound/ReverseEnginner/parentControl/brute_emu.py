import sys
import multiprocessing as mp

def worker(chunk, outq):
    from emu_lib import build_emulator
    test_url, test_pin, onload_ret = build_emulator()
    hits = []
    for w in chunk:
        try:
            r = test_url(w)
        except Exception as e:
            continue
        if r != 0:
            hits.append((w, r))
    outq.put(hits)

def main():
    wl_file = sys.argv[1] if len(sys.argv) > 1 else "wordlist_full.txt"
    with open(wl_file) as f:
        words = [l.strip() for l in f if l.strip()]
    nproc = 8
    chunks = [words[i::nproc] for i in range(nproc)]
    outq = mp.Queue()
    procs = [mp.Process(target=worker, args=(c, outq)) for c in chunks]
    for p in procs:
        p.start()
    all_hits = []
    for _ in procs:
        all_hits.extend(outq.get())
    for p in procs:
        p.join()
    print(f"Total words tested: {len(words)}")
    print(f"Hits: {len(all_hits)}")
    for w, r in all_hits:
        print(f"HIT level={r}: {w!r}")

if __name__ == "__main__":
    main()
