# Requirements traceability matrix

Links the requirements to the stories and planned verification activities. All tests are planned; none has been executed.

## Functional requirements

| Requirement | Story | Planned test | Status |
| --- | --- | --- | --- |
| FR-001 | US-001 | TC-001: Submit valid input | Not executed |
| FR-002 | US-001 | TC-002: Reject empty/whitespace input; TC-003: Reject excessive input | Not executed |
| FR-003 | US-002 | TC-004: Successful API integration | Not executed |
| FR-004 | US-002 | TC-005: Classify requirements | Not executed |
| FR-005 | US-003 | TC-006: Generate user stories | Not executed |
| FR-006 | US-003 | TC-007: Generate acceptance criteria | Not executed |
| FR-007 | US-004 | TC-008: Generate priority suggestions | Not executed |
| FR-008 | US-005 | TC-009: Identify ambiguities | Not executed |
| FR-009 | US-005 | TC-010: Identify missing information | Not executed |
| FR-010 | US-005 | TC-011: Generate clarification questions | Not executed |
| FR-011 | US-006 | TC-012: Validate JSON schema | Not executed |
| FR-012 | US-006 | TC-013: Display structured results | Not executed |
| FR-013 | US-007 | TC-014: Revise and reanalyze input | Not executed |
| FR-014 | US-007 | TC-015: Enforce explicit approval and reset for new results | Not executed |
| FR-015 | US-008 | TC-016: Handle API failure; TC-017: Handle timeout | Not executed |

## Non-functional requirements

| IDs | Area | Planned verification | Status |
| --- | --- | --- | --- |
| NFR-001–003 | Performance | Benchmarks and timeout tests | Not executed |
| NFR-004–007 | Security and privacy | Security tests and configuration review | Not executed |
| NFR-008–010 | Usability | UI and acceptance tests | Not executed |
| NFR-011–013 | Reliability | Failure simulation and integration tests | Not executed |
| NFR-014–016 | Maintainability | Code review, coverage and documentation review | Not executed |
| NFR-017–018 | Portability | Docker and installation tests | Not executed |
| NFR-019–023 | AI quality | Evaluation dataset and approval tests | Not executed |
| NFR-024–026 | Cost control | Input limit, token tracking and configuration tests | Not executed |

Test status: **Not executed** means the test has not run; **Passed** means expected results were met; **Failed** means they were not met; **Blocked** means a dependency prevents execution.

All 15 functional requirements have a story and at least one planned test. Mapping coverage is not implementation or test coverage. Individual non-functional test cases will be refined during test planning.

References: [functional requirements](functional-requirements.md), [non-functional requirements](non-functional-requirements.md), [user stories](user-stories.md).
