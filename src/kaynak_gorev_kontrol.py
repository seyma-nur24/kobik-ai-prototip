import json
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "data" / "kobikin_veri_seti_v1"
files = ["train.jsonl", "val.jsonl", "test.jsonl", "heldout_test.jsonl"]
datasets = {}

for filename in files:
    tasks = set()
    missing = 0
    with open(data_dir / filename, encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            record = json.loads(line)
            provenance = record.get("provenance") or {}
            task_id = provenance.get("source_task_id") or record.get("source_task_id")
            if task_id:
                tasks.add(str(task_id))
            else:
                missing += 1
    datasets[filename] = tasks
    print(f"{filename}: unique source_task_id={len(tasks)}, missing_records={missing}")

for i, first in enumerate(files):
    for second in files[i + 1:]:
        overlap = datasets[first] & datasets[second]
        print(f"{first} <-> {second}: shared source_task_id={len(overlap)}")
