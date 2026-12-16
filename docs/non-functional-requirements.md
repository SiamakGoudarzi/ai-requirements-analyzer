
# Non-Functional Requirements

## 1. Introduction

This document defines the quality requirements,
technical constraints, and operating conditions
of the AI Requirements Analyzer MVP.

## 2. Requirements Identification

Each non-functional requirement has a unique identifier
using the following naming convention:

NFR-XXX

## 3. Non-Functional Requirements

### 3.1. Performance

| ID | Name | Requirement |
|---|---|---|
| NFR-001 | Input Validation Performance | The system shall validate inputs of up to 5,000 characters within 100 milliseconds under local test conditions. |
| NFR-002 | Analysis Response Time | The system shall complete at least 95% of successful analysis requests within 30 seconds under defined benchmark conditions. |
| NFR-003 | Request Timeout | The system shall terminate an analysis attempt if the configured API timeout is exceeded. |

### 3.2. Security and Privacy

| ID | Name | Requirement |
|---|---|---|
| NFR-004 | API Key Protection | The system shall retrieve API credentials from environment variables rather than hardcoding them. |
| NFR-005 | Secure Communication | The system shall communicate with the external LLM API using HTTPS. |
| NFR-006 | Sensitive Data Protection | The system shall not expose API credentials in logs, error messages, or API responses. |
| NFR-007 | Data Privacy | The MVP shall not persist submitted requirements or generated analysis results to disk or a database. |

### 3.3. Usability

| ID | Name | Requirement |
|---|---|---|
| NFR-008 | User Feedback | The system shall display a loading indicator while an analysis request is being processed. |
| NFR-009 | Readability | The system shall present analysis results in clearly labeled sections. |
| NFR-010 | Error Message Clarity | The system shall provide understandable error messages without exposing internal stack traces to users. |

### 3.4. Reliability

| ID | Name | Requirement |
|---|---|---|
| NFR-011 | Fault Tolerance | The system shall handle expected API errors without terminating the application. |
| NFR-012 | Output Integrity | The system shall reject AI responses that do not conform to the predefined output schema. |
| NFR-013 | Input Preservation | The system shall preserve user input within the current session when an analysis request fails. |

### 3.5. Maintainability

| ID | Name | Requirement |
|---|---|---|
| NFR-014 | Modular Architecture | The system shall separate the user interface, business logic, API integration, and data models into dedicated modules. |
| NFR-015 | Automated Testing | The core business logic shall achieve at least 80% statement coverage through automated tests. |
| NFR-016 | Documentation | The project shall provide installation, configuration, architecture, and usage documentation. |

### 3.6. Portability

| ID | Name | Requirement |
|---|---|---|
| NFR-017 | Containerized Execution | The application shall support execution within a Docker container. |
| NFR-018 | Dependency Management | The project shall declare its Python dependencies and supported Python version. |

### 3.7. AI Quality

| ID | Name | Requirement |
|---|---|---|
| NFR-019 | Requirements Extraction Recall | The AI shall identify at least 90% of explicitly stated requirements on a predefined evaluation dataset. |
| NFR-020 | Requirements Extraction Precision | At least 90% of extracted requirements shall be supported by the source text on the evaluation dataset. |
| NFR-021 | Structured Output Compliance | At least 95% of completed, non-error LLM responses shall conform to the predefined output schema before application-side rejection. |
| NFR-022 | Assumption Transparency | Inferred requirements and assumptions shall be clearly distinguished from explicitly stated requirements. |
| NFR-023 | Human Oversight | AI-generated requirements shall remain in draft status until explicitly approved by the user. |

### 3.8. Cost Efficiency

| ID | Name | Requirement |
|---|---|---|
| NFR-024 | Input Length Limit | The system shall limit user input to a maximum of 5,000 characters per analysis request. |
| NFR-025 | Token Usage | The system shall record API-reported input and output token counts for successful requests without logging their content. |
| NFR-026 | Output Token Limit | The system shall enforce a configurable maximum output token limit per API request. |

## 4. Evaluation Conditions

The proposed performance and AI quality targets shall
be evaluated using a predefined test dataset.

The evaluation shall document:

- LLM model and model version
- Prompt version
- Input dataset
- Expected results
- Test environment
- Sample size
- API error rate
- Measured results

## 5. Constraints

- AI responses may vary between identical requests.
- API performance depends on the external provider.
- AI-generated results require human validation.
- Only synthetic or non-sensitive data shall be used
  for portfolio demonstrations.
- External API provider data handling is outside the
  control of the local application.

## 6. Requirements Status

All requirements in this document represent proposed
MVP quality targets.

Compliance must be verified through automated testing,
benchmark testing, or manual evaluation.
