from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, func
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///crawler_data.db"

# Database engine and session
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

# CrawledPage table
class CrawledPage(Base):
    __tablename__ = "crawled_pages"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, nullable=False)
    depth = Column(Integer, default=0)
    file_type = Column(String, default="HTML")
    content = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # ✅ Added

# Initialize database
def init_db():
    Base.metadata.create_all(bind=engine)
