
import os
import csv
import json
import time
import shutil
import argparse
import subprocess
import xml.etree.ElementTree as ET

from datetime import datetime
from pathlib import Path

from config import (
    SPRING_PROJECT,
    PROJECT_ROOT
)

from fault_injector import (
    load_faults,
    inject_fault
)


SUITES = {
    "manual": {
        "selector": "OrderServiceManualIT",
        "expected_tests": 7
    },
    "ai": {
        "selector": "*GeneratedIT",
        "expected_tests": 8
    }
}


def save_json(path, data):

    path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def execute_suite(suite_name, output_directory):

    suite = SUITES[suite_name]

    selector = suite["selector"]

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    if os.name == "nt":

        command = [
            "cmd.exe",
            "/c",
            "mvnw.cmd",
            "clean",
            "verify",
            f"-Dit.test={selector}"
        ]

    else:

        command = [
            "./mvnw",
            "clean",
            "verify",
            f"-Dit.test={selector}"
        ]

    environment = os.environ.copy()

    for key in [
        "GROQ_API_KEY",
        "OPENROUTER_API_KEY",
        "LLM_MODEL",
        "LLM_REASONING_EFFORT"
    ]:

        environment.pop(key, None)

    print(
        f"[EXECUTOR] Running {suite_name} tests"
    )

    start_time = time.perf_counter()

    try:

        process = subprocess.run(
            command,
            cwd=SPRING_PROJECT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
            env=environment
        )

    except subprocess.TimeoutExpired:

        metrics = {
            "suite": suite_name,
            "status": "INVALID",
            "reason": "Execution timeout"
        }

        save_json(
            output_directory / "metrics.json",
            metrics
        )

        return metrics

    elapsed = time.perf_counter() - start_time

    logs = process.stdout + "\n" + process.stderr

    (output_directory / "execution.log").write_text(
        logs,
        encoding="utf-8"
    )

    metrics = {
        "suite": suite_name,
        "total_tests": 0,
        "passed": 0,
        "failures": 0,
        "errors": 0,
        "skipped": 0,
        "failed_tests": [],
        "error_tests": [],
        "execution_time_seconds": round(elapsed, 3),
        "return_code": process.returncode,
        "status": None
    }

    reports_directory = (
        SPRING_PROJECT /
        "target/failsafe-reports"
    )

    if reports_directory.exists():

        shutil.copytree(
            reports_directory,
            output_directory / "failsafe-reports",
            dirs_exist_ok=True
        )

    report_pattern = (
        "TEST-*ManualIT.xml"
        if suite_name == "manual"
        else "TEST-*GeneratedIT.xml"
    )

    try:

        for report in reports_directory.glob(
            report_pattern
        ):

            root = ET.parse(report).getroot()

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

            for testcase in root.findall("testcase"):

                name = testcase.attrib.get(
                    "name",
                    "unknown"
                )

                failure = testcase.find("failure")

                error = testcase.find("error")

                if failure is not None:

                    metrics["failed_tests"].append({
                        "name": name,
                        "message": failure.attrib.get(
                            "message", ""
                        )
                    })

                if error is not None:

                    metrics["error_tests"].append({
                        "name": name,
                        "message": error.attrib.get(
                            "message", ""
                        )
                    })

    except (ET.ParseError, ValueError) as error:

        metrics["status"] = "INVALID"

        metrics["reason"] = str(error)

        save_json(
            output_directory / "metrics.json",
            metrics
        )

        return metrics

    metrics["passed"] = (
        metrics["total_tests"]
        - metrics["failures"]
        - metrics["errors"]
        - metrics["skipped"]
    )

    # Classification of the experiment.

    if metrics["total_tests"] != suite["expected_tests"]:

        metrics["status"] = "INVALID"

        metrics["reason"] = "Unexpected test count"

    elif metrics["skipped"] > 0:

        metrics["status"] = "INVALID"

        metrics["reason"] = "Skipped tests"

    elif metrics["errors"] > 0:

        metrics["status"] = "REVIEW_REQUIRED"

        metrics["reason"] = (
            "Test errors require manual analysis"
        )

    elif metrics["failures"] > 0:

        metrics["status"] = "KILLED"

    elif process.returncode == 0:

        metrics["status"] = "SURVIVED"

    else:

        metrics["status"] = "INVALID"

        metrics["reason"] = "Build failed without test failures"

    coverage_directory = (
        SPRING_PROJECT / "target/site/jacoco"
    )

    if coverage_directory.exists():

        shutil.copytree(
            coverage_directory,
            output_directory / "jacoco",
            dirs_exist_ok=True
        )

    save_json(
        output_directory / "metrics.json",
        metrics
    )

    print(
        f"[RESULT] {suite_name}: "
        f"{metrics['status']} | "
        f"Failures: {metrics['failures']} | "
        f"Errors: {metrics['errors']}"
    )

    return metrics


