import json
from pathlib import Path
from collections import Counter
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
torch.set_num_threads(2)

project=Path(__file__).resolve().parents[1]
out=project/'results/model_test_sonuclari.json'
model_dir=project/'models/berturk'
tokenizer=AutoTokenizer.from_pretrained(str(model_dir),local_files_only=True)
model=AutoModelForSequenceClassification.from_pretrained(str(model_dir),local_files_only=True).to('cpu')
model.eval()
def evaluate(name,batch_size=32):
    rows=[json.loads(s) for s in (project/'data/islenmis_veri'/f'{name}.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
    preds=[]; labels=[]
    for i in range(0,len(rows),batch_size):
        batch=rows[i:i+batch_size]
        texts=['Soru: '+r['question']+' [SEP] Cevap: '+r['answer_text'] for r in batch]
        tokens=tokenizer(texts,truncation=True,padding=True,max_length=128,return_tensors='pt')
        with torch.no_grad(): logits=model(**tokens).logits
        preds.extend(logits.argmax(-1).tolist()); labels.extend(int(r['label']) for r in batch)
        if (i//batch_size+1) % 25 == 0:
            print(f'{name}: {min(i+batch_size,len(rows))}/{len(rows)}',flush=True)
    classes=[0,1,2]
    cm=[[sum(1 for a,b in zip(labels,preds) if a==t and b==p) for p in classes] for t in classes]
    per={}
    for c,n in zip(classes,['weak','average','excellent']):
        tp=cm[c][c]; fp=sum(cm[r][c] for r in classes if r!=c); fn=sum(cm[c][j] for j in classes if j!=c)
        precision=tp/(tp+fp) if tp+fp else 0.; recall=tp/(tp+fn) if tp+fn else 0.
        per[n]={'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0.,'support':sum(cm[c])}
    acc=sum(cm[c][c] for c in classes)/len(labels)
    return {'split':name,'n':len(rows),'accuracy':acc,'macro_f1':sum(x['f1'] for x in per.values())/3,'per_class':per,'confusion_matrix_labels':['weak','average','excellent'],'confusion_matrix':cm,'observed_labels':dict(Counter(str(x) for x in labels))}
print('Standart test kümesi değerlendirmesi başlıyor.',flush=True)
results=[evaluate('test')]
print('Görülmemiş meslek test kümesi değerlendirmesi başlıyor.',flush=True)
results.append(evaluate('heldout_test'))
def read_rows(name):
    return [json.loads(s) for s in (project/'data/islenmis_veri'/f'{name}.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
train_answers={r['answer_text'] for r in read_rows('train')}
audit={}
for name in ['val','test','heldout_test']:
    rows=read_rows(name); unique={r['answer_text'] for r in rows}; shared=unique&train_answers
    audit[name]={'rows':len(rows),'unique_answer_texts':len(unique),'unique_answer_texts_seen_in_train':len(shared),'rows_with_answer_text_seen_in_train':sum(r['answer_text'] in train_answers for r in rows)}
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({'model':'existing local BERTurk checkpoint','input_format':'same concatenated question and answer format as training','results':results,'exact_answer_text_overlap_audit':{'train_unique_answer_texts':len(train_answers),'evaluation_splits':audit,'warning':'Metrics are not independent evidence of response generalization when exact answer text overlaps train.'}},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(results,ensure_ascii=False,indent=2))
