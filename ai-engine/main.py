
from analyzer import analyze_project
from generator import generate_tests
from repair_loop import run_repair_loop

from config import GENERATED_TEST_DIR


def main():

    print("=" * 60)

    print("AI INTEGRATION TEST GENERATOR")

    print("Automatic Repair Loop Enabled")

    print("=" * 60)

    if list(GENERATED_TEST_DIR.glob("*.java")):

        print(
            "Existing generated tests detected."
        )

        print(
            "Archive them before starting "
            "a new generation."
        )

        return

    # Step 1: Analyze the application.

    context = analyze_project()

    # Step 2: Generate integration tests.

    generated_data = generate_tests(
        context
    )

    # Step 3: Execute the repair pipeline.

    result = run_repair_loop(
        context,
        generated_data
    )

    # Step 4: Display final status.

    print("\nFINAL STATUS")

    print(result["final_status"])

    print(
        "Repair attempts:",
        result["repair_attempts"]
    )

    print(
        "Repair successful:",
        result["repair_successful"]
    )


if __name__ == "__main__":

    main()
