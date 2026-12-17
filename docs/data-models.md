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

User stories, acceptance criteria, quality issues, clarification questions, the full response and error models will be defined next.
