
import re

from pydantic import BaseModel, Field

from config import GENERATED_TEST_DIR


class TestScenario(BaseModel):

    name: str

    requirement_ids: list[str]

    description: str

    mocks: list[str]

    mock_justification: str


class GeneratedFile(BaseModel):

    filename: str

    content: str


class GenerationResult(BaseModel):

    scenarios: list[TestScenario] = Field(
        min_length=1
    )

    files: list[GeneratedFile] = Field(
        min_length=1
    )


def validate_and_save(data):

    print("[VALIDATOR] Validating JSON structure...")

    result = GenerationResult.model_validate(data)

    print("[VALIDATOR] JSON structure is valid")

    filenames = set()

    validated_files = []

    for generated_file in result.files:

        filename = generated_file.filename

        content = generated_file.content

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z0-9_]*GeneratedIT\.java",
            filename
        ):
            raise ValueError(
                f"Invalid filename: {filename}"
            )

        if filename in filenames:
            raise ValueError(
                f"Duplicate filename: {filename}"
            )

        filenames.add(filename)

        if not re.search(
            r"package\s+tn\.enis\.smartorder"
            r"\.generated\s*;",
            content
        ):
            raise ValueError(
                f"Invalid package: {filename}"
            )

        if not re.search(
            r"\bextends\s+"
            r"(?:tn\.enis\.smartorder\.support\.)?"
            r"IntegrationTestBase\b",
            content
        ):
            raise ValueError(
                f"{filename} must extend "
                "IntegrationTestBase"
            )

        if not re.search(
            r"@Test\b",
            content
        ):
            raise ValueError(
                f"No test methods in {filename}"
            )

        output_path = (
            GENERATED_TEST_DIR / filename
        )

        if output_path.exists():
            raise FileExistsError(
                f"File already exists: {output_path}"
            )

        validated_files.append(
            (output_path, content)
        )

    saved_files = []

    for output_path, content in validated_files:

        with output_path.open(
            "x",
            encoding="utf-8"
        ) as file:

            file.write(content)

        saved_files.append(output_path)

        print(
            "[VALIDATOR] Saved:",
            output_path
        )

    return saved_files
