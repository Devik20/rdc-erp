from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.auth import current_user, require_role
from app.database import get_db

router = APIRouter(prefix="/consultancies", tags=["consultancies"])


class Consultancy(BaseModel):
    title: str
    client_name: str
    fee: float = Field(gt=0)


@router.post("", status_code=201)
def create(c: Consultancy, user=Depends(current_user), db=Depends(get_db)):
    cur = db.execute(
        "INSERT INTO consultancies(title,client_name,fee,owner) VALUES(?,?,?,?)",
        (c.title, c.client_name, c.fee, user["sub"]),
    )
    db.commit()
    return {"id": cur.lastrowid, "status": "ongoing"}


@router.get("")
def list_all(user=Depends(current_user), db=Depends(get_db)):
    if user["role"] == "admin":
        rows = db.execute("SELECT * FROM consultancies")
    else:
        rows = db.execute(
            "SELECT * FROM consultancies WHERE owner=?", (user["sub"],)
        )
    return [dict(r) for r in rows]


@router.put("/{cid}/complete")
def complete(cid: int, user=Depends(require_role("admin")), db=Depends(get_db)):
    cur = db.execute(
        "UPDATE consultancies SET status='completed' WHERE id=?", (cid,)
    )
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Consultancy not found")
    return {"id": cid, "status": "completed"}
