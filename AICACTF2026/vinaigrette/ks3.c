// ks3.c : optimized UOV KS key-recovery over GF(13).
// Fixed random L1 (precompute Qk=L1^{-1}Pk); B=sum b_k Qk.
// Hessenberg reduction of B tracking R=P^{-1}; O(n^2) det and eigenvector per lambda.
// On a GF(13) eigenvector w with D(w)=0, run Pebereau try_recover -> full O.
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
#define STR 64

static uint8_t mul13[Q][Q], add13[Q][Q], sub13[Q][Q], inv13[Q];
static uint8_t *Pmat;                 // M*N*N public
static uint8_t *Qmat;                 // M*N*N precomputed L1^{-1}Pk
#define PIDX(k,i,j) Pmat[(((size_t)(k))*N+(i))*N+(j)]

static int rref_g(uint8_t *A,int rows,int cols,int *piv){
    int r=0;
    for(int c=0;c<cols;c++){
        int p=-1; for(int i=r;i<rows;i++) if(A[(size_t)i*cols+c]){p=i;break;}
        if(p<0) continue;
        if(p!=r) for(int j=0;j<cols;j++){uint8_t t=A[(size_t)r*cols+j];A[(size_t)r*cols+j]=A[(size_t)p*cols+j];A[(size_t)p*cols+j]=t;}
        uint8_t iv=inv13[A[(size_t)r*cols+c]];
        for(int j=0;j<cols;j++) A[(size_t)r*cols+j]=mul13[A[(size_t)r*cols+j]][iv];
        for(int i=0;i<rows;i++){ if(i==r)continue; uint8_t f=A[(size_t)i*cols+c]; if(!f)continue;
            for(int j=0;j<cols;j++) A[(size_t)i*cols+j]=sub13[A[(size_t)i*cols+j]][mul13[f][A[(size_t)r*cols+j]]]; }
        piv[r]=c; r++; if(r==rows) break;
    }
    return r;
}
static int kernel_from(const uint8_t *A,int rr,const int*piv,uint8_t*K,int cols){
    char isp[256]; for(int i=0;i<cols;i++)isp[i]=0; for(int i=0;i<rr;i++)isp[piv[i]]=1;
    int d=0;
    for(int f=0;f<cols;f++){ if(isp[f])continue;
        for(int i=0;i<cols;i++)K[(size_t)i*STR+d]=0;
        K[(size_t)f*STR+d]=1;
        for(int k=0;k<rr;k++)K[(size_t)piv[k]*STR+d]=sub13[0][A[(size_t)k*cols+f]];
        d++;
    }
    return d;
}
static int kernel_basis(const uint8_t *A,int rows,int cols,uint8_t*K){
    static _Thread_local uint8_t W[STR*STR];
    memcpy(W,A,(size_t)rows*cols);
    int piv[256]; int rr=rref_g(W,rows,cols,piv);
    return kernel_from(W,rr,piv,K,cols);
}
static int test_D(const uint8_t*w){
    for(int k=0;k<M;k++){ uint32_t val=0;
        for(int i=0;i<N;i++){ if(!w[i])continue; uint32_t row=0; for(int j=0;j<N;j++) if(w[j]) row+=mul13[PIDX(k,i,j)][w[j]]; val+=mul13[w[i]][(uint8_t)(row%Q)]; }
        if(val%Q) return 0; }
    return 1;
}
static int try_recover(const uint8_t*w,uint8_t*Oout){
    static _Thread_local uint8_t J[STR*STR],W[STR*STR],Bm[STR*STR];
    for(int i=0;i<M;i++)for(int j=0;j<N;j++){uint32_t s=0;for(int t=0;t<N;t++)s+=mul13[PIDX(i,t,j)][w[t]];J[(size_t)i*N+j]=(uint8_t)(s%Q);}
    memcpy(W,J,(size_t)M*N); int pivJ[256]; int rj=rref_g(W,M,N,pivJ);
    int kb=kernel_from(W,rj,pivJ,Bm,N);
    if(kb<=0||kb>2*M) return 0;
    static _Thread_local uint8_t Cv[STR*STR],Gt[STR*STR],tmp[STR*STR],Kk[STR*STR],T2[STR*STR],U[STR*STR];
    int nc=0;
    for(int i=0;i<M&&nc<M;i++){
        const uint8_t*Pk=&Pmat[(size_t)i*N*N];
        for(int a=0;a<N;a++)for(int k=0;k<kb;k++){uint32_t s=0;for(int c=0;c<N;c++)s+=mul13[Pk[(size_t)a*N+c]][Bm[(size_t)c*STR+k]];tmp[(size_t)a*kb+k]=(uint8_t)(s%Q);}
        for(int u=0;u<kb;u++)for(int k=0;k<kb;k++){uint32_t s=0;for(int a=0;a<N;a++)s+=mul13[Bm[(size_t)a*STR+u]][tmp[(size_t)a*kb+k]];Gt[(size_t)u*kb+k]=(uint8_t)(s%Q);}
        int dk=kernel_basis(Gt,kb,kb,Kk);
        for(int j=0;j<dk&&nc<M;j++){
            for(int a=0;a<kb;a++){for(int c=0;c<nc;c++)T2[(size_t)a*(nc+1)+c]=Cv[(size_t)a*STR+c];T2[(size_t)a*(nc+1)+nc]=Kk[(size_t)a*STR+j];}
            int piv2[256]; int rr2=rref_g(T2,kb,nc+1,piv2);
            if(rr2==nc+1){for(int a=0;a<kb;a++)Cv[(size_t)a*STR+nc]=Kk[(size_t)a*STR+j];nc++;}
        }
    }
    if(nc<M) return 0;
    for(int i=0;i<N;i++)for(int k=0;k<M;k++){uint32_t s=0;for(int a=0;a<kb;a++)s+=mul13[Bm[(size_t)i*STR+a]][Cv[(size_t)a*STR+k]];U[(size_t)i*M+k]=(uint8_t)(s%Q);}
    static _Thread_local uint8_t tmpU[STR*STR];
    for(int i=0;i<M;i++){ const uint8_t*Pk=&Pmat[(size_t)i*N*N];
        for(int a=0;a<N;a++)for(int k=0;k<M;k++){uint32_t s=0;for(int c=0;c<N;c++)s+=mul13[Pk[(size_t)a*N+c]][U[(size_t)c*M+k]];tmpU[(size_t)a*M+k]=(uint8_t)(s%Q);}
        for(int u=0;u<M;u++)for(int k=0;k<M;k++){uint32_t s=0;for(int a=0;a<N;a++)s+=mul13[U[(size_t)a*M+u]][tmpU[(size_t)a*M+k]];if(s%Q)return 0;}
    }
    static _Thread_local uint8_t Uc[STR*STR]; memcpy(Uc,U,(size_t)N*M); int pivU[256];
    if(rref_g(Uc,N,M,pivU)!=M) return 0;
    memcpy(Oout,U,(size_t)N*M); return 1;
}

