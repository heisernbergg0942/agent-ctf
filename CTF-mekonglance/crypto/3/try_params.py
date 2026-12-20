import json, hashlib, subprocess, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "instance.json")))
sl = data["silt_lock"]
M = int(sl["modulus"]); count = int(sl["count"]); salt = bytes.fromhex(sl["salt"])
T = int(sl["target"]); want = sl["mask_sha256"]
anchor = int(data["anchor"])
h = 377516666749

def try_P(P, tag):
    hb = P.to_bytes((P.bit_length()+7)//8, "big")
    stones = [int(hashlib.sha256(hb+b"|silt-lock-stone-v2|"+salt+i.to_bytes(2,"big")).hexdigest(),16) % M for i in range(count)]
    with open(os.path.join(HERE,"stones.txt"),"w") as f:
        f.write(str(T)+"\n")
        for s in stones: f.write(str(s)+"\n")
    out = subprocess.run([os.path.join(HERE,"mitm"), os.path.join(HERE,"stones.txt"), os.path.join(HERE,"mitm_out.txt")], capture_output=True, text=True)
    Ms=[];As=[]
    for line in open(os.path.join(HERE,"mitm_out.txt")):
        p=line.split()
        if p[0]=="M": Ms.append((int(p[1]),int(p[2])))
        elif p[0]=="A": As.append((int(p[1]),int(p[2])))
    for sa,bmask in Ms:
        for sa2,amask in As:
            if sa2!=sa: continue
            full=(amask | (bmask<<27))
            for nm,val in [("normal",full),("compl",((1<<58)-1)^full)]:
                mb=(val & ((1<<58)-1)).to_bytes((count+7)//8,'little')
                if hashlib.sha256(mb).hexdigest()==want:
                    print(f"[+] MATCH tag={tag} P={P} dir={nm} mask={mb.hex()} full={full:#x}")
                    return (P, mb, full)
    print(f"[-] no match tag={tag} P={P} (matches={len(Ms)})")
    return None

if __name__ == "__main__":
    cands = [("h", h), ("anchor+h", anchor+h), ("anchor", anchor), ("anchor-h", anchor-h)]
    for tag,P in cands:
        if P <= 0: continue
        r = try_P(P, tag)
        if r: break