def verify_baseline(output_directory):

    print("\n[BASELINE] Checking original application")

    for suite_name in SUITES:

        result = execute_suite(
            suite_name,
            output_directory / suite_name
        )

        if result["status"] != "SURVIVED":

            raise RuntimeError(
                f"Original application failed "
                f"the {suite_name} baseline. "
                f"Check the archived logs."
            )

    print("[BASELINE] Both suites passed")


def calculate_mutation_score(results, suite_name):

    statuses = [
        result[suite_name]["status"]
        for result in results
    ]

    killed = statuses.count("KILLED")

    survived = statuses.count("SURVIVED")

    valid = killed + survived

    unresolved = len(statuses) - valid

    score = (
        round(killed / valid * 100, 2)
        if valid > 0
        else None
    )

    return {
        "total_faults": len(statuses),
        "killed": killed,
        "survived": survived,
        "valid_faults": valid,
        "unresolved": unresolved,
        "mutation_score": score
    }


def export_results(results, output_directory):

    summary = {
        "manual": calculate_mutation_score(
            results,
            "manual"
        ),
        "ai": calculate_mutation_score(
            results,
            "ai"
        )
    }

    save_json(
        output_directory / "mutation_results.json",
        {
            "summary": summary,
            "faults": results
        }
    )

    csv_file = (
        output_directory / "mutation_results.csv"
    )

    with csv_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Fault ID",
            "Fault Name",
            "Manual Status",
            "Manual Failures",
            "AI Status",
            "AI Failures"
        ])

        for result in results:

            writer.writerow([
                result["id"],
                result["name"],
                result["manual"]["status"],
                result["manual"].get("failures", ""),
                result["ai"]["status"],
                result["ai"].get("failures", "")
            ])

    print("\n" + "=" * 60)

    print("FINAL MUTATION TESTING RESULTS")

    print("=" * 60)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print("\nReports saved to:")

    print(output_directory)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--fault",
        help="Execute only one fault, e.g. F07"
    )

    args = parser.parse_args()

    faults = load_faults()

    if args.fault:

        faults = [
            fault for fault in faults
            if fault["id"] == args.fault
        ]

        if not faults:

            parser.error("Unknown fault ID")

    run_id = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_directory = (
        PROJECT_ROOT /
        "experiments" /
        "mutation_runs" /
        run_id
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=False
    )

    save_json(
        output_directory / "fault_catalog.json",
        faults
    )

    # Verify that the original application is correct.

    verify_baseline(
        output_directory / "baseline"
    )

    results = []

    for fault in faults:

        print("\n" + "=" * 60)

        print(
            f"{fault['id']} - {fault['name']}"
        )

        print("=" * 60)

        fault_directory = (
            output_directory / fault["id"]
        )

        fault_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        try:

            with inject_fault(
                fault,
                fault_directory
            ):

                manual_result = execute_suite(
                    "manual",
                    fault_directory / "manual"
                )

                ai_result = execute_suite(
                    "ai",
                    fault_directory / "ai"
                )

        except (ValueError, FileNotFoundError) as error:

            print("[INVALID MUTATION]", error)

            manual_result = {
                "status": "INVALID",
                "reason": str(error)
            }

            ai_result = {
                "status": "INVALID",
                "reason": str(error)
            }

        results.append({
            "id": fault["id"],
            "name": fault["name"],
            "description": fault["description"],
            "manual": manual_result,
            "ai": ai_result
        })

        # Save progress after every mutation.

        save_json(
            output_directory / "progress.json",
            results
        )

    # Confirm that all source modifications were restored.

    verify_baseline(
        output_directory / "restored_baseline"
    )

    export_results(
        results,
        output_directory
    )


if __name__ == "__main__":

    main()
