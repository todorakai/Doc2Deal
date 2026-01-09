"""Doc2Deal FastAPI Application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import get_settings
from routers import documents_router, deals_router

settings = get_settings()

app = FastAPI(
    title="Doc2Deal API",
    description="Loan document processing and covenant monitoring API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(documents_router)
app.include_router(deals_router)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "name": "Doc2Deal API",
        "version": "1.0.0",
        "status": "healthy"
    }


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "services": {
            "api": "up",
            "database": "configured" if settings.supabase_url else "not_configured",
            "ai": "configured" if settings.cerebras_keys_list else "not_configured"
        }
    }
