from argon2 import PasswordHasher, exceptions

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(hashed: str, password: str) -> bool:
    try:
        return ph.verify(hashed, password)
    except exceptions.VerifyMismatchError:
        return False
    except exceptions.ExpiredHashError:
        return False
