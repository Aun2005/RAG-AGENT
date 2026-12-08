
import time

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.logger import logger
from app.api.routes import router


# =====================================
# CREATE FASTAPI APPLICATION
# =====================================

app = FastAPI(
    title="Advanced RAG Agent API",
    version="1.0.0",
    description="Nexus AI - Knowledge Assistant"
)

logger.info("Nexus AI application initialized")


# =====================================
# REQUEST TIMING MIDDLEWARE
# =====================================

@app.middleware("http")
async def log_request_time(request: Request, call_next):

    start_time = time.time()

    try:
        response = await call_next(request)

        process_time = time.time() - start_time

        logger.info(
            "%s %s | Status: %s | Time: %.3f seconds",
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )

        response.headers["X-Process-Time"] = str(
            round(process_time, 3)
        )

        return response

    except Exception:
        process_time = time.time() - start_time

        logger.exception(
            "%s %s | Failed after %.3f seconds",
            request.method,
            request.url.path,
            process_time
        )

        raise


# =====================================
# CORS CONFIGURATION
# =====================================


app.add_middleware(
    CORSMiddleware,
        allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://rag-agent-gold-chi.vercel.app"
    
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization"
    ]
)


# =====================================
# REGISTER API ROUTES
# =====================================

app.include_router(router)


# =====================================
# ROOT ENDPOINT
# =====================================

@app.get("/")
def root():

    logger.info("Root endpoint accessed")

    return {
        "message": "Nexus AI API is running!",
        "application": "Advanced RAG Agent API",
        "version": "1.0.0"
    }


# =====================================
# HEALTH ENDPOINT
# =====================================

@app.get("/health")
def health():

    logger.info("Application health checked")

    return {
        "status": "healthy",
        "application": "Nexus AI"
    }


# =====================================
# APPLICATION STARTUP
# =====================================

@app.on_event("startup")
async def startup_event():

    logger.info("================================")
    logger.info("Nexus AI backend started")
    logger.info("Application is ready")
    logger.info("================================")


# =====================================
# APPLICATION SHUTDOWN
# =====================================

@app.on_event("shutdown")
async def shutdown_event():

    logger.info("================================")
    logger.info("Nexus AI backend shutting down")
    logger.info("================================")
