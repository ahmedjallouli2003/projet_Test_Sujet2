
import csv
import json
import statistics

from config import REPAIR_RUNS_DIR


def main():

    results = []

    for file in sorted(
        REPAIR_RUNS_DIR.glob(
            "experiment_*/experiment_result.json"
        )
    ):

        result = json.loads(
            file.read_text(encoding="utf-8")
        )

        results.append(result)

    if not results:

        print("No repair experiments found")

        return

    repair_cases = [
        result for result in results
        if result["case_id"] != "R06"
    ]

    control_cases = [
        result for result in results
        if result["case_id"] == "R06"
    ]

    successful = [
        result for result in repair_cases
        if result["repair_successful"]
    ]

    summary = {
        "total_experiments": len(results),
        "repair_cases": len(repair_cases),
        "successful_repairs": len(successful),
        "repair_success_rate": round(
            len(successful) / len(repair_cases) * 100,
            2
        ) if repair_cases else None,
        "average_repair_attempts": round(
            statistics.mean(
                result["repair_attempts"]
                for result in repair_cases
            ),
            2
        ) if repair_cases else None,
        "average_repair_time_seconds": round(
            statistics.mean(
                result["total_repair_time_seconds"]
                for result in repair_cases
            ),
            3
        ) if repair_cases else None,
        "total_repair_tokens": sum(
            result["total_repair_tokens"]
            for result in repair_cases
        ),
        "control_cases": len(control_cases),
        "successful_controls": sum(
            result["experiment_passed"]
            for result in control_cases
        )
    }

    output = {
        "summary": summary,
        "experiments": results
    }

    (
        REPAIR_RUNS_DIR /
        "repair_benchmark.json"
    ).write_text(
        json.dumps(output, indent=4),
        encoding="utf-8"
    )

    with (
        REPAIR_RUNS_DIR /
        "repair_benchmark.csv"
    ).open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        fields = [
            "case_id",
            "case_name",
            "final_status",
            "repair_successful",
            "repair_attempts",
            "total_repair_time_seconds",
            "total_repair_tokens",
            "experiment_passed"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore"
        )

        writer.writeheader()

        writer.writerows(results)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )


if __name__ == "__main__":

    main()
