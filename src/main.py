from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from config import folder
from database import createDatabaseAndTables
from routers import pages, accounts


@asynccontextmanager
async def lifespan(app: FastAPI):
    createDatabaseAndTables()
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(folder / "static")), name="static")

app.include_router(pages.router)
app.include_router(accounts.router)
