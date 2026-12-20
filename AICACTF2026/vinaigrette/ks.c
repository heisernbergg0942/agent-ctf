// Kipnis-Shamir style search for ONE oil vector of a UOV public key over GF(13).
// Fixed L1 = P0: B = sum_k b_k Q_k with Q_k = P0^{-1} P_k.
// For each B, find its GF(13) eigenvalues (singular B - lambda I), and test
// kernel vectors w: require D(w)=0 (all p_k(w)=0) and rank(w^T P_k)=M.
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

static uint8_t mul13[Q][Q];
static uint8_t add13[Q][Q];
static uint8_t sub13[Q][Q];
static uint8_t inv13[Q];

static uint8_t *Pmat; // M*N*N
static uint8_t *Qmat; // M*N*N
#define PIDX(k,i,j) Pmat[(((size_t)(k))*N+(i))*N+(j)]
#define QIDX(k,i,j) Qmat[(((size_t)(k))*N+(i))*N+(j)]

// reduce A (n x n, row-major) in place to RREF; piv[] pivot col per row; return rank
static int rref(uint8_t *A, int *piv, int n) {
    int r = 0;
    for (int c = 0; c < n; c++) {
        int p = -1;
        for (int i = r; i < n; i++) if (A[(size_t)i*n+c]) { p = i; break; }
        if (p < 0) continue;
        if (p != r) {
            for (int j = 0; j < n; j++) { uint8_t t = A[(size_t)r*n+j]; A[(size_t)r*n+j] = A[(size_t)p*n+j]; A[(size_t)p*n+j] = t; }
        }
        uint8_t iv = inv13[A[(size_t)r*n+c]];
        for (int j = 0; j < n; j++) A[(size_t)r*n+j] = mul13[A[(size_t)r*n+j]][iv];
        for (int i = 0; i < n; i++) {
            if (i == r) continue;
            uint8_t f = A[(size_t)i*n+c];
            if (!f) continue;
            for (int j = 0; j < n; j++)
                A[(size_t)i*n+j] = sub13[A[(size_t)i*n+j]][mul13[f][A[(size_t)r*n+j]]];
        }
        piv[r] = c; r++;
        if (r == n) break;
    }
    return r;
}

// Build kernel basis columns of RREF'd A (rank rr, piv[]); returns dim; basis in K (n x n, columns)
static int kernel_from_rref(const uint8_t *A, int rr, const int *piv, uint8_t *K, int n) {
    char ispiv[N];
    for (int i = 0; i < n; i++) ispiv[i] = 0;
    for (int i = 0; i < rr; i++) ispiv[piv[i]] = 1;
    int d = 0;
    for (int f = 0; f < n; f++) {
        if (ispiv[f]) continue;
        // vector v: v[f]=1; v[piv[k]] = -A[k][f]
        for (int i = 0; i < n; i++) K[(size_t)i*n+d] = 0;
        K[(size_t)f*n+d] = 1;
        for (int k = 0; k < rr; k++) {
            int pc = piv[k];
            K[(size_t)pc*n+d] = sub13[0][A[(size_t)k*n+f]]; // -A[k][f]
        }
        d++;
    }
    return d;
}

// D(w) == 0 for all forms? return 1 if yes
static int test_D(const uint8_t *w, uint8_t *tmp) {
    for (int k = 0; k < M; k++) {
        // tmp = P_k w
        for (int i = 0; i < N; i++) {
            uint32_t s = 0;
            const uint8_t *row = &Pmat[(((size_t)k)*N+i)*N];
            for (int j = 0; j < N; j++) if (w[j]) s += mul13[row[j]][w[j]];
            tmp[i] = (uint8_t)(s % Q);
        }
        uint32_t val = 0;
        for (int i = 0; i < N; i++) if (w[i]) val += mul13[w[i]][tmp[i]];
        if (val % Q) return 0;
    }
    return 1;
}

