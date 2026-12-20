
import subprocess
import os
import time

from config import SPRING_PROJECT, REPORTS_DIR


def execute_tests():

    if os.name == "nt":

        command = [
            "cmd.exe",
            "/c",
            "mvnw.cmd",
            "clean",
            "verify",
            "-Dit.test=*GeneratedIT"
        ]

    else:

        command = [
            "./mvnw",
            "clean",
            "verify",
            "-Dit.test=*GeneratedIT"
        ]

    print("[EXECUTOR] Running integration tests...")

    start_time = time.perf_counter()

    # Avoid passing API credentials to generated tests.

    environment = os.environ.copy()

    environment.pop("GROQ_API_KEY", None)

    environment.pop("OPENROUTER_API_KEY", None)

    environment.pop("LLM_MODEL", None)

    environment.pop("LLM_REASONING_EFFORT", None)

    result = subprocess.run(
        command,
        cwd=SPRING_PROJECT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
        env=environment
    )

    elapsed = time.perf_counter() - start_time

    logs = result.stdout + "\n" + result.stderr

    log_file = REPORTS_DIR / "execution.log"

    log_file.write_text(
        logs,
        encoding="utf-8"
    )

    print(logs)

    return {
        "success": result.returncode == 0,
        "return_code": result.returncode,
        "execution_time_seconds": elapsed
    }
