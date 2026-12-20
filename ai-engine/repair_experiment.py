
import json
import argparse
import shutil

from copy import deepcopy
from datetime import datetime

from analyzer import analyze_project

from config import (
    PROJECT_ROOT,
    GENERATED_TEST_DIR,
    REPAIR_RUNS_DIR,
    REPORTS_DIR
)

from repair_loop import run_repair_loop


REPAIR_CASES = {
    "R01": {
        "name": "Missing IntegrationTestBase",
        "original": "extends IntegrationTestBase",
        "replacement": ""
    },
    "R02": {
        "name": "Invalid service method",
        "original": "orderService.createOrder(",
        "replacement": "orderService.createNewOrder("
    },
    "R03": {
        "name": "Invalid Java import",
        "original": (
            "import tn.enis.smartorder.service.OrderService;"
        ),
        "replacement": (
            "import tn.enis.smartorder.services.OrderService;"
        )
    },
    "R04": {
        "name": "Invalid entity getter",
        "original": ".getStock()",
        "replacement": ".getAvailableStock()"
    },
    "R05": {
        "name": "Invalid enum constant",
        "original": "OrderStatus.CONFIRMED",
        "replacement": "OrderStatus.APPROVED"
    },
    "R06": {
        "name": "Incorrect business assertion",
        "original": "assertEquals(95,",
        "replacement": "assertEquals(999,"
    }
}


def load_original_tests():

    source = (
        PROJECT_ROOT /
        "experiments/EXP-01/generated_tests.json"
    )

    if not source.exists():

        raise FileNotFoundError(source)

    return json.loads(
        source.read_text(encoding="utf-8")
    )


def inject_test_error(data, case_id):

    result = deepcopy(data)

    case = REPAIR_CASES[case_id]

    for file in result["files"]:

        if case["original"] in file["content"]:

            file["content"] = file["content"].replace(
                case["original"],
                case["replacement"],
                1
            )

            print(
                "[EXPERIMENT] Injected:",
                case_id,
                case["name"]
            )

            return result

    raise ValueError(
        f"Pattern not found for {case_id}. "
        "Check the original EXP-01 Java source."
    )


def run_experiment(case_id):

    original_data = load_original_tests()

    corrupted_data = inject_test_error(
        original_data,
        case_id
    )

    context = analyze_project()

    experiment_id = (
        datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )
        + "_" + case_id
    )

    experiment_directory = (
        REPAIR_RUNS_DIR /
        f"experiment_{experiment_id}"
    )

    experiment_directory.mkdir(
        parents=True,
        exist_ok=False
    )

    backup_directory = (
        experiment_directory /
        "original_active_tests"
    )

    backup_directory.mkdir()

    report_backup = (
        experiment_directory /
        "original_reports"
    )

    report_backup.mkdir()

    existing_files = list(
        GENERATED_TEST_DIR.glob("*.java")
    )

    # Back up original active tests.

    for file in existing_files:

        shutil.copy2(
            file,
            backup_directory / file.name
        )

    # Back up reports that the repair loop replaces.

    report_names = [
        "execution.log",
        "evaluation.json"
    ]

    for filename in report_names:

        source = REPORTS_DIR / filename

        if source.exists():

            shutil.copy2(
                source,
                report_backup / filename
            )

    (
        experiment_directory /
        "injected_tests.json"
    ).write_text(
        json.dumps(
            corrupted_data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    try:

        # Remove active files only after backup.

        for file in existing_files:

            file.unlink()

        result = run_repair_loop(
            context,
            corrupted_data
        )

        result["case_id"] = case_id

        result["case_name"] = (
            REPAIR_CASES[case_id]["name"]
        )

        result["expected_behavior"] = (
            "MANUAL_REVIEW_REQUIRED"
            if case_id == "R06"
            else "SUCCESS"
        )

        result["experiment_passed"] = (
            result["final_status"]
            == result["expected_behavior"]
        )

        (
            experiment_directory /
            "experiment_result.json"
        ).write_text(
            json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

    finally:

        # Restore the original active suite.

        for file in GENERATED_TEST_DIR.glob("*.java"):

            file.unlink()

        for file in backup_directory.glob("*.java"):

            shutil.copy2(
                file,
                GENERATED_TEST_DIR / file.name
            )

        # Restore previous reports.

        for filename in report_names:

            destination = REPORTS_DIR / filename

            destination.unlink(missing_ok=True)

            source = report_backup / filename

            if source.exists():

                shutil.copy2(
                    source,
                    destination
                )

        print(
            "[EXPERIMENT] Original tests restored"
        )

    print(
        "[EXPERIMENT] Results:",
        experiment_directory
    )

    return result


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--case",
        required=True,
        choices=list(REPAIR_CASES.keys())
    )

    args = parser.parse_args()

    run_experiment(args.case)
