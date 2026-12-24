from fastapi import APIRouter

from app.api.v1.booking import booking
from app.api.v1.rooms import rooms

api_router = APIRouter()

api_router.include_router(booking)
api_router.include_router(rooms)