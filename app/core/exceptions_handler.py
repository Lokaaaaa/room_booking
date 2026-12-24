import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = structlog.get_logger()


class AppError(Exception):
    pass

class RoomNotFoundError(AppError):
    pass

class RoomAlreadyBookedError(AppError):
    pass

class RoomAlreadyExistsError(AppError):
    pass

def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RoomNotFoundError)
    async def room_not_found_handler(request: Request, exc: RoomNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": "Комната не найдена"})

    @app.exception_handler(RoomAlreadyBookedError)
    async def room_already_booked_handler(request: Request, exc: RoomAlreadyBookedError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": "Комната на это время уже занята"})

    @app.exception_handler(RoomAlreadyExistsError)
    async def room_already_exists_handler(request: Request, exc: RoomAlreadyExistsError) -> JSONResponse:
        logger.warning("booking_conflict", path=request.url.path)
        return JSONResponse(status_code=409, content={"detail": "Комната с таким именем уже существует"})

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_server_error", path=request.url.path, method=request.method)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

