from fastapi.responses import JSONResponse

from backend.models.error import ErrorResponse


def error_response(
    status_code: int,
    code: str,
    message: str
) -> JSONResponse:
    error = ErrorResponse(
        code=code,
        message=message
    )

    return JSONResponse(
        status_code=status_code,
        content=error.model_dump(mode="json")
    )