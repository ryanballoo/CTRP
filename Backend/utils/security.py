from argon2 import PasswordHasher, exceptions

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(hashed: str, password: str) -> bool:
    try:
        if password is None:
            return False
        return ph.verify(hashed, password)
    except (exceptions.VerifyMismatchError, exceptions.VerificationError, exceptions.InvalidHash, AttributeError):
        return False
def needs_rehash(hashed: str) -> bool:
    return ph.check_needs_rehash(hashed)
