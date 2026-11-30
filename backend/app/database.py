from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessaoLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass
