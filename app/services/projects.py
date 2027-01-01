from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.auth import current_user, require_role
from app.database import get_db

router = APIRouter(prefix="/projects", tags=["projects"])


class Project(BaseModel):
    title: str
    funding_agency: str
    sanctioned_amount: float = Field(gt=0)


@router.post("", status_code=201)
def create(p: Project, user=Depends(current_user), db=Depends(get_db)):
    cur = db.execute(
        "INSERT INTO projects(title,funding_agency,sanctioned_amount,owner) "
        "VALUES(?,?,?,?)",
        (p.title, p.funding_agency, p.sanctioned_amount, user["sub"]),
    )
    db.commit()
    return {"id": cur.lastrowid, "status": "ongoing"}


@router.get("")
def list_all(user=Depends(current_user), db=Depends(get_db)):
    if user["role"] == "admin":
        rows = db.execute("SELECT * FROM projects")
    else:
        rows = db.execute("SELECT * FROM projects WHERE owner=?", (user["sub"],))
    return [dict(r) for r in rows]


@router.put("/{pid}/complete")
def complete(pid: int, user=Depends(require_role("admin")), db=Depends(get_db)):
    cur = db.execute("UPDATE projects SET status='completed' WHERE id=?", (pid,))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Project not found")
    return {"id": pid, "status": "completed"}
