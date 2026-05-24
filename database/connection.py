from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Define the local SQLite file
DATABASE_URL = "sqlite:///tasks.db"

# Create the engine (echo=False keeps our terminal output clean)
engine = create_engine(DATABASE_URL, echo=False)

# Create a factory for database sessions
SessionLocal = sessionmaker(bind=engine)

# The base class for our ORM models
Base = declarative_base()

def get_session():
    """Utility function to grab a new database session."""
    return SessionLocal()