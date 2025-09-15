# Security/db/mongo_secure.py
import os
import base64
from pymongo import MongoClient
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Key file path
KEY_PATH = "C:/Users/suvin/Capstone/dubai-t3-team-1/Security/Keys/aes256.key"

# Mongo settings - use environment variables in production!
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/")
MONGO_DB = os.getenv("MONGO_DB_NAME", "ctrp_db")

# ----------------- AES UTILS -----------------
def _load_key() -> bytes:
    """Load 32-byte AES key from file."""
    with open(os.path.abspath(KEY_PATH), "rb") as f:
        key = f.read()
    if len(key) != 32:
        raise ValueError("Key must be 32 bytes for AES-256")
    return key

def encrypt_field(plaintext: str) -> dict:
    """Encrypt a string and return {ciphertext, nonce} dict (base64 encoded)."""
    key = _load_key()
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ct = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    return {
        "ciphertext": base64.b64encode(ct).decode("utf-8"),
        "nonce": base64.b64encode(nonce).decode("utf-8"),
    }

def decrypt_field(ciphertext_b64: str, nonce_b64: str) -> str:
    """Decrypt ciphertext with nonce, return plaintext string."""
    key = _load_key()
    aesgcm = AESGCM(key)
    ct = base64.b64decode(ciphertext_b64)
    nonce = base64.b64decode(nonce_b64)
    pt = aesgcm.decrypt(nonce, ct, None)
    return pt.decode("utf-8")

# ----------------- DB UTILS -----------------
def get_db():
    client = MongoClient(MONGO_URI)
    return client[MONGO_DB]

def insert_secure(collection_name: str, user_id: str, sensitive_text: str) -> str:
    """Encrypts sensitive_text and inserts into MongoDB."""
    db = get_db()
    collection = db[collection_name]

    enc = encrypt_field(sensitive_text)
    doc = {
        "user_id": user_id,
        "encrypted_field": enc["ciphertext"],
        "enc_nonce": enc["nonce"],
    }

    result = collection.insert_one(doc)
    return str(result.inserted_id)

def read_secure(collection_name: str, doc_id) -> str:
    """Reads and decrypts sensitive field from MongoDB."""
    db = get_db()
    collection = db[collection_name]

    doc = collection.find_one({"_id": doc_id})
    if not doc:
        return None
    return decrypt_field(doc["encrypted_field"], doc["enc_nonce"])

if __name__ == "__main__":
    from bson import ObjectId

    # Step 1: Insert new encrypted record
    doc_id = insert_secure("sensitive_demo", "user-123", "Employee passport number: P1234567")
    print("Inserted doc ID:", doc_id)

    # Step 2: Fetch raw encrypted document from MongoDB
    db = get_db()
    collection = db["sensitive_demo"]
    raw_doc = collection.find_one({"_id": ObjectId(doc_id)})
    print("\nRaw Encrypted Document from MongoDB:")
    print(raw_doc)

    # Step 3: Decrypt the sensitive field
    decrypted = read_secure("sensitive_demo", ObjectId(doc_id))
    print("\nDecrypted Value:")
    print(decrypted)


