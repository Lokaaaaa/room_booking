from typing import Annotated

import fastapi
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_201_CREATED

from app.core.database import get_db
from app.models.rooms import Room
from app.schemas.booking import RoomCreate, RoomRead
from app.services.booking import create_room

rooms = fastapi.APIRouter(prefix="/rooms")


@rooms.post("/create", response_model=RoomRead, status_code=HTTP_201_CREATED)
async def create_room_endpoint(room: RoomCreate, db: Annotated[AsyncSession, Depends(get_db)]) -> Room:
    return await create_room(room=room, db=db)