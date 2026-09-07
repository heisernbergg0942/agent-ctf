import lief
from unicorn import *
from unicorn.arm64_const import *
import struct

PATH = "extracted/lib/arm64-v8a/libparental.so"
b = lief.parse(PATH)

BASE = 0x40000000
STACK = 0x50000000
STACK_SIZE = 0x100000
SCRATCH = 0x60000000  # for JNIEnv, vtable, string buffer, hook stubs
MAPSZ = 0x400000

mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)

# map main image
mu.mem_map(BASE, MAPSZ)
# load segments
for seg in b.segments:
    if int(seg.type) == 1:  # PT_LOAD (lief enum, check numeric)
        pass

# just load raw file content into BASE (since file offsets == vaddrs typically for this small so, per readelf)
with open(PATH, "rb") as f:
    filedata = f.read()
filedata = filedata.replace(struct.pack("<I", 0xd503245f), struct.pack("<I", 0xd503201f))  # bti c -> nop

for seg in b.segments:
    if str(seg.type) == "SEGMENT_TYPES.LOAD" or "LOAD" in str(seg.type):
        foff = seg.file_offset
        vaddr = seg.virtual_address
        fsz = seg.physical_size
        chunk = filedata[foff:foff+fsz]
        mu.mem_write(BASE + vaddr, chunk)

# apply relocations
for r in b.relocations:
    t = str(r.type)
    addr = BASE + r.address
    if "RELATIVE" in t:
        val = BASE + r.addend
        mu.mem_write(addr, struct.pack("<Q", val))

# map stack
mu.mem_map(STACK, STACK_SIZE)
sp = STACK + STACK_SIZE - 0x1000

# map scratch
mu.mem_map(SCRATCH, 0x10000)

# scratch layout
ENV_STRUCT   = SCRATCH + 0x0000   # env value points here; *env = FUNCS_TABLE
FUNCS_TABLE  = SCRATCH + 0x0100
GETSTR_STUB  = SCRATCH + 0x0200
RELSTR_STUB  = SCRATCH + 0x0210
STRBUF       = SCRATCH + 0x0300   # buffer for jstring utf8 bytes
JSTRING_VAL  = SCRATCH + 0x0500   # arbitrary jstring "handle" value

mu.mem_write(ENV_STRUCT, struct.pack("<Q", FUNCS_TABLE))
mu.mem_write(FUNCS_TABLE + 0x548, struct.pack("<Q", GETSTR_STUB))
mu.mem_write(FUNCS_TABLE + 0x550, struct.pack("<Q", RELSTR_STUB))
RET_INSN = b"\xc0\x03\x5f\xd6"  # ret
mu.mem_write(GETSTR_STUB, RET_INSN)
mu.mem_write(RELSTR_STUB, RET_INSN)

# import stub addresses (one per libc-ish import), each contains just 'ret'
IMPORT_STUBS = {}
IMPORT_NAMES = ["memset","__system_property_get","strlen","memcpy","fopen","fgets","strstr","fclose","strcmp","access","__cxa_finalize","__cxa_atexit"]
stub_base = SCRATCH + 0x1000
for i, name in enumerate(IMPORT_NAMES):
    addr = stub_base + i * 0x10
    mu.mem_write(addr, RET_INSN)
    IMPORT_STUBS[name] = addr

# patch GOT (jump slot relocations) to point to our stubs
for r in b.relocations:
    t = str(r.type)
    if "JUMP_SLOT" in t and r.has_symbol:
        name = r.symbol.name
        if name in IMPORT_STUBS:
            mu.mem_write(BASE + r.address, struct.pack("<Q", IMPORT_STUBS[name]))
        elif name in ("__cxa_finalize","__cxa_atexit"):
            mu.mem_write(BASE + r.address, struct.pack("<Q", IMPORT_STUBS[name]))

def rd_str(addr, maxlen=256):
    out = b""
    for i in range(maxlen):
        c = mu.mem_read(addr+i, 1)
        if c == b"\x00":
            break
        out += bytes(c)
    return out

