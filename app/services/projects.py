from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.auth import current_user, require_role
from app.database import get_db
from app.services._common import list_owned_records, update_record_status

router = APIRouter(prefix="/projects", tags=["projects"])


class Project(BaseModel):
    title: str
    funding_agency: str
    sanctioned_amount: float = Field(gt=0)


@router.post("", status_code=201)
def create_project(
    project: Project, user=Depends(current_user), db=Depends(get_db)
):
    cursor = db.execute(
        "INSERT INTO projects(title,funding_agency,sanctioned_amount,owner) "
        "VALUES(?,?,?,?)",
        (
            project.title,
            project.funding_agency,
            project.sanctioned_amount,
            user["sub"],
        ),
    )
    db.commit()
    return {"id": cursor.lastrowid, "status": "ongoing"}


@router.get("")
def list_projects(user=Depends(current_user), db=Depends(get_db)):
    return list_owned_records(db, "projects", user)


@router.put("/{pid}/complete")
def complete_project(
    pid: int, user=Depends(require_role("admin")), db=Depends(get_db)
):
    return update_record_status(db, "projects", pid, "completed")
