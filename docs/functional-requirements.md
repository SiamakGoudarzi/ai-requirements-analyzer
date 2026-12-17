# Functional requirements

MVP behavior derived from the [business analysis](business-analysis.md). The IDs are used in the backlog, user stories and planned tests.

## Input and analysis

| ID | Requirement |
| --- | --- |
| FR-001 | Users must be able to enter unstructured requirements as plain text. |
| FR-002 | Reject empty or whitespace-only input and input longer than 5,000 characters before calling the external API. |
| FR-003 | Send validated input to an external LLM API for analysis. |
| FR-004 | Identify requirements and classify them as business, functional or non-functional. |
| FR-005 | Generate draft user stories where the source material supports them. |
| FR-006 | Generate draft acceptance criteria for the user stories. |
| FR-007 | Suggest priorities using MoSCoW. |
| FR-008 | Flag potentially ambiguous requirements. |
| FR-009 | Flag potentially missing or incomplete information without treating assumptions as confirmed requirements. |
| FR-010 | Generate clarification questions based on the issues found. |

## Results and review

| ID | Requirement |
| --- | --- |
| FR-011 | Validate model output against the JSON schema before displaying the analysis. |
| FR-012 | Show validated results in a structured interface. |
| FR-013 | Let users revise their input and run the analysis again. |
| FR-014 | Require explicit user approval before marking results as approved in the current session. A new analysis starts as a draft. |
| FR-015 | Display an understandable error when the API call or output validation fails. |

Generated results are drafts. Explicit and inferred requirements must be distinguishable; final approval belongs to the analyst. The MVP does not store results or approval status permanently.

See [priorities](product-backlog.md) and [verification mapping](requirements-traceability-matrix.md).
