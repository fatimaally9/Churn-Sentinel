import os
import time
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

SECRET_KEY = os.getenv("JWT_SECRET", "super-secret-key")
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

# Simple in-memory rate limiter mock
RATE_LIMIT_STORE = {}

async def get_current_user(request: Request, token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # Rate limiting mock check: 100 req / hour per token
    now = time.time()
    user_records = RATE_LIMIT_STORE.get(username, [])
    # Filter records within last 3600 seconds
    user_records = [t for t in user_records if now - t < 3600]
    
    if len(user_records) >= 100:
        raise HTTPException(status_code=429, detail="Rate limit exceeded (100 req/hour per token).")
        
    user_records.append(now)
    RATE_LIMIT_STORE[username] = user_records

    return username
