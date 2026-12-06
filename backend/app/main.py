
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError

from backend.app.database import engine, Base

# Import models so SQLAlchemy registers all their tables
from backend.app import models

from backend.app.routers import workloads, auth


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="GreenScale AI",
    description="Carbon-Aware Dynamic Multi-Cloud Workload Orchestrator",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# DISABLE FRONTEND CACHE
# ============================================================

@app.middleware("http")
async def disable_cache(request: Request, call_next):

    response = await call_next(request)

    response.headers["Cache-Control"] = "no-store"

    return response


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

# PostgreSQL is now used for BOTH authentication and workloads.
# All registered SQLAlchemy models are created in greenscale_db.

try:

    Base.metadata.create_all(bind=engine)

    print("[GreenScale] PostgreSQL database: connected")
    print("[GreenScale] Authentication database: PostgreSQL")
    print("[GreenScale] Workload database: PostgreSQL")

except Exception as error:

    print("[GreenScale] WARNING: PostgreSQL is not reachable.")
    print("[GreenScale] Authentication and workloads require PostgreSQL.")
    print(f"[GreenScale] Reason: {str(error).splitlines()[0]}")


# ============================================================
# DATABASE ERROR HANDLER
# ============================================================

@app.exception_handler(OperationalError)
async def postgres_unavailable(request: Request, exc: OperationalError):

    return JSONResponse(
        status_code=503,
        content={
            "detail": (
                "The PostgreSQL database is not reachable. "
                "Start PostgreSQL and check backend/.env."
            )
        }
    )


# ============================================================
# API ROUTES
# ============================================================

app.include_router(workloads.router)
app.include_router(auth.router)


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "greenscale-backend",
        "project_folder": str(PROJECT_ROOT),
        "users_database": "PostgreSQL",
        "workloads_database": "PostgreSQL"
    }


# ============================================================
# DATABASE TEST
# ============================================================

@app.get("/database-test")
def database_test():

    try:

        with engine.connect():
            return {
                "database": "PostgreSQL",
                "status": "connected",
                "authentication": "PostgreSQL",
                "workloads": "PostgreSQL"
            }

    except Exception:

        return JSONResponse(
            status_code=503,
            content={
                "database": "PostgreSQL",
                "status": "connection failed"
            }
        )


# ============================================================
# FRONTEND PAGES
# ============================================================

@app.get("/", include_in_schema=False)
def frontend_home():

    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/auth", include_in_schema=False)
@app.get("/auth.html", include_in_schema=False)
def frontend_auth():

    return FileResponse(FRONTEND_DIR / "auth.html")


@app.get("/dashboard", include_in_schema=False)
@app.get("/dashboard.html", include_in_schema=False)
def frontend_dashboard():

    return FileResponse(FRONTEND_DIR / "dashboard.html")


# ============================================================
# FRONTEND STATIC FILES
# ============================================================

app.mount(
    "/",
    StaticFiles(
        directory=FRONTEND_DIR,
        html=True
    ),
    name="frontend"
)
