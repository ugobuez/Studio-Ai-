# api/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os

from routers import generate, upload, export, lyrics, jobs, health, auth, songs

app = FastAPI(title="Studio AI API", version="2.0.0")

# ─── CORS — allow CRA dev server on port 3000 ───────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",   # CRA dev server
        "http://127.0.0.1:3000",
        "http://localhost:4300",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routes ─────────────────────────────────────────────────────────────────
app.include_router(generate.router, prefix="/api")
app.include_router(upload.router,   prefix="/api")
app.include_router(export.router,   prefix="/api")
app.include_router(lyrics.router,   prefix="/api")
app.include_router(jobs.router,     prefix="/api")
app.include_router(health.router,   prefix="/api")
app.include_router(auth.router,     prefix="/api")
app.include_router(songs.router,   prefix="/api")

# ─── Static Files ─────────────────────────────────────────────────────────────
# Create uploads directory if it doesn't exist
os.makedirs("uploads/audio", exist_ok=True)
os.makedirs("uploads/covers", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=4300, reload=True)
