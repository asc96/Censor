from uuid import UUID

from fastapi import HTTPException, UploadFile
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.audio_censor import AudioCensor
from app.database.models import Audio
from app.utils import get_file_path, save_uploaded_file

ac = AudioCensor()

class AudioService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_audio_by_id(self, audio_id: UUID) -> Audio | None:
        return await self.session.get(Audio, audio_id)

    async def add_audio(self, audio_file: UploadFile) -> Audio:
        # Save the uploaded audio file to the UPLOAD_DIR
        filename = audio_file.filename
        if filename is None:
            raise HTTPException(status_code=400, detail="A filename is required.")

        
        # destination_path = save_uploaded_file(audio_file) # refer below Note
        destination_path = await run_in_threadpool(save_uploaded_file, audio_file)

        # output path for the censored audio file
        output_path = get_file_path(f"censored_{filename}")

        audio = Audio(
            filepath=filename,
            censored_filepath=f"censored_{filename}",
        )
        self.session.add(audio)
        await self.session.commit()
        await self.session.refresh(audio) # Refresh the audio object to get the updated state from the database, including any auto-generated fields like the primary key.

#          words = ac.transcribe_audio(destination_path)
# -        ac.censor_audio(
# -            audio_file_path=destination_path,
# -            output_path=output_path,
# -            word_segments=ac.detect_profanity(words),
# -        )

        # Note: used run_in_threadpool() because the audio endpoint is now async, while file saving and WhisperX processing are synchronous. 
        # Calling them directly would occupy the event loop thread and delay other requests.
        # await run_in_threadpool(...) runs that work on a worker thread. 
        # The upload request still waits for its result, but the event loop can serve other requests in the meantime.
        #  Database calls use await directly because AsyncSession already supports async I/O.

        # Run WhisperX and audio export in a worker thread to keep the event loop responsive.
        await run_in_threadpool(_censor_saved_audio, destination_path, output_path)

        return audio


def _censor_saved_audio(destination_path: str, output_path: str) -> None:
    words = ac.transcribe_audio(destination_path)
    ac.censor_audio(
        audio_file_path=destination_path,
        output_path=output_path,
        word_segments=ac.detect_profanity(words),
    )
