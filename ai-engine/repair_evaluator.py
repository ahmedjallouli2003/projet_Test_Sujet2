
import json


def evaluate_repair(
    history,
    final_status,
    total_time,
    output_directory
):

    repair_events = [
        event for event in history
        if event["event"] == "repair"
    ]

    total_tokens = 0

    prompt_tokens = 0

    completion_tokens = 0

    repair_time = 0

    for event in repair_events:

        metadata = event.get("metadata", {})

        usage = metadata.get("usage", {})

        total_tokens += usage.get(
            "total_tokens", 0
        )

        prompt_tokens += usage.get(
            "prompt_tokens", 0
        )

        completion_tokens += usage.get(
            "completion_tokens", 0
        )

        repair_time += metadata.get(
            "repair_time_seconds", 0
        )

    repair_required = len(repair_events) > 0

    repair_successful = (
        repair_required
        and final_status == "SUCCESS"
    )

    result = {
        "final_status": final_status,
        "repair_required": repair_required,
        "repair_successful": repair_successful,
        "repair_attempts": len(repair_events),
        "repair_success_rate": (
            100.0 if repair_successful else 0.0
        ) if repair_required else None,
        "total_repair_time_seconds": round(
            repair_time, 3
        ),
        "total_pipeline_time_seconds": round(
            total_time, 3
        ),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_repair_tokens": total_tokens,
        "history": history
    }

    output_file = (
        output_directory /
        "repair_evaluation.json"
    )

    output_file.write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\n" + "=" * 60)

    print("AUTOMATIC REPAIR EVALUATION")

    print("=" * 60)

    print(
        json.dumps(
            result,
            indent=4
        )
    )

    return result
