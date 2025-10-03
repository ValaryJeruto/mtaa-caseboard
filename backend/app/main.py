# backend/app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .db import Base, engine
from .routers import issues
import pathlib
import sys

app = FastAPI(title="MtaaPlatform API")

# --- Paths (robust) ---
# main.py → app → backend → MtaaPlatform (project root)
APP_DIR = pathlib.Path(__file__).resolve().parent          # .../backend/app
BACKEND_DIR = APP_DIR.parent                               # .../backend
ROOT_DIR = BACKEND_DIR.parent                              # .../MtaaPlatform
WEB_DIR = ROOT_DIR / "web"
UPLOAD_DIR = ROOT_DIR / "uploads"

print(f"[BOOT] ROOT_DIR   = {ROOT_DIR}", file=sys.stderr)
print(f"[BOOT] WEB_DIR    = {WEB_DIR}", file=sys.stderr)
print(f"[BOOT] UPLOAD_DIR = {UPLOAD_DIR}", file=sys.stderr)

WEB_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

# --- DB init ---
Base.metadata.create_all(bind=engine)

# --- API routes ---
app.include_router(issues.router)

# --- Static mounts ---
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# --- Serve index.html at root ---
@app.get("/")
async def serve_index():
    index_file = WEB_DIR / "index.html"
    if not index_file.exists():
        # Show a helpful message if index.html is missing
        return {"error": f"index.html not found at {index_file}"}
    return FileResponse(index_file)
