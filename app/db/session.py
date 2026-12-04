from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.shared.sqlite import configure_sqlite_engine
import os
import logging

try:
    from dotenv import load_dotenv
    # Load environment variables
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    load_dotenv(os.path.join(BASE_DIR, ".env"))
except ImportError:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Database connection URL
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")
if not SQLALCHEMY_DATABASE_URL:
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'db.db')}"
elif SQLALCHEMY_DATABASE_URL.startswith("sqlite:///./"):
    # Convert relative sqlite path to absolute
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("./", BASE_DIR + "/")

logger = logging.getLogger("coupon-service")
logger.info(f"Connecting to database: {SQLALCHEMY_DATABASE_URL}")

# Create SQLAlchemy engine & apply WAL/busy_timeout/FK pragmas
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
configure_sqlite_engine(engine)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

# Dependency for database session injection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
