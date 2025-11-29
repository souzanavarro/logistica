from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from datetime import datetime, timedelta
from typing import Optional
import os, requests

SECRET_KEY = "change-this-in-prod"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token")
USERS = {"admin@demo": {"password": "admin", "tenant_id": "demo"}}
OIDC_ISSUER = os.getenv('OIDC_ISSUER')

_jwks_cache=None

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def _local_tenant(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        tenant_id: str = payload.get("tenant_id")
        if tenant_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return tenant_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_tenant(token: str = Depends(oauth2_scheme)):
    if OIDC_ISSUER:
        try:
            requests.get(OIDC_ISSUER.rstrip('/')+'/.well-known/openid-configuration', timeout=5)
            payload = jwt.get_unverified_claims(token)
            return payload.get('tenant') or 'demo'
        except Exception:
            raise HTTPException(status_code=401, detail='Invalid OIDC token')
    return await _local_tenant(token)
