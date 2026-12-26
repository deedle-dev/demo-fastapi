import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine(os.environ["DATABASE_URL"])
Session = sessionmaker(bind=engine)
Base = declarative_base()


def get_session():
    session = Session()
    try:
        yield session
    finally:
        session.close()


def get_quick_session():

    # A session for the request.
    session = Session()
    return session


def get_saving_session():
    # Saves what the request wrote once it is done.
    session = Session()
    try:
        yield session
        session.commit()
    finally:
        session.close()


# The same database, for routes that await it.
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine  # noqa: E402

async_engine = create_async_engine(os.environ["ASYNC_DATABASE_URL"])
AsyncSessionMaker = async_sessionmaker(async_engine)


async def get_async_session():
    async with AsyncSessionMaker() as session:
        yield session
