from argon2 import PasswordHasher

ph = PasswordHasher()
password = "Test123!"
hash = ph.hash(password)
print("Hash:", hash)
print("Verification:", ph.verify(hash, password))
