import gzip, hashlib, sys, time
target=bytes.fromhex("d7cc9d844add518dbac10aa3f2cfe2e84963acbcd5d1e834e761b36c860fd7f3")
t0=time.time(); n=0
with gzip.open("/usr/share/wordlists/rockyou.txt.gz","rt",errors="ignore") as f:
    for line in f:
        w=line.rstrip("\n"); n+=1
        if hashlib.sha256(w.encode()).digest()==target:
            print("SHA256 MATCH:",w); sys.exit(0)
        if n%2000000==0: print(n, f"{time.time()-t0:.0f}s", flush=True)
print("no sha256 match in",n,f"{time.time()-t0:.0f}s")
