
from config import SPRING_PROJECT
from fault_injector import load_faults


def check_faults():

    faults = load_faults()

    valid = 0
    invalid = 0

    print("\nChecking mutation patterns...\n")

    for fault in faults:

        source_file = SPRING_PROJECT / fault["file"]

        if not source_file.exists():

            print(f"[INVALID] {fault['id']} - File not found")

            invalid += 1

            continue

        content = source_file.read_text(
            encoding="utf-8"
        )

        occurrences = content.count(
            fault["original"]
        )

        if occurrences == 1:

            print(
                f"[OK] {fault['id']} - "
                f"{fault['name']}"
            )

            valid += 1

        else:

            print(
                f"[INVALID] {fault['id']} - "
                f"Found {occurrences} occurrences"
            )

            invalid += 1

    print("\n" + "=" * 50)

    print("Valid patterns:", valid)
    print("Invalid patterns:", invalid)

    print("=" * 50)


if __name__ == "__main__":

    check_faults()
