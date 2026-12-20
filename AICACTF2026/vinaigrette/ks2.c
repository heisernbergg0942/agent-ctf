// Full UOV key attack over GF(13): KS search for one (non-generic) oil vector,
// then Pebereau Algorithm 2a to recover the whole oil subspace O.
// Fixed L1 = P0 is wrong (degenerate); use random L1,L2 combos of P_k.
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

#ifndef N
#define N 56
#endif
#ifndef M
#define M 24
#endif
#define Q 13

static uint8_t mul13[Q][Q], add13[Q][Q], sub13[Q][Q], inv13[Q];
static uint8_t *Pmat; // M*N*N
#define PIDX(k,i,j) Pmat[(((size_t)(k))*N+(i))*N+(j)]

static inline void matmul_AB(uint8_t *C, const uint8_t *A, const uint8_t *B, int r, int m, int c) {
    // C[r x c] = A[r x m] * B[m x c]
    for (int i=0;i<r;i++) for(int j=0;j<c;j++){ uint32_t s=0; for(int t=0;t<m;t++) s+=mul13[A[(size_t)i*m+t]][B[(size_t)t*c+j]]; C[(size_t)i*c+j]=(uint8_t)(s%Q); }
}
static inline void matmul_AtB(uint8_t *C, const uint8_t *A, const uint8_t *B, int r, int m, int c) {
    // C[m x m] = A^T[r x m] * B[r x c]  (A is r x m)
    for (int i=0;i<m;i++) for(int j=0;j<c;j++){ uint32_t s=0; for(int t=0;t<r;t++) s+=mul13[A[(size_t)t*m+i]][B[(size_t)t*c+j]]; C[(size_t)i*c+j]=(uint8_t)(s%Q); }
}

// in-place RREF of rows x cols, returns rank, piv holds pivot columns
static int rref_g(uint8_t *A, int rows, int cols, int *piv) {
    int r=0;
    for (int c=0;c<cols;c++){
        int p=-1;
        for (int i=r;i<rows;i++) if (A[(size_t)i*cols+c]) { p=i; break; }
        if (p<0) continue;
        if (p!=r) for(int j=0;j<cols;j++){ uint8_t t=A[(size_t)r*cols+j]; A[(size_t)r*cols+j]=A[(size_t)p*cols+j]; A[(size_t)p*cols+j]=t; }
        uint8_t iv=inv13[A[(size_t)r*cols+c]];
        for(int j=0;j<cols;j++) A[(size_t)r*cols+j]=mul13[A[(size_t)r*cols+j]][iv];
        for(int i=0;i<rows;i++){ if(i==r) continue; uint8_t f=A[(size_t)i*cols+c]; if(!f) continue;
            for(int j=0;j<cols;j++) A[(size_t)i*cols+j]=sub13[A[(size_t)i*cols+j]][mul13[f][A[(size_t)r*cols+j]]]; }
        piv[r]=c; r++; if(r==rows) break;
    }
    return r;
}
// kernel basis of RREF'd A (rank rr, piv), stored with fixed stride KS=64: component i of vec d at K[i*64+d]
#define KS 64
static int kernel_from(const uint8_t *A,int rr,const int*piv,uint8_t*K,int cols){
    char isp[128]; for(int i=0;i<cols;i++) isp[i]=0; for(int i=0;i<rr;i++) isp[piv[i]]=1;
    int d=0;
    for(int f=0;f<cols;f++){ if(isp[f])continue;
        for(int i=0;i<cols;i++) K[(size_t)i*KS+d]=0;
        K[(size_t)f*KS+d]=1;
        for(int k=0;k<rr;k++) K[(size_t)piv[k]*KS+d]=sub13[0][A[(size_t)k*cols+f]];
        d++;
    }
    return d;
}
static int kernel_basis(const uint8_t *A,int rows,int cols,uint8_t*K){
    static _Thread_local uint8_t W[64*64];
    memcpy(W,A,(size_t)rows*cols);
    int piv[128]; int rr=rref_g(W,rows,cols,piv);
    return kernel_from(W,rr,piv,K,cols);
}

