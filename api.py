from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from db import SessionLocal, CrawledPage
from schemas import PageSchema  # Pydantic schema

app = FastAPI(title="Crawler API", version="1.0")


# Dependency: DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", tags=["Home"])
def home():
    return {"message": "Welcome to Crawler API"}


@app.get("/pages", response_model=List[PageSchema], tags=["Pages"])
def get_all_pages(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Number of records to return"),
    db: Session = Depends(get_db),
):
    """Get all crawled pages with pagination"""
    pages = db.query(CrawledPage).offset(skip).limit(limit).all()
    return pages


@app.get("/pages/{page_id}", response_model=PageSchema, tags=["Pages"])
def get_page(page_id: int, db: Session = Depends(get_db)):
    """Get a single crawled page by ID"""
    page = db.query(CrawledPage).filter(CrawledPage.id == page_id).first()
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    return page


@app.get("/search", response_model=List[PageSchema], tags=["Search"])
def search_pages(query: str, db: Session = Depends(get_db)):
    """Search crawled content by keyword"""
    results = db.query(CrawledPage).filter(CrawledPage.content.contains(query)).all()
    return results
