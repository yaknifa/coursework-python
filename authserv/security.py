import hashlib
from jose import jwt

SECRET = "ULTRA_SECRET_KEY"
ALGO = "HS256"

def crypt_pass(raw: str) -> str:
    if len(raw) > 72:
        raw = raw[:72]
    return f"sha256:{hashlib.sha256(raw.encode()).hexdigest()}"

def verify_pass(raw: str, hashed: str) -> bool:
    if len(raw) > 72:
        raw = raw[:72]
    expected = f"sha256:{hashlib.sha256(raw.encode()).hexdigest()}"
    return expected == hashed

def forge_token(user_id: int, role: str) -> str:
    payload = {"sub": str(user_id), "role": role}
    return jwt.encode(payload, SECRET, algorithm=ALGO)
