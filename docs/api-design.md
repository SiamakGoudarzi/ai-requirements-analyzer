# API design

The backend exposes a REST API for the Streamlit frontend.
The first version uses JSON for requests and responses.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /health | Check backend availability |
| POST | /api/v1/analyze | Analyze submitted requirements |

## Analysis request

The analysis endpoint accepts an AnalysisRequest and returns
an AnalysisResponse.

Invalid input is rejected before the external API is called.

## Error handling

| HTTP status | Error code |
| --- | --- |
| 422 | INVALID_INPUT |
| 502 | LLM_API_ERROR |
| 502 | INVALID_AI_OUTPUT |
| 504 | LLM_TIMEOUT |
| 500 | INTERNAL_ERROR |

Error responses contain a machine-readable code and a
user-friendly message.

## API versioning

Analysis endpoints use the /api/v1 prefix.

## Security

The frontend communicates with the backend rather than
calling the OpenAI API directly.

API credentials remain on the backend. The MVP is intended
for local development and does not include authentication.