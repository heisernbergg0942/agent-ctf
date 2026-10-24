import sys
sys.path.insert(0, 'extracted')
from clickclack import Point, Curve, O, point_inverse, point_addition, double_and_add, p as p_val, CHECKPOINT
from hashlib import sha256
from Crypto.Cipher import AES

# Curve parameters
p = p_val
a = 4295866710341558381730993001337260151326704354119856057045858346018488917551
b = 27915475329982779370228189153614202544988456477009880605661666567636553859719

# Points from output.txt
G = Point(
    23660607485931404474159157392651047549672758508793488070957915230753900420346,
    8315837926899275371387974820365523190632259447349013169853248963499139967386,
)

P = Point(
    16661893300385393873168299612904527389254804345363326945433170387510525597777,
    10748783436092281707269388140779922183841038594517620816106589836924805342512,
)

Q = Point(
    20730353746771923164183855546918927514052200667457888753036022790610499001387,
    11023214354676535187264261449659989136982591573877538141550684119908521037491,
)

C = Curve(p, a, b, G)

# s = server's private key, found from DLP on singular curve mapped to Fp*
s = 24463082242328042600680328545930156477892769117871296019487801984291293436706

# Compute shared point: s * Q
shared_point = double_and_add(Q, s, C)

# Derive key
x_str = str(shared_point.x)
shared_key = sha256(x_str.encode()).digest()[:16]

# Decrypt
ciphertext_hex = "44c475dbf81e17fa8bcc09d7ddfe830b8197868540e97e3cb3e5ae30d610eae0c6d4b8462cb431b0aa4ff7a793b5831a9b3548dcdf7cb6c2d9945f2df3b45846e63bd7e940749794a98d44a62ebfeacd"
ciphertext = bytes.fromhex(ciphertext_hex)

iv = ciphertext[:16]
ct = ciphertext[16:]

cipher = AES.new(shared_key, AES.MODE_CBC, iv)
pt_padded = cipher.decrypt(ct)

# Remove PKCS#7 padding manually
pad_byte = pt_padded[-1]
if 1 <= pad_byte <= 16 and pt_padded[-pad_byte:] == bytes([pad_byte]) * pad_byte:
    pt = pt_padded[:-pad_byte]
else:
    pt = pt_padded

print(f"[+] FLAG: {pt.decode()}")
