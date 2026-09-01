from jose import jwt, JWTError
from datetime import datetime, timedelta

SECRET_KEY = "apna-koi-bhi-random-secret-string-yaha-daal-123456"
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24 * 7

def create_access_token(user_id: int, email: str):
    expire = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    payload = {"user_id": user_id, "email": email, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None