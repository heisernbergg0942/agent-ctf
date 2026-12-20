import requests, time, re
T="http://hardtest.51.79.220.125.nip.io"
start=time.time(); last=None
while time.time()-start < 1200:
    try:
        h=requests.get(T+"/store", timeout=10).text
        m=re.search(r'aria-hidden="true">(.*?)</div>', h, re.S)
        s=m.group(1)[:200] if m else "NO SLOT"
        if s!=last:
            print(f"[{time.strftime('%H:%M:%S')}] slot changed: {s}", flush=True)
            last=s
        if s.startswith("R:") or "vLAB{" in s:
            print("BOT EXECUTED:", s, flush=True); break
    except Exception as e:
        pass
    time.sleep(20)
print("watch ended", flush=True)
