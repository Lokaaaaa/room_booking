# приём HTTP-запросов, внедрение сессии БД через Depends(get_db)
# (паттерн Unit of Work) и преобразование доменных исключений
# в HTTP-статусы (404 Not Found, 409 Conflict).
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_201_CREATED

from app.core.database import get_db
from app.schemas.booking import BookingCreate, BookingRead
from app.services.booking import booking_create

booking = APIRouter(prefix="/booking")


@booking.post("/create", response_model=BookingRead, status_code=HTTP_201_CREATED)

async def booking_create_endpoint(booking_data: BookingCreate,db: Annotated[AsyncSession, Depends(get_db)]):
    return await booking_create(user_id=1, new_booking=booking_data, db=db)