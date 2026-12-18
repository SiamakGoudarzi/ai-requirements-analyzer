from backend.models.request import AnalysisRequest
from backend.models.response import AnalysisResponse
from backend.services.prompt_builder import build_prompt
from backend.integrations.openai_client import request_analysis
from backend.validators.output_validator import validate_output


def analyze(request: AnalysisRequest) -> AnalysisResponse:
    instructions, text = build_prompt(request.text)

    raw_output, usage = request_analysis(instructions, text)

    result = validate_output(raw_output, request.text)

    return AnalysisResponse(
        analysis=result,
        usage=usage
    )