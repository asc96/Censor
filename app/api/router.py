from uuid import UUID

from fastapi import HTTPException, UploadFile
from fastapi.routing import APIRouter

from app.api.dependencies import AudioServiceDep
from app.api.schemas import AudioRead

router = APIRouter()


@router.get("/audio/{audio_id}", response_model=AudioRead)
async def read_audio(audio_id: UUID, service: AudioServiceDep):
    audio = await service.get_audio_by_id(audio_id)

    if not audio:
        raise HTTPException(status_code=404, detail="Audio not found.")

    return audio

@router.post("/audio", response_model=AudioRead)
async def submit_audio(audio_file: UploadFile, service: AudioServiceDep): # UploadFile is a class provided by FastAPI to handle file uploads. It represents an uploaded file and provides methods to read its content. # Session Dependency: Session = Depends()
    filename = audio_file.filename
    if filename is None:
        raise HTTPException(status_code=400, detail="A filename is required.")

    audio = await service.add_audio(audio_file)

    return audio
