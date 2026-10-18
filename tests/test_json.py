import json
from pathlib import Path


def test_json() -> None:
    path: Path = Path("./tests/invalid.json")
    try:
        with path.open("r") as file:
            json.load(file)

    except json.JSONDecodeError as e:
        assert str(e) == "Expecting property name enclosed in double quotes: line 7 column 1 (char 62)"
