from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from scalar_fastapi import get_scalar_api_reference

from app.api.router import router
from app.database.session import engine, init_db
from app.utils import UPLOAD_DIR


# FastAPI now calls init_db() once per server startup through its lifespan hook, before serving requests. In this case, it initializes the database before the application starts running.
@asynccontextmanager
async def lifespan(app: FastAPI): # lifespan is a context manager that manages the lifespan of the FastAPI application. It is used to perform setup and teardown operations when the application starts and stops. 
    try:
        await init_db()
        print(" Starting up ...")
        yield # yield is used to pause the execution of the lifespan context manager, allowing the FastAPI application to run. After the application is done running, the code after yield will execute, allowing for cleanup or teardown operations if needed.
        print(" Shutting down ...")
    finally:
        await engine.dispose()


app = FastAPI(docs_url=None, lifespan=lifespan)

# Mount the uploads directory to serve static files.
# This allows users to access uploaded files via the /uploads endpoint.
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Include the API router to handle requests to the /censor endpoint.
app.include_router(router)

@app.get("/docs")
def scalar_docs():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Audio Censor API",
    )



def main():
    print("Hello from censor!")


if __name__ == "__main__":
    main()
