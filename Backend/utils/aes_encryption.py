# Backend/utils/aes_encryption.py
# AES-256 Encryption and Decryption Utility
# Author: Suvin Krishna
# Date: October 2025
# Purpose: To securely encrypt and decrypt sensitive data using AES-256.

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from base64 import b64encode, b64decode
import os

# Generate or load AES secret key (256-bit = 32 bytes)
KEY_FILE = "aes_secret.key"

def generate_key():
    """Generate a new AES-256 key and save it to a file."""
    key = get_random_bytes(32)  # 256-bit key
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    print("✅ AES-256 key generated and saved successfully.")

def load_key():
    """Load the AES-256 key from file."""
    if not os.path.exists(KEY_FILE):
        raise FileNotFoundError("Key file not found. Please run generate_key() first.")
    with open(KEY_FILE, "rb") as f:
        return f.read()

def encrypt(plaintext: str) -> str:
    """Encrypt plaintext using AES-256 (CBC mode)."""
    key = load_key()
    cipher = AES.new(key, AES.MODE_CBC)
    iv = cipher.iv  # Initialization vector
    # Pad plaintext to be multiple of 16 bytes
    padded_data = plaintext + (16 - len(plaintext) % 16) * chr(16 - len(plaintext) % 16)
    ciphertext = cipher.encrypt(padded_data.encode("utf-8"))
    # Encode for safe storage/transmission
    return b64encode(iv + ciphertext).decode("utf-8")

def decrypt(ciphertext_b64: str) -> str:
    """Decrypt AES-256 encrypted text."""
    key = load_key()
    raw_data = b64decode(ciphertext_b64)
    iv = raw_data[:16]
    ciphertext = raw_data[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_plaintext = cipher.decrypt(ciphertext).decode("utf-8")
    # Remove padding
    padding_len = ord(padded_plaintext[-1])
    return padded_plaintext[:-padding_len]
