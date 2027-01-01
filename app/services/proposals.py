from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.auth import current_user, require_role
from app.database import get_db

router = APIRouter(prefix="/proposals", tags=["proposals"])

class Proposal(BaseModel):
    title: str = Field(min_length=3)
    amount: float = Field(gt=0)

@router.post("", status_code=201)
def create(p: Proposal, user=Depends(current_user), db=Depends(get_db)):
    cur = db.execute("INSERT INTO proposals(title,amount,owner) VALUES(?,?,?)",
                     (p.title, p.amount, user["sub"]))
    db.commit()
    return {"id": cur.lastrowid, "status": "pending"}

@router.get("")
def list_all(user=Depends(current_user), db=Depends(get_db)):
    if user["role"] == "admin":
        rows = db.execute("SELECT * FROM proposals")
    else:
        rows = db.execute("SELECT * FROM proposals WHERE owner=?", (user["sub"],))
    return [dict(r) for r in rows]

@router.put("/{pid}/approve")
def approve(pid: int, user=Depends(require_role("admin")), db=Depends(get_db)):
    cur = db.execute("UPDATE proposals SET status='approved' WHERE id=?", (pid,))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Proposal not found")
    return {"id": pid, "status": "approved"}