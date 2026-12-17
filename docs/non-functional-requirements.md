# Non-functional requirements

Proposed quality and operating requirements for the MVP. None of the numerical targets has been verified yet.

## Performance

| ID | Requirement |
| --- | --- |
| NFR-001 | Validate inputs of up to 5,000 characters within 100 ms under local test conditions. |
| NFR-002 | Complete at least 95% of successful analysis requests within 30 seconds under defined benchmark conditions. |
| NFR-003 | Stop an analysis attempt when the configured API timeout is exceeded. |

## Security and privacy

| ID | Requirement |
| --- | --- |
| NFR-004 | Read API credentials from environment variables; never hardcode them. |
| NFR-005 | Use HTTPS for communication with the external LLM API. |
| NFR-006 | Keep API credentials out of logs, error messages and API responses. |
| NFR-007 | Do not write submitted requirements or generated results to disk or a database in the MVP. |

## Usability

| ID | Requirement |
| --- | --- |
| NFR-008 | Show a loading indicator during analysis. |
| NFR-009 | Present results in clearly labeled sections. |
| NFR-010 | Show understandable error messages without internal stack traces. |

## Reliability

| ID | Requirement |
| --- | --- |
| NFR-011 | Handle expected API errors without crashing the application. |
| NFR-012 | Reject model output that does not match the defined schema. |
| NFR-013 | Keep the user's input in the current session when analysis fails. |

## Maintainability and portability

| ID | Requirement |
| --- | --- |
| NFR-014 | Separate the interface, business logic, API integration and data models into dedicated modules. |
| NFR-015 | Reach at least 80% statement coverage for the core business logic through automated tests. |
| NFR-016 | Document installation, configuration, architecture and usage. |
| NFR-017 | Support execution in Docker containers. |
| NFR-018 | Declare dependencies and the supported Python version. |

## AI quality

| ID | Requirement |
| --- | --- |
| NFR-019 | Identify at least 90% of explicitly stated requirements on the evaluation dataset (recall). |
| NFR-020 | At least 90% of extracted requirements must be supported by the source text on the evaluation dataset (precision). |
| NFR-021 | At least 95% of completed, non-error model responses must match the schema before application-side rejection. |
| NFR-022 | Distinguish inferred requirements and assumptions from explicitly stated requirements. |
| NFR-023 | Keep generated results in draft status until the user explicitly approves them. |

## Cost control

| ID | Requirement |
| --- | --- |
| NFR-024 | Limit input to 5,000 characters per analysis request. |
| NFR-025 | Record API-reported input and output token counts for successful requests without logging their content. |
| NFR-026 | Enforce a configurable maximum output token limit for each API request. |

## Verification

Record the LLM and model version, prompt version, dataset, expected results, test environment, sample size, API error rate and measurements. Use automated tests, benchmarks or manual evaluation as appropriate. See the [evaluation plan](kpis-and-success-criteria.md) and [traceability matrix](requirements-traceability-matrix.md).

Identical requests may produce different output, and latency depends partly on the external provider. The local application cannot control how the provider handles submitted data. Use synthetic or non-sensitive demonstration inputs and review the model's results manually.
