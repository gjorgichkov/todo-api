import os

from dotenv import find_dotenv, load_dotenv
from sqlmodel import Session, create_engine

load_dotenv(find_dotenv())

DATBASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATBASE_URL, echo=True)


def get_session():
    with Session(engine) as session:
        yield session