static int test_D(const uint8_t *w){
    for(int k=0;k<M;k++){
        uint32_t val=0;
        // val = w^T P_k w
        for(int i=0;i<N;i++){ if(!w[i])continue; uint32_t row=0; for(int j=0;j<N;j++) if(w[j]) row+=mul13[PIDX(k,i,j)][w[j]]; val+=mul13[w[i]][(uint8_t)(row%Q)]; }
        if(val%Q) return 0;
    }
    return 1;
}

// Pebereau Algorithm 2a: recover O (N x M) from one oil vector w. returns 1 on success.
static int try_recover(const uint8_t *w, uint8_t *Oout){
    static _Thread_local uint8_t J[64*64], W[64*64], Bmat[64*64];
    for(int i=0;i<M;i++) for(int j=0;j<N;j++){ uint32_t s=0; for(int t=0;t<N;t++) s+=mul13[PIDX(i,t,j)][w[t]]; J[(size_t)i*N+j]=(uint8_t)(s%Q); }
    memcpy(W,J,(size_t)M*N);
    int pivJ[128]; int rj=rref_g(W,M,N,pivJ);
    int kb=kernel_from(W,rj,pivJ,Bmat,N);   // Bmat[i*64+d]
    if(kb<=0 || kb>2*M) return 0;
    static _Thread_local uint8_t Cvec[64*64]; // Cvec[a*64+c]
    int nc=0;
    static _Thread_local uint8_t Gt[64*64], tmp[64*64], Kk[64*64], T2[64*64], U[64*64];
    for(int i=0;i<M && nc<M;i++){
        const uint8_t *Pk=&Pmat[(size_t)i*N*N];
        for(int a=0;a<N;a++) for(int k=0;k<kb;k++){ uint32_t s=0; for(int c=0;c<N;c++) s+=mul13[Pk[(size_t)a*N+c]][Bmat[(size_t)c*64+k]]; tmp[(size_t)a*kb+k]=(uint8_t)(s%Q); }
        for(int u=0;u<kb;u++) for(int k=0;k<kb;k++){ uint32_t s=0; for(int a=0;a<N;a++) s+=mul13[Bmat[(size_t)a*64+u]][tmp[(size_t)a*kb+k]]; Gt[(size_t)u*kb+k]=(uint8_t)(s%Q); }
        int dk=kernel_basis(Gt,kb,kb,Kk);  // Kk[a*64+j]
        for(int j=0;j<dk && nc<M;j++){
            for(int a=0;a<kb;a++){ for(int c=0;c<nc;c++) T2[(size_t)a*(nc+1)+c]=Cvec[(size_t)a*64+c]; T2[(size_t)a*(nc+1)+nc]=Kk[(size_t)a*64+j]; }
            int piv2[128]; int rr2=rref_g(T2,kb,nc+1,piv2);
            if(rr2==nc+1){ for(int a=0;a<kb;a++) Cvec[(size_t)a*64+nc]=Kk[(size_t)a*64+j]; nc++; }
        }
    }
    if(nc<M) return 0;
    // U[i*M+k] = sum_a Bmat[i*64+a] * Cvec[a*64+k]
    for(int i=0;i<N;i++) for(int k=0;k<M;k++){ uint32_t s=0; for(int a=0;a<kb;a++) s+=mul13[Bmat[(size_t)i*64+a]][Cvec[(size_t)a*64+k]]; U[(size_t)i*M+k]=(uint8_t)(s%Q); }
    // isotropic check
    static _Thread_local uint8_t tmpU[64*64];
    for(int i=0;i<M;i++){
        const uint8_t *Pk=&Pmat[(size_t)i*N*N];
        for(int a=0;a<N;a++) for(int k=0;k<M;k++){ uint32_t s=0; for(int c=0;c<N;c++) s+=mul13[Pk[(size_t)a*N+c]][U[(size_t)c*M+k]]; tmpU[(size_t)a*M+k]=(uint8_t)(s%Q); }
        for(int u=0;u<M;u++) for(int k=0;k<M;k++){ uint32_t s=0; for(int a=0;a<N;a++) s+=mul13[U[(size_t)a*M+u]][tmpU[(size_t)a*M+k]]; if(s%Q) return 0; }
    }
    // rank check
    static _Thread_local uint8_t Uc[64*64]; memcpy(Uc,U,(size_t)N*M);
    int pivU[128]; if(rref_g(Uc,N,M,pivU)!=M) return 0;
    memcpy(Oout,U,(size_t)N*M);
    return 1;
}

