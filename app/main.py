from fastapi import FastAPI

from app.models.loan import Loan
from app.models.user import User
from app.models.audit_log import AuditLog

from app.api.loans import router as loans_router
from app.api.auth import router as auth_router

from app.services.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FinSecure Lending API")


@app.get("/")
def root():
    return {
        "message": "FinSecure Lending API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


app.include_router(loans_router)
app.include_router(auth_router)