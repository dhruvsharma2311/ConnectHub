
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME
)

# Engine: Manages connectivity to the database and maintains a connection pool.
# create_engine() -- Creates the SQLAlchemy engine.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

# Session: Provides a workspace for interacting with the database.
# It tracks changes and manages transactions.
# SessionLocal() -- Creates an individual session.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# Base: Provides the foundation for defining SQLAlchemy ORM models.
class Base(DeclarativeBase):
    pass

# Provides a session to an API request and closes it afterwards
def get_db():
    # SessionLocal() -- Creates an individual session.
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
