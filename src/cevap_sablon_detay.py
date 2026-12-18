import json
import re
from collections import Counter, defaultdict
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "data" / "kobikin_veri_seti_v1"
files = ["train.jsonl", "val.jsonl", "test.jsonl", "heldout_test.jsonl"]

def normalize(text):
    return re.sub(r"\s+", " ", text.casefold()).strip()

def stable(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)

templates = defaultdict(lambda: {
    "labels": Counter(), "splits": Counter(), "questions": set(),
    "occupations": set(), "kinds": Counter(), "tasks": set()
})
split_stats = {}

for filename in files:
    split = filename.removesuffix(".jsonl")
    record_count = answer_count = 0
    questions, occupations, kinds = set(), set(), Counter()
    with open(data_dir / filename, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            record = json.loads(line)
            record_count += 1
            question = stable(record.get("question", ""))
            occupation = stable(record.get("occupation", {}))
            kind = record.get("example_kind", "unknown")
            questions.add(question)
            occupations.add(occupation)
            kinds[kind] += 1
            provenance = record.get("provenance") or {}
            task = provenance.get("source_task_id")
            for answer in record.get("answers", []):
                answer_count += 1
                text = normalize(answer.get("answer_text", ""))
                item = templates[text]
                item["labels"][str(answer.get("quality_label", "unknown"))] += 1
                item["splits"][split] += 1
                item["questions"].add(question)
                item["occupations"].add(occupation)
                item["kinds"][kind] += 1
                if task is not None:
                    item["tasks"].add(str(task))
    split_stats[split] = (record_count, answer_count, len(questions), len(occupations), kinds)

print("DATASET TEMPLATE SUMMARY")
print(f"normalized unique answer templates: {len(templates)}")
print(f"templates used with multiple quality labels: {sum(len(v['labels']) > 1 for v in templates.values())}")
print(f"templates appearing in multiple splits: {sum(len(v['splits']) > 1 for v in templates.values())}")
print(f"templates reused across multiple questions: {sum(len(v['questions']) > 1 for v in templates.values())}")
print(f"templates reused across multiple occupations: {sum(len(v['occupations']) > 1 for v in templates.values())}")
print("\nSPLIT COUNTS (records, answers, unique questions, unique occupations, example kinds)")
for split, stats in split_stats.items():
    print(split, stats)
print("\nANONYMIZED TEMPLATE STATS (no answer text emitted)")
for index, (text, item) in enumerate(sorted(templates.items()), start=1):
    print(f"T{index:02d}: labels={dict(item['labels'])}; splits={dict(item['splits'])}; questions={len(item['questions'])}; occupations={len(item['occupations'])}; tasks={len(item['tasks'])}; kinds={dict(item['kinds'])}")

print("\nSINIF BAŞINA BENZERSİZ ŞABLON SAYISI")
class_templates = defaultdict(set)
for template, info in templates.items():
    for label in info["labels"]:
        class_templates[label].add(template)
for label, values in sorted(class_templates.items()):
    print(f"{label}: {len(values)} benzersiz şablon")
