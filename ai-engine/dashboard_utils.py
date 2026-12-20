
import json
from pathlib import Path

import pandas as pd

from config import PROJECT_ROOT, REPORTS_DIR


EXPERIMENTS_DIR = PROJECT_ROOT / "experiments"

BASELINE_DIR = EXPERIMENTS_DIR / "EXP-01"

MUTATION_DIR = EXPERIMENTS_DIR / "mutation_runs"

STABILITY_DIR = EXPERIMENTS_DIR / "stability_runs"

REPAIR_DIR = EXPERIMENTS_DIR / "repair_runs"


def load_json(path):

    path = Path(path)

    if not path.exists():
        return {}

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def load_csv(path):

    path = Path(path)

    if not path.exists():
        return pd.DataFrame()

    return pd.read_csv(path)


def find_latest_file(directory, filename):

    directory = Path(directory)

    if not directory.exists():
        return None

    files = list(directory.rglob(filename))

    if not files:
        return None

    return max(
        files,
        key=lambda file: file.stat().st_mtime
    )


def load_baseline():

    return load_json(
        BASELINE_DIR / "evaluation.json"
    )


def load_generation_metadata():

    return load_json(
        BASELINE_DIR / "generation_metadata.json"
    )


def load_generated_tests():

    return load_json(
        BASELINE_DIR / "generated_tests.json"
    )


def load_current_evaluation():

    return load_json(
        REPORTS_DIR / "evaluation.json"
    )


def load_mutation_results():

    path = find_latest_file(
        MUTATION_DIR,
        "mutation_results.json"
    )

    return load_json(path) if path else {}


def load_stability_results():

    path = find_latest_file(
        STABILITY_DIR,
        "stability_results.json"
    )

    return load_json(path) if path else {}


def load_stability_summary():

    path = find_latest_file(
        STABILITY_DIR,
        "stability_summary.csv"
    )

    return load_csv(path) if path else pd.DataFrame()


def load_repair_results():

    return load_json(
        REPAIR_DIR / "repair_benchmark.json"
    )


def load_repair_dataframe():

    return load_csv(
        REPAIR_DIR / "repair_benchmark.csv"
    )


def get_available_reports():

    files = []

    for directory in [
        REPORTS_DIR,
        EXPERIMENTS_DIR
    ]:

        if not directory.exists():
            continue

        for file in directory.rglob("*"):

            if (
                file.is_file()
                and file.suffix.lower()
                in {".json", ".csv", ".log", ".xml"}
            ):

                files.append(file)

    return sorted(files)


def coverage_dataframe(evaluation):

    coverage = evaluation.get(
        "coverage", {}
    )

    return pd.DataFrame([
        {
            "Metric": metric.title(),
            "Coverage": value
        }
        for metric, value in coverage.items()
    ])