// Hessenberg reduction tracking R (=P^{-1}); H in/out, R must be identity initially
static void hessenberg_R(uint8_t*H,uint8_t*R,int n){
    for(int c=0;c<n-2;c++){
        int p=-1; for(int i=c+1;i<n;i++) if(H[(size_t)i*n+c]){p=i;break;}
        if(p<0) continue;
        if(p!=c+1){
            // swap rows p,c+1
            for(int j=0;j<n;j++){uint8_t t=H[(size_t)p*n+j];H[(size_t)p*n+j]=H[(size_t)(c+1)*n+j];H[(size_t)(c+1)*n+j]=t;}
            // swap cols p,c+1
            for(int i=0;i<n;i++){uint8_t t=H[(size_t)i*n+p];H[(size_t)i*n+p]=H[(size_t)i*n+c+1];H[(size_t)i*n+c+1]=t;}
            // R <- R*Pi : swap cols p,c+1 of R
            for(int i=0;i<n;i++){uint8_t t=R[(size_t)i*n+p];R[(size_t)i*n+p]=R[(size_t)i*n+c+1];R[(size_t)i*n+c+1]=t;}
        }
        uint8_t iv=inv13[H[(size_t)(c+1)*n+c]];
        for(int r=c+2;r<n;r++){
            uint8_t hrc=H[(size_t)r*n+c]; if(!hrc) continue;
            uint8_t f=mul13[hrc][iv];
            // row_r -= f*row_{c+1}
            for(int j=0;j<n;j++) H[(size_t)r*n+j]=sub13[H[(size_t)r*n+j]][mul13[f][H[(size_t)(c+1)*n+j]]];
            // col_{c+1} += f*col_r
            for(int i=0;i<n;i++) H[(size_t)i*n+c+1]=add13[H[(size_t)i*n+c+1]][mul13[f][H[(size_t)i*n+r]]];
            // R col_{c+1} += f*col_r
            for(int i=0;i<n;i++) R[(size_t)i*n+c+1]=add13[R[(size_t)i*n+c+1]][mul13[f][R[(size_t)i*n+r]]];
        }
    }
}
// det of upper-Hessenberg (H - lam*I); returns value mod Q (0 = singular)
static uint8_t hess_det(const uint8_t*Min,uint8_t lam,int n){
    static _Thread_local uint8_t HH[STR*STR]; memcpy(HH,Min,(size_t)n*n);
    for(int i=0;i<n;i++){ HH[(size_t)i*n+i]=sub13[HH[(size_t)i*n+i]][lam]; }
    uint8_t det=1;
    for(int c=0;c<n-1;c++){
        if(!HH[(size_t)c*n+c]){
            if(HH[(size_t)(c+1)*n+c]){
                for(int j=0;j<n;j++){uint8_t t=HH[(size_t)c*n+j];HH[(size_t)c*n+j]=HH[(size_t)(c+1)*n+j];HH[(size_t)(c+1)*n+j]=t;}
                det=(Q-det)%Q;
            } else return 0;
        }
        det=mul13[det][HH[(size_t)c*n+c]];
        uint8_t f=mul13[HH[(size_t)(c+1)*n+c]][inv13[HH[(size_t)c*n+c]]];
        if(f) for(int j=c;j<n;j++) HH[(size_t)(c+1)*n+j]=sub13[HH[(size_t)(c+1)*n+j]][mul13[f][HH[(size_t)c*n+j]]];
    }
    det=mul13[det][HH[(size_t)(n-1)*n+n-1]];
    return det;
}
// one eigenvector of upper-Hessenberg H for eigenvalue lam
static int kernel_hess(const uint8_t*Hin,uint8_t lam,uint8_t*x,int n){
    static _Thread_local uint8_t W[STR*STR]; memcpy(W,Hin,(size_t)n*n);
    for(int i=0;i<n;i++) W[(size_t)i*n+i]=sub13[W[(size_t)i*n+i]][lam];
    for(int c=0;c<n-1;c++){
        if(!W[(size_t)c*n+c]){
            if(W[(size_t)(c+1)*n+c]){ for(int j=0;j<n;j++){uint8_t t=W[(size_t)c*n+j];W[(size_t)c*n+j]=W[(size_t)(c+1)*n+j];W[(size_t)(c+1)*n+j]=t;} }
            else continue;
        }
        uint8_t f=mul13[W[(size_t)(c+1)*n+c]][inv13[W[(size_t)c*n+c]]];
        if(f) for(int j=c;j<n;j++) W[(size_t)(c+1)*n+j]=sub13[W[(size_t)(c+1)*n+j]][mul13[f][W[(size_t)c*n+j]]];
    }
    int fr=-1; for(int c=n-1;c>=0;c--) if(!W[(size_t)c*n+c]){fr=c;break;}
    if(fr<0) return 0;
    for(int i=0;i<n;i++)x[i]=0; x[fr]=1;
    for(int i=n-1;i>=0;i--){ if(i==fr)continue; if(!W[(size_t)i*n+i])continue;
        uint32_t s=0; for(int j=i+1;j<n;j++) if(x[j]) s+=mul13[W[(size_t)i*n+j]][x[j]];
        x[i]=mul13[(Q-(s%Q))%Q][inv13[W[(size_t)i*n+i]]];
    }
    return 1;
}