// rectangular rref (rows x cols) return rank
static int rref_rect(uint8_t *A, int rows, int cols) {
    int r = 0;
    for (int c = 0; c < cols; c++) {
        int p = -1;
        for (int i = r; i < rows; i++) if (A[(size_t)i*cols+c]) { p = i; break; }
        if (p < 0) continue;
        if (p != r) for (int j = 0; j < cols; j++) { uint8_t t = A[(size_t)r*cols+j]; A[(size_t)r*cols+j] = A[(size_t)p*cols+j]; A[(size_t)p*cols+j] = t; }
        uint8_t iv = inv13[A[(size_t)r*cols+c]];
        for (int j = 0; j < cols; j++) A[(size_t)r*cols+j] = mul13[A[(size_t)r*cols+j]][iv];
        for (int i = 0; i < rows; i++) {
            if (i == r) continue;
            uint8_t f = A[(size_t)i*cols+c];
            if (!f) continue;
            for (int j = 0; j < cols; j++)
                A[(size_t)i*cols+j] = sub13[A[(size_t)i*cols+j]][mul13[f][A[(size_t)r*cols+j]]];
        }
        r++;
        if (r == rows) break;
    }
    return r;
}

static int test_generic2(const uint8_t *w) {
    static _Thread_local uint8_t R[M*N];
    for (int k = 0; k < M; k++) {
        for (int j = 0; j < N; j++) {
            uint32_t s = 0;
            for (int i = 0; i < N; i++) if (w[i]) s += mul13[w[i]][PIDX(k,i,j)];
            R[(size_t)k*N+j] = (uint8_t)(s % Q);
        }
    }
    return rref_rect(R, M, N) == M;
}

