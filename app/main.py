from fastapi import FastAPI

from app.api.loans import router as loans_router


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