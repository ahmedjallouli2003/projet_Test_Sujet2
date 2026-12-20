
from openai import OpenAI

from config import (
    GROQ_API_KEY,
    GROQ_BASE_URL,
    LLM_MODEL,
    LLM_REASONING_EFFORT
)

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing")

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url=GROQ_BASE_URL
)

response = client.chat.completions.create(
    model=LLM_MODEL,

    messages=[
        {
            "role": "user",
            "content": (
                "Explain the difference between "
                "unit testing and integration testing "
                "in Spring Boot in three sentences."
            )
        }
    ],

    reasoning_effort=LLM_REASONING_EFFORT,

    max_completion_tokens=2048,

    temperature=0.5
)

print("Model:", response.model)

print("\nResponse:")

print(response.choices[0].message.content)

print("\nToken usage:")

print(response.usage)
