from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import equipment, chat, search

app = FastAPI(title="PromBilimDala API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(equipment.router, prefix="/api/equipment", tags=["equipment"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(search.router, prefix="/api/search", tags=["search"])


@app.get("/")
def root():
    return {"status": "ok", "app": "PromBilimDala"}
