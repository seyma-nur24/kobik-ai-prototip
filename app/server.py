#!/usr/bin/env python3
"""Local-only KOBİK interview answer demo. No candidate data is persisted."""
from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import tempfile
import threading
import zipfile
from collections import defaultdict
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models" / "berturk"
RAW_DATA = ROOT / "data" / "kobikin_veri_seti_v1" / "train.jsonl"
CROSSWALK = ROOT / "data" / "kobikin_veri_seti_v1" / "occupations_crosswalk.csv"
PDF_EXTRACTOR = ROOT / "app" / "extract_pdf.swift"
PORT = int(os.environ.get("KOBIK_PORT", "8765"))
MAX_BODY = 6 * 1024 * 1024
MAX_CV_CHARS = 25_000

_model = None
_tokenizer = None
_model_error = None
_model_lock = threading.Lock()
_catalog = None
_occupations = None
_catalog_lock = threading.Lock()

HTML = r'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KOBİK AI | Mülakat yanıtı prototipi</title>
<style>
:root{--navy:#173b55;--blue:#237c91;--ink:#182a37;--muted:#607483;--line:#dbe5eb;--paper:#f5f8fa;--white:#fff;--gold:#fff4d6;--green:#e8f5ee;--red:#fff0ee;--radius:16px}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{background:var(--navy);color:white;padding:28px max(24px,calc((100vw - 1100px)/2));}header h1{margin:0;font-size:26px;letter-spacing:.2px}header p{margin:5px 0 0;color:#dce9f0}
main{max-width:1100px;margin:26px auto;padding:0 20px 48px}.notice{border:1px solid #e8d494;background:var(--gold);padding:14px 16px;border-radius:12px;margin-bottom:18px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.card{background:var(--white);border:1px solid var(--line);border-radius:var(--radius);padding:20px;box-shadow:0 4px 14px #16394f08}.card h2{font-size:18px;margin:0 0 14px}.card h3{font-size:15px;margin:18px 0 8px}
label{display:block;font-weight:650;margin:12px 0 5px}input,select,textarea{width:100%;font:inherit;border:1px solid #bfccd5;border-radius:10px;padding:11px 12px;background:white;color:var(--ink)}textarea{min-height:125px;resize:vertical}textarea[readonly]{background:#f8fafb}
.row{display:flex;gap:10px;align-items:center}.row>*{flex:1}.muted{color:var(--muted);font-size:13px}.small{font-size:12px;color:var(--muted)}
button{font:inherit;font-weight:700;border:0;border-radius:10px;background:var(--blue);color:white;padding:11px 15px;cursor:pointer}button.secondary{background:#e9f0f4;color:var(--navy)}button:disabled{opacity:.55;cursor:wait}.actions{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap}
.question-list{display:grid;gap:9px}.qitem{border:1px solid var(--line);border-radius:11px;padding:12px;cursor:pointer}.qitem:has(input:checked){border-color:var(--blue);background:#eef8fa}.qitem input{width:auto;margin-right:8px}.qmeta{font-size:12px;color:var(--muted);margin:5px 0 0 25px}
.result{margin-top:16px;border-radius:12px;padding:16px;border:1px solid var(--line);display:none}.result.show{display:block}.result.weak{background:var(--red)}.result.average{background:var(--gold)}.result.excellent{background:var(--green)}.badge{font-size:24px;font-weight:800}.privacy{margin-top:18px;padding:12px;border:1px dashed #b9c8d1;border-radius:12px;color:#4a5f6e;font-size:13px}
#cvPreview{max-height:180px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;background:#f8fafb;padding:10px;border-radius:8px;display:none}
@media(max-width:780px){.grid{grid-template-columns:1fr}main{margin-top:16px}.row{display:block}.row button{margin-top:8px;width:100%}}
</style></head><body>
<header><h1>KOBİK AI</h1><p>Mülakat yanıtı değerlendirme prototipi</p></header>
<main>
<div class="notice"><strong>Prototip uyarısı:</strong> Bu modelin cevap metinlerinde veri sızıntısı vardır; gerçek aday yanıtlarında doğrulanmamıştır. Sonuç yalnızca teknik gösterim ve gelişim geri bildirimi içindir. Aday seçimi veya eleme kararı için kullanmayın.</div>
<div class="grid">
<section class="card"><h2>1. Aday ve pozisyon bilgisi</h2>
<label for="role">Pozisyon</label><input id="role" list="roles" placeholder="Örn. Satış danışmanı" autocomplete="off"><datalist id="roles"></datalist>
<p class="small">Meslek listesi O*NET kaynaklı, otomatik Türkçeleştirilmiş unvanlar içerebilir. Pozisyonu kendiniz de yazabilirsiniz.</p>
<label for="cv">CV dosyası (isteğe bağlı)</label><input id="cv" type="file" accept=".pdf,.docx,.txt,.md">
<p class="small">CV yalnızca bu bilgisayarda metin olarak açılır; modele puanlama için gönderilmez ve uygulamada saklanmaz.</p>
<div id="cvState" class="small"></div><pre id="cvPreview"></pre>
<div class="actions"><button id="loadQs">Pozisyona uygun örnek soruları getir</button></div>
<div id="questionNotice" class="small" role="status"></div></section>
<section class="card"><h2>2. Soru seç ve yanıtı değerlendir</h2>
<div id="questions" class="question-list"><p class="muted">Önce pozisyonu yazıp örnek soruları getirin.</p></div>
<label for="answer">Aday yanıtı</label><textarea id="answer" placeholder="Mülakat yanıtını buraya girin…"></textarea>
<div class="actions"><button id="evaluate">Yanıtı değerlendir</button><button id="clear" class="secondary">Alanları temizle</button></div>
<div id="result" class="result" aria-live="polite"></div></section></div>
<div class="privacy"><strong>Gizlilik:</strong> Sunucu yalnızca 127.0.0.1 adresinde çalışır. CV metni ve yanıt kalıcı olarak saklanmaz veya internet servisine gönderilmez. PDF metni çıkarılırken dosya geçici yerel klasöre yazılır ve işlem bitince silinir. CV, isim ve profil bilgileri model puanına katılmaz. Sayfa kapatıldığında form verileri kaybolur.</div>
</main>
<script>
const $=id=>document.getElementById(id);let questionData=[];
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function loadRoles(){try{const r=await fetch('/api/occupations');const d=await r.json();$('roles').innerHTML=d.occupations.map(x=>`<option value="${esc(x.title_tr)}">${esc(x.title_en)}</option>`).join('')}catch{}}
loadRoles();
$('loadQs').onclick=async()=>{const role=$('role').value.trim();if(!role){$('questionNotice').textContent='Önce pozisyonu yazın.';return}const b=$('loadQs');b.disabled=true;$('questionNotice').textContent='Soru havuzu aranıyor…';try{const r=await fetch('/api/questions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({role})});const d=await r.json();if(!r.ok)throw Error(d.error||'Soru alınamadı');questionData=d.questions;$('questions').innerHTML=questionData.map((q,i)=>`<label class="qitem"><input type="radio" name="question" value="${i}" ${i===0?'checked':''}><span>${esc(q.question)}</span><div class="qmeta">${esc(q.competencies.join(', '))} | ${esc(q.question_type)}${q.source?' | '+esc(q.source):''}</div></label>`).join('');$('questionNotice').textContent=d.matched_occupation?`Kaynak meslek: ${d.matched_occupation}. Sorular mevcut sentetik havuzdan seçildi.`:'Bu pozisyon için eşleşme bulunmadı; genel örnek sorular gösteriliyor.'}catch(e){$('questionNotice').textContent=e.message}finally{b.disabled=false}};
document.querySelector('#questions').addEventListener('change',e=>{if(e.target.name==='question')$('answer').focus()});
$('cv').onchange=async()=>{const f=$('cv').files[0];$('cvPreview').style.display='none';if(!f){$('cvState').textContent='';return}if(f.size>6*1024*1024){$('cvState').textContent='Dosya 6 MB sınırını aşıyor.';return}const fd=new FormData();fd.append('file',f);$('cvState').textContent='Dosya bu bilgisayarda okunuyor…';try{const r=await fetch('/api/cv',{method:'POST',body:fd});const d=await r.json();if(!r.ok)throw Error(d.error||'CV okunamadı');$('cvState').textContent=`${f.name}: ${d.characters} karakter okundu. Bu metin puanlama için kullanılmıyor.`;$('cvPreview').textContent=d.text;$('cvPreview').style.display='block'}catch(e){$('cvState').textContent=e.message}};
$('evaluate').onclick=async()=>{const idx=document.querySelector('input[name="question"]:checked');const answer=$('answer').value.trim();if(!idx){alert('Önce bir soru seçin.');return}if(answer.length<8){alert('Yanıtı değerlendirmek için biraz daha metin girin.');return}const q=questionData[Number(idx.value)];const b=$('evaluate');b.disabled=true;b.textContent='Değerlendiriliyor…';$('result').className='result show';$('result').textContent='Model yerel bilgisayarda yükleniyor ve yanıtı değerlendiriyor…';try{const r=await fetch('/api/evaluate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q.question,answer})});const d=await r.json();if(!r.ok)throw Error(d.error||'Değerlendirme başarısız');const names={weak:'Zayıf',average:'Ortalama',excellent:'Mükemmel'};$('result').className='result show '+d.label;$('result').innerHTML=`<div class="small">Model tahmini · ${esc(d.score)} / 3</div><div class="badge">${esc(names[d.label])}</div><p>${esc(d.feedback)}</p><div class="small">Bu tahmin işe alım kararı değildir. Model gerçek aday yanıtlarında doğrulanmamıştır.</div>`}catch(e){$('result').className='result show';$('result').textContent=e.message}finally{b.disabled=false;b.textContent='Yanıtı değerlendir'}};
$('clear').onclick=()=>{['role','answer','cv'].forEach(x=>$(x).value='');$('cvPreview').textContent='';$('cvPreview').style.display='none';$('cvState').textContent='';$('questionNotice').textContent='';$('questions').innerHTML='<p class="muted">Önce pozisyonu yazıp örnek soruları getirin.</p>';$('result').className='result';$('result').textContent='';questionData=[]};
</script></body></html>'''

FALLBACK_QUESTIONS = [
    {"question": "İşinizde aynı anda birkaç öncelik olduğunda sıralamayı nasıl belirlersiniz?", "competencies": ["planlama", "iletişim"], "question_type": "durumsal", "source": "genel örnek"},
    {"question": "Bir işi doğru ve güvenli tamamlamak için hangi adımları izlersiniz?", "competencies": ["görev uygulama", "kalite", "güvenlik"], "question_type": "durumsal", "source": "genel örnek"},
    {"question": "Bir müşteri veya ekip sorunu çıktığında nasıl ilerlersiniz?", "competencies": ["iletişim", "problem çözme"], "question_type": "davranışsal", "source": "genel örnek"},
    {"question": "Zaman baskısı altında kaliteyi nasıl korursunuz?", "competencies": ["planlama", "kalite"], "question_type": "durumsal", "source": "genel örnek"},
    {"question": "Bir işin sonucunu nasıl kontrol eder ve takip edersiniz?", "competencies": ["sorumluluk", "kalite"], "question_type": "davranışsal", "source": "genel örnek"},
]

def norm(text: str) -> str:
    text = (text or "").casefold().translate(str.maketrans({"ı":"i","ğ":"g","ü":"u","ş":"s","ö":"o","ç":"c"}))
    return " ".join(re.findall(r"[a-z0-9]+", text))

def load_catalog():
    global _catalog, _occupations
    with _catalog_lock:
        if _catalog is not None:
            return _catalog, _occupations
        by_role = defaultdict(list)
        titles = {}
        if RAW_DATA.exists():
            with RAW_DATA.open(encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    occ = row.get("occupation") or {}
                    tr, en = occ.get("title_tr", ""), occ.get("title_en", "")
                    for key in {norm(tr), norm(en)} - {""}:
                        titles[key] = tr or en
                    entry = {
                        "question": row.get("question", ""),
                        "competencies": [c.get("name", "") for c in (row.get("interview", {}).get("targeted_competencies") or []) if c.get("name")],
                        "question_type": row.get("interview", {}).get("question_type", "mülakat"),
                        "difficulty": row.get("interview", {}).get("difficulty", ""),
                        "source": "O*NET tabanlı sentetik soru havuzu",
                    }
                    if entry["question"]:
                        for key in {norm(tr), norm(en)} - {""}:
                            by_role[key].append(entry)
        occupations = []
        if CROSSWALK.exists():
            with CROSSWALK.open(encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    tr = row.get("title_tr_machine_translated", "")
                    en = row.get("title_en", "")
                    if tr or en:
                        occupations.append({"title_tr": tr, "title_en": en})
                        if tr:
                            titles[norm(tr)] = tr
                        if en:
                            titles[norm(en)] = en
        _catalog, _occupations = dict(by_role), occupations
        return _catalog, _occupations

def get_questions(role: str):
    catalog, occupations = load_catalog()
    key = norm(role)
    match_key = key if key in catalog else ""
    if not match_key and key:
        # Accept exact title matches from the crosswalk and conservative token overlap.
        for occupation in occupations:
            for title in (occupation.get("title_tr", ""), occupation.get("title_en", "")):
                candidate = norm(title)
                if candidate and (candidate == key or candidate in key or key in candidate):
                    if candidate in catalog:
                        match_key = candidate
                        break
            if match_key:
                break
    if not match_key and key:
        tokens = set(key.split())
        ranked = []
        for title_key in catalog:
            overlap = len(tokens & set(title_key.split())) / max(1, len(tokens | set(title_key.split())))
            if overlap >= 0.5:
                ranked.append((overlap, title_key))
        if ranked:
            ranked.sort(reverse=True)
            match_key = ranked[0][1]
    entries = catalog.get(match_key, []) if match_key else []
    unique = []
    seen = set()
    for entry in entries:
        qkey = norm(entry["question"])
        if qkey and qkey not in seen:
            unique.append(entry)
            seen.add(qkey)
    if not unique:
        return "", FALLBACK_QUESTIONS
    # Spread the five examples across interview question types where possible.
    selected, types = [], set()
    for item in unique:
        if item["question_type"] not in types:
            selected.append(item)
            types.add(item["question_type"])
            if len(selected) == 5:
                break
    for item in unique:
        if len(selected) == 5:
            break
        if item not in selected:
            selected.append(item)
    title = next((o.get("title_tr") or o.get("title_en") for o in occupations if norm(o.get("title_tr", "")) == match_key or norm(o.get("title_en", "")) == match_key), "")
    return title, selected

def extract_cv(filename: str, payload: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in {".txt", ".md"}:
        text = payload.decode("utf-8-sig", errors="replace")
    elif suffix == ".docx":
        with zipfile.ZipFile(__import__("io").BytesIO(payload)) as archive:
            info = archive.getinfo("word/document.xml")
            if info.file_size > 20 * 1024 * 1024:
                raise ValueError("DOCX içeriği izin verilen sınırı aşıyor.")
            xml = ET.fromstring(archive.read("word/document.xml"))
            text = " ".join(node.text or "" for node in xml.iter() if node.tag.endswith("}t"))
    elif suffix == ".pdf":
        if not PDF_EXTRACTOR.exists():
            raise ValueError("PDF metin aracı bulunamadı; CV'yi DOCX veya TXT olarak yükleyin.")
        with tempfile.TemporaryDirectory(prefix="kobik_cv_") as temp:
            path = Path(temp) / "cv.pdf"
            path.write_bytes(payload)
            try:
                result = subprocess.run(["swift", str(PDF_EXTRACTOR), str(path)], capture_output=True, text=True, timeout=30)
            except (OSError, subprocess.TimeoutExpired) as exc:
                raise ValueError("PDF okunamadı; CV'yi DOCX veya TXT olarak yükleyin.") from exc
            if result.returncode:
                raise ValueError("PDF metni çıkarılamadı; CV'yi DOCX veya TXT olarak deneyin.")
            text = result.stdout
    else:
        raise ValueError("Desteklenen CV biçimleri PDF, DOCX, TXT ve MD.")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        raise ValueError("Dosyadan okunabilir metin çıkarılamadı.")
    return text[:MAX_CV_CHARS]

def get_model():
    global _model, _tokenizer, _model_error
    if _model is not None:
        return _tokenizer, _model
    if _model_error:
        raise RuntimeError(_model_error)
    with _model_lock:
        if _model is not None:
            return _tokenizer, _model
        try:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            torch.set_num_threads(2)
            _tokenizer = AutoTokenizer.from_pretrained(str(MODEL_DIR), local_files_only=True)
            _model = AutoModelForSequenceClassification.from_pretrained(str(MODEL_DIR), local_files_only=True).to("cpu")
            _model.eval()
            return _tokenizer, _model
        except Exception as exc:
            _model_error = f"Yerel model yüklenemedi: {type(exc).__name__}"
            raise RuntimeError(_model_error) from exc

def predict(question: str, answer: str):
    import torch
    tokenizer, model = get_model()
    text = f"Soru: {question} [SEP] Cevap: {answer}"
    tokens = tokenizer(text, truncation=True, padding="max_length", max_length=128, return_tensors="pt")
    with torch.inference_mode():
        logits = model(**tokens).logits
        predicted = int(logits.argmax(-1).item())
    labels = {0: "weak", 1: "average", 2: "excellent"}
    feedback = {
        "weak": "Yanıtta somut eylem, örnek ve sonuç adımlarını açıkça belirtmek gelişim sağlayabilir.",
        "average": "İlgili yaklaşım var. Kendi yaptığınız somut bir adımı ve bunun sonucunu ekleyin.",
        "excellent": "Yanıt yapılandırılmış görünüyor. Kişisel katkınızı ve sonucu doğrulama biçiminizi açıkça koruyun.",
    }
    label = labels.get(predicted, "average")
    return {"label": label, "score": predicted + 1, "feedback": feedback[label]}

def send_json(handler, status: int, data):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.end_headers()
    handler.wfile.write(body)

def model_weights_available() -> bool:
    """Match the weight formats accepted by Hugging Face from_pretrained."""
    names = (
        "model.safetensors",
        "pytorch_model.bin",
        "tf_model.h5",
        "flax_model.msgpack",
        "model.safetensors.index.json",
        "pytorch_model.bin.index.json",
    )
    if any((MODEL_DIR / name).is_file() for name in names):
        return True
    return any(MODEL_DIR.glob("model-*.safetensors")) or any(MODEL_DIR.glob("pytorch_model-*.bin"))

class Handler(BaseHTTPRequestHandler):
    server_version = "KobikLocal/1.0"
    def log_message(self, fmt, *args):
        # Log route/method only; never log request body or candidate content.
        print(f"{self.log_date_time_string()} {self.command} {self.path.split('?')[0]}")

    def do_GET(self):
        route = urlparse(self.path).path
        if route == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)
        elif route == "/api/health":
            send_json(self, 200, {"status": "ok", "model_file_available": model_weights_available(), "model_loaded": _model is not None, "local_only": True})
        elif route == "/api/occupations":
            _, occupations = load_catalog()
            send_json(self, 200, {"occupations": occupations})
        else:
            send_json(self, 404, {"error": "Sayfa bulunamadı."})

    def do_POST(self):
        route = urlparse(self.path).path
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 0 or size > MAX_BODY:
                send_json(self, 413, {"error": "İstek boyutu 6 MB sınırını aşıyor."})
                return
            raw = self.rfile.read(size)
            if route == "/api/questions":
                data = json.loads(raw or b"{}")
                role = str(data.get("role", "")).strip()[:200]
                if not role:
                    send_json(self, 400, {"error": "Pozisyon gerekli."})
                    return
                title, questions = get_questions(role)
                send_json(self, 200, {"matched_occupation": title, "questions": questions})
            elif route == "/api/evaluate":
                data = json.loads(raw or b"{}")
                question = str(data.get("question", "")).strip()[:2000]
                answer = str(data.get("answer", "")).strip()[:12000]
                if not question or len(answer) < 8:
                    send_json(self, 400, {"error": "Soru ve en az 8 karakterlik yanıt gerekli."})
                    return
                send_json(self, 200, predict(question, answer))
            elif route == "/api/cv":
                content_type = self.headers.get("Content-Type", "")
                envelope = BytesParser(policy=policy.default).parsebytes((f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n").encode() + raw)
                part = next((p for p in envelope.iter_parts() if p.get_param("name", header="content-disposition") == "file"), None)
                if part is None:
                    send_json(self, 400, {"error": "CV dosyası bulunamadı."})
                    return
                filename = part.get_filename() or "cv.txt"
                payload = part.get_payload(decode=True) or b""
                if len(payload) > MAX_BODY:
                    send_json(self, 413, {"error": "CV dosyası 6 MB sınırını aşıyor."})
                    return
                text = extract_cv(filename, payload)
                send_json(self, 200, {"text": text, "characters": len(text), "stored": False})
            else:
                send_json(self, 404, {"error": "API yolu bulunamadı."})
        except ValueError as exc:
            send_json(self, 400, {"error": str(exc)})
        except json.JSONDecodeError:
            send_json(self, 400, {"error": "Geçersiz JSON."})
        except RuntimeError as exc:
            send_json(self, 503, {"error": str(exc)})
        except Exception as exc:
            send_json(self, 500, {"error": f"İstek işlenemedi ({type(exc).__name__})."})

def main():
    if not MODEL_DIR.exists():
        raise SystemExit(f"Model klasörü yok: {MODEL_DIR}")
    if not RAW_DATA.exists():
        raise SystemExit(f"Soru havuzu yok: {RAW_DATA}")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"KOBİK AI prototipi: http://127.0.0.1:{PORT}")
    print("Yerel sunucu. CV ve yanıt içerikleri diske kaydedilmez.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatılıyor.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
