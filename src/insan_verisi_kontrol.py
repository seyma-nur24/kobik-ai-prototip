"""Validate source-separated human review JSONL records."""
import json
import sys
from pathlib import Path

REQUIRED = {"example_id", "source_group_id", "occupation", "question", "competencies", "rubric_version", "answer_text", "source_type", "consent_status", "provenance", "annotation_status"}
LABELS = {"weak": 1, "average": 2, "excellent": 3}

def validate(path: Path) -> list[str]:
    errors, ids = [], set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"{path}:{number}: geçersiz JSON: {exc}")
            continue
        missing = REQUIRED - row.keys()
        if missing:
            errors.append(f"{path}:{number}: eksik alanlar: {sorted(missing)}")
            continue
        if row["example_id"] in ids:
            errors.append(f"{path}:{number}: yinelenen example_id {row['example_id']}")
        ids.add(row["example_id"])
        if not row["answer_text"].strip():
            errors.append(f"{path}:{number}: boş cevap")
        if row["source_type"] == "controlled_synthetic":
            if row["consent_status"] != "not_applicable_synthetic":
                errors.append(f"{path}:{number}: sentetik izin durumu yanlış")
            label, score = row.get("intended_label"), row.get("intended_score")
            if label not in LABELS or LABELS.get(label) != score:
                errors.append(f"{path}:{number}: sentetik hedef etiket/puan eşleşmiyor")
            if row.get("annotation_status") != "pending_human_review":
                errors.append(f"{path}:{number}: sentetik kayıt insan incelemesi beklemeli")
        elif row["source_type"] == "real_consent_anonymized":
            if row["consent_status"] != "consented":
                errors.append(f"{path}:{number}: gerçek veri için izin onayı yok")
        else:
            errors.append(f"{path}:{number}: bilinmeyen source_type")
    return errors

if __name__ == "__main__":
    targets = [Path(arg) for arg in sys.argv[1:]] or [Path("data/insan_degerlendirme/ham_veri/kontrollu_ornekler/ornekler.jsonl")]
    problems = [problem for target in targets for problem in validate(target)]
    if problems:
        print("\n".join(problems))
        raise SystemExit(1)
    print(f"OK: {len(targets)} dosyada kayıt şeması ve kaynak koşulları geçerli.")
