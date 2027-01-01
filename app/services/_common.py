from typing import Literal

from fastapi import HTTPException

ServiceTable = Literal["proposals", "projects", "consultancies"]

_TABLE_LABELS = {
    "proposals": "Proposal",
    "projects": "Project",
    "consultancies": "Consultancy",
}


def list_owned_records(db, table: ServiceTable, user):
    if table not in _TABLE_LABELS:
        raise ValueError(f"Unsupported service table: {table}")
    if user["role"] == "admin":
        rows = db.execute(f"SELECT * FROM {table}")
    else:
        rows = db.execute(
            f"SELECT * FROM {table} WHERE owner=?", (user["sub"],)
        )
    return [dict(row) for row in rows]


def update_record_status(db, table: ServiceTable, record_id: int, status: str):
    label = _TABLE_LABELS.get(table)
    if label is None:
        raise ValueError(f"Unsupported service table: {table}")

    cursor = db.execute(
        f"UPDATE {table} SET status=? WHERE id=?", (status, record_id)
    )
    if cursor.rowcount == 0:
        raise HTTPException(404, f"{label} not found")
    db.commit()
    return {"id": record_id, "status": status}
