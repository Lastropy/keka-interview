import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import router
from app.config import settings
from app.errors import AppError
from app.logging_setup import setup_logging

setup_logging(settings.log_level)
log = logging.getLogger("app")

app = FastAPI(title="keka-service")
app.include_router(router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = request.headers.get("X-Request-Id", str(uuid.uuid4()))
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    log.info("rid=%s %s %s -> %s in %.1fms",
             request_id, request.method, request.url.path, response.status_code, ms)
    response.headers["X-Request-Id"] = request_id
    return response


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code,
                        content={"error": exc.code, "message": exc.message})


@app.get("/health")
def health():
    return {"status": "ok"}
