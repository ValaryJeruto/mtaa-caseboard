import time, os, uuid
from pathlib import Path
from sqlalchemy.orm import Session
from fastapi import UploadFile
from . import models, schemas

# -------- Issues (unchanged logic) --------
def _classify(desc: str) -> str:
    d = desc.lower()
    if any(k in d for k in ["water","pipe","shortage"]): return "Water"
    if any(k in d for k in ["clinic","health","malaria"]): return "Health"
    if any(k in d for k in ["school","teacher","class"]):  return "Education"
    if any(k in d for k in ["light","electric","power","road","bridge","pothole"]): return "Infrastructure"
    if any(k in d for k in ["crime","theft","fight"]):     return "Safety"
    return "General"

def _urgency(desc: str) -> int:
    d = desc.lower()
    if any(k in d for k in ["fire","cholera","flood"]): return 5
    if any(k in d for k in ["injured","outage","violent","no water","broken pipe"]): return 4
    if any(k in d for k in ["broken","shortage"]): return 3
    return 2

def create_issue(db: Session, data: schemas.IssueCreate) -> models.Issue:
    ts = data.created_at or time.strftime("%Y-%m-%d %H:%M")
    obj = models.Issue(
        description=data.description,
        location=data.location,
        zone=data.zone or "",
        created_at=ts,
        category=_classify(data.description),
        urgency=_urgency(data.description),
        status="routed",
        agent="AutoAssign",
    )
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def list_issues(db: Session, limit: int = 100, offset: int = 0):
    return db.query(models.Issue).order_by(models.Issue.id.desc()).offset(offset).limit(limit).all()

def close_issue(db: Session, issue_id: int, note: str = "Resolved"):
    it = db.query(models.Issue).get(issue_id)
    if not it: return None
    it.status = "closed"
    db.commit(); db.refresh(it)
    return it

# -------- Comments --------
def add_comment(db: Session, issue_id: int, data: schemas.CommentCreate) -> models.Comment:
    ts = data.created_at or time.strftime("%Y-%m-%d %H:%M")
    c = models.Comment(issue_id=issue_id, author=data.author or "anonymous", body=data.body, created_at=ts)
    db.add(c); db.commit(); db.refresh(c)
    return c

def list_comments(db: Session, issue_id: int):
    return db.query(models.Comment).filter(models.Comment.issue_id == issue_id).order_by(models.Comment.id.asc()).all()

# -------- Attachments --------
UPLOAD_DIR = (Path(__file__).resolve().parents[2] / "uploads").resolve()
UPLOAD_DIR.mkdir(exist_ok=True)

def add_attachment(db: Session, issue_id: int, up: UploadFile) -> models.Attachment:
    suffix = Path(up.filename).suffix or ""
    stored = f"{uuid.uuid4().hex}{suffix}"
    dest = UPLOAD_DIR / stored
    content = up.file.read()
    dest.write_bytes(content)
    a = models.Attachment(
        issue_id=issue_id,
        filename=stored,
        original_name=up.filename or "file",
        content_type=up.content_type or "application/octet-stream",
        size=len(content),
        created_at=time.strftime("%Y-%m-%d %H:%M"),
    )
    db.add(a); db.commit(); db.refresh(a)
    return a

def list_attachments(db: Session, issue_id: int):
    return db.query(models.Attachment).filter(models.Attachment.issue_id == issue_id).order_by(models.Attachment.id.asc()).all()
