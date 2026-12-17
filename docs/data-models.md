# Data models

Work in progress. This is the initial data model, to be extended before implementing validation and the API.

The frontend sends plain text to the backend. The backend validates the input, calls the language model and checks the returned data before sending results to the frontend.

## Analysis request

```json
{
  "text": "Customers must be able to download invoices as PDF files."
}
```

| Field | Type | Rule |
| --- | --- | --- |
| text | string | Required; at most 5,000 characters; not empty or whitespace-only. |

## Requirement

```json
{
  "id": "REQ-001",
  "type": "functional",
  "statement": "Customers must be able to download invoices as PDF files.",
  "source_quote": "Customers must be able to download invoices as PDF files.",
  "origin": "explicit",
  "suggested_priority": "must_have"
}
```

| Field | Type | Meaning |
| --- | --- | --- |
| id | string | Required; unique within the analysis result. |
| type | enum | Required; business, functional or non_functional. |
| statement | string | Required; structured requirement. |
| source_quote | string or null | Required field; source excerpt if available. |
| origin | enum | Required; explicit or inferred. |
| suggested_priority | enum or null | Required field; suggested MoSCoW priority when supported. |

The allowed priority values are `must_have`, `should_have`, `could_have` and `wont_have`. Use null if the source is insufficient to suggest a priority. The analyst reviews each suggestion.

An explicit requirement is directly supported by the source. An inferred requirement is a possible interpretation that requires review; it must not be shown as a confirmed stakeholder need.

## User stories

A user story describes a user need and the expected value of meeting that need. Each story references at least one identified requirement. Keeping these references makes it easier to trace generated stories back to the original analysis.

| Field | Type | Meaning |
| --- | --- | --- |
| id | string | Unique story identifier within the analysis |
| requirement_ids | list of strings | References to the related requirements |
| role | string | User role |
| goal | string | What the user wants to achieve |
| benefit | string | Expected benefit |
| acceptance_criteria | list | Acceptance criteria associated with the story |

A requirement may be linked to more than one story. Each referenced requirement must exist in the same analysis result.

## Acceptance criteria

Acceptance criteria describe the conditions under which a user story can be considered complete. They use the Given–When–Then format.

| Field | Type | Meaning |
| --- | --- | --- |
| id | string | Unique acceptance criterion identifier within the analysis |
| given | string | Initial condition |
| when | string | Action or event |
| then | string | Expected result |

A user story may contain several acceptance criteria. If suitable criteria cannot be generated from the available information, the list may be empty.

Generated stories and acceptance criteria are drafts. Unsupported assumptions should be flagged for review rather than treated as confirmed business requirements.
## Analysis issues

An analysis issue describes a potential problem found in
the submitted requirements.

Issues may relate to individual requirements, several
requirements or the input as a whole.

| Field | Type | Meaning |
| --- | --- | --- |
| id | string | Unique issue identifier within the analysis |
| type | enum | Category of the identified issue |
| requirement_ids | list of strings | References to affected requirements |
| description | string | Description of the issue |

The supported issue types are:

- ambiguity
- missing_information
- conflict

An empty list of requirement IDs is allowed when an issue
cannot be linked to a specific requirement.

## Clarification questions

Clarification questions help the business analyst discuss
identified issues with stakeholders.

Each question references an issue found during the analysis.

| Field | Type | Meaning |
| --- | --- | --- |
| id | string | Unique question identifier within the analysis |
| issue_id | string | Reference to the related analysis issue |
| question | string | Suggested question for the stakeholder |

An issue may have several clarification questions.

Missing information must not be presented as a confirmed
requirement. The analyst reviews the questions and clarifies
open points with the relevant stakeholders.
## Analysis result

The analysis result contains the structured information
returned by the language model and validated by the backend.

| Field | Type | Meaning |
| --- | --- | --- |
| requirements | list of requirements | Identified requirements |
| user_stories | list of user stories | Generated user stories |
| issues | list of analysis issues | Identified quality issues |
| clarification_questions | list of questions | Suggested stakeholder questions |

All four fields are required. Lists may be empty when
no relevant information has been identified.

References between requirements, stories, issues and
questions must point to existing items in the same result.

## Token usage

Token usage is obtained from the external API response.
It is not generated by the language model as part of
the analysis.

| Field | Type | Meaning |
| --- | --- | --- |
| input_tokens | integer | Number of input tokens reported by the API |
| output_tokens | integer | Number of output tokens reported by the API |

Token counts must be non-negative.

## Analysis response

The backend returns the validated analysis together with
available token usage information.

| Field | Type | Meaning |
| --- | --- | --- |
| analysis | AnalysisResult | Validated analysis result |
| usage | TokenUsage or null | API-reported token usage, if available |

Approval status is managed separately within the frontend
session. New analysis results are always presented as drafts.

## Error response

The backend returns a consistent error response when
a request cannot be completed.

| Field | Type | Meaning |
| --- | --- | --- |
| code | string | Application-specific error code |
| message | string | User-friendly error description |

The error response must not expose API credentials,
internal stack traces or sensitive request content.
