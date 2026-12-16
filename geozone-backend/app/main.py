from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from typing import AsyncIterator

from contextlib import asynccontextmanager

from app.core.logging import (
    LoggingMiddleware,
    configure_logging
)

from app.api.v1.router import router as v1_router
from app.core.config import settings

import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.core.logging.config import configure_logging
from app.core.logging.middleware import LoggingMiddleware

# configure_logging(
#     log_level=settings.log_level,
#     json_logging=settings.environment != "local",
#     service_name="geozone-api",
#     service_version=settings.version,
#     environment=settings.environment,
# )
# logger = structlog.get_logger(__name__)


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     logger.info("app_starting")
#     yield
#     logger.info("app_shutdown")


app = FastAPI(
    title=settings.project_name,
    openapi_url=f"{settings.api_v1_str}/openapi.json",
    version="1.0.0",
)
# Define the origins that are allowed to make requests to your API
origins = [
    "http://localhost:8080",      # React default port
    "https://yourdomain.com",     # Production domain
    "https://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # List of allowed origins
    allow_credentials=True,       # Allow cookies and auth headers
    allow_methods=["*"],          # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["Access-Control-Allow-Headers", "Content-Type", "Authorization", "Access-Control-Allow-Origin","Set-Cookie"],         # Allow all custom HTTP headers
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