def hook_code(uc, address, size, user_data):
    if address == GETSTR_STUB:
        # x0=env, x1=jstring, x2=isCopy ptr -> return pointer to STRBUF
        uc.reg_write(UC_ARM64_REG_X0, STRBUF)
    elif address == RELSTR_STUB:
        pass
    elif address == IMPORT_STUBS["memset"]:
        dst = uc.reg_read(UC_ARM64_REG_X0)
        val = uc.reg_read(UC_ARM64_REG_X1) & 0xff
        n = uc.reg_read(UC_ARM64_REG_X2)
        uc.mem_write(dst, bytes([val])*n)
        uc.reg_write(UC_ARM64_REG_X0, dst)
    elif address == IMPORT_STUBS["memcpy"]:
        dst = uc.reg_read(UC_ARM64_REG_X0)
        src = uc.reg_read(UC_ARM64_REG_X1)
        n = uc.reg_read(UC_ARM64_REG_X2)
        data = uc.mem_read(src, n)
        uc.mem_write(dst, bytes(data))
        uc.reg_write(UC_ARM64_REG_X0, dst)
    elif address == IMPORT_STUBS["strlen"]:
        s = uc.reg_read(UC_ARM64_REG_X0)
        st = rd_str(s)
        uc.reg_write(UC_ARM64_REG_X0, len(st))
    elif address == IMPORT_STUBS["strcmp"]:
        a = rd_str(uc.reg_read(UC_ARM64_REG_X0))
        c = rd_str(uc.reg_read(UC_ARM64_REG_X1))
        uc.reg_write(UC_ARM64_REG_X0, (a>c)-(a<c) & 0xffffffff if a!=c else 0)
    elif address == IMPORT_STUBS["__system_property_get"]:
        uc.reg_write(UC_ARM64_REG_X0, 0xffffffff)  # -1: not found
    elif address == IMPORT_STUBS["fopen"]:
        uc.reg_write(UC_ARM64_REG_X0, 0)  # NULL, fail to open -> skip QEMU cpuinfo check
    elif address == IMPORT_STUBS["fgets"]:
        uc.reg_write(UC_ARM64_REG_X0, 0)
    elif address == IMPORT_STUBS["strstr"]:
        uc.reg_write(UC_ARM64_REG_X0, 0)
    elif address == IMPORT_STUBS["fclose"]:
        uc.reg_write(UC_ARM64_REG_X0, 0)
    elif address == IMPORT_STUBS["access"]:
        uc.reg_write(UC_ARM64_REG_X0, 0xffffffff)  # -1: file not found -> no su
    elif address in (IMPORT_STUBS["__cxa_finalize"], IMPORT_STUBS["__cxa_atexit"]):
        uc.reg_write(UC_ARM64_REG_X0, 0)

mu.hook_add(UC_HOOK_CODE, hook_code, begin=0, end=0xffffffffffffffff)

def call(addr, args, sp_base):
    sp = sp_base
    lr = 0x1  # sentinel return address; we set a real trap addr instead
    TRAP = 0x41414141
    mu.reg_write(UC_ARM64_REG_SP, sp)
    for i, a in enumerate(args):
        mu.reg_write(getattr(unicorn.arm64_const, f"UC_ARM64_REG_X{i}"), a)
    mu.reg_write(UC_ARM64_REG_LR, TRAP)
    try:
        mu.emu_start(addr, TRAP, timeout=0, count=0)
    except UcError as e:
        pc = mu.reg_read(UC_ARM64_REG_PC)
        if pc != TRAP:
            print("EXCEPTION at pc=", hex(pc), e)
            raise
    return mu.reg_read(UC_ARM64_REG_X0)

import unicorn
# Need mem for a JNI_OnLoad arg (sp+0x1f0), just give garbage pointer safe area
sp0 = STACK + STACK_SIZE - 0x2000

JNI_ONLOAD = BASE + 0x5564
NATIVE_EMERGENCY = BASE + 0x5828

print("Calling JNI_OnLoad...")
ret = call(JNI_ONLOAD, [0,0], sp0)
print("JNI_OnLoad returned", hex(ret & 0xffffffff))

def test_url(s: str):
    data = s.encode() + b"\x00"
    mu.mem_write(STRBUF, data)
    # args: x0=env(ENV_STRUCT), x1=thiz(0), x2=jstring(JSTRING_VAL - arbitrary handle)
    ret = call(NATIVE_EMERGENCY, [ENV_STRUCT, 0, JSTRING_VAL], sp0)
    return ret & 0xffffffff

if __name__ == "__main__":
    import sys
    tests = sys.argv[1:] or ["google.com", "youtube.com", "test", "a"]
    for t in tests:
        r = test_url(t)
        print(f"{t!r} -> {r:#x} ({r})")
