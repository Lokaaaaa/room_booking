# управление транзакцией√, блокировка строки комнаты√,
# проверка пересечения временных интервалов и создание брони√.
import structlog
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions_handler import (
    RoomAlreadyBookedError,
    RoomAlreadyExistsError,
    RoomNotFoundError,
)
from app.models.booking import Booking, BookingStatus
from app.models.rooms import Room
from app.schemas.booking import BookingCreate, RoomCreate

logger = structlog.get_logger()


#   example               1       24.12.2026_17:30  -  24.12.2026_19:30
async def booking_create(user_id: int, new_booking: BookingCreate, db: AsyncSession) -> Booking:
    """Room booking without overlap"""
    get_room = select(Room).where(Room.id == new_booking.room_id).with_for_update()
    room_found = (await db.execute(get_room)).scalar_one_or_none()

    if room_found is None:
        raise RoomNotFoundError

    # overlap check left and right sides of existing booking bids
    booking_overlap_check = select(Booking).where(
        Booking.room_id == new_booking.room_id,
        Booking.status == BookingStatus.ACTIVE,
        Booking.start_time < new_booking.end_time,
        Booking.end_time > new_booking.start_time
    ).limit(1)

    booking_time_overlap = (await db.execute(booking_overlap_check)).scalar_one_or_none()

    if booking_time_overlap:
        raise RoomAlreadyBookedError

    new_booking_row = Booking(room_id=new_booking.room_id, user_id=user_id,
                              start_time=new_booking.start_time,
                              end_time=new_booking.end_time
                              )
    db.add(new_booking_row)

    await db.flush()
    logger.info("booking_created", booking_id=new_booking_row.id, room_id=new_booking_row.room_id, user_id=user_id)

    return new_booking_row


async def create_room(room: RoomCreate, db: AsyncSession) -> Room:
    try:
        new_room = Room(name=room.name, capacity=room.capacity)
        db.add(new_room)

        await db.flush()
        logger.info("room_created", id=new_room.id, name=room.name, capacity=room.capacity)
        return new_room
    except IntegrityError as exc:
        raise RoomAlreadyExistsError from exc
