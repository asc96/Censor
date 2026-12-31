from typing import Annotated

from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database.session import get_session
from app.service.audio import AudioService


# Dependency function to provide an instance of AudioService.
# Dependency chain: get_audio_service depends on get_session, which provides a database session to AudioService.
async def get_audio_service(session: Annotated[AsyncSession, Depends(get_session)]) -> AudioService:
    """Dependency function to provide an instance of AudioService."""
    return AudioService(session)

# Annotated type for AudioService dependency injection in FastAPI.
# used as type hint in route functions to indicate that an AudioService instance should be injected by FastAPI's dependency injection system.
# This line is used to annotate the AudioService dependency for FastAPI's dependency injection system.
# It indicates that whenever an AudioService instance is required, FastAPI should use the get_audio_service function to provide it.
AudioServiceDep = Annotated[AudioService, Depends(get_audio_service)]
