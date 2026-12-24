from datetime import UTC, datetime, timedelta

from pydantic import BaseModel, ConfigDict, Field, model_validator


class RoomRead(BaseModel):
    id: int = Field(ge=1)
    name: str = Field(..., min_length=1, max_length=100)
    capacity: int = Field(..., ge=1)
    model_config = ConfigDict(from_attributes=True)


class RoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    capacity: int = Field(..., ge=1)
    model_config = ConfigDict(from_attributes=True)


class BookingCreate(BaseModel):
    room_id: int

    start_time: datetime
    end_time: datetime

    @model_validator(mode="after")
    def check_dates(self) -> "BookingCreate":
        if self.end_time <= self.start_time:
            raise ValueError("Время окончания должно быть позже времени начала")
        if (self.end_time - self.start_time) > timedelta(hours=6):
            raise ValueError("Длительность бронирования не может превышать 6 часов")
        if self.start_time < datetime.now(UTC):
            raise ValueError("Нельзя забронировать переговорную в прошлом")
        return self



class BookingRead(BaseModel):
    id: int
    room_id: int
    user_id: int
    start_time: datetime
    end_time: datetime
    status: str
    model_config = ConfigDict(from_attributes=True)