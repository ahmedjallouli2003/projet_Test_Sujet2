
import json
import xml.etree.ElementTree as ET

from config import SPRING_PROJECT, REPORTS_DIR


def evaluate_tests(execution):

    failsafe_directory = (
        SPRING_PROJECT / "target/failsafe-reports"
    )

    metrics = {
        "total_tests": 0,
        "passed": 0,
        "failures": 0,
        "errors": 0,
        "skipped": 0,
        "test_duration_seconds": 0.0,
        "success_rate": None,
        "build_success": execution["success"],
        "execution_time_seconds": (
            execution["execution_time_seconds"]
        ),
        "reports_found": 0
    }

    for file in failsafe_directory.glob(
        "TEST-*GeneratedIT.xml"
    ):

        root = ET.parse(file).getroot()

        metrics["reports_found"] += 1

        metrics["total_tests"] += int(
            root.attrib.get("tests", 0)
        )

        metrics["failures"] += int(
            root.attrib.get("failures", 0)
        )

        metrics["errors"] += int(
            root.attrib.get("errors", 0)
        )

        metrics["skipped"] += int(
            root.attrib.get("skipped", 0)
        )

        metrics["test_duration_seconds"] += float(
            root.attrib.get("time", 0)
        )

    metrics["passed"] = (
        metrics["total_tests"]
        - metrics["failures"]
        - metrics["errors"]
        - metrics["skipped"]
    )

    if metrics["total_tests"] > 0:

        metrics["success_rate"] = round(
            metrics["passed"]
            / metrics["total_tests"] * 100,
            2
        )

    # Read JaCoCo coverage if available

    coverage_file = (
        SPRING_PROJECT
        / "target/site/jacoco/jacoco.xml"
    )

    metrics["coverage"] = {}

    if coverage_file.exists():

        root = ET.parse(coverage_file).getroot()

        for counter in root.findall("counter"):

            counter_type = counter.attrib["type"]

            covered = int(counter.attrib["covered"])

            missed = int(counter.attrib["missed"])

            total = covered + missed

            metrics["coverage"][counter_type] = (
                round(covered / total * 100, 2)
                if total else None
            )

    output_file = REPORTS_DIR / "evaluation.json"

    output_file.write_text(
        json.dumps(metrics, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(metrics, indent=4))

    return metrics
