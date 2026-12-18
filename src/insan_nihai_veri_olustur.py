"""Merge independent human ratings and third-rater adjudications."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/insan_degerlendirme/ham_veri/kontrollu_ornekler/ornekler.jsonl'
R1 = ROOT / 'data/insan_degerlendirme/etiketlenmis_veri/kontrollu_ornekler/r1_kuyruk.jsonl'
R2 = ROOT / 'data/insan_degerlendirme/etiketlenmis_veri/kontrollu_ornekler/r2_kuyruk.jsonl'
R3 = ROOT / 'data/insan_degerlendirme/etiketlenmis_veri/kontrollu_ornekler/r3_uzlasma.jsonl'
OUT = ROOT / 'data/insan_degerlendirme/nihai_veri/kontrollu_ornekler_nihai.jsonl'
SCORES = {'weak': 1, 'average': 2, 'excellent': 3}

def read(path):
    rows=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    ids=[row.get('example_id') for row in rows]
    if None in ids or len(ids)!=len(set(ids)):
        raise ValueError(f'{path}: example_id eksik veya yinelenmiş')
    return {row['example_id']:row for row in rows}

def main():
    source,r1,r2,r3=map(read,(SOURCE,R1,R2,R3))
    if source.keys()!=r1.keys() or source.keys()!=r2.keys():
        raise SystemExit('Kaynak, R1 ve R2 örnek kimlikleri aynı değil.')
    conflicts={eid for eid in source if r1[eid].get('label')!=r2[eid].get('label')}
    if conflicts!=r3.keys():
        raise SystemExit(f'R3 kayıtları anlaşmazlıklarla eşleşmiyor. Eksik/fazla: {sorted(conflicts ^ r3.keys())}')
    output=[]
    for eid,base in source.items():
        raters=[]
        for reviewer,record in [('R1',r1[eid]),('R2',r2[eid])]:
            label=record.get('label'); rationale=record.get('rationale')
            if label not in SCORES or not isinstance(rationale,str) or not rationale.strip():
                raise SystemExit(f'{eid}: {reviewer} puanı veya gerekçesi eksik/geçersiz.')
            raters.append({'annotator_id':reviewer,'label':label,'score':SCORES[label],'rationale':rationale})
        if eid in conflicts:
            third=r3[eid]; label=third.get('label'); rationale=third.get('rationale')
            if label not in SCORES or not isinstance(rationale,str) or not rationale.strip():
                raise SystemExit(f'{eid}: R3 kararı veya gerekçesi eksik/geçersiz.')
            raters.append({'annotator_id':'R3','label':label,'score':SCORES[label],'rationale':rationale})
            final_label=label; status='third_rater_adjudication'; note=rationale
        else:
            final_label=r1[eid]['label']; status='independent_rater_agreement'; note=None
        output.append({
            'example_id':eid,'source_group_id':base['source_group_id'],'occupation':base['occupation'],
            'question':base['question'],'competencies':base['competencies'],'rubric_version':base['rubric_version'],
            'answer_text':base['answer_text'],'source_type':base['source_type'],'consent_status':base['consent_status'],
            'provenance':base['provenance'],'ratings':raters,'final_label':final_label,
            'final_score':SCORES[final_label],'adjudication_status':status,'adjudication_note':note,
            'annotation_status':'final_human_review_complete'
        })
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in output),encoding='utf-8')
    print(f'OK: {len(output)} nihai kayıt; {len(conflicts)} üçüncü değerlendirici kararı; çıktı={OUT}')

if __name__=='__main__':
    main()
