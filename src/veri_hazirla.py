import json
from pathlib import Path
from collections import Counter

# Proje ve veri klasörleri
project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "data" / "kobikin_veri_seti_v1"
output_dir = project_dir / "data" / "islenmis_veri"

output_dir.mkdir(parents=True, exist_ok=True)

# Etiketleri sayısal değerlere dönüştür
label_map = {
    "weak": 0,
    "average": 1,
    "excellent": 2
}

files = [
    "train.jsonl",
    "val.jsonl",
    "test.jsonl",
    "heldout_test.jsonl"
]

for filename in files:

    input_path = data_dir / filename
    output_path = output_dir / filename

    prepared_data = []
    label_counts = Counter()

    with open(input_path, "r", encoding="utf-8") as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            question = record["question"]
            occupation = record.get("occupation", "")

            for answer in record["answers"]:

                label = answer["quality_label"]

                if label not in label_map:
                    continue

                item = {
    "occupation": str(occupation),
    "question": question,
    "answer_text": answer["answer_text"],
    "label": label_map[label],
    "quality_label": label,
    "score": answer["overall_score"]
}

                prepared_data.append(item)
                label_counts[label] += 1

    with open(output_path, "w", encoding="utf-8") as file:

        for item in prepared_data:
            file.write(
                json.dumps(item, ensure_ascii=False) + "\n"
            )

    print(f"\n{filename}")
    print("Hazırlanan cevap:", len(prepared_data))
    print("Etiket dağılımı:", dict(label_counts))
    print("Kaydedildi:", output_path)

print("\nVERİ HAZIRLAMA TAMAMLANDI.")