"""İki kör değerlendirici kuyruğu hazırlar ve uzlaşma durumlarını denetler."""
import json
from pathlib import Path

SOURCE = Path("data/insan_degerlendirme/ham_veri/kontrollu_ornekler/ornekler.jsonl")
OUT = Path("data/insan_degerlendirme/etiketlenmis_veri/kontrollu_ornekler")
LABELS = {"weak", "average", "excellent"}
FORBIDDEN = {"intended_label", "intended_score", "model_prediction", "score"}

def load_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def task_for(row):
    # Paketlerde yalnızca cevaplama için gerekli alanlar bulunur.
    return {key: row[key] for key in ("example_id", "occupation", "question", "competencies", "rubric_version", "answer_text", "source_type")}

def status_for(reviews, adjudication=None):
    if len(reviews) < 2:
        return "pending_human_review"
    if reviews[0]["label"] == reviews[1]["label"]:
        return "independent_review_complete"
    if adjudication is None:
        return "requires_adjudication"
    return "adjudicated"

def validate_review(review):
    return (review.get("label") in LABELS and bool(review.get("rationale", "").strip())
            and bool(review.get("reviewer_id")) and bool(review.get("example_id")))

def self_check():
    a = {"reviewer_id": "R1", "example_id": "x", "label": "average", "rationale": "Gerekçe"}
    b = {**a, "reviewer_id": "R2"}
    assert validate_review(a) and validate_review(b)
    assert status_for([a]) == "pending_human_review"
    assert status_for([a, b]) == "independent_review_complete"
    c = {**b, "label": "weak"}
    assert status_for([a, c]) == "requires_adjudication"
    assert status_for([a, c], {"reviewer_id": "R3", "label": "average", "rationale": "Uzlaşma gerekçesi"}) == "adjudicated"
    assert not validate_review({**a, "label": "excellent", "rationale": " "})

def main():
    rows = load_rows(SOURCE)
    OUT.mkdir(parents=True, exist_ok=True)
    for reviewer in ("R1", "R2"):
        packet = []
        for row in rows:
            item = task_for(row)
            item.update(reviewer_id=reviewer, label=None, rationale=None, annotation_status="pending_human_review")
            assert not (FORBIDDEN & item.keys())
            packet.append(item)
        dest = OUT / f"{reviewer.lower()}_kuyruk.jsonl"
        dest.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in packet), encoding="utf-8")
    self_check()
    queues = [load_rows(OUT / "r1_kuyruk.jsonl"), load_rows(OUT / "r2_kuyruk.jsonl")]
    assert len(queues[0]) == len(rows) == len(queues[1])
    assert {x["example_id"] for x in queues[0]} == {x["example_id"] for x in queues[1]}
    assert all(not (FORBIDDEN & x.keys()) for q in queues for x in q)
    print(f"OK: {len(rows)} örnek, iki ayrı kör kuyruk; hedef etiket/tahmin sızmıyor. Durum geçişleri ve gerekçe kontrolleri başarılı.")

if __name__ == "__main__":
    main()
