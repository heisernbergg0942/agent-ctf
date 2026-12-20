#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

#define NBITS 54
#define MASK ((1ULL<<NBITS)-1ULL)

static int NTOT=58;
static int NA=27;          // first 27 items in A
static int NB=31;          // remaining 31 items in B
static uint64_t stones[64];
static uint64_t T;
static uint64_t *table;    // hash table for A sums
static uint64_t table_size;
static uint64_t table_mask;
static const uint64_t EMPTY = 0xFFFFFFFFFFFFFFFFULL;

static inline uint64_t mix64(uint64_t x){
    x ^= x >> 33; x *= 0xff51afd7ed558ccdULL;
    x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL;
    x ^= x >> 33; return x;
}

typedef struct { uint64_t sa; uint64_t bmask; } Match;
static Match *matches; static long nmatch=0; static long cap_match=1000000;
static void add_match(uint64_t sa, uint64_t bmask){
    #pragma omp critical
    {
        if(nmatch<cap_match){ matches[nmatch].sa=sa; matches[nmatch].bmask=bmask; nmatch++; }
    }
}

// needed A sums collector
static uint64_t *needed; static long nneed=0;

int main(int argc,char**argv){
    // read stones.txt: line1 = T, then NTOT decimals
    FILE*f=fopen(argv[1],"r");
    if(!f){perror("open");return 1;}
    unsigned long long tmp;
    if(fscanf(f,"%llu",&tmp)!=1){return 1;} T=(uint64_t)tmp;
    for(int i=0;i<NTOT;i++){ if(fscanf(f,"%llu",&tmp)!=1){fprintf(stderr,"need %d stones\n",NTOT);return 1;} stones[i]=(uint64_t)tmp; }
    fclose(f);

    // hash table for A: size 2^28
    table_size = 1ULL<<28;
    table_mask = table_size-1;
    table = malloc(table_size*sizeof(uint64_t));
    if(!table){fprintf(stderr,"alloc table failed\n");return 1;}
    memset(table,0xFF,table_size*sizeof(uint64_t)); // EMPTY

    fprintf(stderr,"[C] building A hash table (%d items)\n",NA);
    double t0=omp_get_wtime();
    {
        uint32_t N=1u<<NA;
        uint64_t S=0; uint32_t g=0;
        // process empty
        uint64_t h=mix64(S)&table_mask;
        table[h]=S;
        for(uint32_t i=1;i<N;i++){
            int p=__builtin_ctz(i);
            if((g>>p)&1) S-=stones[p]; else S+=stones[p];
            g ^= (1u<<p);
            uint64_t sm=S&MASK;
            uint64_t hh=mix64(sm)&table_mask;
            while(table[hh]!=EMPTY && table[hh]!=sm) hh=(hh+1)&table_mask;
            table[hh]=sm;
        }
    }
    fprintf(stderr,"[C] A table built in %.1fs\n",omp_get_wtime()-t0);

    matches=malloc(cap_match*sizeof(Match));
    // needed array from matches later; first collect matches
    // B items = stones[NA .. NA+NB-1]; split prefix 5 (high) + suffix 26 items (low)
    int NSUF=26, NPRE=NB-NSUF; // 26,5
    long nchunk = 1L<<NPRE; // 32
    #pragma omp parallel
    {
        #pragma omp for schedule(dynamic)
        for(long c=0;c<nchunk;c++){
            // prefix subset from c bits -> items stones[NA+NSUF+j]
            uint64_t pref=0;
            for(int j=0;j<NPRE;j++){ if((c>>j)&1) pref+=stones[NA+NSUF+j]; }
            uint64_t masksuf=(1ULL<<NSUF)-1ULL;
            uint32_t Nsuf=1u<<NSUF;
            uint64_t S=0; uint32_t g=0;
            // process empty suffix
            {
                uint64_t St=(pref+S)&MASK;
                uint64_t need=(T-St)&MASK;
                uint64_t hh=mix64(need)&table_mask;
                while(table[hh]!=EMPTY){ if(table[hh]==need){ uint64_t bm=((uint64_t)c<<NSUF)|g; add_match(need,bm);} hh=(hh+1)&table_mask; }
            }
            for(uint32_t i=1;i<Nsuf;i++){
                int p=__builtin_ctz(i);
                if((g>>p)&1) S-=stones[NA+p]; else S+=stones[NA+p];
                g ^= (1u<<p);
                uint64_t St=(pref+S)&MASK;
                uint64_t need=(T-St)&MASK;
                uint64_t hh=mix64(need)&table_mask;
                while(table[hh]!=EMPTY){ if(table[hh]==need){ uint64_t bm=((uint64_t)c<<NSUF)|(uint64_t)g; add_match(need,bm);} hh=(hh+1)&table_mask; }
            }
        }
    }
    fprintf(stderr,"[C] B scan done in %.1fs, matches=%ld\n",omp_get_wtime()-t0,nmatch);

    // unique needed sums
    needed=malloc((nmatch+1)*sizeof(uint64_t));
    nneed=0;
    for(long i=0;i<nmatch;i++){
        int found=0; for(long j=0;j<nneed;j++) if(needed[j]==matches[i].sa){found=1;break;}
        if(!found) needed[nneed++]=matches[i].sa;
    }
    fprintf(stderr,"[C] unique needed A sums: %ld\n",nneed);

    // re-enumerate A and collect (sa, amask) for needed sums; store in file
    FILE*out=fopen(argv[2],"w");
    fprintf(out,"MATCHES %ld\n",nmatch);
    for(long i=0;i<nmatch;i++) fprintf(out,"M %llu %llu\n",(unsigned long long)matches[i].sa,(unsigned long long)matches[i].bmask);
    // enumerate A once; for each needed match, output A entries
    {
        uint32_t N=1u<<NA; uint64_t S=0; uint32_t g=0;
        // check empty
        for(long j=0;j<nneed;j++) if(needed[j]==S) fprintf(out,"A %llu %u\n",(unsigned long long)S,(unsigned)g);
        for(uint32_t i=1;i<N;i++){
            int p=__builtin_ctz(i);
            if((g>>p)&1) S-=stones[p]; else S+=stones[p];
            g ^= (1u<<p);
            uint64_t sm=S&MASK;
            // linear scan needed (small)
            for(long j=0;j<nneed;j++) if(needed[j]==sm){ fprintf(out,"A %llu %u\n",(unsigned long long)sm,(unsigned)g); }
        }
    }
    fclose(out);
    fprintf(stderr,"[C] done\n");
    return 0;
}
