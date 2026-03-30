from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.routes import router
from backend.app.api.incidents import router as incidents_router
from backend.app.api.checks import router as checks_router

app = FastAPI(title="API Health Monitor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(incidents_router)
app.include_router(checks_router)

@app.get("/")
def root():
    return {"status": "Backend is running"}