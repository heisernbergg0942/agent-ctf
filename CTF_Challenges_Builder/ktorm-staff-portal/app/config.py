import os

FLAG = os.environ.get("FLAG") or "KTORM{n0sql_0p3r4t0rs_4r3n7_str1ngs}"
APP_SECRET_KEY = os.environ.get("APP_SECRET_KEY") or os.urandom(32).hex()

# The "staff directory" this portal queries against -- deliberately styled
# like a Mongo collection (each user is a document).
USERS = [
    {"username": "barista", "password": "northpole123", "role": "staff"},
    {"username": "bunchayyy", "password": os.urandom(16).hex(), "role": "manager"},
    {"username": "admin", "password": os.urandom(16).hex(), "role": "admin"},
]
