from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Like spring.datasource.url in application.properties
# Reads from environment variable set in docker-compose.yml
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/customer_db"  # local fallback
)

# Like DataSource bean — creates the DB connection pool
engine = create_engine(DATABASE_URL)

# Like a transaction manager — each request gets its own session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class all models will extend — like @Entity requires JPA
Base = declarative_base()


# Dependency — like @Autowired but for DB session per request
# FastAPI calls this automatically for each request, closes session after
def get_db():
    db = SessionLocal()
    try:
        yield db        # gives the session to the route handler
    finally:
        db.close()      # always closes, like try-with-resources in Java
