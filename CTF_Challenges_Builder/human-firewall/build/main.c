// The Human Firewall -- reverse engineering challenge.
//
// High-level flow (not obvious from a `strings` dump or a quick read of
// main() alone -- the interesting part is what derive_key1() actually
// computes and how debugger_present() quietly changes its input):
//   1. Anti-debug check (classic self-PTRACE_TRACEME trick). If a debugger
//      is already attached (e.g. `gdb ./human_firewall`), this silently
//      flips the LCG seed used in step 2 -- no crash, no obvious message,
//      just a garbage image later. Running under gdb from the start will
//      not get you a usable captcha.png; static analysis, or attaching
//      *after* the sensitive code has already run, will.
//   2. A 32-bit seed feeds a linear congruential generator to derive a
//      16-byte XOR key.
//   3. That key XOR-decrypts an embedded PNG and writes it to captcha.png.
//   4. The PNG is a heavily distorted CAPTCHA -- reading it is the one
//      step this binary genuinely cannot do for you.
//   5. Your typed answer is hashed (two independent 64-bit FNV-1a passes)
//      and compared to a hash stored in the binary. Match required to
//      proceed -- but note the *comparison* hash and the *flag-decryption*
//      key are two different one-way functions of the same secret, so
//      recovering one does not hand you the other.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ptrace.h>
#include <unistd.h>

#include "embedded_data.h"

#define FNV_PRIME 0x100000001B3ULL

static int debugger_present(void) {
    // If we're already being traced (e.g. launched under gdb), a second
    // PTRACE_TRACEME from ourselves fails. If nothing is tracing us, it
    // succeeds (and we immediately detach so nothing else breaks).
    long rc = ptrace(PTRACE_TRACEME, 0, NULL, NULL);
    if (rc == -1) {
        return 1;
    }
    ptrace(PTRACE_DETACH, 0, NULL, NULL);
    return 0;
}

static uint64_t fnv1a(const unsigned char *data, size_t len, uint64_t basis) {
    uint64_t h = basis;
    for (size_t i = 0; i < len; i++) {
        h ^= data[i];
        h *= FNV_PRIME;
    }
    return h;
}

static void double_fnv(const unsigned char *data, size_t len, uint64_t basis,
                        unsigned char out[16]) {
    uint64_t h1 = fnv1a(data, len, basis);

    unsigned char *rev = (unsigned char *)malloc(len + 1);
    for (size_t i = 0; i < len; i++) rev[i] = data[len - 1 - i];
    rev[len] = 0;
    uint64_t h2 = fnv1a(rev, len + 1, basis ^ 0x2545F4914F6CDD1DULL);
    free(rev);

    for (int i = 0; i < 8; i++) out[i] = (unsigned char)((h1 >> (8 * i)) & 0xFF);
    for (int i = 0; i < 8; i++) out[8 + i] = (unsigned char)((h2 >> (8 * i)) & 0xFF);
}

static void lcg_key(uint32_t seed, unsigned char out[16]) {
    uint32_t state = seed;
    for (int i = 0; i < 16; i++) {
        state = state * 1103515245u + 12345u;
        out[i] = (unsigned char)((state >> 13) & 0xFF);
    }
}

static uint64_t rotl64(uint64_t x, int r) {
    return (x << r) | (x >> (64 - r));
}

int main(int argc, char **argv) {
    if (argc != 2 || strlen(argv[1]) != 16) {
        fprintf(stderr, "usage: %s <16-hex-digit license key>\n", argv[0]);
        return 1;
    }
    uint64_t x = strtoull(argv[1], NULL, 16);

    uint64_t t1 = x + LICENSE_C1;
    uint64_t t2 = t1 ^ LICENSE_C2;
    uint64_t t3 = t2 * LICENSE_C3;
    uint64_t t4 = rotl64(t3, LICENSE_ROT_R);
    uint64_t result = t4 ^ LICENSE_C4;

    if (result != LICENSE_TARGET) {
        printf("Invalid license key.\n");
        return 1;
    }

    uint32_t seed = (uint32_t)(x & 0xFFFFFFFFu);
    if (debugger_present()) {
        seed ^= 0xFFFFFFFFu;
    }

    unsigned char key1[16];
    lcg_key(seed, key1);

    unsigned char *png = (unsigned char *)malloc(PNG_ENC_len);
    for (unsigned int i = 0; i < PNG_ENC_len; i++) {
        png[i] = PNG_ENC[i] ^ key1[i % 16];
    }

    FILE *out = fopen("captcha.png", "wb");
    if (out) {
        fwrite(png, 1, PNG_ENC_len, out);
        fclose(out);
    }
    free(png);

    printf("A verification image has been written to captcha.png\n");
    printf("Enter the code shown in the image: ");
    fflush(stdout);

    char answer[128];
    if (!fgets(answer, sizeof(answer), stdin)) {
        return 1;
    }
    size_t alen = strlen(answer);
    while (alen > 0 && (answer[alen - 1] == '\n' || answer[alen - 1] == '\r')) {
        answer[--alen] = 0;
    }

    unsigned char got_hash[16];
    double_fnv((unsigned char *)answer, alen, FNV_OFFSET_B, got_hash);

    if (memcmp(got_hash, EXPECTED_HASH, 16) != 0) {
        printf("Access denied.\n");
        return 1;
    }

    unsigned char key2[16];
    double_fnv((unsigned char *)answer, alen, FNV_OFFSET_A, key2);

    unsigned char flag[FLAG_ENC_len + 1];
    for (unsigned int i = 0; i < FLAG_ENC_len; i++) {
        flag[i] = FLAG_ENC[i] ^ key2[i % 16];
    }
    flag[FLAG_ENC_len] = 0;

    printf("Access granted.\n%s\n", flag);
    return 0;
}
