from openai import OpenAI, APIError, APITimeoutError

from backend.config import get_settings
from backend.models.analysis_result import AnalysisResult
from backend.models.response import TokenUsage


class LLMAPIError(Exception):
    pass


class LLMTimeoutError(Exception):
    pass


class LLMOutputError(Exception):
    pass


def request_analysis(
    instructions: str,
    text: str
) -> tuple[str, TokenUsage | None]:

    settings = get_settings()

    try:
        with OpenAI(
            api_key=settings.api_key,
            timeout=settings.timeout_seconds,
            max_retries=0
        ) as client:

            response = client.responses.create(
                model=settings.model,
                instructions=instructions,
                input=text,
                reasoning={"effort": "low"},
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "analysis_result",
                        "schema": AnalysisResult.model_json_schema(),
                        "strict": True
                    }
                },
                max_output_tokens=settings.max_output_tokens,
                store=False
            )

    except APITimeoutError:
        raise LLMTimeoutError(
            "The AI analysis request timed out."
        ) from None

    except APIError:
        raise LLMAPIError(
            "The AI service could not process the request."
        ) from None

    if response.status == "failed":
        raise LLMAPIError("The AI analysis failed.")

    if response.status != "completed":
        raise LLMOutputError("The AI response is incomplete.")

    if not response.output_text.strip():
        raise LLMOutputError("The AI returned no analysis result.")

    usage = None

    if response.usage is not None:
        usage = TokenUsage(
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens
        )

    return response.output_text, usage