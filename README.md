# AI Requirements Analyzer

A Python portfolio project for turning rough business requirements into a structured draft that a business analyst can review. The aim is to reduce the time spent sorting and rewriting requirements, not to replace the analyst.

## What I'm building

The first version will accept plain text and return:

- Business, functional and non-functional requirements
- Draft user stories and acceptance criteria
- Suggested MoSCoW priorities
- Ambiguities, missing information and questions for stakeholders

The analyst can review the output, revise the input and run the analysis again. Approval is always a separate, explicit action.

## Project status

The business analysis and initial architecture are documented. Data modeling is in progress; the application, API integration, automated tests and benchmarks have not been implemented yet.

## Planned stack

Python, FastAPI, Streamlit, Pydantic and the OpenAI API. Pytest and Docker are planned for testing and local deployment. GitHub Actions will be used for continuous integration.

The frontend and backend run separately. The backend is modular rather than split into microservices.

## Documentation

| Document | What it covers |
| --- | --- |
| [Business analysis](docs/business-analysis.md) | Problem, stakeholders, scope and process models |
| [Functional requirements](docs/functional-requirements.md) | What the application must do |
| [Non-functional requirements](docs/non-functional-requirements.md) | Quality targets and technical constraints |
| [User stories](docs/user-stories.md) | Stories and acceptance criteria |
| [Product backlog](docs/product-backlog.md) | Priorities, estimates and dependencies |
| [Traceability matrix](docs/requirements-traceability-matrix.md) | Requirements, stories and planned tests |
| [KPIs and success criteria](docs/kpis-and-success-criteria.md) | How the MVP will be evaluated |
| [Software architecture](docs/software-architecture.md) | C4 diagrams, sequence diagram and design decisions |
| [Data models](docs/data-models.md) | Initial request and requirement models |

## Scope and limitations

For the MVP, there is no database, sign-in or integration with enterprise systems. Results are drafts and are not stored permanently by the application. Use synthetic, non-sensitive examples: the analysis requires sending the input to an external API.

Setup instructions and a working example will be added when the first runnable version is ready.

## Author

Siamak Goudarzi
