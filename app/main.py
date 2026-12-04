import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy import text
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from app.db.session import engine, Base
from app.db.seeding import seed_data
from app.api import health, auth, apps, coupons, validate, claim, dashboard, settings as settings_api
from app.shared.middleware import apply_standard_middleware, create_health_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("coupon-service")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database schemas...")
    Base.metadata.create_all(bind=engine)
    seed_data()
    yield

app = FastAPI(
    title="Centralized Coupon Service",
    version="1.0.0",
    lifespan=lifespan
)

apply_standard_middleware(app, rate_limit_rpm=400)


def _db_ready() -> bool:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True


app.include_router(create_health_router("portal-coupon", _db_ready))

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation Error on {request.url}: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"error": "Unprocessable Entity", "detail": exc.errors(), "code": 422}
    )

# Include routers
API_V1_STR = "/api/v1"
app.include_router(health.router, prefix=f"{API_V1_STR}", tags=["Health"])
app.include_router(auth.router, prefix=f"{API_V1_STR}/auth", tags=["Authentication"])
app.include_router(apps.router, prefix=f"{API_V1_STR}/apps", tags=["Applications Admin"])
app.include_router(coupons.router, prefix=f"{API_V1_STR}/coupons", tags=["Coupons Admin"])
app.include_router(validate.router, prefix=f"{API_V1_STR}/coupons", tags=["Client Validation"])
app.include_router(claim.router, prefix=f"{API_V1_STR}/coupons", tags=["Client Claiming"])
app.include_router(dashboard.router, prefix=f"{API_V1_STR}/dashboard", tags=["Dashboard"])
app.include_router(settings_api.router, prefix=f"{API_V1_STR}/settings", tags=["Settings"])

@app.get("/")
def root():
    return {"message": "Welcome to Centralized Coupon Service API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=5007, reload=True)
