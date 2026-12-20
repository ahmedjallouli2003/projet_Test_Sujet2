
import re

from config import REPORTS_DIR


def analyze_validation_error(exception):

    return {
        "error_type": "VALIDATION_ERROR",
        "repairable": True,
        "message": str(exception),
        "errors": [str(exception)]
    }


def analyze_execution_error():

    log_file = REPORTS_DIR / "execution.log"

    if not log_file.exists():

        return {
            "error_type": "UNKNOWN_ERROR",
            "repairable": False,
            "errors": ["Execution log not found"]
        }

    log = log_file.read_text(
        encoding="utf-8",
        errors="replace"
    )

    # Remove ANSI terminal formatting.

    log = re.sub(
        r"\x1b\[[0-9;]*m",
        "",
        log
    )

    lower_log = log.lower()

    infrastructure_patterns = [
        "could not find a valid docker environment",
        "dockerdesktoplinuxengine",
        "connection refused",
        "containerlaunchException".lower(),
        "could not resolve dependencies",
        "could not transfer artifact",
        "failed to connect to docker"
    ]

    for pattern in infrastructure_patterns:

        if pattern in lower_log:

            return {
                "error_type": "INFRASTRUCTURE_ERROR",
                "repairable": False,
                "errors": [pattern]
            }

    lines = log.splitlines()

    # Extract Maven compilation errors.

    compilation_errors = []

    for index, line in enumerate(lines):

        if (
            "[ERROR]" in line
            and ".java:[" in line
        ):

            error_block = [line]

            for following in lines[index + 1:index + 5]:

                if (
                    "symbol:" in following
                    or "location:" in following
                    or "required:" in following
                    or "found:" in following
                    or "reason:" in following
                ):

                    error_block.append(following)

                else:
                    break

            compilation_errors.append(
                "\n".join(error_block)
            )

    if compilation_errors:

        unique_errors = list(
            dict.fromkeys(compilation_errors)
        )

        generated_only = all(
            re.search(
                r"[/\\]generated[/\\]",
                error
            )
            for error in unique_errors
        )

        return {
            "error_type": "COMPILATION_ERROR",
            "repairable": generated_only,
            "errors": unique_errors[:15]
        }

    if (
        "AssertionFailedError" in log
        or "WantedButNotInvoked" in log
        or "TooManyActualInvocations" in log
        or "ArgumentsAreDifferent" in log
    ):

        return {
            "error_type": "ASSERTION_FAILURE",
            "repairable": False,
            "errors": [
                line for line in lines
                if "[ERROR]" in line
            ][:15]
        }

    if re.search(
        r"Errors:\s*[1-9]\d*",
        log
    ):

        return {
            "error_type": "TEST_RUNTIME_ERROR",
            "repairable": False,
            "errors": [
                line for line in lines
                if "[ERROR]" in line
            ][:15]
        }

    return {
        "error_type": "UNKNOWN_ERROR",
        "repairable": False,
        "errors": [
            line for line in lines
            if "[ERROR]" in line
        ][:15]
    }


if __name__ == "__main__":

    import json

    print(
        json.dumps(
            analyze_execution_error(),
            indent=4
        )
    )
