from pwn import *
from itertools import combinations

def solve():
    conn = remote("tcp.flagyard.com", 13679)
    
    # Parse e, n, c
    conn.recvuntil(b"e = ")
    e = int(conn.recvline().strip())
    conn.recvuntil(b"n = ")
    n = int(conn.recvline().strip())
    conn.recvuntil(b"c = ")
    c = int(conn.recvline().strip())
    
    bits = n.bit_length()
    print(f"[+] n has {bits} bits")
    
    # Query popcount(m * 2^i mod n) for i = 0 to bits
    # w[i] = popcount(m * 2^i mod n)
    w = []
    for i in range(bits + 1):
        x = (c * pow(2, e * i, n)) % n
        conn.sendline(str(x).encode())
        line = conn.recvline().decode().strip()
        w.append(int(line))
        if i % 256 == 0:
            print(f"[+] Queried {i}/{bits}")
    
    print(f"[+] Collected {len(w)} oracle responses")
    
    # Reconstruct m bit by bit from MSB to LSB
    # If w[i+1] != w[i], bit i is 1 (certain)
    # If w[i+1] == w[i], bit i is probably 0 (but could be 1 with ~1.8% chance)
    m_guess = 0
    ambiguous = []  # positions where we guessed 0 but might be wrong
    
    for i in range(bits):
        if w[i+1] != w[i]:
            m_guess |= (1 << (bits - 1 - i))
        else:
            ambiguous.append(i)
    
    print(f"[+] Initial guess reconstructed")
    print(f"[+] Ambiguous positions (possible errors): {len(ambiguous)}")
    
    # Verify initial guess
    if pow(m_guess, e, n) == c:
        print("[+] CORRECT ON FIRST TRY!")
        conn.sendline(str(m_guess).encode())
        print(conn.recvall().decode())
        return
    
    # Error correction: try flipping 1 ambiguous bit
    print("[+] Trying single-bit corrections...")
    for pos in ambiguous:
        m_test = m_guess | (1 << (bits - 1 - pos))
        if pow(m_test, e, n) == c:
            print(f"[+] FOUND! Single error at bit position {pos}")
            conn.sendline(str(m_test).encode())
            print(conn.recvall().decode())
            return
    
    # Error correction: try flipping 2 ambiguous bits
    print("[+] Trying double-bit corrections...")
    total = len(ambiguous) * (len(ambiguous) - 1) // 2
    count = 0
    for pos1, pos2 in combinations(ambiguous, 2):
        count += 1
        if count % 50000 == 0:
            print(f"[+] Progress: {count}/{total}")
        m_test = m_guess | (1 << (bits - 1 - pos1)) | (1 << (bits - 1 - pos2))
        if pow(m_test, e, n) == c:
            print(f"[+] FOUND! Double error at bit positions {pos1}, {pos2}")
            conn.sendline(str(m_test).encode())
            print(conn.recvall().decode())
            return
    
    print("[-] Failed with up to 2 errors. You may need to extend to 3+ errors.")
    conn.close()

if __name__ == "__main__":
    solve()
