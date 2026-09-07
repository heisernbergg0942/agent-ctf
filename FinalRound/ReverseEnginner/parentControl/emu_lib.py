import lief
from unicorn import *
from unicorn.arm64_const import *
import struct
import unicorn

PATH = "extracted/lib/arm64-v8a/libparental.so"


def build_emulator():
    b = lief.parse(PATH)

    BASE = 0x40000000
    STACK = 0x50000000
    STACK_SIZE = 0x100000
    SCRATCH = 0x60000000
    MAPSZ = 0x400000

    mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(BASE, MAPSZ)

    with open(PATH, "rb") as f:
        filedata = f.read()
    filedata = filedata.replace(struct.pack("<I", 0xd503245f), struct.pack("<I", 0xd503201f))  # bti c -> nop

    for seg in b.segments:
        if "LOAD" in str(seg.type):
            foff = seg.file_offset
            vaddr = seg.virtual_address
            fsz = seg.physical_size
            chunk = filedata[foff:foff + fsz]
            mu.mem_write(BASE + vaddr, chunk)

    for r in b.relocations:
        t = str(r.type)
        addr = BASE + r.address
        if "RELATIVE" in t:
            val = BASE + r.addend
            mu.mem_write(addr, struct.pack("<Q", val))

    mu.mem_map(STACK, STACK_SIZE)
    mu.mem_map(SCRATCH, 0x10000)

    ENV_STRUCT = SCRATCH + 0x0000
    FUNCS_TABLE = SCRATCH + 0x0100
    GETSTR_STUB = SCRATCH + 0x0200
    RELSTR_STUB = SCRATCH + 0x0210
    STRBUF = SCRATCH + 0x0300
    JSTRING_VAL = SCRATCH + 0x0500

    mu.mem_write(ENV_STRUCT, struct.pack("<Q", FUNCS_TABLE))
    mu.mem_write(FUNCS_TABLE + 0x548, struct.pack("<Q", GETSTR_STUB))
    mu.mem_write(FUNCS_TABLE + 0x550, struct.pack("<Q", RELSTR_STUB))
    RET_INSN = b"\xc0\x03\x5f\xd6"
    mu.mem_write(GETSTR_STUB, RET_INSN)
    mu.mem_write(RELSTR_STUB, RET_INSN)

    IMPORT_STUBS = {}
    IMPORT_NAMES = ["memset", "__system_property_get", "strlen", "memcpy", "fopen", "fgets", "strstr", "fclose",
                     "strcmp", "access", "__cxa_finalize", "__cxa_atexit"]
    stub_base = SCRATCH + 0x1000
    for i, name in enumerate(IMPORT_NAMES):
        addr = stub_base + i * 0x10
        mu.mem_write(addr, RET_INSN)
        IMPORT_STUBS[name] = addr

    for r in b.relocations:
        t = str(r.type)
        if "JUMP_SLOT" in t and r.has_symbol:
            name = r.symbol.name
            if name in IMPORT_STUBS:
                mu.mem_write(BASE + r.address, struct.pack("<Q", IMPORT_STUBS[name]))
            elif name in ("__cxa_finalize", "__cxa_atexit"):
                mu.mem_write(BASE + r.address, struct.pack("<Q", IMPORT_STUBS[name]))

    def rd_str(addr, maxlen=256):
        out = b""
        for i in range(maxlen):
            c = mu.mem_read(addr + i, 1)
            if c == b"\x00":
                break
            out += bytes(c)
        return out

    def hook_code(uc, address, size, user_data):
        if address == GETSTR_STUB:
            uc.reg_write(UC_ARM64_REG_X0, STRBUF)
        elif address == RELSTR_STUB:
            pass
        elif address == IMPORT_STUBS["memset"]:
            dst = uc.reg_read(UC_ARM64_REG_X0)
            val = uc.reg_read(UC_ARM64_REG_X1) & 0xff
            n = uc.reg_read(UC_ARM64_REG_X2)
            uc.mem_write(dst, bytes([val]) * n)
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
            uc.reg_write(UC_ARM64_REG_X0, ((a > c) - (a < c)) & 0xffffffff if a != c else 0)
        elif address == IMPORT_STUBS["__system_property_get"]:
            uc.reg_write(UC_ARM64_REG_X0, 0xffffffff)
        elif address == IMPORT_STUBS["fopen"]:
            uc.reg_write(UC_ARM64_REG_X0, 0)
        elif address == IMPORT_STUBS["fgets"]:
            uc.reg_write(UC_ARM64_REG_X0, 0)
        elif address == IMPORT_STUBS["strstr"]:
            uc.reg_write(UC_ARM64_REG_X0, 0)
        elif address == IMPORT_STUBS["fclose"]:
            uc.reg_write(UC_ARM64_REG_X0, 0)
        elif address == IMPORT_STUBS["access"]:
            uc.reg_write(UC_ARM64_REG_X0, 0xffffffff)
        elif address in (IMPORT_STUBS["__cxa_finalize"], IMPORT_STUBS["__cxa_atexit"]):
            uc.reg_write(UC_ARM64_REG_X0, 0)

    mu.hook_add(UC_HOOK_CODE, hook_code, begin=GETSTR_STUB, end=GETSTR_STUB + 3)
    mu.hook_add(UC_HOOK_CODE, hook_code, begin=RELSTR_STUB, end=RELSTR_STUB + 3)
    for name, addr in IMPORT_STUBS.items():
        mu.hook_add(UC_HOOK_CODE, hook_code, begin=addr, end=addr + 3)

    def call(addr, args, sp_base):
        TRAP = 0x41414141
        mu.reg_write(UC_ARM64_REG_SP, sp_base)
        for i, a in enumerate(args):
            mu.reg_write(getattr(unicorn.arm64_const, f"UC_ARM64_REG_X{i}"), a)
        mu.reg_write(UC_ARM64_REG_LR, TRAP)
        try:
            mu.emu_start(addr, TRAP, timeout=0, count=0)
        except UcError as e:
            pc = mu.reg_read(UC_ARM64_REG_PC)
            if pc != TRAP:
                raise
        return mu.reg_read(UC_ARM64_REG_X0)

    sp0 = STACK + STACK_SIZE - 0x2000
    JNI_ONLOAD = BASE + 0x5564
    NATIVE_EMERGENCY = BASE + 0x5828
    NATIVE_CHECKPIN = BASE + 0x5a1c

    ret = call(JNI_ONLOAD, [0, 0], sp0)

    def test_url(s):
        if isinstance(s, str):
            data = s.encode() + b"\x00"
        else:
            data = s + b"\x00"
        mu.mem_write(STRBUF, data)
        ret = call(NATIVE_EMERGENCY, [ENV_STRUCT, 0, JSTRING_VAL], sp0)
        return ret & 0xffffffff

    def test_pin(s):
        if isinstance(s, str):
            data = s.encode() + b"\x00"
        else:
            data = s + b"\x00"
        mu.mem_write(STRBUF, data)
        ret = call(NATIVE_CHECKPIN, [ENV_STRUCT, 0, JSTRING_VAL], sp0)
        return ret & 0xffffffff

    return test_url, test_pin, ret
