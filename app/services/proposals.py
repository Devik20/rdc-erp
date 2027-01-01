from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.auth import current_user, require_role
from app.database import get_db
from app.services._common import list_owned_records, update_record_status

router = APIRouter(prefix="/proposals", tags=["proposals"])


class Proposal(BaseModel):
    title: str = Field(min_length=3)
    amount: float = Field(gt=0)


@router.post("", status_code=201)
def create_proposal(
    proposal: Proposal, user=Depends(current_user), db=Depends(get_db)
):
    cursor = db.execute(
        "INSERT INTO proposals(title,amount,owner) VALUES(?,?,?)",
        (proposal.title, proposal.amount, user["sub"]),
    )
    db.commit()
    return {"id": cursor.lastrowid, "status": "pending"}


@router.get("")
def list_proposals(user=Depends(current_user), db=Depends(get_db)):
    return list_owned_records(db, "proposals", user)


@router.put("/{pid}/approve")
def approve_proposal(
    pid: int, user=Depends(require_role("admin")), db=Depends(get_db)
):
    return update_record_status(db, "proposals", pid, "approved")