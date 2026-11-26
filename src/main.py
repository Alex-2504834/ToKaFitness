from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from config import folder
from database import createDatabaseAndTables
from routers import pages, accounts, profiles, settings
from middleware.auth import authMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    createDatabaseAndTables()
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(folder / "static")), name="static")
app.middleware("http")(authMiddleware)

app.include_router(pages.router)
app.include_router(accounts.router)
app.include_router(profiles.router)
app.include_router(settings.router)