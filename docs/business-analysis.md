# Business analysis

## Background

AI Requirements Analyzer is a portfolio project in requirements engineering. It is currently in development and uses a hypothetical business scenario rather than a live client engagement.

Requirements often arrive as emails, workshop notes, interview notes or support tickets. Before development can begin, analysts have to turn that material into clear, consistent requirements. Missing details, vague wording and contradictory needs can lead to rework and delays.

The idea is to use a language model to help with this first pass. The analyst still reviews the results, resolves open questions with stakeholders and decides what can be approved.

## Objectives

- Reduce the manual effort needed to analyze and document requirements.
- Improve consistency and make unclear or incomplete requirements easier to spot.
- Produce draft user stories and acceptance criteria, classify requirements and suggest priorities.
- Prepare useful clarification questions for stakeholders.
- Keep the analyst in control of the final result.

The expected benefits are hypotheses. The [evaluation plan](kpis-and-success-criteria.md) describes how they will be tested.

## Stakeholders

These are typical roles and estimated levels of influence for the example scenario, not the results of actual stakeholder interviews.

| Role | Interest | Power | Engagement | Responsibility |
| --- | --- | --- | --- | --- |
| Business analyst | High | High | Manage closely | Review and validate results |
| Product owner | High | High | Manage closely | Set business priorities and check value |
| Project manager | High | High | Manage closely | Track progress, risks and dependencies |
| Software developer | High | Low | Keep informed | Implement and maintain the application |
| QA engineer | High | Low | Keep informed | Test functionality and AI output |
| Data protection officer | Low | High | Keep satisfied | Review privacy and compliance |

The business analyst is the primary user. The role and influence assumptions would need to be checked with real stakeholders before organizational use.

## MVP scope

Included:

- Plain-text input and analysis through an external LLM API.
- Extraction and classification of business, functional and non-functional requirements.
- Draft user stories, acceptance criteria and priority suggestions.
- Detection of ambiguous wording and missing details, with clarification questions.
- Structured JSON output, validation and a web interface.
- Human review and explicit approval, basic error handling and automated tests.

Not included:

- Authentication, authorization or multi-user collaboration.
- Jira, SAP or other enterprise integrations, including automatic ticket creation.
- PDF or Word processing, persistent database storage or custom model training.
- Automatic approval of requirements.

The MVP assumes that users know the basics of requirements engineering, have an internet connection and can provide requirements as text. Development capacity, API limits and costs, and variable model output constrain the initial implementation. Demonstrations use synthetic, non-sensitive data.

Possible later work: SQL Server storage and analysis history, document uploads, exports, requirements management integrations, user accounts and role-based access, and more extensive AI evaluation.

## Current process (AS-IS)

An analyst collects requirements, analyzes them manually, classifies and documents them, identifies gaps, clarifies questions and finalizes the result. Unresolved questions send the work back for another round of analysis.

![AS-IS process](diagrams/as-is-process.svg)

| ID | Pain point | Impact |
| --- | --- | --- |
| PP-01 | Manual analysis effort | Longer processing time |
| PP-02 | Inconsistent documentation | Lower requirements quality |
| PP-03 | Missed ambiguities | Misunderstood stakeholder needs |
| PP-04 | Missing requirements | Higher project risk |
| PP-05 | Repeated clarification rounds | More rework |
| PP-06 | Manual acceptance criteria | Delayed testing preparation |

## Proposed process (TO-BE)

The analyst enters the text and the application validates it. Valid input is sent to the model. The backend validates the returned structure before the frontend displays it. The analyst checks the draft, revises or clarifies it as needed, and explicitly approves the final result.

![TO-BE process](diagrams/to-be-process.svg)

| Activity | Current | Proposed |
| --- | --- | --- |
| Analysis and classification | Manual | AI-assisted analysis and suggestions |
| User stories and acceptance criteria | Written manually | AI-generated drafts |
| Ambiguity detection | Manual | AI-assisted |
| Requirements validation | Human | Human |
| Final approval | Human | Human |

The model may overlook information or make unsupported assumptions. The analyst checks accuracy and business relevance, corrects the draft, discusses open questions with stakeholders and takes responsibility for approval. Neither process model describes a measured production workflow.
