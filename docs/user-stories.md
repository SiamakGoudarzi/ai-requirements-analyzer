# User stories and acceptance criteria

These stories describe the analyst's workflow in the MVP. Acceptance criteria use Given/When/Then and will be used to prepare tests.

## US-001 — Submit requirements

Related: FR-001, FR-002

As a business analyst, I want to paste rough requirements into the application so I can start an analysis without preparing a separate document.

```gherkin
Scenario: Accept valid input
  Given the analyst has entered valid text
  When they start an analysis
  Then the application accepts the input
  And starts the analysis request

Scenario: Reject empty input
  Given the text is empty or contains only whitespace
  When the analyst starts an analysis
  Then a validation error is displayed
  And no LLM API request is sent

Scenario: Reject excessive input
  Given the text contains more than 5000 characters
  When the analyst starts an analysis
  Then an input length error is displayed
  And no LLM API request is sent
```

## US-002 — Analyze and classify requirements

Related: FR-003, FR-004

As a business analyst, I want a first pass at identifying and classifying requirements so I spend less time sorting raw notes.

```gherkin
Scenario: Classify requirements
  Given valid input and a valid LLM response
  When the application processes the response
  Then extracted requirements are displayed
  And each has a classification

Scenario: Identify inferred requirements
  Given the response includes inferred requirements
  When the results are displayed
  Then inferred requirements are clearly marked
  And are not presented as confirmed stakeholder needs
```

## US-003 — Draft user stories and acceptance criteria

Related: FR-005, FR-006

As a business analyst, I want draft stories and acceptance criteria that I can refine with developers and testers.

```gherkin
Scenario: Generate user stories
  Given the input includes suitable user-related requirements
  And the LLM returns a valid response
  When generated stories are displayed
  Then each story contains a role, goal and business value

Scenario: Display acceptance criteria
  Given a story has been generated
  When its acceptance criteria are displayed
  Then the criteria are associated with that story
  And are presented as drafts
```

## US-004 — Suggest priorities

Related: FR-007

As a business analyst, I want suggested priorities to help me prepare planning discussions with stakeholders.

```gherkin
Scenario: Display suggested priorities
  Given an analysis succeeded
  When priorities are displayed
  Then available suggestions use MoSCoW categories
  And are labeled as suggestions
  And insufficient information is indicated
```

## US-005 — Identify quality issues

Related: FR-008, FR-009, FR-010

As a business analyst, I want to spot vague wording and missing details before requirements reach development.

```gherkin
Scenario: Flag ambiguity
  Given the analysis identifies an ambiguous requirement
  When the results are displayed
  Then the ambiguity is shown
  And a related clarification question is provided

Scenario: Flag missing information
  Given the analysis identifies a gap
  When the results are displayed
  Then the missing information is indicated
  And assumptions are not presented as facts
```

## US-006 — Review structured results

Related: FR-011, FR-012

As a business analyst, I want results organized in a consistent format so I can review them efficiently.

```gherkin
Scenario: Display valid results
  Given the model returns a schema-compliant response
  When the backend validates it
  Then results are displayed in labeled sections

Scenario: Reject invalid results
  Given the model returns a response that does not match the schema
  When the backend validates it
  Then the response is rejected
  And an error message is displayed
```

## US-007 — Revise and approve requirements

Related: FR-013, FR-014

As a business analyst, I want to review the draft, revise my input if needed and decide when the results are ready for approval.

```gherkin
Scenario: Review new results
  Given an analysis has completed successfully
  When the analyst views the results
  Then the results have draft status

Scenario: Approve results
  Given the analyst has reviewed the results
  When they explicitly approve them
  Then the results have approved status in the current session

Scenario: Reanalyze revised input
  Given the analyst has received results
  When they modify the input and start a new analysis
  Then the previous approval does not apply to the new results
  And the new results have draft status
```

## US-008 — Recover from analysis errors

Related: FR-015

As a business analyst, I want understandable error messages that let me retry without losing my work.

```gherkin
Scenario: Handle an API failure
  Given valid requirements have been submitted
  When the LLM API returns an error
  Then an understandable error is displayed
  And the application remains operational
  And the original input is kept

Scenario: Handle a timeout
  Given an analysis is in progress
  When the configured timeout is exceeded
  Then the analysis attempt stops
  And the analyst receives a timeout message
  And can start a new analysis
```

## Acceptance testing

Use automated or manual tests for the criteria above. Mock LLM responses when testing deterministic application behavior; use a reference dataset to evaluate extraction accuracy, ambiguity detection and generated content. See the [traceability matrix](requirements-traceability-matrix.md) and [evaluation plan](kpis-and-success-criteria.md).
