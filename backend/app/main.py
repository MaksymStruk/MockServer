"""FastAPI application main module.

This module creates and configures the FastAPI application with
async database initialization, middleware setup, and route registration.
"""

from fastapi import FastAPI

from backend.app.routers.v1 import aws, server
from backend.app.core.config import settings
from backend.app.core.ascii_art import ASCII_ART
from backend.app.core.middleware import setup_middlewares


app = FastAPI(
    title=settings['PROJECT_NAME'],
    description=settings['DESCRIPTION'],
    version=settings['VERSION'],
)

# Enable CORS and other middleware
setup_middlewares(app)

# --- Route registration ---
app.include_router(server.router)
app.include_router(aws.router, prefix="/api/v1")
