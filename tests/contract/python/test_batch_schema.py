"""Contract test: the batch schema accepts every valid example and rejects every invalid one.

The Go test in tests/contract/go reads the same files and must give the same result.
Run from the repository root:  python -m pytest tests/contract/python
"""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = REPO_ROOT / "schemas" / "batch.v1.schema.json"
EXAMPLES_DIR = REPO_ROOT / "schemas" / "examples" / "batch"

VALID = sorted((EXAMPLES_DIR / "valid").glob("*.json"))
INVALID = sorted((EXAMPLES_DIR / "invalid").glob("*.json"))


@pytest.fixture(scope="module")
def validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_examples_exist():
    assert VALID, f"no valid examples in {EXAMPLES_DIR / 'valid'}"
    assert INVALID, f"no invalid examples in {EXAMPLES_DIR / 'invalid'}"


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.stem)
def test_valid_example_is_accepted(validator, path):
    errors = [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}"
              for e in validator.iter_errors(load(path))]
    assert not errors, "\n".join(errors)


@pytest.mark.parametrize("path", INVALID, ids=lambda p: p.stem)
def test_invalid_example_is_rejected(validator, path):
    assert not validator.is_valid(load(path)), f"{path.name} was accepted but must be rejected"
