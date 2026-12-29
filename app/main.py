from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, UploadFile
from fastapi.staticfiles import StaticFiles
from scalar_fastapi import get_scalar_api_reference
from sqlmodel import Session

from app.audio_censor import AudioCensor
from app.database.models import Audio
from app.database.session import engine, get_session, init_db

UPLOAD_DIR = "./uploads"


# FastAPI now calls init_db() once per server startup through its lifespan hook, before serving requests. In this case, it initializes the database before the application starts running.
@asynccontextmanager
async def lifespan(app: FastAPI): # lifespan is a context manager that manages the lifespan of the FastAPI application. It is used to perform setup and teardown operations when the application starts and stops. 
    init_db()
    print(" Starting up ...")
    yield # yield is used to pause the execution of the lifespan context manager, allowing the FastAPI application to run. After the application is done running, the code after yield will execute, allowing for cleanup or teardown operations if needed.
    print(" Shutting down ...")

app = FastAPI(docs_url=None, lifespan=lifespan)

# Mount the uploads directory to serve static files. 
# This allows users to access uploaded files via the /uploads endpoint.
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# ac is an instance of the AudioCensor class, which is responsible for 
# handling audio processing tasks such as transcribing audio, 
# detecting profanity, and censoring audio files.
ac = AudioCensor()

# save_uploaded_file method saves the uploaded audio file to the specified destination path.
#  It opens the destination file in binary write mode and writes the content of the uploaded file to it.
def save_uploaded_file(upload_file: UploadFile, destination_path: str) -> None:
    with open(destination_path, "wb") as buffer:
        buffer.write(upload_file.file.read())


@app.post("/censor")
def censor_audio(audio_file: UploadFile, session: Session = Depends(get_session)): # UploadFile is a class provided by FastAPI to handle file uploads. It represents an uploaded file and provides methods to read its content. # Session Dependency: Session = Depends() # noqa: B008
    # Save the uploaded audio file to the UPLOAD_DIR
    destination_path = f"{UPLOAD_DIR}/{audio_file.filename}"
    output_path = f"{UPLOAD_DIR}/censored_{audio_file.filename}"

    audio = Audio(
        filepath=destination_path,
        censored_filepath=output_path,
    )
    session.add(audio)
    session.commit() 
    session.refresh(audio)  # Refresh the audio object to get the updated state from the database, including any auto-generated fields like the primary key.    

     # output path for the censored audio file
    save_uploaded_file(audio_file, destination_path)

    words = ac.transcribe_audio(destination_path)
    ac.censor_audio(
        audio_file_path=destination_path,
        output_path=output_path,
        word_segments=ac.detect_profanity(words),
    )

    return {
        "message": "Audio censored successfully.",
        "id": audio.id,
        "censored_audio_url": f"/uploads/censored_{audio_file.filename}",
    }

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
