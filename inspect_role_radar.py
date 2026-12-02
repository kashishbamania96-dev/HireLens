
import json
from pathlib import Path
from huggingface_hub import hf_hub_download

REPO_ID = "jimyones/role-radar-dataset"

FILES = [
    "scraped_jobs.json",
    "synthetic_profiles.json",
    "benchmarks.json",
    "gold_labels.json",
    "phase2_pairs.json",
    "phase2_labels.json",
    "phase3_pairs.json",
    "phase3_labels.json",
]

def describe_data(data, name):
    print("\n" + "=" * 65)
    print(f"FILE: {name}")
    print("=" * 65)
    print("Data type:", type(data).__name__)

    if isinstance(data, dict):
        print("Top-level keys:", list(data.keys())[:40])

        for key, value in list(data.items())[:8]:
            print(f"\nSection: {key}")
            print("Type:", type(value).__name__)

            if isinstance(value, list):
                print("Number of records:", len(value))
                if value:
                    first = value[0]
                    if isinstance(first, dict):
                        print("Record fields:", list(first.keys()))
                        print("First record:")
                        print(json.dumps(first, indent=2, ensure_ascii=False)[:2500])
                    else:
                        print("First item:", str(first)[:1000])

            elif isinstance(value, dict):
                print("Nested keys:", list(value.keys())[:30])
                print(json.dumps(value, indent=2, ensure_ascii=False)[:1500])

            else:
                print("Value:", str(value)[:500])

    elif isinstance(data, list):
        print("Number of records:", len(data))

        if data:
            first = data[0]
            if isinstance(first, dict):
                print("Record fields:", list(first.keys()))
                print("First record:")
                print(json.dumps(first, indent=2, ensure_ascii=False)[:2500])
            else:
                print("First item:", str(first)[:1000])

    else:
        print("Preview:", str(data)[:1000])


def main():
    output_dir = Path("role_radar_inspection")
    output_dir.mkdir(exist_ok=True)

    for filename in FILES:
        print(f"\nFetching {filename}...")

        try:
            local_path = hf_hub_download(
                repo_id=REPO_ID,
                filename=filename,
                repo_type="dataset",
            )

            with open(local_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            describe_data(data, filename)

            # Save a readable copy of the inspected file locally
            output_path = output_dir / filename
            with open(output_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=2, ensure_ascii=False)

            print(f"\nSaved copy to: {output_path}")

        except Exception as error:
            print(f"\nCould not inspect {filename}: {error}")

    print("\nInspection finished.")
    print("Check the output above for record fields and role names.")


if __name__ == "__main__":
    main()
