from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import logging
from contextlib import asynccontextmanager

from app.api import certificates, accounts, devices, transfers, hub, audit, reporting, auth
from app.core.config import settings
from app.core.database import engine, Base
from app.core.lifespan import lifespan

# Configure logging
log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="EECS Certificate Platform API",
    description="European Energy Certificate System - Guarantee of Origin Platform",
    version="1.0.0",
    lifespan=lifespan
)

# Middleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(certificates.router, prefix="/api/v1/certificates", tags=["Certificates"])
app.include_router(accounts.router, prefix="/api/v1/accounts", tags=["Accounts"])
app.include_router(devices.router, prefix="/api/v1/devices", tags=["Devices"])
app.include_router(transfers.router, prefix="/api/v1/transfers", tags=["Transfers"])
app.include_router(hub.router, prefix="/api/v1/hub", tags=["Hub Integration"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["Compliance"])
app.include_router(reporting.router, prefix="/api/v1/reporting", tags=["Reporting"])

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "message": "EECS Certificate Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    try:
        from sqlalchemy import text
        from app.core.database import SessionLocal
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": str(e)}
        )

@app.get("/readiness", tags=["Health"])
async def readiness():
    """Readiness check endpoint"""
    return {
        "status": "ready",
        "timestamp": str(__import__('datetime').datetime.now())
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
