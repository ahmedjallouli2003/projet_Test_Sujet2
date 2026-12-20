
import json

from config import SPRING_PROJECT, REPORTS_DIR


def analyze_project():

    context = {
        "project_name": "SmartOrder",
        "source_files": {},
        "configuration": {},
        "requirements": {},
        "test_support": {}
    }

    source_dir = SPRING_PROJECT / "src/main/java"

    excluded_files = {
        "SmartorderApplication.java",
        "GlobalExceptionHandler.java",
        "OrderResponse.java",
        "CreateOrderRequest.java",
        "PaymentClientImpl.java",
        "NotificationClientImpl.java"
    }

    included_packages = {
        "service",
        "repository",
        "entity",
        "client",
        "exception",
        "dto"
    }

    all_files = sorted(source_dir.rglob("*.java"))

    for file in all_files:

        if file.name in excluded_files:
            continue

        if file.parent.name not in included_packages:
            continue

        relative_path = file.relative_to(SPRING_PROJECT)

        context["source_files"][str(relative_path)] = (
            file.read_text(encoding="utf-8")
        )

    # Business requirements and interface contracts
    for filename in [
        "requirements.md",
        "interface-contracts.md"
    ]:

        path = SPRING_PROJECT / "docs" / filename

        if path.exists():

            context["requirements"][filename] = (
                path.read_text(encoding="utf-8")
            )

    # Test environment
    test_base = (
        SPRING_PROJECT /
        "src/test/java/tn/enis/smartorder/"
        "support/IntegrationTestBase.java"
    )

    if test_base.exists():

        context["test_support"]["IntegrationTestBase.java"] = (
            test_base.read_text(encoding="utf-8")
        )

    # Essential technical configuration
    context["configuration"] = {
        "java": "17",
        "spring_boot": "3.5.0",
        "testing": [
            "JUnit 5",
            "Mockito",
            "Spring Boot Test",
            "Testcontainers"
        ],
        "database": "PostgreSQL 16",
        "mock_annotation": "@MockitoBean",
        "build_tool": "Maven"
    }

    output_file = REPORTS_DIR / "project_context.json"

    output_file.write_text(
        json.dumps(
            context,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    compact_context = json.dumps(
        context,
        ensure_ascii=False,
        separators=(",", ":")
    )

    print(f"[ANALYZER] Total Java files: {len(all_files)}")

    print(
        f"[ANALYZER] Selected Java files: "
        f"{len(context['source_files'])}"
    )

    print(
        f"[ANALYZER] Context characters: "
        f"{len(compact_context)}"
    )

    print(
        f"[ANALYZER] Estimated context tokens: "
        f"{len(compact_context) // 4}"
    )

    return context


if __name__ == "__main__":
    analyze_project()
