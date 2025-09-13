import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEY_PATH = os.path.join(os.path.dirname(__file__), "../keys/aes256.key")

def _load_key() -> bytes:
    """
    Read raw 32-byte AES key from the key file.
    """
    key_file = os.path.abspath(KEY_PATH)
    with open(key_file, "rb") as f:
        key = f.read()
    if len(key) != 32:
        raise ValueError("Invalid AES key length; expected 32 bytes for AES-256.")
    return key

def encrypt(plaintext: str) -> dict:
    """
    Encrypts plaintext (UTF-8 string) and returns a dict with base64 ciphertext and base64 nonce.
    Uses AES-256-GCM for authenticated encryption.
    """
    key = _load_key()
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # 96-bit nonce recommended
    ct = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), associated_data=None)
    return {
        "ciphertext": base64.b64encode(ct).decode("utf-8"),
        "nonce": base64.b64encode(nonce).decode("utf-8"),
    }

def decrypt(ciphertext_b64: str, nonce_b64: str) -> str:
    """
    Decrypt ciphertext using AES-256-GCM and return plaintext string.
    """
    key = _load_key()
    aesgcm = AESGCM(key)
    ct = base64.b64decode(ciphertext_b64)
    nonce = base64.b64decode(nonce_b64)
    pt = aesgcm.decrypt(nonce, ct, associated_data=None)
    return pt.decode("utf-8")


# Quick CLI test (optional)
if __name__ == "__main__":
    secret = "This is a test secret for MongoDB field."
    out = encrypt(secret)
    print("Ciphertext:", out["ciphertext"])
    print("Nonce:", out["nonce"])
    recovered = decrypt(out["ciphertext"], out["nonce"])
    print("Recovered:", recovered)
