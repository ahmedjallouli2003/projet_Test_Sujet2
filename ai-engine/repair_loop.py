
import json
import re
import time
import shutil

from datetime import datetime

from pydantic import ValidationError

from config import (
    GENERATED_TEST_DIR,
    REPORTS_DIR,
    REPAIR_RUNS_DIR,
    MAX_REPAIR_ATTEMPTS
)

from validator import validate_and_save
from executor import execute_tests
from evaluator import evaluate_tests

from error_analyzer import (
    analyze_validation_error,
    analyze_execution_error
)

from repair_agent import repair_tests

from repair_evaluator import evaluate_repair


def save_json(path, data):

    path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def extract_test_methods(content):

    return set(
        re.findall(
            r"@Test\s+"
            r"(?:public\s+)?"
            r"void\s+(\w+)\s*\(",
            content
        )
    )


def count_assertions(content):

    return len(
        re.findall(
            r"\bassert[A-Z]\w*\s*\(",
            content
        )
    )


def verify_repair_integrity(
    original_data,
    corrected_data
):

    original_files = {
        file["filename"]: file["content"]
        for file in original_data["files"]
    }

    corrected_files = {
        file["filename"]: file["content"]
        for file in corrected_data["files"]
    }

    if (
        len(corrected_files)
        != len(corrected_data["files"])
    ):

        raise ValueError(
            "Duplicate filenames in repair"
        )

    if set(original_files) != set(corrected_files):

        raise ValueError(
            "Repair changed the list of test files"
        )

    for filename, original in original_files.items():

        corrected = corrected_files[filename]

        if (
            extract_test_methods(original)
            != extract_test_methods(corrected)
        ):

            raise ValueError(
                f"Test methods changed: {filename}"
            )

        if (
            count_assertions(corrected)
            < count_assertions(original)
        ):

            raise ValueError(
                f"Assertions removed: {filename}"
            )

        forbidden_patterns = [
            r"@Disabled\b",
            r"@Ignore\b",
            r"@Transactional\b",
            r"assertTrue\s*\(\s*true\s*\)",
            r"assertFalse\s*\(\s*false\s*\)"
        ]

        for pattern in forbidden_patterns:

            if re.search(pattern, corrected):

                raise ValueError(
                    f"Forbidden repair: {pattern}"
                )


def archive_execution(directory):

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    for filename in [
        "execution.log",
        "evaluation.json"
    ]:

        source = REPORTS_DIR / filename

        if source.exists():

            shutil.copy2(
                source,
                directory / filename
            )


def run_repair_loop(context, generated_data):

    # Protect the existing validated suite.

    existing_files = list(
        GENERATED_TEST_DIR.glob("*.java")
    )

    if existing_files:

        raise FileExistsError(
            "Generated test directory is not empty. "
            "Archive and remove existing tests first."
        )

    run_id = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_directory = (
        REPAIR_RUNS_DIR / run_id
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=False
    )

    start_time = time.perf_counter()

    history = []

    original_data = generated_data

    current_data = generated_data

    active_files = []

    final_status = "FAILED"

    save_json(
        output_directory / "initial_tests.json",
        original_data
    )

    save_json(
        output_directory / "project_context.json",
        context
    )

    try:

        for attempt in range(
            MAX_REPAIR_ATTEMPTS + 1
        ):

            print("\n" + "=" * 60)

            print(
                f"VALIDATION / EXECUTION "
                f"ATTEMPT {attempt}"
            )

            print("=" * 60)

            attempt_directory = (
                output_directory /
                f"attempt_{attempt:02d}"
            )

            attempt_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            save_json(
                attempt_directory / "tests.json",
                current_data
            )

            # Remove only files created by this loop.

            for file in active_files:

                file.unlink(missing_ok=True)

            active_files = []

            # Prevent stale reports.

            for filename in [
                "execution.log",
                "evaluation.json"
            ]:

                (
                    REPORTS_DIR / filename
                ).unlink(missing_ok=True)

            try:

                active_files = validate_and_save(
                    current_data
                )

            except (ValidationError, ValueError) as error:

                diagnosis = analyze_validation_error(
                    error
                )

            else:

                # Mandatory review before executing
                # any newly generated Java code.

                confirmation = input(
                    "\nReview the Java test files. "
                    "Execute? (yes/no): "
                )

                if confirmation.strip().lower() != "yes":

                    final_status = "CANCELLED"

                    break

                execution = execute_tests()

                evaluation = evaluate_tests(
                    execution
                )

                archive_execution(
                    attempt_directory
                )

                tests = evaluation.get(
                    "total_tests",
                    evaluation.get("tests", 0)
                )

                passed = evaluation.get(
                    "passed",
                    evaluation.get("passed_tests", 0)
                )

                expected_tests = sum(
                    len(
                        extract_test_methods(
                            file["content"]
                        )
                    )
                    for file in current_data["files"]
                )

                if (
                    execution["success"]
                    and expected_tests > 0
                    and tests == expected_tests
                    and passed == expected_tests
                ):

                    final_status = "SUCCESS"

                    history.append({
                        "event": "execution",
                        "attempt": attempt,
                        "status": "SUCCESS",
                        "evaluation": evaluation
                    })

                    save_json(
                        output_directory /
                        "final_tests.json",
                        current_data
                    )

                    break

                diagnosis = analyze_execution_error()

            # Archive diagnosis.

            save_json(
                attempt_directory /
                "diagnosis.json",
                diagnosis
            )

            history.append({
                "event": "diagnosis",
                "attempt": attempt,
                **diagnosis
            })

            print(
                "[LOOP] Error type:",
                diagnosis["error_type"]
            )

            if not diagnosis["repairable"]:

                final_status = "MANUAL_REVIEW_REQUIRED"

                break

            if attempt >= MAX_REPAIR_ATTEMPTS:

                final_status = "MAX_ATTEMPTS_REACHED"

                break

            repair_directory = (
                output_directory /
                f"repair_{attempt + 1:02d}"
            )

            repair_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            repair_event = {
                "event": "repair",
                "attempt": attempt + 1
            }

            history.append(repair_event)

            try:

                corrected_data, metadata = repair_tests(
                    context,
                    current_data,
                    diagnosis,
                    repair_directory
                )

                repair_event["metadata"] = metadata

                verify_repair_integrity(
                    original_data,
                    corrected_data
                )

                if (
                    corrected_data["files"]
                    == current_data["files"]
                ):

                    raise ValueError(
                        "Repair did not change the code"
                    )

                current_data = corrected_data

                repair_event["status"] = "ACCEPTED"

            except Exception as error:

                repair_event["status"] = "REJECTED"

                repair_event["error"] = str(error)

                metadata_file = (
                    repair_directory /
                    "repair_metadata.json"
                )

                if metadata_file.exists():

                    repair_event["metadata"] = (
                        json.loads(
                            metadata_file.read_text(
                                encoding="utf-8"
                            )
                        )
                    )

                final_status = "REPAIR_REJECTED"

                print("[LOOP]", error)

                break

            save_json(
                output_directory / "progress.json",
                history
            )

    except Exception as error:

        final_status = "PIPELINE_ERROR"

        history.append({
            "event": "pipeline_error",
            "error": str(error)
        })

        print("[LOOP] Pipeline error:", error)

    finally:

        total_time = (
            time.perf_counter() - start_time
        )

        result = evaluate_repair(
            history,
            final_status,
            total_time,
            output_directory
        )

        print(
            "\nResults directory:",
            output_directory
        )

    return result
