from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


from contextlib import asynccontextmanager

from app.core.logging.middleware import LoggingMiddleware

from app.api.v1.router import router as v1_router
from app.core.config import settings

import structlog

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Configure logging on startup
    configure_logging(
        log_level="INFO",
        json_logging=True,  # JSON in production
        service_name="my-fastapi-service",
        service_version="1.0.0",
        environment="production",
    )

    logger = structlog.get_logger(__name__)
    logger.info(
        "Application starting",
        service_name="my-fastapi-service",
        version="1.0.0"
    )

    yield

    logger.info("Application shutting down")

app = FastAPI(
    title=settings.project_name,
    openapi_url=f"{settings.api_v1_str}/openapi.json",
    version="1.0.0",
    lifespan=lifespan,
)
# Define the origins that are allowed to make requests to your API
origins = [
    "http://localhost:8080",      # React default port
    "https://yourdomain.com",     # Production domain
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # List of allowed origins
    allow_credentials=True,       # Allow cookies and auth headers
    allow_methods=["*"],          # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],          # Allow all custom HTTP headers
)



# Add logging middleware (add LAST so it wraps all other middleware)
app.add_middleware(
    LoggingMiddleware,
    exclude_paths={"/health"}  # Don't log health checks
)

app.include_router(v1_router, prefix=settings.api_v1_str)

@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
       content={"success": False, "message": "Resource not found"}
    )