// invert N x N matrix A over GF(13); returns 1 on success
static int invert(const uint8_t *A, uint8_t *out) {
    uint8_t M_[64*128];
    for(int i=0;i<N;i++){ for(int j=0;j<N;j++) M_[(size_t)i*(2*N)+j]=A[(size_t)i*N+j]; for(int j=0;j<N;j++) M_[(size_t)i*(2*N)+N+j]=(i==j); }
    int r=0;
    for(int c=0;c<N;c++){
        int p=-1; for(int i=r;i<N;i++) if(M_[(size_t)i*(2*N)+c]){p=i;break;}
        if(p<0) return 0; // singular
        if(p!=r) for(int j=0;j<2*N;j++){ uint8_t t=M_[(size_t)r*(2*N)+j]; M_[(size_t)r*(2*N)+j]=M_[(size_t)p*(2*N)+j]; M_[(size_t)p*(2*N)+j]=t; }
        uint8_t iv=inv13[M_[(size_t)r*(2*N)+c]];
        for(int j=0;j<2*N;j++) M_[(size_t)r*(2*N)+j]=mul13[M_[(size_t)r*(2*N)+j]][iv];
        for(int i=0;i<N;i++){ if(i==r)continue; uint8_t f=M_[(size_t)i*(2*N)+c]; if(!f)continue;
            for(int j=0;j<2*N;j++) M_[(size_t)i*(2*N)+j]=sub13[M_[(size_t)i*(2*N)+j]][mul13[f][M_[(size_t)r*(2*N)+j]]]; }
        r++;
    }
    for(int i=0;i<N;i++) for(int j=0;j<N;j++) out[(size_t)i*N+j]=M_[(size_t)i*(2*N)+N+j];
    return 1;
}

