import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
DATABASE_URL = os.getenv("DATABASE_URL")

if SECRET_KEY is None:
    raise RuntimeError("SECRET_KEY not set in environment")

if DATABASE_URL is None:
    raise RuntimeError("DATABASE_URL not set in environment")