import json
import re
from collections import Counter, defaultdict
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "data" / "kobikin_veri_seti_v1"
files = ["train.jsonl", "val.jsonl", "test.jsonl", "heldout_test.jsonl"]

for filename in files:
    label_answers = defaultdict(Counter)
    normalized_to_exact = defaultdict(set)
    source_counts = Counter()
    example_counts = Counter()
    record_count = 0

    with open(data_dir / filename, encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            record = json.loads(line)
            record_count += 1
            example_counts[record.get("example_kind", "unknown")] += 1
            provenance = record.get("provenance") or {}
            source_counts[str(provenance.get("source_task_id", "unknown"))] += 1

            for answer in record.get("answers", []):
                text = answer.get("answer_text", "").strip()
                label = answer.get("quality_label", "unknown")
                label_answers[text][str(label)] += 1
                normalized = re.sub(r"[^\w]+", "", text.casefold(), flags=re.UNICODE)
                normalized_to_exact[normalized].add(text)

    templates_by_label_count = Counter(len(labels) for labels in label_answers.values())
    mixed_label_templates = sum(len(labels) > 1 for labels in label_answers.values())
    print(f"\n{filename}: records={record_count}")
    print(f"  example_kind counts: {dict(example_counts)}")
    print(f"  unique source_task_id values: {len(source_counts)}; most common counts: {source_counts.most_common(5)}")
    print(f"  unique exact answer templates: {len(label_answers)}")
    print(f"  templates with multiple labels: {mixed_label_templates}")
    print(f"  templates by number of labels: {dict(sorted(templates_by_label_count.items()))}")
    print(f"  normalized answer groups: {len(normalized_to_exact)}")
    print(f"  normalized groups with spelling/punctuation variants: {sum(len(v) > 1 for v in normalized_to_exact.values())}")
    print(f"  answer-label frequency: {dict(Counter({label: sum(c[label] for c in label_answers.values()) for labels in label_answers.values() for label in labels}))}")
