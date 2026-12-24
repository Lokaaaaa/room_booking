import asyncio
from datetime import UTC, datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking

BOOKING_CREATE_URL = "/api/v1/booking/create"
ROOM_CREATE_URL = "/api/v1/rooms/create"


def build_booking_payload(room_id: int, start_time: datetime, end_time: datetime) -> dict:
    return {
        "room_id": room_id,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
    }


@pytest.mark.asyncio
async def test_chaos_same_time_requests(
    async_client: httpx.AsyncClient,
    db_session: AsyncSession,
) -> None:
    start_booking = datetime.now(UTC) + timedelta(days=1)
    end_booking = start_booking + timedelta(hours=1)
    payload = build_booking_payload(1, start_booking, end_booking)

    tasks = [
        asyncio.create_task(async_client.post(BOOKING_CREATE_URL, json=payload))
        for _ in range(5)
    ]
    responses = await asyncio.gather(*tasks)
    status_codes = [r.status_code for r in responses]

    assert status_codes.count(201) == 1
    assert status_codes.count(409) == 4

    # Проверяем реальное состояние БД: должна быть ровно 1 запись
    total_bookings = await db_session.scalar(select(func.count(Booking.id)))
    assert total_bookings == 1


@pytest.mark.asyncio
async def test_status_code_created(
    async_client: httpx.AsyncClient,
    db_session: AsyncSession,
) -> None:
    start = datetime.now(UTC) + timedelta(days=1)
    end = start + timedelta(hours=1)
    payload = build_booking_payload(1, start, end)

    response = await async_client.post(BOOKING_CREATE_URL, json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["room_id"] == 1
    assert data["status"] == "active"

    total_bookings = await db_session.scalar(select(func.count(Booking.id)))
    assert total_bookings == 1


@pytest.mark.asyncio
async def test_status_code_created_borderlines_connected(
    async_client: httpx.AsyncClient,
    db_session: AsyncSession,
) -> None:
    start_1 = datetime.now(UTC) + timedelta(days=1)
    end_1 = start_1 + timedelta(hours=1)
    end_2 = end_1 + timedelta(hours=1)

    res_1 = await async_client.post(BOOKING_CREATE_URL, json=build_booking_payload(1, start_1, end_1))
    # Вторая бронь начинается ровно в момент окончания первой (встык)
    res_2 = await async_client.post(BOOKING_CREATE_URL, json=build_booking_payload(1, end_1, end_2))

    assert res_1.status_code == 201
    assert res_2.status_code == 201

    total_bookings = await db_session.scalar(select(func.count(Booking.id)))
    assert total_bookings == 2


@pytest.mark.asyncio
async def test_status_code_invalid_data(async_client: httpx.AsyncClient) -> None:
    start = datetime.now(UTC) + timedelta(days=1)
    # Ошибка: конец брони раньше начала + превышение лимита 6 часов
    payload_end_before_start = build_booking_payload(1, start, start - timedelta(hours=1))
    payload_too_long = build_booking_payload(1, start, start + timedelta(hours=7))

    res_1 = await async_client.post(BOOKING_CREATE_URL, json=payload_end_before_start)
    res_2 = await async_client.post(BOOKING_CREATE_URL, json=payload_too_long)

    assert res_1.status_code == 422
    assert res_2.status_code == 422


@pytest.mark.asyncio
async def test_status_code_overlap(
    async_client: httpx.AsyncClient,
    db_session: AsyncSession,
) -> None:
    start_1 = datetime.now(UTC) + timedelta(days=1)
    end_1 = start_1 + timedelta(hours=1)

    res_1 = await async_client.post(BOOKING_CREATE_URL, json=build_booking_payload(1, start_1, end_1))
    # Пересечение на 45 минут
    res_2 = await async_client.post(
        BOOKING_CREATE_URL,
        json=build_booking_payload(1, start_1 + timedelta(minutes=15), end_1 + timedelta(minutes=15)),
    )

    assert res_1.status_code == 201
    assert res_2.status_code == 409

    total_bookings = await db_session.scalar(select(func.count(Booking.id)))
    assert total_bookings == 1


@pytest.mark.asyncio
async def test_status_room_does_not_exist(async_client: httpx.AsyncClient) -> None:
    start = datetime.now(UTC) + timedelta(days=1)
    end = start + timedelta(hours=1)

    response = await async_client.post(BOOKING_CREATE_URL, json=build_booking_payload(999, start, end))

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_status_room_with_name_already_exists(async_client: httpx.AsyncClient) -> None:
    name = "IT Lounge Lianbei City"
    capacity = 15

    response = await async_client.post(ROOM_CREATE_URL,
                json={"name": name, "capacity": capacity})

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_status_room_create_new(async_client: httpx.AsyncClient) -> None:
    name = "IT Lounge Moscow City"
    capacity = 35

    response = await async_client.post(ROOM_CREATE_URL,
                json={"name": name, "capacity": capacity})
    assert response.status_code == 201
