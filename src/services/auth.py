import jwt
from datetime import datetime, timedelta, timezone
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

passwordHasher = PasswordHash.recommended()


def createAccessToken(userId: int):
    expiry = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(userId), "exp": expiry}

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decodeAccessToken(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]})
        return int(payload["sub"])

    except (InvalidTokenError, ValueError):
        return None

def hashPassword(password: str):
    return passwordHasher.hash(password)

def verifyPassword(plainPassword, hashedPassword):
    return passwordHasher.verify(plainPassword, hashedPassword)
