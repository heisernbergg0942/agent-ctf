#!/home/tong/.venvs/pwn/bin/python
import struct
d = bytearray(open('pets', 'rb').read())
d[0x18:0x20] = struct.pack('<Q', 0x1130)
open('pets_patched', 'wb').write(d)
print('patched e_entry -> 0x1130')
