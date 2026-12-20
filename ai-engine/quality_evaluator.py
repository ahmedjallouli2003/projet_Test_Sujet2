
import re
import json

from config import (
    GENERATED_TEST_DIR,
    REPORTS_DIR
)


def evaluate_quality():

    files = list(
        GENERATED_TEST_DIR.glob("*GeneratedIT.java")
    )

    if not files:
        raise RuntimeError(
            "No generated integration tests found"
        )

    results = []

    for file in files:

        content = file.read_text(
            encoding="utf-8"
        )

        checks = {

            "extends_integration_base": bool(
                re.search(
                    r"extends\s+IntegrationTestBase",
                    content
                )
            ),

            "uses_mockito_bean": bool(
                re.search(
                    r"@MockitoBean\b",
                    content
                )
            ),

            "no_deprecated_mockbean": not bool(
                re.search(
                    r"@MockBean\b",
                    content
                )
            ),

            "no_test_transactional": not bool(
                re.search(
                    r"@Transactional\b",
                    content
                )
            ),

            "uses_before_each": bool(
                re.search(
                    r"@BeforeEach\b",
                    content
                )
            ),

            "direct_order_persistence_check": bool(
                re.search(
                    r"orderRepository\s*\.\s*"
                    r"(findById|existsById)\s*\(",
                    content
                )
            ),

            "direct_stock_check": bool(
                re.search(
                    r"productRepository\s*\.\s*"
                    r"findById\s*\(",
                    content
                )
            ),

            "uses_bigdecimal_compareto": (
                ".compareTo(" in content
            ),

            "verifies_payment": bool(
                re.search(
                    r"verify\s*\(\s*paymentClient\b",
                    content
                )
            ),

            "verifies_notification": bool(
                re.search(
                    r"verify\s*\(\s*notificationClient\b",
                    content
                )
            ),

            "uses_exception_assertions": (
                "assertThrows(" in content
            ),

            "no_thread_sleep": not bool(
                re.search(
                    r"Thread\s*\.\s*sleep\s*\(",
                    content
                )
            )
        }

        test_count = len(
            re.findall(
                r"@Test\b",
                content
            )
        )

        assertion_count = len(
            re.findall(
                r"\bassert[A-Z]\w*\s*\(",
                content
            )
        )

        verification_count = len(
            re.findall(
                r"\bverify\s*\(",
                content
            )
        )

        passed_checks = sum(checks.values())

        quality_score = round(
            passed_checks / len(checks) * 100,
            2
        )

        results.append({
            "file": file.name,
            "test_count": test_count,
            "assertion_count": assertion_count,
            "mock_verification_count": verification_count,
            "passed_checks": passed_checks,
            "total_checks": len(checks),
            "quality_score": quality_score,
            "checks": checks
        })

    total_passed = sum(
        result["passed_checks"]
        for result in results
    )

    total_checks = sum(
        result["total_checks"]
        for result in results
    )

    evaluation = {
        "total_files": len(results),
        "total_tests": sum(
            result["test_count"]
            for result in results
        ),
        "total_assertions": sum(
            result["assertion_count"]
            for result in results
        ),
        "total_mock_verifications": sum(
            result["mock_verification_count"]
            for result in results
        ),
        "overall_quality_score": round(
            total_passed / total_checks * 100,
            2
        ),
        "files": results
    }

    output_file = (
        REPORTS_DIR / "quality_evaluation.json"
    )

    output_file.write_text(
        json.dumps(
            evaluation,
            indent=4
        ),
        encoding="utf-8"
    )

    print(
        json.dumps(
            evaluation,
            indent=4
        )
    )

    return evaluation


if __name__ == "__main__":

    evaluate_quality()
