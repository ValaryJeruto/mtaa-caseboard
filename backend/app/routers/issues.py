# backend/app/routers/issues.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models
from .. import schemas
from datetime import datetime

router = APIRouter(prefix="/issues", tags=["issues"])

@router.get("/", response_model=list[schemas.IssueOut])
def list_issues(db: Session = Depends(get_db)):
    return db.query(models.Issue).order_by(models.Issue.id.desc()).all()

@router.post("/", response_model=schemas.IssueOut)
def create_issue(payload: schemas.IssueIn, db: Session = Depends(get_db)):
    issue = models.Issue(
        description=payload.description,
        location=payload.location,
        zone=payload.zone,
        category=payload.category,
        urgency=payload.urgency,
        status=payload.status or "open",
        agent=payload.agent,
        created_at=payload.created_at or datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    )
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return issue
