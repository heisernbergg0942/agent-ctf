#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

static inline uint32_t rol32(uint32_t x, int r) { return (x<<r)|(x>>(32-r)); }

#define SALT 0x5c5c5c5cu

uint32_t hash_buf(const unsigned char *buf) {
    uint32_t H = 0x6c078965u;
    H ^= 0xd9c7b1a3u; H = rol32(H,5); H ^= SALT;
    H ^= 0; H = rol32(H,5); H ^= SALT;
    H ^= 0; H = rol32(H,5); H ^= SALT;
    H ^= 0; H = rol32(H,5); H ^= SALT;
    for (int i=0;i<10;i++) {
        uint32_t w;
        memcpy(&w, buf+i*4, 4);
        H ^= w; H = rol32(H,5); H ^= SALT;
    }
    return H;
}

uint32_t targets[5] = {0x17f2315fu,0x622ee16fu,0xb422e459u,0xdaefb10fu,0xd99b9ddbu};

const char charset[] = "abcdefghijklmnopqrstuvwxyz0123456789";
#define NCHARS 36

int main(int argc, char**argv) {
    int maxlen = argc>1 ? atoi(argv[1]) : 6;
    unsigned char buf[40];
    memset(buf,0,40);
    long long total=0;
    for (int L=1; L<=maxlen; L++) {
        long long combos=1;
        for (int i=0;i<L;i++) combos*=NCHARS;
        int idx[16]={0};
        for (long long c=0;c<combos;c++) {
            long long t=c;
            for (int i=0;i<L;i++) { idx[i]=t%NCHARS; t/=NCHARS; }
            for (int i=0;i<L;i++) buf[i]=charset[idx[i]];
            buf[L]=0;
            for(int i=L+1;i<40;i++) buf[i]=0;
            uint32_t h = hash_buf(buf);
            for (int k=0;k<5;k++) {
                if (h==targets[k]) {
                    printf("HIT target%d: %.*s\n", k+1, L, buf);
                }
            }
            total++;
        }
        fprintf(stderr, "done len=%d total=%lld\n", L, total);
    }
    return 0;
}
