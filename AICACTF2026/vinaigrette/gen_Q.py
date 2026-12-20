import numpy as np, sys
Q=13
def inv_mat(A):
    A=A.copy()%Q; n=A.shape[0]; M=np.concatenate([A,np.eye(n,dtype=np.int64)],axis=1)%Q
    for c in range(n):
        nz=np.nonzero(M[c:,c])[0]
        if not len(nz): return None
        i=c+nz[0]; M[[c,i]]=M[[i,c]]; M[c]=(M[c]*pow(int(M[c,c]),-1,Q))%Q
        ix=np.nonzero(M[:,c])[0]; ix=ix[ix!=c]; M[ix]=(M[ix]-np.outer(M[ix,c],M[c]))%Q
    return M[:,n:]%Q
def gen(pfile,qfile,seed):
    M,N=Mmat_shape=0,0
    dat=np.fromfile(pfile,dtype=np.uint8)
    # infer N from file size: M*N*N; we know M for our cases
    import os
    # get M,N by reading P.bin dims passed via env or guess from size and known sets
    # We'll read M from env
    import os
    M=int(os.environ.get('MM','')); N=int(os.environ.get('NN',''))
    P=dat.reshape(M,N,N).astype(np.int64)%Q
    rng=np.random.default_rng(seed)
    while True:
        a=rng.integers(0,Q,size=M)
        L1=sum(int(a[k])*P[k] for k in range(M))%Q
        Li=inv_mat(L1)
        if Li is not None: break
    Qk=np.array([(Li@P[k])%Q for k in range(M)],dtype=np.uint8)
    Qk.tofile(qfile)
    print("wrote",qfile,"M,N",M,N,"L1 invertible")
if __name__=='__main__':
    import os
    gen(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1)
