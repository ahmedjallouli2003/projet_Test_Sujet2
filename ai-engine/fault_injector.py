
import json
from contextlib import contextmanager

from config import BASE_DIR, SPRING_PROJECT


FAULTS_FILE = BASE_DIR / "faults.json"


def load_faults():

    with FAULTS_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        faults = json.load(file)

    print(
        f"[FAULT INJECTOR] {len(faults)} faults loaded"
    )

    return faults


@contextmanager
def inject_fault(fault, archive_directory):

    source_file = (
        SPRING_PROJECT / fault["file"]
    ).resolve()

    source_file.relative_to(
        SPRING_PROJECT.resolve()
    )

    if not source_file.exists():

        raise FileNotFoundError(source_file)

    # Preserve original bytes, including line endings.
    original_bytes = source_file.read_bytes()

    original_content = original_bytes.decode(
        "utf-8"
    )

    original_pattern = fault["original"]

    replacement = fault["replacement"]

    # Handle Windows CRLF line endings.
    if "\r\n" in original_content:

        original_pattern = original_pattern.replace(
            "\n", "\r\n"
        )

        replacement = replacement.replace(
            "\n", "\r\n"
        )

    occurrences = original_content.count(
        original_pattern
    )

    if occurrences != 1:

        raise ValueError(
            f"{fault['id']}: expected exactly one "
            f"matching instruction, found {occurrences}"
        )

    mutated_content = original_content.replace(
        original_pattern,
        replacement,
        1
    )

    if mutated_content == original_content:

        raise ValueError(
            "Mutation did not modify the source code"
        )

    archive_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    backup_file = (
        archive_directory /
        f"{source_file.stem}.original.java"
    )

    mutated_file = (
        archive_directory /
        f"{source_file.stem}.mutated.java"
    )

    backup_file.write_bytes(original_bytes)

    mutated_file.write_bytes(
        mutated_content.encode("utf-8")
    )

    try:

        source_file.write_bytes(
            mutated_content.encode("utf-8")
        )

        print(
            f"[FAULT INJECTOR] "
            f"{fault['id']} injected"
        )

        print(
            f"[FAULT INJECTOR] "
            f"Modified file: {source_file.name}"
        )

        yield source_file

    finally:

        source_file.write_bytes(original_bytes)

        print(
            f"[FAULT INJECTOR] "
            f"{fault['id']} restored successfully"
        )


if __name__ == "__main__":

    faults = load_faults()

    for fault in faults:

        print(
            fault["id"],
            "-",
            fault["name"]
        )
