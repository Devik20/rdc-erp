import hashlib, hmac, os, secrets
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from app.database import get_db

SECRET = os.environ.get("RDC_SECRET") or secrets.token_hex(32)
router = APIRouter(prefix="/auth", tags=["auth"])
bearer = HTTPBearer()

class Credentials(BaseModel):
    username: str = Field(min_length=3)
    password: str = Field(min_length=8)

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000).hex()

@router.post("/register", status_code=201)
def register(c: Credentials, db=Depends(get_db)):
    if db.execute("SELECT 1 FROM users WHERE username=?", (c.username,)).fetchone():
        raise HTTPException(409, "User already exists")
    salt = secrets.token_hex(16)
    db.execute("INSERT INTO users VALUES(?,?,?,?)",
               (c.username, salt, hash_password(c.password, salt), "faculty"))
    db.commit()
    return {"username": c.username, "role": "faculty"}

@router.post("/login")
def login(c: Credentials, db=Depends(get_db)):
    u = db.execute("SELECT * FROM users WHERE username=?", (c.username,)).fetchone()
    if not u or not hmac.compare_digest(u["password"], hash_password(c.password, u["salt"])):
        raise HTTPException(401, "Invalid username or password")
    exp = datetime.now(timezone.utc) + timedelta(hours=1)
    token = jwt.encode({"sub": u["username"], "role": u["role"], "exp": exp}, SECRET, algorithm="HS256")
    return {"access_token": token}

def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer)):
    try:
        return jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")

def require_role(role):
    def check(user=Depends(current_user)):
        if user["role"] != role:
            raise HTTPException(403, "Not allowed")
        return user
    return check