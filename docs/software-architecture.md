
# Software Architecture

## 1. Introduction

This document describes the planned software architecture
of the AI Requirements Analyzer MVP.

The architecture is derived from the business requirements,
functional requirements, and non-functional requirements.

## 2. Architecture Goals

- Separation of concerns
- Maintainability
- Testability
- Modularity
- Secure API integration
- Structured data validation
- Human oversight
- Future extensibility

## 3. Architecture Style

The application follows a layered architecture
with a modular backend and a separate frontend.

The backend is organized into modules with clearly
defined responsibilities.

These modules are deployed together as a single backend
application rather than as independent microservices.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application programming language |
| FastAPI | REST API and backend |
| Streamlit | Web-based user interface |
| OpenAI API | Large Language Model integration |
| Pydantic | Data modeling and validation |
| python-dotenv | Environment variable management |
| Pytest | Automated testing |
| Docker | Containerized execution |
| Git | Version control |
| GitHub Actions | Continuous integration |

## 5. Architecture Layers

### 5.1. Presentation Layer

Responsible for:

- User input
- Starting analysis requests
- Displaying structured results
- Displaying error messages
- Supporting human review and approval
- Maintaining approval status within the current session

Technology: Streamlit

### 5.2. API Layer

Responsible for:

- REST API endpoints
- Request validation
- Response handling
- HTTP status codes
- Error handling

Technology: FastAPI

### 5.3. Application Layer

Responsible for:

- Requirements analysis workflow
- Business logic
- Input and output validation
- Prompt management
- Requirements processing

Technology: Python

### 5.4. Integration Layer

Responsible for:

- Communication with the external LLM API
- API request configuration
- API response handling
- Token usage collection
- External service error handling

Technology: OpenAI Python SDK

### 5.5. Data Models

Responsible for:

- Request and response schemas
- Requirements data structures
- Data type validation
- Structured AI output validation

Data models are shared across relevant application layers.

Technology: Pydantic

## 6. Architecture Decision Records

### ADR-001: Modular Backend Architecture

**Status:** Accepted

**Context:**

The MVP is developed by a single developer and
focuses on a limited set of business capabilities.

**Decision:**

Use a modular backend with a separate frontend
instead of a microservice-based architecture.

**Rationale:**

- Reduced infrastructure complexity
- Easier development and maintenance
- Clear separation of responsibilities
- Improved testability
- Reduced internal network communication

**Consequences:**

- Backend modules are deployed together.
- Individual modules cannot be scaled independently.
- Components may be extracted into independent
  services in future versions if necessary.

### ADR-002: Deferred Database Integration

**Status:** Accepted

**Context:**

Persistent data storage is outside the defined MVP scope.

**Decision:**

Do not implement persistent database storage
in the initial version.

**Rationale:**

- Reduced implementation complexity
- Alignment with the defined project scope
- Focus on AI-assisted requirements analysis

**Consequences:**

- Analysis history is not permanently stored.
- Approval status is limited to the current session.
- SQL Server may be integrated in a future version.

### ADR-003: External LLM Integration

**Status:** Accepted

**Context:**

Training and hosting a custom language model
is outside the scope of the MVP.

**Decision:**

Use the OpenAI API through a dedicated integration module.

**Rationale:**

- Reduced AI infrastructure requirements
- Faster implementation
- Access to language model capabilities
- Separation of business logic and provider integration

**Consequences:**

- Dependency on an external API provider
- API usage costs
- External service availability and rate limits
- Variability of AI-generated results

## 7. Architecture Constraints

- Dependency on an external LLM API
- External API availability and rate limits
- API usage costs
- Secure handling of API credentials
- Human validation of AI-generated results
- No persistent database storage in the MVP

## 8. Architecture Status

This architecture represents the initial design baseline.

Architecture decisions may be refined during implementation
based on technical findings and test results.

## 9. Architecture Visualization

The software architecture is documented using the C4 model.

The following abstraction levels are used:

