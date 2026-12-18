from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.api.routes import router
from backend.api.errors import error_response


app = FastAPI(
    title="AI Requirements Analyzer",
    version="0.1.0"
)

app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    return error_response(
        422,
        "INVALID_INPUT",
        "Requirements text must contain between 1 and 5000 "
        "characters and must not be blank. "
        "Only the text field is allowed."
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}