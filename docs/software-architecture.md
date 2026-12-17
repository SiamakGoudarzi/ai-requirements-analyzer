# Software architecture

The MVP uses a Streamlit frontend and a FastAPI backend. The backend is split into modules with clear responsibilities, but they run together as one application. This is the initial design, not a description of a deployed system.

The main goals are to keep HTTP handling separate from analysis logic, make components testable, protect credentials, validate model output and keep human approval outside the AI provider.

## Planned technology

| Technology | Use |
| --- | --- |
| Python | Application code |
| FastAPI | Backend HTTP API |
| Streamlit | Web interface and session state |
| OpenAI API / Python SDK | External language model |
| Pydantic | Request, response and output validation |
| python-dotenv | Local environment configuration |
| pytest | Automated tests |
| Docker | Containerized execution |
| Git | Version control |
| GitHub Actions | Continuous integration |

## Layers

| Layer | Responsibility |
| --- | --- |
| Presentation | Accept text, start analysis, show results/errors, support review and keep session approval status. |
| API | Handle HTTP requests and responses, request validation, status codes and error mapping. |
| Application | Coordinate the workflow, business logic, input/output checks and prompt preparation. |
| Integration | Configure and send model requests, handle responses and errors, collect token usage. |
| Data models | Define request and response structures and validate data shared by the relevant layers. |

## Architecture decisions

### ADR-001 — Modular backend

Accepted. The scope is small and the project has one developer. A modular backend avoids the deployment, networking and operational overhead of microservices while making it possible to test responsibilities separately.

The frontend and backend can run independently. Backend modules deploy together, so individual modules cannot be scaled separately. If a later release needs independent services, components can be extracted then.

### ADR-002 — Defer the database

Accepted. Persistent storage is outside the initial scope. Leaving it out reduces complexity and keeps attention on the analysis workflow.

There is no permanent analysis history, and approval lasts only for the current session. SQL Server remains a possible later addition.

### ADR-003 — External LLM

Accepted. Rather than train or host a model, use the OpenAI API behind a dedicated client. This keeps provider-specific calls out of the analysis logic and reduces implementation and infrastructure work.

The trade-off is reliance on an external provider, including service availability, rate limits, usage costs and variable output. Credentials stay on the backend, and the analyst must check generated results.

## System context (C4 level 1)

The business analyst uses the application to submit, review and approve requirements. The application orchestrates validation and analysis, and calls the external OpenAI API to generate draft results. The model provider sits outside the system boundary.

![System context](diagrams/system-context.svg)

## Containers (C4 level 2)

![Container diagram](diagrams/container-diagram.svg)

| Container | Responsibility |
| --- | --- |
| Web application (Streamlit) | User interaction, displaying results and session-level approval. |
| Backend API (FastAPI) | Request validation, analysis orchestration, output validation and provider integration. |

For local development the analyst uses a browser, the frontend talks to the backend over HTTP/JSON, and the backend calls OpenAI over HTTPS/JSON. The frontend never calls OpenAI directly or receives the API key.

C4 containers describe execution boundaries, not necessarily Docker containers. No persistent database is planned for the MVP.

## Backend components (C4 level 3)

![Component diagram](diagrams/component-diagram.svg)

| Component | Responsibility |
| --- | --- |
| API controller | Handle HTTP requests and return analysis results or errors. |
| Analysis service | Coordinate the workflow. |
| Input validator | Check the submitted requirements. |
| Prompt builder | Prepare instructions for the model. |
| OpenAI client | Send requests and handle provider responses. |
| Output validator | Check the returned data structure using Pydantic. |

The analysis service calls the other components. The controller does not contain the main analysis logic, and the OpenAI client isolates provider-specific behavior. All six components run in the same backend application.

## Analysis sequence

![Sequence diagram](diagrams/sequence-diagram.svg)

1. The frontend submits text to the backend.
2. The backend checks the input. If it is invalid, reject it without sending an OpenAI request.
3. Build the prompt, call the provider and validate the returned output.
4. Return valid results as a draft. If the API call or validation fails, show an error and keep the original input.
5. The analyst reviews the results and may revise the input or explicitly approve the draft. A new analysis starts in draft status.

The approval status belongs to the current session, not the language model. Design decisions will be revisited if implementation or test results reveal a problem.
