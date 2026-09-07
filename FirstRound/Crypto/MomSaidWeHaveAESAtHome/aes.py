#!/usr/bin/python3
import itertools
import string
import hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

flag = b"MPTC{test}" 

def derive_key_and_iv(password, salt, key_length, iv_length):
    d = d_i = b''
    while len(d) < key_length + iv_length:
        d_i = hashlib.md5(d_i + password + salt).digest()
        d += d_i
    return d[:key_length], d[key_length:key_length+iv_length]

def encrypt(inpath, password, mode="CBC"):
    iv = b'\x00' * 16
    key_length = 32 
    key = password.encode()  
    
    salt = b'\x00' * 8
    key, iv = derive_key_and_iv(key, salt, key_length, len(iv))
    
    if mode == "CBC":
        cipher = AES.new(key, AES.MODE_CBC, iv)
    elif mode == "ECB":
        cipher = AES.new(key, AES.MODE_ECB)
    else:
        print("Unknown Mode!")
        return
    
    with open(inpath, 'rb') as f:
        plaintext = f.read()
    
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))
    
    outpath = inpath + ".enc"
    with open(outpath, 'wb') as f:
        f.write(ciphertext)

    
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python3 %s <password> <inpath>" % sys.argv[0])
        exit()
        
    password = sys.argv[1]
    inpath = sys.argv[2]
    
    encrypt(inpath, password)
