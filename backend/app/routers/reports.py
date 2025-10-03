from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
import io, csv

from ..db import SessionLocal
from .. import models

router = APIRouter(prefix="/reports", tags=["reports"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    by_status   = dict(db.query(models.Issue.status,   func.count(models.Issue.id)).group_by(models.Issue.status).all())
    by_category = dict(db.query(models.Issue.category, func.count(models.Issue.id)).group_by(models.Issue.category).all())
    by_zone     = dict(db.query(models.Issue.zone,     func.count(models.Issue.id)).group_by(models.Issue.zone).all())
    return {"by_status": by_status, "by_category": by_category, "by_zone": by_zone}

@router.get("/issues.csv", response_class=PlainTextResponse)
def issues_csv(db: Session = Depends(get_db)):
    rows = db.query(models.Issue).order_by(models.Issue.id.asc()).all()
    f = io.StringIO()
    w = csv.writer(f)
    w.writerow(["id","created_at","zone","location","category","urgency","status","agent","description"])
    for r in rows:
        w.writerow([r.id, r.created_at, r.zone, r.location, r.category, r.urgency, r.status, r.agent, r.description])
    return PlainTextResponse(f.getvalue(), media_type="text/csv")

@router.get("/top")
def top(n: int = 5, db: Session = Depends(get_db)):
    # simple priority = urgency + category weight
    cat_w = {"Health":3, "Safety":3, "Water":2, "Infrastructure":2, "Education":1}
    rows = db.query(models.Issue).filter(models.Issue.status != "closed").all()
    def score(r): return (r.urgency or 0) + cat_w.get(r.category or "General", 0)
    ranked = sorted(rows, key=score, reverse=True)[:n]
    return [
        {"id": r.id, "priority": score(r), "created_at": r.created_at, "zone": r.zone,
         "location": r.location, "category": r.category, "urgency": r.urgency,
         "status": r.status, "agent": r.agent, "description": r.description}
        for r in ranked
    ]
