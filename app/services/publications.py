from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.auth import current_user
from app.database import get_db

router = APIRouter(prefix="/publications", tags=["publications"])


class Publication(BaseModel):
    title: str = Field(min_length=3)
    journal: str = Field(min_length=2)
    year: int = Field(ge=1900, le=2027)


@router.post("", status_code=201)
def create(p: Publication, user=Depends(current_user), db=Depends(get_db)):
    cur = db.execute(
        "INSERT INTO publications(title, journal, year, owner) VALUES(?,?,?,?)",
        (p.title, p.journal, p.year, user["sub"]),
    )
    db.commit()
    return {"id": cur.lastrowid}


@router.get("")
def list_all(user=Depends(current_user), db=Depends(get_db)):
    if user["role"] == "admin":
        rows = db.execute("SELECT * FROM publications")
    else:
        rows = db.execute("SELECT * FROM publications WHERE owner=?", (user["sub"],))
    return [dict(r) for r in rows]