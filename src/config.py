from pathlib import Path
import os
from dotenv import load_dotenv

folder = Path(__file__).resolve().parent
load_dotenv(folder / ".env")

SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
SECURE_COOKIES = False
DEFAULT_THEME = "olive"
validThemes = ["olive", "dark", "navy", "oxblood", "concrete"]

sqliteFileName = str(folder / "database.db")
sqliteUrl = f"sqlite:///{sqliteFileName}"



