/* river_herd.c — herding (Nostradamus) attack helper for Hashstradamus.
 *
 * Builds a 2^8-wide, depth-8 diamond over the 40-bit river-hash chaining state
 * and searches the connect block that links a given prefix state into the
 * diamond. All heavy loops are C + pthreads; orchestration lives in solve.py.
 *
 * Usage:
 *   river_herd build <salt_hex> <bits> <outdir>
 *     writes outdir/leaves.bin (256x u64 LE), outdir/root.bin (u64 LE),
 *     outdir/edges.bin (per level l: (256>>l) records of 18 bytes:
 *     parent u16 LE + block 16 bytes, indexed by child)
 *   river_herd search <salt_hex> <bits> <h4_hex> <outdir> <nthreads>
 *     writes outdir/connect.txt: "<leaf_idx> <ctr_hex16>" where the connect
 *     block = ctr (u64 LE) || 0x00*8
 */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define DOMAIN "LMC/H1/river-hash/v1\x00"
#define DOMAIN_LEN 19
#define WIDTH 256
#define DEPTH 8
#define TAB_BITS 25
#define TAB_SIZE (1ULL << TAB_BITS)
#define EMPTY 0xFFFFFFFFFFFFFFFFULL

static const uint32_t K[64] = {
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};

#define ROTR(x, n) (((x) >> (n)) | ((x) << (32 - (n))))

