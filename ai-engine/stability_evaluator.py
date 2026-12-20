
import os
import csv
import json
import time
import shutil
import argparse
import statistics
import subprocess
import xml.etree.ElementTree as ET

from datetime import datetime

from config import SPRING_PROJECT, PROJECT_ROOT


SUITES = {
    "manual": {
        "selector": "OrderServiceManualIT",
        "pattern": "TEST-*ManualIT.xml",
        "expected_tests": 7
    },
    "ai": {
        "selector": "*GeneratedIT",
        "pattern": "TEST-*GeneratedIT.xml",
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


def execute_run(suite_name, iteration, output_directory):

    suite = SUITES[suite_name]

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    selector = suite["selector"]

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
        f"\n[STABILITY] Suite: {suite_name} "
        f"| Iteration: {iteration}"
    )

    result = {
        "suite": suite_name,
        "iteration": iteration,
        "total_tests": 0,
        "passed": 0,
        "failures": 0,
        "errors": 0,
        "skipped": 0,
        "valid": False,
        "success": False,
        "testcases": [],
        "reason": None
    }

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

        result["reason"] = "Maven execution timeout"

        result["execution_time_seconds"] = round(
            time.perf_counter() - start_time,
            3
        )

        save_json(
            output_directory / "metrics.json",
            result
        )

        return result

    elapsed = time.perf_counter() - start_time

    result["execution_time_seconds"] = round(
        elapsed,
        3
    )

    result["return_code"] = process.returncode

    logs = process.stdout + "\n" + process.stderr

    (output_directory / "execution.log").write_text(
        logs,
        encoding="utf-8"
    )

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

    try:

        for report in reports_directory.glob(
            suite["pattern"]
        ):

            root = ET.parse(report).getroot()

            for testcase in root.findall("testcase"):

                name = testcase.attrib.get(
                    "name",
                    "unknown"
                )

                class_name = testcase.attrib.get(
                    "classname",
                    "unknown"
                )

                duration = float(
                    testcase.attrib.get("time", 0)
                )

                failure = testcase.find("failure")

                error = testcase.find("error")

                skipped = testcase.find("skipped")

                status = "PASSED"

                message = ""

                if failure is not None:

                    status = "FAILED"

                    message = failure.attrib.get(
                        "message", ""
                    )

                elif error is not None:

                    status = "ERROR"

                    message = error.attrib.get(
                        "message", ""
                    )

                elif skipped is not None:

                    status = "SKIPPED"

                result["testcases"].append({
                    "name": name,
                    "class": class_name,
                    "status": status,
                    "duration_seconds": duration,
                    "message": message
                })

    except (ET.ParseError, ValueError) as error:

        result["reason"] = str(error)

        save_json(
            output_directory / "metrics.json",
            result
        )

        return result

    cases = result["testcases"]

    result["total_tests"] = len(cases)

    result["passed"] = sum(
        case["status"] == "PASSED"
        for case in cases
    )

    result["failures"] = sum(
        case["status"] == "FAILED"
        for case in cases
    )

    result["errors"] = sum(
        case["status"] == "ERROR"
        for case in cases
    )

    result["skipped"] = sum(
        case["status"] == "SKIPPED"
        for case in cases
    )

    # Validate the experiment.

    if result["total_tests"] != suite["expected_tests"]:

        result["reason"] = "Unexpected test count"

    elif result["skipped"] > 0:

        result["reason"] = "Skipped tests detected"

    elif result["errors"] > 0:

        result["reason"] = (
            "Execution errors require manual review"
        )

    elif (
        process.returncode != 0
        and result["failures"] == 0
    ):

        result["reason"] = (
            "Build failed without assertion failures"
        )

    else:

        result["valid"] = True

        result["success"] = (
            result["failures"] == 0
            and process.returncode == 0
        )

    save_json(
        output_directory / "metrics.json",
        result
    )

    print(
        f"[RESULT] "
        f"Passed: {result['passed']} | "
        f"Failures: {result['failures']} | "
        f"Errors: {result['errors']} | "
        f"Valid: {result['valid']} | "
        f"Time: {elapsed:.2f}s"
    )

    return result


def calculate_metrics(runs):

    valid_runs = [
        run for run in runs
        if run["valid"]
    ]

    successful_runs = [
        run for run in valid_runs
        if run["success"]
    ]

    total_tests = sum(
        run["total_tests"]
        for run in valid_runs
    )

    passed_tests = sum(
        run["passed"]
        for run in valid_runs
    )

    failed_tests = sum(
        run["failures"]
        for run in valid_runs
    )

    durations = [
        run["execution_time_seconds"]
        for run in valid_runs
    ]

    test_history = {}

    for run in valid_runs:

        for testcase in run["testcases"]:

            test_id = (
                testcase["class"]
                + "."
                + testcase["name"]
            )

            if test_id not in test_history:

                test_history[test_id] = []

            test_history[test_id].append(
                testcase["status"]
            )

    flaky_tests = []

    consistently_failing_tests = []

    individual_results = []

    for test_id, statuses in test_history.items():

        passed = statuses.count("PASSED")

        failed = statuses.count("FAILED")

        is_flaky = passed > 0 and failed > 0

        if is_flaky:

            flaky_tests.append(test_id)

        if failed > 0 and passed == 0:

            consistently_failing_tests.append(test_id)

        individual_results.append({
            "test": test_id,
            "executions": len(statuses),
            "passed": passed,
            "failed": failed,
            "flaky": is_flaky,
            "pass_rate": round(
                passed / len(statuses) * 100,
                2
            )
        })

    unique_tests = len(test_history)

    metrics = {
        "total_runs": len(runs),
        "valid_runs": len(valid_runs),
        "invalid_runs": len(runs) - len(valid_runs),
        "successful_runs": len(successful_runs),
        "total_test_executions": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "unique_tests": unique_tests,

        "test_pass_rate": round(
            passed_tests / total_tests * 100,
            2
        ) if total_tests else None,

        "suite_stability_rate": round(
            len(successful_runs) / len(valid_runs) * 100,
            2
        ) if valid_runs else None,

        "flaky_test_count": len(flaky_tests),

        "flaky_test_rate": round(
            len(flaky_tests) / unique_tests * 100,
            2
        ) if unique_tests and len(valid_runs) >= 2 else None,

        "flaky_tests": flaky_tests,

        "consistently_failing_tests": (
            consistently_failing_tests
        ),

        "average_execution_time": round(
            statistics.mean(durations),
            3
        ) if durations else None,

        "median_execution_time": round(
            statistics.median(durations),
            3
        ) if durations else None,

        "min_execution_time": min(
            durations
        ) if durations else None,

        "max_execution_time": max(
            durations
        ) if durations else None,

        "standard_deviation": round(
            statistics.pstdev(durations),
            3
        ) if len(durations) >= 2 else None,

        "individual_tests": individual_results
    }

    return metrics


def export_results(all_runs, output_directory):

    summary = {}

    for suite_name in SUITES:

        suite_runs = [
            run for run in all_runs
            if run["suite"] == suite_name
        ]

        summary[suite_name] = calculate_metrics(
            suite_runs
        )

    save_json(
        output_directory / "stability_results.json",
        {
            "summary": summary,
            "runs": all_runs
        }
    )

    with (
        output_directory / "stability_results.csv"
    ).open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        fields = [
            "suite",
            "iteration",
            "total_tests",
            "passed",
            "failures",
            "errors",
            "skipped",
            "valid",
            "success",
            "execution_time_seconds",
            "reason"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore"
        )

        writer.writeheader()

        writer.writerows(all_runs)

    with (
        output_directory / "stability_summary.csv"
    ).open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Metric",
            "Manual",
            "AI"
        ])

        for key in summary["manual"]:

            manual_value = summary["manual"][key]

            ai_value = summary["ai"][key]

            if isinstance(manual_value, (list, dict)):

                continue

            writer.writerow([
                key,
                manual_value,
                ai_value
            ])

    print("\n" + "=" * 60)

    print("FINAL STABILITY RESULTS")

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
        "--runs",
        type=int,
        default=20,
        help="Number of repetitions per suite"
    )

    args = parser.parse_args()

    if args.runs < 2:

        parser.error(
            "At least two repetitions are required"
        )

    run_id = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_directory = (
        PROJECT_ROOT /
        "experiments" /
        "stability_runs" /
        run_id
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=False
    )

    print("=" * 60)

    print("SMARTORDER STABILITY EVALUATOR")

    print("=" * 60)

    print("Repetitions per suite:", args.runs)

    print("Total Maven executions:", args.runs * 2)

    all_runs = []

    for iteration in range(1, args.runs + 1):

        print("\n" + "=" * 60)

        print(
            f"ITERATION {iteration}/{args.runs}"
        )

        print("=" * 60)

        # Alternate execution order.

        suite_order = (
            ["manual", "ai"]
            if iteration % 2 == 1
            else ["ai", "manual"]
        )

        for suite_name in suite_order:

            result = execute_run(
                suite_name,
                iteration,
                output_directory /
                suite_name /
                f"run_{iteration:02d}"
            )

            all_runs.append(result)

            save_json(
                output_directory / "progress.json",
                all_runs
            )

    export_results(
        all_runs,
        output_directory
    )


if __name__ == "__main__":

    main()
