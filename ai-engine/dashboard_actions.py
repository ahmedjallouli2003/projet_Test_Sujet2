
import json
import shutil

from datetime import datetime

from analyzer import analyze_project
from generator import generate_tests
from validator import validate_and_save
from executor import execute_tests
from evaluator import evaluate_tests

from config import (
    PROJECT_ROOT,
    SPRING_PROJECT,
    GENERATED_TEST_DIR,
    REPORTS_DIR
)


DASHBOARD_RUNS_DIR = (
    PROJECT_ROOT /
    "experiments" /
    "dashboard_runs"
)

DASHBOARD_RUNS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def save_json(path, data):

    path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def create_run_directory():

    run_id = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    directory = DASHBOARD_RUNS_DIR / run_id

    directory.mkdir(
        parents=True,
        exist_ok=False
    )

    return directory


def analyze_application():

    return analyze_project()


def generate_application_tests(context):

    run_directory = create_run_directory()

    save_json(
        run_directory / "project_context.json",
        context
    )

    data = generate_tests(context)

    save_json(
        run_directory / "generated_tests.json",
        data
    )

    for filename in [
        "generation_metadata.json",
        "raw_response.txt"
    ]:

        source = REPORTS_DIR / filename

        if source.exists():

            shutil.copy2(
                source,
                run_directory / filename
            )

    return data, run_directory


def run_generated_tests(data, run_directory):

    run_directory = run_directory.resolve()

    backup_directory = (
        run_directory / "original_active_tests"
    )

    backup_directory.mkdir(exist_ok=False)

    report_backup = (
        run_directory / "original_reports"
    )

    report_backup.mkdir(exist_ok=False)

    existing_files = list(
        GENERATED_TEST_DIR.glob("*.java")
    )

    report_names = [
        "execution.log",
        "evaluation.json"
    ]

    for file in existing_files:

        shutil.copy2(
            file,
            backup_directory / file.name
        )

    for filename in report_names:

        source = REPORTS_DIR / filename

        if source.exists():

            shutil.copy2(
                source,
                report_backup / filename
            )

    try:

        for file in existing_files:

            file.unlink()

        for filename in report_names:

            (
                REPORTS_DIR / filename
            ).unlink(missing_ok=True)

        generated_files = validate_and_save(data)

        generated_directory = (
            run_directory / "generated"
        )

        generated_directory.mkdir(exist_ok=True)

        for file in generated_files:

            shutil.copy2(
                file,
                generated_directory / file.name
            )

        execution = execute_tests()

        evaluation = evaluate_tests(execution)

        save_json(
            run_directory / "evaluation.json",
            evaluation
        )

        save_json(
            run_directory / "execution.json",
            execution
        )

        for filename in report_names:

            source = REPORTS_DIR / filename

            if source.exists():

                shutil.copy2(
                    source,
                    run_directory / filename
                )

        target = SPRING_PROJECT / "target"

        for source, name in [
            (
                target / "failsafe-reports",
                "failsafe-reports"
            ),
            (
                target / "site" / "jacoco",
                "jacoco"
            )
        ]:

            if source.exists():

                shutil.copytree(
                    source,
                    run_directory / name,
                    dirs_exist_ok=True
                )

        return evaluation

    finally:

        for file in GENERATED_TEST_DIR.glob("*.java"):

            file.unlink()

        for file in backup_directory.glob("*.java"):

            shutil.copy2(
                file,
                GENERATED_TEST_DIR / file.name
            )

        for filename in report_names:

            destination = REPORTS_DIR / filename

            destination.unlink(missing_ok=True)

            source = report_backup / filename

            if source.exists():

                shutil.copy2(
                    source,
                    destination
                )
