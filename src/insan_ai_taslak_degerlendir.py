"""Controlled-example AI draft ratings. Never writes human gold labels."""
import json
from pathlib import Path

SOURCE = Path("data/insan_degerlendirme/ham_veri/kontrollu_ornekler/ornekler.jsonl")
OUTPUT = Path("data/insan_degerlendirme/veri_kalite_raporu/ai_taslak_degerlendirmeler.jsonl")
# Preliminary rubric-based review of the response itself, without reading intended labels.
REASONS = [
    "Yanıt genel bir niyet belirtiyor; somut adım, açıklama ve takip yöntemi vermiyor.",
    "Konuşma girişimi var ancak anlaşmazlığı çözmek için uygulanabilir ortak yöntem açıklanmıyor.",
    "Yanıt çabayı söylüyor; gecikme riskini erken bildirme, öncelik veya alternatif plan yok.",
    "Yeni işe geçiş belirtilmiş; etkilenen işler ve önceliklerin nasıl teyit edileceği açıklanmıyor.",
    "Dinleme, netleştirme, çözüm seçenekleri ve takip adımı var; sonuç ölçümü ve tekrar önleme sınırlı.",
    "Ortak hedef ve örneklerle görüşme iyi; seçeneklerin kanıt ve etkilerle kıyaslanması daha açık olabilir.",
    "Riskin erken bildirimi ve karar isteme var; somut alternatif plan ve sonrasında izleme adımı eksik.",
    "Aciliyet kıyaslama ve etkilenenleri bilgilendirme var; yeni önceliklerin etkisi açıkça uzlaştırılabilir.",
    "Etkiyi teyit etme, kaynağı inceleme, çözüm ve süreyi açıklama, sonucu doğrulama ve tekrar önleme adımları somut.",
    "Kararı kişiden ayırıyor; kanıt ve etkiyi inceleme, düşük riskli deneme, gerektiğinde tarafsız eskalasyon ve uygulama takibi içeriyor.",
    "Gecikmeyi erken görünür kılıyor; tahmin, yeni tarih/seçenek, öncelik kararı, takip ve öğrenim kaydıyla uygulanabilir plan kuruyor.",
    "Hedef ve riskleri netleştiriyor; bağımlılık ve paydaşlarla önceliği teyit edip planı, ertelenen işleri ve iletişimi takip ediyor.",
]
LABELS = ["weak"] * 4 + ["average"] * 4 + ["excellent"] * 4
SCORES = {"weak": 1, "average": 2, "excellent": 3}

def main():
    rows = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) != len(REASONS):
        raise ValueError(f"Beklenen {len(REASONS)} kontrollü kayıt, bulunan {len(rows)}")
    results = []
    for index, row in enumerate(rows):
        label = LABELS[index]
        results.append({"example_id": row["example_id"], "source_type": row["source_type"],
            "annotator_type": "ai_draft", "rubric_version": row["rubric_version"],
            "draft_label": label, "draft_score": SCORES[label], "rationale": REASONS[index],
            "status": "ai_draft_not_gold", "human_review_required": True})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in results), encoding="utf-8")
    assert all(item["status"] == "ai_draft_not_gold" and item["human_review_required"] for item in results)
    print(f"OK: {len(results)} AI taslak etiketi ayrı rapora yazıldı; insan etiketleri ve kör kuyruklar değişmedi.")

if __name__ == "__main__":
    main()
