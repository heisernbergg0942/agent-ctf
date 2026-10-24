# IronVest solve - the flag is embedded in the binary, XOR table is all zeros

with open('extracted/IronVest.exe', 'rb') as f:
    data = f.read()

# .rdata section: vaddr=0x140003000, file_offset=0x1c00
# Flag string at vaddr 0x1400035a0
flag_offset = 0x35a0 - 0x3000 + 0x1c00
flag_bytes = data[flag_offset:flag_offset+40]

# Find null terminator
null_pos = flag_bytes.index(0) if 0 in flag_bytes else len(flag_bytes)
flag = flag_bytes[:null_pos].decode()

print(f"[+] FLAG: {flag}")
