from fastapi import FastAPI
from app import auth
from app.database import init_db
from app.services import proposals

init_db()
app = FastAPI(title="RDC ERP")
app.include_router(auth.router)
app.include_router(proposals.router)