static void sha256_transform(uint32_t h[8], const uint8_t *p) {
    uint32_t w[64];
    for (int i = 0; i < 16; i++)
        w[i] = ((uint32_t)p[4 * i] << 24) | ((uint32_t)p[4 * i + 1] << 16) |
               ((uint32_t)p[4 * i + 2] << 8) | (uint32_t)p[4 * i + 3];
    for (int i = 16; i < 64; i++) {
        uint32_t s0 = ROTR(w[i - 15], 7) ^ ROTR(w[i - 15], 18) ^ (w[i - 15] >> 3);
        uint32_t s1 = ROTR(w[i - 2], 17) ^ ROTR(w[i - 2], 19) ^ (w[i - 2] >> 10);
        w[i] = w[i - 16] + s0 + w[i - 7] + s1;
    }
    uint32_t a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
    for (int i = 0; i < 64; i++) {
        uint32_t S1 = ROTR(e, 6) ^ ROTR(e, 11) ^ ROTR(e, 25);
        uint32_t ch = (e & f) ^ ((~e) & g);
        uint32_t t1 = hh + S1 + ch + K[i] + w[i];
        uint32_t S0 = ROTR(a, 2) ^ ROTR(a, 13) ^ ROTR(a, 22);
        uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
        uint32_t t2 = S0 + maj;
        hh = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
}

/* ---- fast compression with precomputed mid-state (after SHA-256 block 0) ---- */
static uint32_t mid_h[8];
static int g_bits;
static uint64_t g_mask;

static void init_mid(const uint8_t *salt, int bits) {
    uint8_t b0[64];
    memset(b0, 0, 64);
    memcpy(b0, DOMAIN, DOMAIN_LEN);
    memcpy(b0 + DOMAIN_LEN, salt, 16);
    b0[DOMAIN_LEN + 16] = (uint8_t)bits;
    b0[36] = 0x80;
    uint64_t len = (DOMAIN_LEN + 16 + 1) * 8; /* 288 bits */
    for (int i = 0; i < 8; i++) b0[63 - i] = (uint8_t)(len >> (8 * i));
    uint32_t h[8] = {0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
                     0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19};
    sha256_transform(h, b0);
    memcpy(mid_h, h, 32);
    g_bits = bits;
    g_mask = (bits == 64) ? ~0ULL : ((1ULL << bits) - 1);
}

static inline uint64_t compress_q(uint64_t state, const uint8_t *block16) {
    uint8_t b1[64];
    memset(b1, 0, 64);
    for (int i = 0; i < 8; i++) b1[7 - i] = (uint8_t)(state >> (8 * i));
    memcpy(b1 + 8, block16, 16);
    b1[24] = 0x80;
    uint64_t len = 60 * 8; /* 480 bits */
    for (int i = 0; i < 8; i++) b1[63 - i] = (uint8_t)(len >> (8 * i));
    uint32_t h[8];
    memcpy(h, mid_h, 32);
    sha256_transform(h, b1);
    uint64_t d = ((uint64_t)h[0] << 32) | h[1];
    return (d >> (64 - g_bits)) & g_mask;
}

/* ---- deterministic RNG (xorshift64) ---- */
static uint64_t rng_s = 0xC0FFEE123456789ULL;

static inline uint64_t xrand(void) {
    rng_s ^= rng_s << 13;
    rng_s ^= rng_s >> 7;
    rng_s ^= rng_s << 17;
    return rng_s;
}

/* block = counter (u64 LE) || 0x00*8 */
static inline void make_block(uint8_t *b16, uint64_t ctr) {
    for (int i = 0; i < 8; i++) b16[i] = (uint8_t)(ctr >> (8 * i));
    memset(b16 + 8, 0, 8);
}

static int hexval(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int unhex(const char *s, uint8_t *out) {
    size_t n = strlen(s);
    if (n % 2) return -1;
    for (size_t i = 0; i < n / 2; i++) {
        int hi = hexval(s[2 * i]), lo = hexval(s[2 * i + 1]);
        if (hi < 0 || lo < 0) return -1;
        out[i] = (uint8_t)((hi << 4) | lo);
    }
    return (int)(n / 2);
}

/* ---- diamond build ---- */
static uint64_t *tab;    /* (v << 8) | (idx+1) ; EMPTY when free */
static uint32_t *tabc;   /* counter that produced the stored block */

static int build_diamond(const uint8_t *salt, int bits, const char *outdir) {
    init_mid(salt, bits);
    uint64_t leaves[WIDTH];
    for (int i = 0; i < WIDTH; i++) leaves[i] = xrand() & g_mask;

    /* edges[l] : (WIDTH>>l) records of 18 bytes (parent u16 LE + block 16B) */
    size_t edge_total = 0;
    for (int l = 0; l < DEPTH; l++) edge_total += (WIDTH >> l) * 18;
    uint8_t *edges = malloc(edge_total);
    if (!edges) { fprintf(stderr, "oom edges\n"); return 1; }
    size_t eoff = 0;

    tab = malloc(TAB_SIZE * sizeof(uint64_t));
    tabc = malloc(TAB_SIZE * sizeof(uint32_t));
    if (!tab || !tabc) { fprintf(stderr, "oom table\n"); return 1; }

    uint64_t states[WIDTH];
    memcpy(states, leaves, sizeof(leaves));

    for (int l = 0; l < DEPTH; l++) {
        int w = WIDTH >> l;
        int np = 0;
        uint64_t nstates[WIDTH >> 1];
        uint8_t *E = edges + eoff;            /* w records */
        memset(E, 0, (size_t)w * 18);
        uint8_t *merged = calloc(w, 1);
        memset(tab, 0xFF, TAB_SIZE * sizeof(uint64_t));
        uint64_t ctr = 0;
        uint8_t b16[16];
        int remain = w;
        int ci = 0;
        while (remain >= 2) {
            while (merged[ci]) ci = (ci + 1) % w;
            make_block(b16, ctr++);
            uint64_t v = compress_q(states[ci], b16);
            uint64_t slot = (v * 11400714819323198485ULL) >> (64 - TAB_BITS);
            int merged_now = 0;
            int done = 0;
            while (!done) {
                uint64_t cur = tab[slot];
                if (cur == EMPTY) {
                    tab[slot] = (v << 8) | (uint64_t)ci;
                    tabc[slot] = (uint32_t)(ctr - 1);
                    done = 1;
                } else {
                    int idx = (int)(cur & 0xFF);
                    uint64_t vv = cur >> 8;
                    if (vv == v && idx == ci) {
                        tabc[slot] = (uint32_t)(ctr - 1); /* keep latest block */
                        done = 1;
                    } else if (vv == v && merged[idx]) {
                        tab[slot] = EMPTY; /* stale: reuse slot on next pass */
                        /* reinsert current */
                        tab[slot] = (v << 8) | (uint64_t)ci;
                        tabc[slot] = (uint32_t)(ctr - 1);
                        done = 1;
                    } else if (vv == v) {
                        /* merge ci and idx into parent v */
                        uint8_t *r1 = E + (size_t)ci * 18;
                        uint8_t *r2 = E + (size_t)idx * 18;
                        r1[0] = (uint8_t)(np & 0xFF);
                        r1[1] = (uint8_t)(np >> 8);
                        memcpy(r1 + 2, b16, 16);
                        r2[0] = (uint8_t)(np & 0xFF);
                        r2[1] = (uint8_t)(np >> 8);
                        make_block(b16, tabc[slot]);
                        memcpy(r2 + 2, b16, 16);
                        nstates[np++] = v;
                        merged[ci] = merged[idx] = 1;
                        remain -= 2;
                        tab[slot] = EMPTY;
                        merged_now = 1;
                        done = 1;
                    } else {
                        slot = (slot + 1) & (TAB_SIZE - 1);
                    }
                }
            }
            (void)merged_now;
            ci = (ci + 1) % w;
        }
        free(merged);
        /* sanity: np must be w/2 */
        if (np != w / 2) { fprintf(stderr, "level %d: np=%d != %d\n", l, np, w / 2); return 1; }
        memcpy(states, nstates, sizeof(uint64_t) * np);
        eoff += (size_t)w * 18;
    }

    /* write outputs */
    char path[1024];
    FILE *f;
    snprintf(path, sizeof path, "%s/leaves.bin", outdir);
    f = fopen(path, "wb");
    if (!f) { perror(path); return 1; }
    for (int i = 0; i < WIDTH; i++) {
        uint64_t v = leaves[i];
        for (int j = 0; j < 8; j++) fputc((int)(v >> (8 * j)) & 0xFF, f);
    }
    fclose(f);
    snprintf(path, sizeof path, "%s/root.bin", outdir);
    f = fopen(path, "wb");
    if (!f) { perror(path); return 1; }
    for (int j = 0; j < 8; j++) fputc((int)(states[0] >> (8 * j)) & 0xFF, f);
    fclose(f);
    snprintf(path, sizeof path, "%s/edges.bin", outdir);
    f = fopen(path, "wb");
    if (!f) { perror(path); return 1; }
    fwrite(edges, 1, edge_total, f);
    fclose(f);
    fprintf(stderr, "diamond built: root=%016llx\n", (unsigned long long)states[0]);
    return 0;
}

/* ---- connect-block search ---- */
typedef struct {
    uint64_t h4;
    uint64_t leaves[WIDTH];
    int nthreads;
    int tid;
    volatile int found;
    uint64_t ctr_found;
    int leaf_idx;
} SearchCtx;

static void *search_thread(void *arg) {
    SearchCtx *sc = (SearchCtx *)arg;
    uint8_t b16[16];
    uint64_t i = (uint64_t)sc->tid;
    uint64_t step = (uint64_t)sc->nthreads;
    while (!__atomic_load_n(&sc->found, __ATOMIC_RELAXED)) {
        make_block(b16, i);
        uint64_t v = compress_q(sc->h4, b16);
        int lo = 0, hi = WIDTH - 1, hit = -1;
        while (lo <= hi) {
            int mid = (lo + hi) / 2;
            uint64_t lv = sc->leaves[mid];
            if (lv == v) { hit = mid; break; }
            if (v < lv) hi = mid - 1; else lo = mid + 1;
        }
        if (hit >= 0) {
            if (__atomic_exchange_n(&sc->found, 1, __ATOMIC_RELAXED) == 0) {
                sc->ctr_found = i;
                sc->leaf_idx = hit;
            }
            break;
        }
        i += step;
    }
    return NULL;
}

static int cmp_u64(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return (x > y) - (x < y);
}

static int do_search(const uint8_t *salt, int bits, uint64_t h4, const char *outdir, int nthreads) {
    init_mid(salt, bits);
    char path[1024];
    snprintf(path, sizeof path, "%s/leaves.bin", outdir);
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); return 1; }
    SearchCtx sc;
    for (int i = 0; i < WIDTH; i++) {
        uint8_t b[8];
        if (fread(b, 1, 8, f) != 8) { fprintf(stderr, "short leaves\n"); return 1; }
        uint64_t v = 0;
        for (int j = 0; j < 8; j++) v |= (uint64_t)b[j] << (8 * j);
        sc.leaves[i] = v;
    }
    fclose(f);
    qsort(sc.leaves, WIDTH, sizeof(uint64_t), cmp_u64);
    sc.h4 = h4;
    sc.nthreads = nthreads;
    sc.found = 0;
    sc.ctr_found = 0;
    sc.leaf_idx = -1;

    pthread_t *ths = malloc(sizeof(pthread_t) * nthreads);
    SearchCtx *ctxs = malloc(sizeof(SearchCtx) * nthreads);
    for (int t = 0; t < nthreads; t++) {
        ctxs[t] = sc;
        ctxs[t].tid = t;
        pthread_create(&ths[t], NULL, search_thread, &ctxs[t]);
    }
    for (int t = 0; t < nthreads; t++) pthread_join(ths[t], NULL);

    /* each thread records into its own ctx copy */
    for (int t = 0; t < nthreads; t++) {
        if (ctxs[t].leaf_idx >= 0) {
            sc.leaf_idx = ctxs[t].leaf_idx;
            sc.ctr_found = ctxs[t].ctr_found;
            break;
        }
    }
    if (sc.leaf_idx < 0) {
        fprintf(stderr, "search failed\n");
        return 1;
    }
    /* map sorted-leaf index back to original leaf index: re-read unsorted */
    snprintf(path, sizeof path, "%s/leaves.bin", outdir);
    f = fopen(path, "rb");
    if (!f) { perror(path); return 1; }
    int orig_idx = -1;
    for (int i = 0; i < WIDTH; i++) {
        uint8_t b[8];
        fread(b, 1, 8, f);
        uint64_t v = 0;
        for (int j = 0; j < 8; j++) v |= (uint64_t)b[j] << (8 * j);
        if (v == sc.leaves[sc.leaf_idx]) { orig_idx = i; }
    }
    fclose(f);
    snprintf(path, sizeof path, "%s/connect.txt", outdir);
    f = fopen(path, "wb");
    fprintf(f, "%d %016llx\n", orig_idx, (unsigned long long)sc.ctr_found);
    fclose(f);
    fprintf(stderr, "found: leaf=%d ctr=%016llx\n", orig_idx, (unsigned long long)sc.ctr_found);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s build <salt_hex> <bits> <outdir>\n", argv[0]);
        fprintf(stderr, "       %s search <salt_hex> <bits> <h4_hex> <outdir> <nthreads>\n", argv[0]);
        return 1;
    }
    const char *cmd = argv[1];
    uint8_t salt[16];
    if (unhex(argv[2], salt) != 16) { fprintf(stderr, "bad salt\n"); return 1; }
    int bits = atoi(argv[3]);
    if (strcmp(cmd, "build") == 0) {
        if (argc < 5) return 1;
        return build_diamond(salt, bits, argv[4]);
    } else if (strcmp(cmd, "search") == 0) {
        if (argc < 7) return 1;
        uint64_t h4 = strtoull(argv[4], NULL, 16);
        int nthreads = atoi(argv[6]);
        return do_search(salt, bits, h4, argv[5], nthreads);
    }
    fprintf(stderr, "unknown command\n");
    return 1;
}
