from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=True)

async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_session() -> AsyncIterator[AsyncSession]:
    """Yield a database session for the request."""
    # async with AsyncSession(engine, expire_on_commit=False) as session:
    #     yield session
    async with async_session() as session:
        yield session


async def init_db() -> None:
    from app.database.models import Audio

    async with engine.begin() as connection:
        await connection.run_sync(Audio.metadata.create_all) # as SQLModel.metadata.create_all run synchronously we started a connection and ran it run_sync

    '''
     instead of from app.database.models import Audio 
     we import from app.database.models import models

     then 
     async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)
    '''









#-------------- Synchronous Code -----------------------#
# from sqlalchemy import URL, create_engine
# from sqlmodel import Session, SQLModel

# from app.config import settings

# DATABASE_USER = "postgres"
# DATABASE_PASSWORD = "Welcome@1" 
# DATABASE_NAME = "censor"
# DATABASE_PORT = 5432

# # DATABASE_URL is a string that contains the connection URL for the PostgreSQL database.
# # Note: Psycopg 3 is a Python driver for PostgreSQL. In your app, SQLAlchemy calls Psycopg to connect to PostgreSQL, send SQL queries, and read the results.
# # The package is named psycopg. In a SQLAlchemy URL, postgresql+psycopg:// selects Psycopg 3, while postgresql+psycopg2:// selects the older Psycopg 2 driver. Both connect to the same PostgreSQL server.
# # With your installed SQLAlchemy 2.1.10, postgresql:// is enough. It defaults to Psycopg 3. Use "postgresql" in URL.create(), or "postgresql+psycopg" to select Psycopg 3 explicitly 
# DATABASE_URL = URL.create( 
#     "postgresql", # The database dialect and driver to use. In this case, it's PostgreSQL with the psycopg driver.
#     username=DATABASE_USER,
#     password=DATABASE_PASSWORD,
#     host="localhost",
#     port=DATABASE_PORT,
#     database=DATABASE_NAME,
# )


############ Running DB Synchronously ####################
# create_engine is used to create a new SQLAlchemy engine instance, which is the starting point for any SQLAlchemy application. 
# It represents the core interface to the database and provides a source of connectivity and configuration for the database.
# engine = create_engine(
#     settings.DATABASE_URL,
#     echo=True  # Enable logging of SQL statements for debugging purposes}
# )

# Create a new SQLAlchemy session to interact with the database.
# expire_on_commit=False prevents the session from expiring objects after a commit, allowing them to be accessed after the transaction is committed.
# withContextManager is used to handle the session's lifecycle, ensuring opening and closing the session properly, even if an error occurs during the database operations.
# def get_session():
#     """Create a new SQLAlchemy session for interacting with the database."""
#     with Session(bind=engine, expire_on_commit=False) as session:
#         yield session
#         session.close()  # Ensure the session is closed after use to free up resources.

# def init_db():
#      #importing models here to avoid circular import issues and to ensure that the models are registered with SQLAlchemy before creating the tables.
#      from app.database import models # known as a local or lazy import , Loaded only when init_db() is called, preventing circular import issues and reducing initial load time. 

#       # Create all tables defined in the models if they don't exist already.
#      SQLModel.metadata.create_all(engine)  # checkfirst=True ensures that the tables are only created if they don't already exist in the database.