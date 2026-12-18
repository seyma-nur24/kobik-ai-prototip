import json
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "data" / "kobikin_veri_seti_v1"

files = [
    "train.jsonl",
    "val.jsonl",
    "test.jsonl",
    "heldout_test.jsonl"
]

datasets = {}

for filename in files:
    records = []

    with open(data_dir / filename, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    datasets[filename] = records

    ids = [record["id"] for record in records]
    print(f"\n{filename}")
    print("Benzersiz ID:", len(set(ids)))
    print("Toplam kayıt:", len(ids))

print("\nVERİ BÖLÜMLERİ ARASI ID KONTROLÜ")

names = list(datasets.keys())

for i in range(len(names)):
    for j in range(i + 1, len(names)):
        first = names[i]
        second = names[j]

        ids_first = {
            record["id"] for record in datasets[first]
        }

        ids_second = {
            record["id"] for record in datasets[second]
        }

        overlap = ids_first.intersection(ids_second)

        print(f"{first} - {second}: {len(overlap)} ortak ID")