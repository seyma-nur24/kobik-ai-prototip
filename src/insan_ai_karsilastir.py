"""Compare R1 annotations with an assistant draft; never adjudicates automatically."""
import json
from pathlib import Path

R1 = Path("data/insan_degerlendirme/etiketlenmis_veri/kontrollu_ornekler/r1_kuyruk.jsonl")
AI = Path("data/insan_degerlendirme/veri_kalite_raporu/ai_taslak_degerlendirmeler.jsonl")
OUT = Path("data/insan_degerlendirme/veri_kalite_raporu/r1_ai_karsilastirma.jsonl")
SUMMARY = Path("data/insan_degerlendirme/veri_kalite_raporu/r1_ai_karsilastirma_ozeti.md")

def read(path):
    return {x["example_id"]: x for x in (json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip())}

def main():
    r1, ai = read(R1), read(AI)
    if r1.keys() != ai.keys():
        raise ValueError("R1 ve AI taslak örnek kimlikleri eşleşmiyor")
    rows = []
    for example_id in sorted(r1):
        human, draft = r1[example_id], ai[example_id]
        equal = human.get("label") == draft.get("draft_label")
        rows.append({"example_id": example_id, "r1_label": human.get("label"),
            "r1_rationale": human.get("rationale"), "assistant_draft_label": draft.get("draft_label"),
            "assistant_draft_rationale": draft.get("rationale"), "labels_match": equal,
            "status": "ai_match_not_independent_confirmation" if equal else "ai_disagreement_second_human_needed",
            "gold_label_set": False})
    OUT.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")
    matches = sum(x["labels_match"] for x in rows)
    disagreements = len(rows) - matches
    SUMMARY.write_text(
        "# R1 ve AI taslak karşılaştırması\n\n"
        f"- Karşılaştırılan kayıt: {len(rows)}\n- Etiket eşleşmesi: {matches}\n- Etiket uyuşmazlığı: {disagreements}\n\n"
        "AI taslakları bağımsız ikinci insan değerlendirici değildir. Eşleşmeler altın etiketi doğrulamaz; uyuşmazlıklar otomatik çözülmez. Bu nedenle nihai insan etiketi oluşturulmamış ve model eğitimi için veri üretilmemiştir. Gerçek kullanım için ikinci bir insan değerlendirici ve uyuşmazlıklarda uzlaşma gerekir.\n",
        encoding="utf-8")
    print(f"OK: {len(rows)} kayıt karşılaştırıldı; {matches} eşleşme, {disagreements} uyuşmazlık. Altın etiket üretilmedi.")

if __name__ == "__main__":
    main()
