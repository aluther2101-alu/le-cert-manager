from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import certificates
from .core.scheduler import start_scheduler
from .core.database import engine
from .models.certificate import Base as CertBase
from .models.account import Base as AccountBase
import logging
import os

# Configure Logging to both Console and File
log_file = "/app/logs/certmanager.log"
os.makedirs(os.path.dirname(log_file), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("certmanager")

app = FastAPI(
    title="Let's Encrypt CertManager API",
    description="API for managing Let's Encrypt certificates via ACME protocol",
    version="0.1.0"
)

# CORS configuration for Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, this will be restricted to the frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(certificates.router)

@app.on_event("startup")
async def startup_event():
    # Create database tables if they don't exist
    CertBase.metadata.create_all(bind=engine)
    AccountBase.metadata.create_all(bind=engine)
    start_scheduler()
    logger.info("System started. Logging active at " + log_file)

@app.get("/health", tags=["System"])
async def health_check():
    """
    Basic health check endpoint to verify the API is running.
    """
    return {"status": "healthy", "version": "0.1.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
