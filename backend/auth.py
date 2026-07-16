from passlib.context import CryptoContext

pwd_context = CryptoContext(schemes=["bcrypt"], deprecated="auto")

def hash_pasword(password):
    return pwd_context.hash(password)

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)