- Level 1: System Context
- Level 2: Container
- Level 3: Component

### 9.1. System Context Diagram

The System Context Diagram illustrates the relationship
between the Business Analyst, the AI Requirements Analyzer,
and the external OpenAI API.

![System Context Diagram](diagrams/system-context.svg)

#### Actors and Systems

| Element | Type | Responsibility |
|---|---|---|
| Business Analyst | Person | Submits, reviews, and approves requirements |
| AI Requirements Analyzer | Software System | Provides AI-assisted requirements analysis |
| OpenAI API | External Software System | Provides LLM-based analysis capabilities |

#### Relationships

- The Business Analyst uses the AI Requirements Analyzer
  to analyze and review business requirements.
- The AI Requirements Analyzer uses the external OpenAI API
  to generate structured analysis results.

#### System Boundary

The AI Requirements Analyzer is responsible for input
validation, analysis orchestration, output validation,
result presentation, and human oversight.

The OpenAI API is an external system outside
the application boundary.

### 9.2. Container Diagram

The Container Diagram illustrates the high-level
internal structure of the AI Requirements Analyzer.

![Container Diagram](diagrams/container-diagram.svg)

#### Containers

| Container | Technology | Responsibility |
|---|---|---|
| Web Application | Python, Streamlit | User interaction, requirements input, result presentation, and human approval |
| Backend API | Python, FastAPI | Request validation, analysis orchestration, output validation, and external API integration |

#### Communication

| Source | Target | Protocol |
|---|---|---|
| Business Analyst | Web Application | Browser-based HTTP interaction in local development |
| Web Application | Backend API | HTTP/JSON in local development |
| Backend API | OpenAI API | HTTPS/JSON |

#### Security Boundary

The frontend does not communicate directly with
the external LLM provider.

API credentials are managed exclusively
within the backend environment.

#### Session Management

Analysis results and approval status are maintained
within the current application session.

Persistent database storage is not included in the MVP.

#### Architecture Notes

The frontend and backend are independently executable
applications.

The backend follows a modular architecture.

The C4 containers represent architectural execution
boundaries rather than Docker containers.

### 9.3. Component Diagram

The Component Diagram shows how the backend is organized
and how its components work together.

![Component Diagram](diagrams/component-diagram.svg)

#### Backend Components

| Component | Technology | Responsibility |
|---|---|---|
| API Controller | FastAPI | Handles HTTP requests and returns analysis results. |
| Analysis Service | Python | Coordinates the analysis workflow. |
| Input Validator | Python | Checks whether the submitted requirements are valid. |
| Prompt Builder | Python | Prepares the instructions sent to the language model. |
| OpenAI Client | OpenAI Python SDK | Communicates with the OpenAI API and handles its responses. |
| Output Validator | Pydantic | Checks whether the analysis matches the expected data structure. |

#### Component Design

The backend is divided into small components so that
each part can be developed and tested separately.

The Analysis Service coordinates the workflow.
The API Controller handles HTTP communication
but does not contain the main business logic.

Communication with the external language model
is managed by the OpenAI Client. Keeping this
logic separate makes it easier to replace the
provider in the future.

All backend components run within the same application.
They are not deployed as separate microservices.

### 9.4. Sequence Diagram

The sequence diagram shows what happens after a user
submits requirements for analysis.

![Sequence Diagram](diagrams/sequence-diagram.svg)

#### Successful Analysis

The frontend sends the submitted text to the backend.
The backend validates the input, prepares the prompt,
and sends a request to the OpenAI API.

Once the response is received, the backend checks
its structure before returning the results to the frontend.

The user can review the results and decide whether
to approve them or revise the original requirements.

#### Error Handling

If the input is invalid, the backend rejects the request
before contacting the OpenAI API.

If the API request fails or the returned response does
not match the expected structure, the frontend displays
an error message and preserves the user's input.

#### Human Approval

Analysis results are initially displayed as drafts.

Approval takes place only after an explicit user action.
The approval status is maintained within the current session.


