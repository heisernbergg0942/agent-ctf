#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <ucontext.h>
#include <unistd.h>

struct chunk_info { size_t off, sz; };

static const struct chunk_info infos[41] = {
    {0x20e6b18,0x2ab55},{0x3a020,0x261de},{0x60200,0x1bb4a},{0x7bd50,0x261da},
    {0xa1f30,0x1f296},{0xc11c8,0x55d4},{0xc67a0,0x22a36},{0xe91d8,0x1f79},
    {0xeb158,0x29851},{0x1149b0,0x14df5},{0x1297a8,0x14df5},{0x13e5a0,0x14df5},
    {0x153398,0x14df5},{0x168190,0x14df5},{0x17cf88,0x14df5},{0x191d80,0x14df5},
    {0x1a6b78,0x20de1},{0x1c7960,0x1849d},{0x1dfe00,0xa6f2},{0x1ea4f8,0xa6f3},
    {0x1f4bf0,0xa6f3},{0x1ff2e8,0xa6f3},{0x2099e0,0x1d6fe},{0x2270e0,0x54cb},
    {0x22c5b0,0x5122c},{0x27d7e0,0x51230},{0x2cea10,0x51230},{0x31fc40,0x51230},
    {0x370e70,0x51230},{0x3c20a0,0x51230},{0x4132d0,0x51230},{0x464500,0x51230},
    {0x4b5730,0x6fed4f},{0xbb4480,0x6fed55},{0x12b31d8,0x6fed55},{0x19b1f30,0x6fed55},
    {0x20b0c88,0xa6f3},{0x20bb380,0x1673d},{0x20d1ac0,0xa6f6},{0x20dc1b8,0x54c9},
    {0x20e1688,0x548b}
};

static void *chunks[41];
static size_t chunk_sz[41];
static int path[1024];
static int path_n;

static int dispatch(uint64_t x) {
    int64_t r = (int64_t)(x - 0x500);
    if (r < 0 || r > 0xfa) return -1;
    int64_t v = (((r - 13) % 251) + 251) % 251;
    v = (v * 44) % 251;
    if (v <= 0 || v > 40) return -1;
    return (int)v;
}

static void trap_handler(int sig, siginfo_t *si, void *vctx) {
    (void)sig; (void)si;
    ucontext_t *uc = (ucontext_t *)vctx;
    uint64_t r10 = (uint64_t)uc->uc_mcontext.gregs[REG_R10];
    int cid = dispatch(r10);
    if (path_n < (int)(sizeof(path)/sizeof(path[0]))) path[path_n++] = cid;
    if (cid < 1 || cid > 40 || !chunks[cid]) {
        const char msg[] = "bad dispatch\n";
        write(2, msg, sizeof(msg)-1);
        _exit(111);
    }
    uc->uc_mcontext.gregs[REG_R8] = uc->uc_mcontext.gregs[REG_RIP] + 1;
    uc->uc_mcontext.gregs[REG_RIP] = (greg_t)chunks[cid];
}

static void dec_page(uint8_t *dst, const uint8_t *src, size_t n) {
    static const uint8_t key[16] = {0x1a,0xf2,0x3c,0x9d,0x7e,0x41,0xb8,0xc5,0x06,0x9f,0x2a,0xe7,0x58,0xd3,0x4b,0x8c};
    uint8_t S[256];
    for (int i = 0; i < 256; i++) S[i] = (uint8_t)i;
    uint8_t j = 0;
    for (int i = 0; i < 256; i++) {
        j = (uint8_t)(j + S[i] + key[i & 15]);
        uint8_t t = S[i]; S[i] = S[j]; S[j] = t;
    }
    uint8_t prev = 0;
    j = 0;
    for (int pos = 0; pos < 4096; pos++) {
        uint8_t i = (uint8_t)(pos + 1);
        j = (uint8_t)(j + S[i]);
        uint8_t si = S[i], sj = S[j];
        S[i] = sj; S[j] = si;
        uint8_t c = pos < (int)n ? src[pos] : 0;
        uint8_t p = (uint8_t)(S[(uint8_t)(si + sj)] ^ c ^ prev);
        if (pos < (int)n) dst[pos] = p;
        prev = c;
    }
}

