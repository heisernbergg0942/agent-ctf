import re, random, ast, itertools, requests, urllib3, sys, time
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))

def ex(src):
    try:
        r=s.post(BASE+"/api/rules/explain",json={"source":src},timeout=20); return r.json()
    except Exception as e: return {"ok":False,"errors":["exc"]}
def dry(src,inputs):
    try:
        r=s.post(BASE+"/api/rules/dryrun",json={"source":src,"inputs":{k:str(v) for k,v in inputs.items()}},timeout=20)
        j=r.json()
        return j.get("result"), j
    except Exception as e: return None,{"exc":str(e)[:80]}

class RW(ast.NodeTransformer):
    def visit_BinOp(self,node):
        self.generic_visit(node)
        if isinstance(node.op,ast.Div): return ast.Call(func=ast.Name('cdiv',ast.Load()),args=[node.left,node.right],keywords=[])
        if isinstance(node.op,ast.Mod): return ast.Call(func=ast.Name('cmod',ast.Load()),args=[node.left,node.right],keywords=[])
        return node
def cdiv(a,b):
    if b==0: raise ZeroDivisionError
    q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q
def cmod(a,b): return a-cdiv(a,b)*b
def ceval(expr,env):
    t=ast.parse(expr,mode='eval'); t=RW().visit(t); ast.fix_missing_locations(t)
    return eval(compile(t,'<e>','eval'),{'cdiv':cdiv,'cmod':cmod,'abs':abs,'min':min,'max':max},env)

random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 7)
N=int(sys.argv[2]) if len(sys.argv)>2 else 300
OPS=['+','-','*','/','%']
CONSTS=[0,1,2,3,4,5,7,10,13,127,128,255,256,1000]
BIG=[2147483647,1073741824,1000000000,65536]
rangesets=[
 [('a',-8,8),('b',1,8)],
 [('a',-20,20),('b',-9,-1)],
 [('a',0,30),('b',1,10)],
 [('a',-100,100),('b',3,7)],
 [('a',-50,-1),('b',1,50)],
 [('a',0,1000),('b',1,1000)],
]
def leaf(names,consts):
    r=random.random()
    if r<0.5: return random.choice(names)
    if r<0.9: return str(random.choice(consts))
    return random.choice(names)  # avoid tbl here
def gen(names,consts,depth):
    if depth<=0: return leaf(names,consts)
    r=random.random()
    if r<0.12: return f"(-{gen(names,consts,depth-1)})"
    if r<0.22: return f"abs({gen(names,consts,depth-1)})"
    if r<0.32: return f"min({gen(names,consts,depth-1)}, {gen(names,consts,depth-1)})"
    if r<0.42: return f"max({gen(names,consts,depth-1)}, {gen(names,consts,depth-1)})"
    if r<0.55:
        cmp=random.choice(['<','<=','>','>=','==','!='])
        return f"(if {gen(names,consts,depth-1)} {cmp} {gen(names,consts,depth-1)} then {gen(names,consts,depth-1)} else {gen(names,consts,depth-1)})"
    op=random.choice(OPS)
    return f"({gen(names,consts,depth-1)} {op} {gen(names,consts,depth-1)})"

mism=0; tested=0; accepted=0
for it in range(N):
    ranges=random.choice(rangesets)
    names=[r[0] for r in ranges]
    body=gen(names,CONSTS,3)
    src="\n".join(f"input {n}: {lo}..{hi}" for n,lo,hi in ranges)+"\nreturn "+body
    d=ex(src)
    if not d.get("ok"): continue
    accepted+=1
    iv=d["steps"][-1]["nodes"][-1]["iv"]
    # sample inputs
    samples=[]
    for _ in range(6):
        env={n:random.randint(lo,hi) for n,lo,hi in ranges}
        samples.append(env)
    # add corners
    for combo in itertools.product(*[[lo,hi] for _,lo,hi in ranges]):
        samples.append(dict(zip(names,combo)))
    for env in samples:
        try: predicted=ceval(body,env)
        except Exception: continue
        res,j=dry(src,env)
        if res is None: continue
        tested+=1
        if res<iv[0] or res>iv[1]:
            mism+=1
            print("MISMATCH iv",iv,"runtime",res,"predicted(C)",predicted,"inputs",env,flush=True)
            print("  SRC:",src.replace("\n"," ; "),flush=True)
            print("  DRY:",j,flush=True)
            if mism>=20: break
    if mism>=20: break
print("done accepted",accepted,"tested",tested,"mism",mism)
