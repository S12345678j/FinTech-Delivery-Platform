from fastapi import FastAPI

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