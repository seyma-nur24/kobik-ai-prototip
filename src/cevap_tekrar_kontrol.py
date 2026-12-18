import json
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "data" / "kobikin_veri_seti_v1"
files = ["train.jsonl", "val.jsonl", "test.jsonl", "heldout_test.jsonl"]
datasets = {}

for filename in files:
    records = []
    with open(data_dir / filename, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
    answers = {
        answer["answer_text"].strip()
        for record in records
        for answer in record["answers"]
    }
    datasets[filename] = answers
    print(filename, "| Benzersiz cevap metni:", len(answers))

for i, first in enumerate(files):
    for second in files[i + 1:]:
        overlap = datasets[first] & datasets[second]
        print(f"{first} <-> {second} | ortak cevap metni: {len(overlap)}")