int main(int argc, char **argv) {
    for (int i = 0; i < Q; i++) for (int j = 0; j < Q; j++) { mul13[i][j] = (uint8_t)((i*j)%Q); add13[i][j]=(uint8_t)((i+j)%Q); sub13[i][j]=(uint8_t)((i-j+Q)%Q); }
    for (int i = 1; i < Q; i++) for (int j = 1; j < Q; j++) if ((i*j)%Q==1) inv13[i]=j;
    const char *pfile = argc>1?argv[1]:"P.bin";
    const char *qfile = argc>2?argv[2]:"Q.bin";
    long long maxiter = argc>3?atoll(argv[3]):0; // 0 = unlimited
    Pmat = malloc((size_t)M*N*N); Qmat = malloc((size_t)M*N*N);
    FILE *f=fopen(pfile,"rb"); if(!f){perror("P");return 1;} fread(Pmat,1,(size_t)M*N*N,f); fclose(f);
    f=fopen(qfile,"rb"); if(!f){perror("Q");return 1;} fread(Qmat,1,(size_t)M*N*N,f); fclose(f);

    // optional debug: KS_DBG_W=file with N ints -> print test_D/test_generic and eigenvalue info
    const char *dbgw = getenv("KS_DBG_W");
    if (dbgw) {
        FILE *wf=fopen(dbgw,"r"); uint8_t w[N]; for(int i=0;i<N;i++){int x; fscanf(wf,"%d",&x); w[i]=(uint8_t)x;} fclose(wf);
        uint8_t tmp[N];
        printf("DBG test_D=%d test_generic2=%d\n", test_D(w,tmp), test_generic2(w));
        // also dump B for a fixed b = (1,2,3,...) and eigenvalue singularities
        uint8_t *Bm=malloc((size_t)N*N); memset(Bm,0,(size_t)N*N);
        for(int k=0;k<M;k++){ uint8_t bk=(uint8_t)((k%12)+1); const uint8_t*Qk=&Qmat[((size_t)k)*N*N]; for(int t=0;t<N*N;t++) Bm[t]=add13[Bm[t]][mul13[bk][Qk[t]]]; }
        uint8_t *A=malloc((size_t)N*N); int *piv=malloc(sizeof(int)*N); uint8_t *K=malloc((size_t)N*N);
        int nsing=0;
        for(int lam=0;lam<Q;lam++){ memcpy(A,Bm,(size_t)N*N); for(int i=0;i<N;i++) A[(size_t)i*N+i]=sub13[A[(size_t)i*N+i]][(uint8_t)lam];
            int rr=rref(A,piv,N); if(rr<N){ int d=kernel_from_rref(A,rr,piv,K,N); nsing++; printf("  lam=%d rank=%d kerdim=%d\n",lam,rr,d);} }
        printf("DBG singular lambdas=%d\n",nsing);
        free(Bm);free(A);free(piv);free(K);
        return 0;
    }

    volatile int found = 0;
    uint8_t result[N];
    double t0 = omp_get_wtime();
    long long global_iters = 0;
    long long n_sing=0, n_dpass=0;

    #pragma omp parallel
    {
        uint64_t seed = 0x9E3779B97F4A7C15ULL ^ (uint64_t)(omp_get_thread_num()+1)*0x2545F4914F6CDD1DULL;
        uint8_t *Bm = malloc((size_t)N*N);
        uint8_t *A = malloc((size_t)N*N);
        uint8_t *K = malloc((size_t)N*N);
        uint8_t *tmp = malloc(N);
        int *piv = malloc(sizeof(int)*N);
        long long local=0;
        while (!found) {
            if (maxiter>0 && global_iters>=maxiter) break;
            int b[M]; uint32_t anyc=0;
            for (int k=0;k<M;k++){ seed^=seed<<13; seed^=seed>>7; seed^=seed<<17; b[k]= (int)(seed % Q); anyc|=b[k]; }
            if (!anyc) continue;
            // Bm = sum b_k Q_k
            memset(Bm,0,(size_t)N*N);
            for (int k=0;k<M;k++){
                uint8_t bk=b[k]; if(!bk) continue;
                const uint8_t *Qk=&Qmat[((size_t)k)*N*N];
                for (int t=0;t<N*N;t++) Bm[t]=add13[Bm[t]][mul13[bk][Qk[t]]];
            }
            // for each lambda, A = Bm - lambda I ; rref -> rank; if singular get kernel
            for (int lam=0; lam<Q && !found; lam++){
                memcpy(A,Bm,(size_t)N*N);
                for (int i=0;i<N;i++) A[(size_t)i*N+i]=sub13[A[(size_t)i*N+i]][(uint8_t)lam];
                int rr=rref(A,piv,N);
                if (rr<N){
                    #pragma omp atomic
                    n_sing++;
                    int d=kernel_from_rref(A,rr,piv,K,N);
                    for (int col=0; col<d && !found; col++){
                        uint8_t w[N];
                        for (int i=0;i<N;i++) w[i]=K[(size_t)i*N+col];
                        int nz=0; for(int i=0;i<N;i++) nz|=w[i];
                        if(!nz) continue;
                        if (!test_D(w,tmp)) continue;
                        #pragma omp atomic
                        n_dpass++;
                        if (!test_generic2(w)) continue;
                        #pragma omp critical
                        {
                            if(!found){ memcpy(result,w,N); found=1;
                                printf("[+] FOUND oil vector after ~%lld global iterations (%.1fs)\n", global_iters, omp_get_wtime()-t0);
                                printf("W:"); for(int i=0;i<N;i++) printf(" %d", w[i]); printf("\n"); fflush(stdout);
                            }
                        }
                    }
                }
            }
            local++; 
            #pragma omp atomic
            global_iters++;
            if ((local & 0x3FFF)==0){
                #pragma omp critical
                { if ((global_iters & 0xFFFFF)==0) { double el=omp_get_wtime()-t0; fprintf(stderr,"iters=%lld rate=%.0f/s\n",(long long)global_iters,(double)global_iters/el);} }
            }
        }
        free(Bm);free(A);free(K);free(tmp);free(piv);
    }
    if(!found){ fprintf(stderr,"not found within %lld iters (%.1fs) n_sing=%lld n_dpass=%lld\n",(long long)global_iters, omp_get_wtime()-t0, n_sing, n_dpass); return 2; }
    FILE *o=fopen("oil_vector.txt","w"); for(int i=0;i<N;i++) fprintf(o,"%d ",result[i]); fprintf(o,"\n"); fclose(o);
    return 0;
}
