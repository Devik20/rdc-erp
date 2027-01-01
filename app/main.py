from fastapi import FastAPI
from app import auth
from app.database import init_db
from app.services import consultancy, proposals, projects
from app.services import publications

init_db()
app = FastAPI(title="RDC ERP")
app.include_router(auth.router)
app.include_router(proposals.router)
app.include_router(projects.router)
app.include_router(consultancy.router)
app.include_router(publications.router)