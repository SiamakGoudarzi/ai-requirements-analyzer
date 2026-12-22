def validate_ratings(
    observations: list[str],
    ratings: list[bool]
) -> None:

    if not observations:
        raise ValueError(
            "The observation list must not be empty."
        )

    if len(observations) != len(ratings):
        raise ValueError(
            "Each observation must have exactly one rating."
        )

    if any(type(rating) is not bool for rating in ratings):
        raise ValueError(
            "All ratings must be boolean values."
        )


def evaluate_case(
    case: dict,
    expected_matches: list[bool],
    forbidden_matches: list[bool]
) -> dict:

    expected = case["expected_observations"]
    forbidden = case["forbidden_observations"]

    validate_ratings(expected, expected_matches)
    validate_ratings(forbidden, forbidden_matches)

    fulfilled = sum(expected_matches)
    violations = sum(forbidden_matches)

    quality_score = round(
        fulfilled / len(expected) * 100,
        2
    )

    passed = (
        fulfilled == len(expected)
        and violations == 0
    )

    return {
        "case_id": case["id"],
        "case_name": case["name"],
        "category": case["category"],
        "expected_total": len(expected),
        "expected_fulfilled": fulfilled,
        "forbidden_total": len(forbidden),
        "violations": violations,
        "quality_score": quality_score,
        "status": "passed" if passed else "failed",
        "expected_results": [
            {
                "observation": observation,
                "fulfilled": rating
            }
            for observation, rating in zip(
                expected,
                expected_matches
            )
        ],
        "forbidden_results": [
            {
                "observation": observation,
                "detected": rating
            }
            for observation, rating in zip(
                forbidden,
                forbidden_matches
            )
        ]
    }


def summarize_evaluation(results: list[dict]) -> dict:

    if not results:
        raise ValueError(
            "At least one evaluation result is required."
        )

    total_cases = len(results)

    passed_cases = sum(
        result["status"] == "passed"
        for result in results
    )

    expected_total = sum(
        result["expected_total"]
        for result in results
    )

    expected_fulfilled = sum(
        result["expected_fulfilled"]
        for result in results
    )

    total_violations = sum(
        result["violations"]
        for result in results
    )

    return {
        "total_cases": total_cases,
        "passed_cases": passed_cases,
        "failed_cases": total_cases - passed_cases,
        "case_pass_rate": round(
            passed_cases / total_cases * 100,
            2
        ),
        "expected_total": expected_total,
        "expected_fulfilled": expected_fulfilled,
        "expected_observation_coverage": round(
            expected_fulfilled / expected_total * 100,
            2
        ),
        "total_violations": total_violations
    }