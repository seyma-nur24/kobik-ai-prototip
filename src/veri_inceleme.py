import json
from pathlib import Path
from collections import Counter

data_dir = Path("data/kobikin_veri_seti_v1")

files = [
    "train.jsonl",
    "val.jsonl",
    "test.jsonl",
    "heldout_test.jsonl"
]

for filename in files:
    path = data_dir / filename

    with open(path, "r", encoding="utf-8") as file:
        records = [json.loads(line) for line in file if line.strip()]

    print(f"\n{filename}")
    print("Kayıt sayısı:", len(records))

    if filename == "train.jsonl":
        print("\nVERİ ALANLARI:")
        print(list(records[0].keys()))

        print("\nÖRNEK MÜLAKAT SORUSU:")
        print(records[0]["question"])

        print("\nÖRNEK CEVAPLAR:")
        print(json.dumps(
            records[0]["answers"],
            ensure_ascii=False,
            indent=2
        ))

        label_counts = Counter(
            answer["quality_label"]
            for record in records
            for answer in record["answers"]
        )

        print("\nEĞİTİM VERİSİ ETİKET DAĞILIMI:")

        for label, count in label_counts.items():
            print(label, ":", count)

        print("Toplam cevap sayısı:", sum(label_counts.values()))

print("\nVERİ SETİ İNCELEMESİ TAMAMLANDI.")