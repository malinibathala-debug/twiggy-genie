
import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "intents.json"

def test_intents_dataset():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        intents = json.load(file)

    assert len(intents) >= 25, "At least 25 sample intents are required"

    for intent in intents:
        assert "profile" in intent
        assert "text" in intent
        assert "expect" in intent

    print(f"\nDataset validation passed: {len(intents)} intents found.")

if __name__ == "__main__":
    test_intents_dataset()