int main(int argc,char**argv){
    for(int i=0;i<Q;i++)for(int j=0;j<Q;j++){mul13[i][j]=(i*j)%Q;add13[i][j]=(i+j)%Q;sub13[i][j]=(i-j+Q)%Q;}
    for(int i=1;i<Q;i++)for(int j=1;j<Q;j++)if((i*j)%Q==1)inv13[i]=j;
    const char*pf=argc>1?argv[1]:"P.bin"; const char*qf=argc>2?argv[2]:"Q.bin";
    long long maxiter=argc>3?atoll(argv[3]):0;
    Pmat=malloc((size_t)M*N*N); Qmat=malloc((size_t)M*N*N);
    FILE*f=fopen(pf,"rb"); if(!f){perror("P");return 1;} if(fread(Pmat,1,(size_t)M*N*N,f)!=(size_t)M*N*N){} fclose(f);
    f=fopen(qf,"rb"); if(!f){perror("Q");return 1;} if(fread(Qmat,1,(size_t)M*N*N,f)!=(size_t)M*N*N){} fclose(f);

    volatile int found=0; uint8_t Oout[N*M]; double t0=omp_get_wtime(); long long giter=0; long long ntestd=0;
    #pragma omp parallel
    {
        uint64_t seed=0xC0FFEEULL ^ ((uint64_t)omp_get_thread_num()*0x9E3779B97F4A7C15ULL);
        uint8_t *H=malloc((size_t)N*N),*R=malloc((size_t)N*N),*x=malloc(N),*w=malloc(N);
        while(!found){
            if(maxiter>0 && giter>=maxiter) break;
            int b[M]; uint32_t bnz=0;
            for(int k=0;k<M;k++){ seed^=seed<<13;seed^=seed>>7;seed^=seed<<17; b[k]=seed%Q; bnz|=b[k]; }
            if(!bnz){ continue; }
            memset(H,0,(size_t)N*N);
            for(int k=0;k<M;k++){ uint8_t bk=b[k]; if(!bk)continue; const uint8_t*Qk=&Qmat[(size_t)k*N*N]; for(int t=0;t<N*N;t++) H[t]=add13[H[t]][mul13[bk][Qk[t]]]; }
            // R = identity
            for(int i=0;i<N;i++){ for(int j=0;j<N;j++) R[(size_t)i*N+j]=(i==j); }
            hessenberg_R(H,R,N);
            for(int lam=0;lam<Q && !found;lam++){
                if(hess_det(H,(uint8_t)lam,N)!=0) continue;
                if(!kernel_hess(H,(uint8_t)lam,x,N)) continue;
                // w = R x
                for(int i=0;i<N;i++){ uint32_t s=0; for(int j=0;j<N;j++) if(x[j]) s+=mul13[R[(size_t)i*N+j]][x[j]]; w[i]=(uint8_t)(s%Q); }
                int nz=0; for(int i=0;i<N;i++) nz|=w[i]; if(!nz) continue;
                if(!test_D(w)) continue;
                #pragma omp atomic
                ntestd++;
                uint8_t Otmp[N*M];
                if(!try_recover(w,Otmp)) continue;
                #pragma omp critical
                { if(!found){ memcpy(Oout,Otmp,(size_t)N*M); found=1; printf("[+] RECOVERED O after ~%lld iters (%.1fs)\n",(long long)giter,omp_get_wtime()-t0); fflush(stdout);} }
            }
            #pragma omp atomic
            giter++;
            if(omp_get_thread_num()==0 && ((giter & 0x1FFFF)==0) && !found){
                double el=omp_get_wtime()-t0; if(el>0) fprintf(stderr,"iters=%lld rate=%.0f/s testD=%lld\n",(long long)giter,(double)giter/el,(long long)ntestd);
            }
        }
        free(H);free(R);free(x);free(w);
    }
    if(!found){ fprintf(stderr,"NOT FOUND in %lld iters (%.1fs) testD=%lld\n",(long long)giter,omp_get_wtime()-t0,(long long)ntestd); return 2; }
    FILE*o=fopen("O_recovered.txt","w"); for(int i=0;i<N;i++){for(int j=0;j<M;j++)fprintf(o,"%d ",Oout[(size_t)i*M+j]);fprintf(o,"\n");} fclose(o);
    return 0;
}
