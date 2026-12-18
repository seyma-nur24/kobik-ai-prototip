"""Create a review queue for R1 vs assistant-draft mismatches."""
import json
from pathlib import Path
R1=Path("data/insan_degerlendirme/etiketlenmis_veri/kontrollu_ornekler/r1_kuyruk.jsonl")
AI=Path("data/insan_degerlendirme/veri_kalite_raporu/ai_taslak_degerlendirmeler.jsonl")
RAW=Path("data/insan_degerlendirme/ham_veri/kontrollu_ornekler/ornekler.jsonl")
OUT=Path("data/insan_degerlendirme/etiketlenmis_veri/kontrollu_ornekler/r1_ai_uyusmazliklari.jsonl")
def read(p): return {r["example_id"]:r for r in (json.loads(s) for s in p.read_text(encoding="utf-8").splitlines() if s.strip())}
def main():
 r1,ai,raw=read(R1),read(AI),read(RAW); queue=[]
 for eid,h in r1.items():
  a=ai[eid]
  if h.get("label") != a.get("draft_label"):
   src=raw[eid]
   queue.append({"example_id":eid,"source_type":src["source_type"],"question":src["question"],"answer_text":src["answer_text"],"r1_label":h["label"],"r1_rationale":h["rationale"],"assistant_draft_label":a["draft_label"],"assistant_draft_rationale":a["rationale"],"status":"ai_vs_r1_difference_requires_review_after_blind_r2","review_note":None})
 OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in queue),encoding="utf-8")
 print(f"OK: {len(queue)} kayıt ikinci insan incelemesi için kuyruğa alındı; otomatik nihai etiket yok.")
if __name__=="__main__": main()
