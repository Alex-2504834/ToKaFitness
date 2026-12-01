from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from config import folder
from database import createDatabaseAndTables
from routers import pages, accounts, profiles, settings, content, bookings, plans, social, admin, checkout
from services.catalog import seedContent
from middleware.auth import authMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    createDatabaseAndTables()
    seedContent()
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(folder / "static")), name="static")
app.middleware("http")(authMiddleware)

app.include_router(pages.router)
app.include_router(accounts.router)
app.include_router(profiles.router)
app.include_router(settings.router)
app.include_router(content.router)
app.include_router(bookings.router)
app.include_router(plans.router)
app.include_router(social.router)
app.include_router(admin.router)
app.include_router(checkout.router)
