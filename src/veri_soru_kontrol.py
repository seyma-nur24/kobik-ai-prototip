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
    with open(data_dir / filename, "r", encoding="utf-8") as file:
        datasets[filename] = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

print("\nSORU TEKRARI KONTROLÜ")

for filename, records in datasets.items():
    questions = [r["question"] for r in records]
    print(
        filename,
        "| Toplam:", len(questions),
        "| Benzersiz soru:", len(set(questions))
    )

print("\nBÖLÜMLER ARASI ORTAK SORULAR")

names = list(datasets.keys())

for i in range(len(names)):
    for j in range(i + 1, len(names)):
        first = names[i]
        second = names[j]

        q1 = {r["question"] for r in datasets[first]}
        q2 = {r["question"] for r in datasets[second]}

        print(
            first, "-", second,
            ":", len(q1.intersection(q2)),
            "ortak soru"
        )