int main(int argc,char**argv){
    for(int i=0;i<Q;i++)for(int j=0;j<Q;j++){mul13[i][j]=(i*j)%Q;add13[i][j]=(i+j)%Q;sub13[i][j]=(i-j+Q)%Q;}
    for(int i=1;i<Q;i++)for(int j=1;j<Q;j++)if((i*j)%Q==1)inv13[i]=j;
    const char*pf=argc>1?argv[1]:"P.bin"; const char*qf=argc>2?argv[2]:"Q.bin";
    long long maxiter=argc>3?atoll(argv[3]):0;
    Pmat=malloc((size_t)M*N*N);
    uint8_t *Qmat=malloc((size_t)M*N*N);
    FILE*f=fopen(pf,"rb"); if(!f){perror("P");return 1;} if(fread(Pmat,1,(size_t)M*N*N,f)!=(size_t)M*N*N){} fclose(f);
    f=fopen(qf,"rb"); if(!f){perror("Q");return 1;} if(fread(Qmat,1,(size_t)M*N*N,f)!=(size_t)M*N*N){} fclose(f);

    const char *oilchk=getenv("OILCHECK");
    if(oilchk){
        FILE*wf=fopen(oilchk,"r"); uint8_t w[N]; for(int i=0;i<N;i++){int x; if(fscanf(wf,"%d",&x)!=1){fprintf(stderr,"bad w file\n");return 1;} w[i]=(uint8_t)((x%Q+Q)%Q);} fclose(wf);
        printf("test_D=%d\n",test_D(w));
        uint8_t Otmp[N*M];
        int ok=try_recover(w,Otmp);
        printf("try_recover=%d\n",ok);
        if(ok){ FILE*o=fopen("O_recovered.txt","w"); for(int i=0;i<N;i++){for(int j=0;j<M;j++)fprintf(o,"%d ",Otmp[(size_t)i*M+j]);fprintf(o,"\n");} fclose(o); printf("wrote O_recovered.txt\n"); }
        return 0;
    }

    volatile int found=0; uint8_t Oout[N*M]; double t0=omp_get_wtime(); long long giter=0;
    long long nrec=0; long long ntestd=0;
    #pragma omp parallel
    {
        uint64_t seed=0x1234567ULL ^ ((uint64_t)omp_get_thread_num()*0x9E3779B97F4A7C15ULL);
        uint8_t *L1=malloc((size_t)N*N),*L2=malloc((size_t)N*N),*A=malloc((size_t)N*N),*K=malloc((size_t)64*64),*Li=malloc((size_t)N*N),*B=malloc((size_t)N*N);
        int *piv=malloc(sizeof(int)*N);
        while(!found){
            if(maxiter>0 && giter>=maxiter) break;
            int a[M],b[M]; uint32_t anz=0,bnz=0;
            for(int k=0;k<M;k++){ seed^=seed<<13;seed^=seed>>7;seed^=seed<<17; a[k]=seed%Q; seed^=seed<<13;seed^=seed>>7;seed^=seed<<17; b[k]=seed%Q; anz|=a[k]; bnz|=b[k]; }
            if(!anz||!bnz){ continue; }
            memset(L1,0,(size_t)N*N); memset(L2,0,(size_t)N*N);
            for(int k=0;k<M;k++){ if(a[k]){ const uint8_t*Pk=&Pmat[(size_t)k*N*N]; uint8_t ak=a[k]; for(int t=0;t<N*N;t++) L1[t]=add13[L1[t]][mul13[ak][Pk[t]]]; }
                                   if(b[k]){ const uint8_t*Pk=&Pmat[(size_t)k*N*N]; uint8_t bk=b[k]; for(int t=0;t<N*N;t++) L2[t]=add13[L2[t]][mul13[bk][Pk[t]]]; } }
            // invert L1
            if(!invert(L1,Li)) continue;
            matmul_AB(B,Li,L2,N,N,N);
            for(int lam=0;lam<Q && !found;lam++){
                memcpy(A,B,(size_t)N*N); for(int i=0;i<N;i++) A[(size_t)i*N+i]=sub13[A[(size_t)i*N+i]][(uint8_t)lam];
                int rr=rref_g(A,N,N,piv);
                if(rr<N){
                    int d=kernel_from(A,rr,piv,K,N);
                    for(int col=0;col<d && !found;col++){
                        uint8_t w[N]; for(int i=0;i<N;i++) w[i]=K[(size_t)i*64+col];
                        int nz=0; for(int i=0;i<N;i++) nz|=w[i]; if(!nz)continue;
                        if(!test_D(w)) continue;
                        #pragma omp atomic
                        ntestd++;
                        uint8_t Otmp[N*M];
                        if(!try_recover(w,Otmp)) continue;
                        #pragma omp critical
                        { if(!found){ memcpy(Oout,Otmp,(size_t)N*M); found=1; printf("[+] RECOVERED O after ~%lld iters (%.1fs)\n",(long long)giter,omp_get_wtime()-t0); fflush(stdout);} }
                    }
                }
            }
            #pragma omp atomic
            giter++;
            if(omp_get_thread_num()==0 && ((giter & 0x1FFFF)==0) && !found){
                double el=omp_get_wtime()-t0; if(el>0) fprintf(stderr,"iters=%lld rate=%.0f/s testD=%lld\n",(long long)giter,(double)giter/el,(long long)ntestd);
            }
        }
        free(L1);free(L2);free(A);free(K);free(Li);free(piv);
    }
    if(!found){ fprintf(stderr,"NOT FOUND in %lld iters (%.1fs) testD=%lld\n",(long long)giter,omp_get_wtime()-t0,(long long)ntestd); return 2; }
    FILE*o=fopen("O_recovered.bin","wb"); fwrite(Oout,1,(size_t)N*M,o); fclose(o);
    // print O as text too
    o=fopen("O_recovered.txt","w"); for(int i=0;i<N;i++){for(int j=0;j<M;j++)fprintf(o,"%d ",Oout[(size_t)i*M+j]);fprintf(o,"\n");} fclose(o);
    return 0;
}
