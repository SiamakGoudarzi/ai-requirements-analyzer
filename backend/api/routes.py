import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.errors import error_response
from backend.models.request import AnalysisRequest
from backend.models.response import AnalysisResponse
from backend.models.error import ErrorResponse
from backend.services.analysis_service import analyze
from backend.integrations.openai_client import (
    LLMAPIError,
    LLMTimeoutError,
    LLMOutputError
)
from backend.validators.output_validator import InvalidAIOutputError


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Analysis"]
)


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    responses={
        422: {
            "model": ErrorResponse,
            "description": "Invalid input"
        },
        500: {
            "model": ErrorResponse,
            "description": "Internal server error"
        },
        502: {
            "model": ErrorResponse,
            "description": "AI service or output error"
        },
        504: {
            "model": ErrorResponse,
            "description": "AI service timeout"
        }
    }
)
def analyze_requirements(
    request: AnalysisRequest
) -> AnalysisResponse | JSONResponse:

    try:
        return analyze(request)

    except LLMTimeoutError:
        return error_response(
            504,
            "LLM_TIMEOUT",
            "The AI analysis request timed out."
        )

    except LLMAPIError:
        return error_response(
            502,
            "LLM_API_ERROR",
            "The AI service could not process the request."
        )

    except (LLMOutputError, InvalidAIOutputError):
        return error_response(
            502,
            "INVALID_AI_OUTPUT",
            "The AI returned an invalid or incomplete result."
        )

    except Exception as error:
        logger.error(
            "Analysis failed: %s",
            type(error).__name__
        )

        return error_response(
            500,
            "INTERNAL_ERROR",
            "An unexpected error occurred."
        )