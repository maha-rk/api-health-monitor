from fastapi import FastAPI

from backend.app.api.routes import router

app = FastAPI(title="API Health Monitor")

@app.get("/")
def root():
    return {"status": "Backend is running"}

app.include_router(router)