
# Business Analysis

## 1. Project Overview

Project Name: AI Requirements Analyzer |
Project Type: AI-powered Business Analysis Application |
Domain: Requirements Engineering |
Project Status: In Development |
Author: Siamak Goudarzi

## 2. Business Problem

Business requirements are often collected from multiple sources,
including emails, stakeholder interviews, meetings, workshops,
and support tickets.

These requirements are frequently unstructured, incomplete,
ambiguous, or inconsistent.

Business analysts spend significant time manually analyzing,
structuring, and documenting requirements.

This manual process can lead to:

- Increased analysis effort
- Misinterpretation of stakeholder needs
- Missing or incomplete requirements
- Inconsistent documentation
- Increased risk of project delays and rework

## 3. Proposed Solution

The AI Requirements Analyzer is an AI-powered application
designed to transform unstructured business requirements
into structured and actionable requirements.

The application uses a Large Language Model (LLM) API
to support business analysts in requirements engineering.

The generated results must be reviewed and validated
by a human business analyst before approval.

## 4. Project Objectives

- Reduce manual requirements analysis effort.
- Improve the quality and consistency of requirements.
- Identify ambiguous and incomplete requirements.
- Generate structured user stories and acceptance criteria.
- Support requirements classification and prioritization.
- Generate clarification questions for stakeholders.
- Maintain human oversight and control.

## 5. Stakeholder Analysis

The following stakeholder groups represent potential
stakeholders in a business environment.

| Stakeholder | Interest | Power | Engagement Strategy |
|---|---|---|---|
| Business Analyst | High | High | Manage Closely |
| Product Owner | High | High | Manage Closely |
| Project Manager | High | High | Manage Closely |
| Software Developer | High | Low | Keep Informed |
| QA Engineer | High | Low | Keep Informed |
| Data Protection Officer | Low | High | Keep Satisfied |

### 5.1. Stakeholder Responsibilities

- **Business Analyst:** Reviews and validates AI-generated requirements.
- **Product Owner:** Defines business priorities and validates business value.
- **Project Manager:** Monitors project progress, risks, and dependencies.
- **Software Developer:** Implements and maintains the application.
- **QA Engineer:** Tests application functionality and AI output quality.
- **Data Protection Officer:** Reviews data privacy and compliance requirements.

### 5.2. Primary User

The primary user of the application is the Business Analyst,
who is responsible for analyzing, reviewing, and validating
business requirements.

### 5.3. Stakeholder Assumptions

The stakeholder identification and power-interest assessment
are hypothetical and represent a typical business environment.

They must be validated with actual stakeholders before
implementation in a real organization.

## 6. Project Scope

The initial project scope focuses on developing a
Minimum Viable Product (MVP) for AI-assisted
requirements engineering.

### 6.1. In Scope

- Manual input of unstructured business requirements.
- Integration with a Large Language Model API.
- Extraction of business and functional requirements.
- Identification of non-functional requirements.
- Generation of user stories and acceptance criteria.
- Suggested requirements prioritization.
- Identification of ambiguous and incomplete requirements.
- Generation of stakeholder clarification questions.
- Structured JSON output and validation.
- Web-based user interface.
- Human review and validation of AI-generated results.
- Basic error handling and automated testing.

### 6.2. Out of Scope

- User authentication and authorization.
- Multi-user collaboration.
- Integration with Jira, SAP, and other enterprise systems.
- PDF and Word document processing.
- Persistent database storage.
- Custom AI model training.
- Automated approval of requirements.
- Automated creation of development tickets.

### 6.3. Constraints

- Dependency on an external LLM API.
- API usage costs and rate limits.
- Variability of AI-generated results.
- Limited resources for initial development.
- No confidential or personal data in demonstration inputs.

### 6.4. Assumptions

- Users provide requirements as plain text.
- AI-generated results require human validation.
- An internet connection is available for API requests.
- Users have basic knowledge of requirements engineering.

### 6.5. Future Enhancements

- Persistent storage using SQL Server.
- Requirements analysis history.
- Document upload and processing.
- Export functionality.
- Integration with requirements management platforms.
- User authentication and role-based access control.
- Advanced AI quality evaluation.

## 7. Business Process Analysis

### 7.1. AS-IS Process

In the current process, business analysts manually collect,
analyze, classify, and document business requirements.

The current process consists of the following steps:

1. Collect unstructured business requirements.
2. Analyze requirements manually.
3. Classify and structure requirements.
4. Identify missing or ambiguous information.
5. Clarify open questions with stakeholders.
6. Review and finalize requirements.

![AS-IS Business Process](diagrams/as-is-process.svg)

### 7.2. Pain Points

| ID | Pain Point | Business Impact |
|---|---|---|
| PP-01 | High manual analysis effort | Increased processing time |
| PP-02 | Inconsistent documentation | Reduced requirements quality |
| PP-03 | Undetected ambiguities | Misinterpretation of requirements |
| PP-04 | Missing requirements | Increased project risk |
| PP-05 | Repeated clarification cycles | Increased rework |
| PP-06 | Manual creation of acceptance criteria | Testing delays |

### 7.3. TO-BE Process

The proposed process introduces AI-assisted requirements
analysis while maintaining human oversight.

The future process consists of the following steps:

1. The business analyst enters unstructured requirements.
2. The application validates the input.
3. The application submits valid input to the LLM API.
4. The AI generates structured requirements.
5. The application validates the structured output.
6. The business analyst reviews the generated results.
7. Unclear or incorrect results are revised or clarified.
8. The business analyst approves and finalizes the requirements.

![TO-BE Business Process](diagrams/to-be-process.svg)

### 7.4. Expected Process Improvements

| Activity | AS-IS | TO-BE |
|---|---|---|
| Requirements analysis | Manual | AI-assisted |
| Requirements classification | Manual | AI-generated suggestions |
| User story generation | Manual | AI-generated drafts |
| Acceptance criteria generation | Manual | AI-generated drafts |
| Ambiguity detection | Manual | AI-assisted |
| Requirements validation | Human | Human |
| Final approval | Human | Human |

### 7.5. Human-in-the-Loop

AI-generated results are considered suggestions rather
than approved business requirements.

The business analyst remains responsible for:

- Reviewing generated requirements.
- Correcting inaccurate or incomplete results.
- Clarifying open questions with stakeholders.
- Validating business relevance.
- Approving final requirements.

### 7.6. Process Assumptions

The AS-IS and TO-BE processes represent a hypothetical
business scenario for this portfolio project.

Expected process improvements must be evaluated using
defined KPIs and representative test cases.



