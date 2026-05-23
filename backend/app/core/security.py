from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str):
    # Bcrypt has a 72-character limit
    if len(password) > 71:
        password = password[:71]
    return pwd_context.hash(password)
