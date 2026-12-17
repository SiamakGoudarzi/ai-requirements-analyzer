# KPIs and success criteria

The main question is whether AI assistance saves the analyst time without sacrificing requirements quality. These are proposed targets for the first evaluation, not achieved results.

| ID | Metric | Target | How to measure |
| --- | --- | --- | --- |
| KPI-001 | Analysis time reduction | ≥ 30% | Compare manual and assisted analysis, including human review, correction and finalization. |
| KPI-002 | Extraction precision | ≥ 90% | Compare extracted requirements with the reference dataset. |
| KPI-003 | Extraction recall | ≥ 90% | Compare expected requirements with those identified. |
| KPI-004 | Structured output compliance | ≥ 95% | Measure schema-valid responses before rejection by the backend. |
| KPI-005 | P95 analysis response time | ≤ 30 s | Measure successful request durations under benchmark conditions. |
| KPI-006 | Core logic statement coverage | ≥ 80% | Measure automated test coverage. |
| KPI-007 | Human approval enforcement | 100% | Check that results cannot be approved without explicit user action. |
| KPI-008 | API error rate | Monitor | Count failed requests relative to total API requests. |
| KPI-009 | API resource consumption | Monitor | Record input and output token counts for successful analyses. |

## Calculations

- Time reduction (%) = 100 × (manual time − assisted time) / manual time.
- Precision = TP / (TP + FP).
- Recall = TP / (TP + FN).
- F1 = 2 × precision × recall / (precision + recall).
- Schema compliance (%) = 100 × valid responses / completed non-error responses.
- API error rate (%) = 100 × failed API requests / total API requests.

TP means correctly matched extracted requirements, FP means unsupported extractions, and FN means expected requirements that were missed. Define matching rules and the treatment of empty denominators before evaluation.

## Evaluation approach

Build a synthetic dataset with clear, ambiguous, incomplete and conflicting requirements, functional and non-functional requirements, and inputs containing multiple requirements. Prepare reference results and assessment criteria before running the evaluation. Record the test environment, model and prompt versions, and sample size so results can be interpreted and repeated.

Use the same reference inputs for the manual and assisted workflows. Include checking, correction and finalization in the assisted time. Test deterministic application behavior separately from the quality of generated content.

## Release criteria

The MVP is ready when the Must-have requirements and their acceptance criteria are verified, mandatory security and quality requirements are met, the defined business and AI quality targets are achieved, explicit approval is enforced, no critical defects remain, and installation and usage are documented.

No benchmarks or AI quality evaluations have been run yet. Results will be recorded after implementation.
