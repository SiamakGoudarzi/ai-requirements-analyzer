# Product backlog

Initial MVP priorities and rough relative effort estimates. Story points are not development hours. All stories are still to do.

## Requirement priorities

| Priority | Requirements |
| --- | --- |
| Must have | FR-001, FR-002, FR-003, FR-004, FR-005, FR-008, FR-010, FR-011, FR-012, FR-014, FR-015 |
| Should have | FR-006, FR-007, FR-009, FR-013 |
| Could have | None assigned |
| Won't have in the MVP | See the out-of-scope items in the [business analysis](business-analysis.md). |

## Delivery order

| Rank | ID | Story | Priority | Points | Depends on | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US-001 | Submit and validate requirements | Must | 3 | — | To do |
| 2 | US-002 | Analyze requirements using AI | Must | 5 | US-001 | To do |
| 3 | US-006 | Validate and display results | Must | 5 | US-002 | To do |
| 4 | US-008 | Handle analysis errors | Must | 3 | US-001, US-002 | To do |
| 5 | US-003 | Generate stories and acceptance criteria | Must | 5 | US-002 | To do |
| 6 | US-005 | Identify requirement quality issues | Must | 5 | US-002 | To do |
| 7 | US-007 | Revise and approve requirements | Must | 3 | US-006 | To do |
| 8 | US-004 | Suggest priorities | Should | 3 | US-002 | To do |

Initial estimate: 32 story points. Some Must-have stories also cover Should-have requirements; the Must-have part takes precedence if scope needs to be reduced. See [user stories](user-stories.md) for the acceptance criteria.

## Epics

| ID | Epic | Stories |
| --- | --- | --- |
| EP-001 | Input management | US-001 |
| EP-002 | AI requirements analysis | US-002, US-003, US-004, US-005 |
| EP-003 | Output management | US-006 |
| EP-004 | Human oversight | US-007 |
| EP-005 | Error handling | US-008 |

Technical work includes credential management, architecture, automated tests, AI evaluation, Docker and documentation. These items will be refined as implementation proceeds.

## Definition of done

Applicable acceptance criteria and functional tests pass, relevant non-functional requirements are verified, code is reviewed, no critical defects remain and no API credentials are exposed. Update the documentation and commit the changes to version control.

## Later releases

Database storage and analysis history, PDF and Word processing, exports, Jira integration, sign-in and role-based access, and collaboration are outside the first release.

Revisit priorities, dependencies and estimates as technical findings and test results become available.
