
import json
from pathlib import Path

DATA_DIR = Path("role_radar_inspection")

FILES = [
    "synthetic_profiles.json",
    "phase3_pairs.json",
    "phase3_labels.json",
    "gold_labels.json",
]

for filename in FILES:
    path = DATA_DIR / filename

    print("\n" + "=" * 60)
    print(filename)
    print("=" * 60)

    if not path.exists():
        print("File not found:", path)
        continue

    with open(path, "r", encoding="utf-8-sig") as file:
        data = json.load(file)

    print("Data type:", type(data).__name__)
    print("Number of records/items:", len(data))

    if isinstance(data, list) and data:
        first = data[0]

        if isinstance(first, dict):
            print("\nFields:", list(first.keys()))

        print("\nFirst record:")
        print(json.dumps(first, indent=2, ensure_ascii=False)[:2000])

    elif isinstance(data, dict):
        print("\nTop-level keys:", list(data.keys())[:30])
        print("\nFirst item:")
        first_key = next(iter(data), None)

        if first_key is not None:
            print(
                json.dumps(
                    {first_key: data[first_key]},
                    indent=2,
                    ensure_ascii=False
                )[:2000]
            )

print("\nInspection completed.")