static uint8_t *read_file(const char *path, size_t *psz) {
    int fd = open(path, O_RDONLY);
    if (fd < 0) { perror("open"); exit(1); }
    struct stat st;
    if (fstat(fd, &st)) { perror("stat"); exit(1); }
    uint8_t *buf = malloc(st.st_size);
    if (!buf) { perror("malloc"); exit(1); }
    size_t off = 0;
    while (off < (size_t)st.st_size) {
        ssize_t r = read(fd, buf + off, (size_t)st.st_size - off);
        if (r <= 0) { perror("read"); exit(1); }
        off += (size_t)r;
    }
    close(fd);
    *psz = (size_t)st.st_size;
    return buf;
}

static void load_chunks(const uint8_t *bin, size_t binsz) {
    for (int i = 0; i <= 40; i++) {
        size_t off = infos[i].off, sz = infos[i].sz;
        if (off + sz > binsz) { fprintf(stderr, "bad range %d\n", i); exit(1); }
        size_t msz = (sz + 0xfff) & ~0xfffUL;
        uint8_t *mem = mmap(NULL, msz, PROT_READ|PROT_WRITE|PROT_EXEC, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
        if (mem == MAP_FAILED) { perror("mmap"); exit(1); }
        if (i == 0) memcpy(mem, bin + off, sz);
        else {
            for (size_t p = 0; p < sz; p += 0x1000) {
                size_t n = sz - p;
                if (n > 0x1000) n = 0x1000;
                dec_page(mem + p, bin + off + p, n);
            }
        }
        chunks[i] = mem;
        chunk_sz[i] = sz;
    }
}

static void run_chain(uint8_t *state, uint32_t ret0) {
    void *entry = chunks[1];
    asm volatile(
        "mov %[state], %%r12\n\t"
        "mov $0x56e, %%r10\n\t"
        "mov %[ret0], %%ebx\n\t"
        "lea 1f(%%rip), %%r8\n\t"
        "jmp *%[entry]\n\t"
        "1:\n\t"
        :
        : [state]"r"(state), [ret0]"r"(ret0), [entry]"r"(entry)
        : "r8", "r10", "r12", "rbx", "memory", "cc");
}

int main(int argc, char **argv) {
    const char *binpath = argc > 1 ? argv[1] : "/home/kali/Documents/BlackHAT/Rev/extracted/challenge";
    const char *user = argc > 2 ? argv[2] : "kali";
    size_t binsz = 0;
    uint8_t *bin = read_file(binpath, &binsz);
    load_chunks(bin, binsz);

    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = trap_handler;
    sa.sa_flags = SA_SIGINFO | SA_NODEFER;
    sigemptyset(&sa.sa_mask);
    if (sigaction(SIGTRAP, &sa, NULL)) { perror("sigaction"); return 1; }

    uint8_t *state = mmap(NULL, 0x4000, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
    if (state == MAP_FAILED) { perror("state mmap"); return 1; }
    uint64_t userhash = 0x63f2c3c3e4fac02cULL;
    memcpy(state + 0x10, &userhash, 8);
    char uname[256];
    memset(uname, 0, sizeof(uname));
    snprintf(uname, sizeof(uname), "%s", user);

    uint32_t (*c0)(char *, uint8_t *) = (uint32_t (*)(char *, uint8_t *))chunks[0];
    uint32_t ret0 = c0(uname, state);
    printf("chunk0_ret=%08x succ=%016lx len=%lu\n", ret0, *(uint64_t *)(state+0x58), *(uint64_t *)(state+0x88));
    fflush(stdout);
    run_chain(state, ret0);
    printf("after ret0=%08x succ=%016lx len=%lu traps=%d path=", ret0, *(uint64_t *)(state+0x58), *(uint64_t *)(state+0x88), path_n);
    for (int i = 0; i < path_n; i++) printf("%s%d", i ? "," : "", path[i]);
    printf("\nouthex=");
    size_t n = *(uint64_t *)(state+0x88);
    if (n > 0x100) n = 0x100;
    for (size_t i = 0; i < n; i++) printf("%02x", state[0x98+i]);
    printf("\n");
    return 0;
}
