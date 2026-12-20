
import json
import time

from openai import OpenAI

from config import (
    GROQ_API_KEY,
    GROQ_BASE_URL,
    LLM_MODEL,
    LLM_REASONING_EFFORT,
    REPORTS_DIR,
    PROMPTS_DIR
)


def generate_tests(context):

    client = OpenAI(
        api_key=GROQ_API_KEY,
        base_url=GROQ_BASE_URL,
        timeout=180
    )

    prompt_path = (
        PROMPTS_DIR / "generate_tests.txt"
    )

    system_prompt = prompt_path.read_text(
        encoding="utf-8"
    )

    system_prompt += (
        "\n\nIMPORTANT: Return your response "
        "as a valid JSON object. Output JSON "
        "only, without Markdown or additional "
        "explanations."
    )

    user_prompt = (
        "Analyze the following Spring Boot "
        "application and generate integration tests. "
        "Return the result as a valid JSON object "
        "following the required schema.\n\n"
        + json.dumps(
            context,
            ensure_ascii=False
        )
    )

    print("[GENERATOR] Model:", LLM_MODEL)

    print(
        "[GENERATOR] Reasoning effort:",
        LLM_REASONING_EFFORT
    )

    print("[GENERATOR] Generating tests...")

    start_time = time.perf_counter()

    response = client.chat.completions.create(
        model=LLM_MODEL,
        reasoning_effort=LLM_REASONING_EFFORT,
        temperature=0.5,
        max_completion_tokens=16384,
        response_format={
            "type": "json_object"
        },
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    generation_time = (
        time.perf_counter() - start_time
    )

    choice = response.choices[0]

    content = choice.message.content

    (REPORTS_DIR / "raw_response.txt").write_text(
        content or "",
        encoding="utf-8"
    )

    if not content:
        raise RuntimeError(
            "Empty LLM response"
        )

    if choice.finish_reason == "length":
        raise RuntimeError(
            "LLM response was truncated"
        )

    result = json.loads(content)

    (REPORTS_DIR / "generated_tests.json").write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    metadata = {
        "provider": "Groq",
        "model": LLM_MODEL,
        "reasoning_effort": LLM_REASONING_EFFORT,
        "temperature": 0.5,
        "max_completion_tokens": 16384,
        "finish_reason": choice.finish_reason,
        "generation_time_seconds": round(
            generation_time,
            3
        ),
        "usage": (
            response.usage.model_dump()
            if response.usage
            else {}
        )
    }

    (REPORTS_DIR / "generation_metadata.json").write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )

    print(
        "[GENERATOR] Generation completed in",
        round(generation_time, 3),
        "seconds"
    )

    return result
