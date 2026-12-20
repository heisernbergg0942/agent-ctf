import re, random, itertools, requests, urllib3, sys
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))

def ex(src):
    r=s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20)
    try: return r.json()
    except: return {"ok":False,"errors":[r.text[:80]]}

def cdiv(a,b):
    assert b!=0
    q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q
def cmod(a,b):
    return a - cdiv(a,b)*b

random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
OPS=['+','-','*','/','%']
def leaf(names,consts):
    r=random.random()
    if r<0.45: return random.choice(names)
    if r<0.9: return str(random.choice(consts))
    return f"tbl[{random.choice(names)}]"

def gen(exprs, names, consts, depth):
    if depth<=0 or (exprs and random.random()<0.25):
        return leaf(names,consts)
    r=random.random()
    if r<0.15:
        return f"(-{gen(exprs,names,consts,depth-1)})"
    if r<0.25:
        return f"abs({gen(exprs,names,consts,depth-1)})"
    if r<0.35:
        return f"min({gen(exprs,names,consts,depth-1)}, {gen(exprs,names,consts,depth-1)})"
    if r<0.45:
        return f"max({gen(exprs,names,consts,depth-1)}, {gen(exprs,names,consts,depth-1)})"
    if r<0.60:
        cmp=random.choice(['<','<=','>','>=','==','!='])
        return f"(if {gen(exprs,names,consts,depth-1)} {cmp} {gen(exprs,names,consts,depth-1)} then {gen(exprs,names,consts,depth-1)} else {gen(exprs,names,consts,depth-1)})"
    op=random.choice(OPS)
    return f"({gen(exprs,names,consts,depth-1)} {op} {gen(exprs,names,consts,depth-1)})"

# ranges choices; avoid huge enumeration
range_sets=[([('a',-5,5),('b',1,5)]),([('a',0,9),('b',-4,-1)]),([('a',-8,8),('b',-6,6)]),([('a',0,12),('b',2,6)]),([('a',-12,-1),('b',3,7)])]
consts=[0,1,2,3,5,7,10,127,128]

def eval_expr(e, env, tbl):
    # safe eval of our generated syntax with python semantics replaced
    # transform := use custom functions; simpler: recursively parse via eval with helper div/mod
    # We'll eval by substituting ops using a small parser: reuse python eval with wrappers for / and %? python / is float. Instead implement recursive descent quickly.
    raise NotImplementedError

# simpler: implement a tiny evaluator by translating tokens
import ast
def to_ast(e):
    # replace tbl[..] with TBL[..]; replace / and % won't help. Build our own parser below.
    return None

# We'll just implement a recursive evaluator using Python's ast by rewriting binary ops to calls.
class Rewrite(ast.NodeTransformer):
    def visit_BinOp(self,node):
        self.generic_visit(node)
        if isinstance(node.op, ast.Div):
            return ast.Call(func=ast.Name('cdiv',ast.Load()),args=[node.left,node.right],keywords=[])
        if isinstance(node.op, ast.Mod):
            return ast.Call(func=ast.Name('cmod',ast.Load()),args=[node.left,node.right],keywords=[])
        return node
    def visit_IfExp(self,node):
        self.generic_visit(node); return node

def true_range(expr_src, ranges, tbl):
    tree=ast.parse(expr_src, mode='eval')
    tree=Rewrite().visit(tree); ast.fix_missing_locations(tree)
    code=compile(tree,'<e>','eval')
    names=[r[0] for r in ranges]
    grid=[range(r[1],r[2]+1) for r in ranges]
    vals=[]
    for combo in itertools.product(*grid):
        env=dict(zip(names,combo)); env['tbl']=tbl
        v=eval(code, {'cdiv':cdiv,'cmod':cmod,'abs':abs,'min':min,'max':max}, env)
        vals.append(v)
    return min(vals),max(vals)

found=[]
N=int(sys.argv[2]) if len(sys.argv)>2 else 200
for i in range(N):
    ranges=random.choice(range_sets)
    names=[r[0] for r in ranges]
    srcdecl="\n".join(f"input {n}: {lo}..{hi}" for n,lo,hi in ranges)
    body=gen([],names,consts,3)
    src=srcdecl+"\nreturn "+body
    d=ex(src)
    if not d.get("ok"):
        continue
    iv=d["steps"][-1]["nodes"][-1]["iv"]
    try:
        tr=true_range(body, ranges, [0]*129)
    except Exception as e:
        continue
    # unsound if true range extends beyond reported iv
    if tr[0]<iv[0] or tr[1]>iv[1]:
        found.append((src,iv,tr))
        print("UNCLEAR? reported",iv,"true",tr)
        print("   ",src.replace("\n"," ; "))
        if len(found)>=15: break
print("done, tested",N,"found",len(found))
