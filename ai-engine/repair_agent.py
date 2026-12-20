
import json
import time

from openai import OpenAI

from config import (
    GROQ_API_KEY,
    GROQ_BASE_URL,
    REPAIR_MODEL,
    REPAIR_REASONING_EFFORT,
    REPAIR_MAX_COMPLETION_TOKENS,
    PROMPTS_DIR
)


def build_repair_context(context):

    allowed_packages = {
        "service",
        "repository",
        "entity",
        "client",
        "exception",
        "dto"
    }

    excluded_files = {
        "GlobalExceptionHandler.java",
        "OrderResponse.java",
        "CreateOrderRequest.java",
        "PaymentClientImpl.java",
        "NotificationClientImpl.java"
    }

    selected_sources = {}

    for path, content in context[
        "source_files"
    ].items():

        parts = path.replace("\\", "/").split("/")

        package = parts[-2]

        filename = parts[-1]

        if (
            package in allowed_packages
            and filename not in excluded_files
        ):

            selected_sources[path] = content

    return {
        "project_name": context["project_name"],
        "source_files": selected_sources,
        "requirements": context["requirements"],
        "test_support": context["test_support"]
    }


def repair_tests(
    context,
    generated_data,
    diagnosis,
    attempt_directory
):

    prompt = (
        PROMPTS_DIR / "repair_tests.txt"
    ).read_text(encoding="utf-8")

    repair_context = build_repair_context(
        context
    )

    payload = {
        "application_context": repair_context,
        "generated_files": generated_data["files"],
        "diagnosis": diagnosis
    }

    user_prompt = (
        "Repair the following generated tests. "
        "Return a valid JSON object.\n\n"
        + json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":")
        )
    )

    attempt_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    (
        attempt_directory / "repair_input.json"
    ).write_text(
        json.dumps(
            payload,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    (
        attempt_directory / "repair_prompt.txt"
    ).write_text(
        prompt,
        encoding="utf-8"
    )

    client = OpenAI(
        api_key=GROQ_API_KEY,
        base_url=GROQ_BASE_URL,
        timeout=180,
        max_retries=0
    )

    print("[REPAIR] Model:", REPAIR_MODEL)

    print("[REPAIR] Requesting correction...")

    start_time = time.perf_counter()

    response = client.chat.completions.create(
        model=REPAIR_MODEL,
        reasoning_effort=REPAIR_REASONING_EFFORT,
        temperature=0.2,
        max_completion_tokens=(
            REPAIR_MAX_COMPLETION_TOKENS
        ),
        response_format={
            "type": "json_object"
        },
        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    elapsed = time.perf_counter() - start_time

    choice = response.choices[0]

    content = choice.message.content

    metadata = {
        "model": REPAIR_MODEL,
        "temperature": 0.2,
        "reasoning_effort": REPAIR_REASONING_EFFORT,
        "finish_reason": choice.finish_reason,
        "repair_time_seconds": round(elapsed, 3),
        "usage": (
            response.usage.model_dump()
            if response.usage
            else {}
        )
    }

    (
        attempt_directory / "repair_metadata.json"
    ).write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )

    (
        attempt_directory / "raw_repair_response.txt"
    ).write_text(
        content or "",
        encoding="utf-8"
    )

    if not content:

        raise RuntimeError(
            "Empty repair response"
        )

    if choice.finish_reason == "length":

        raise RuntimeError(
            "Repair response was truncated"
        )

    result = json.loads(content)

    if not result.get("files"):

        raise RuntimeError(
            result.get(
                "reason",
                "No corrected files returned"
            )
        )

    corrected_data = {
        **generated_data,
        "files": result["files"]
    }

    (
        attempt_directory / "repair_changes.json"
    ).write_text(
        json.dumps(
            result.get("changes", []),
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    (
        attempt_directory / "corrected_tests.json"
    ).write_text(
        json.dumps(
            corrected_data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        "[REPAIR] Correction generated in",
        round(elapsed, 3),
        "seconds"
    )

    return corrected_data, metadata
