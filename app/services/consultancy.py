from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.auth import current_user, require_role
from app.database import get_db
from app.services._common import list_owned_records, update_record_status

router = APIRouter(prefix="/consultancies", tags=["consultancies"])


class Consultancy(BaseModel):
    title: str
    client_name: str
    fee: float = Field(gt=0)


@router.post("", status_code=201)
def create_consultancy(
    consultancy: Consultancy, user=Depends(current_user), db=Depends(get_db)
):
    cursor = db.execute(
        "INSERT INTO consultancies(title,client_name,fee,owner) VALUES(?,?,?,?)",
        (consultancy.title, consultancy.client_name, consultancy.fee, user["sub"]),
    )
    db.commit()
    return {"id": cursor.lastrowid, "status": "ongoing"}


@router.get("")
def list_consultancies(user=Depends(current_user), db=Depends(get_db)):
    return list_owned_records(db, "consultancies", user)


@router.put("/{cid}/complete")
def complete_consultancy(
    cid: int, user=Depends(require_role("admin")), db=Depends(get_db)
):
    return update_record_status(db, "consultancies", cid, "completed")
