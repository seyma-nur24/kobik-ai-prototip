# KOBİK AI teknik prototip teslimi

## Kapsam

Bu teslim mevcut BERTurk modelini korur; yerel web arayüzü, rol bazlı sentetik soru seçimi, isteğe bağlı yerel CV metin önizlemesi ve mülakat yanıtı tahmin akışını içerir. CV ve yanıt metinleri saklanmaz. Model tahmini işe alım kararında kullanılmamalıdır.

## Tamamlanan bileşenler

- R1, R2 ve R3 puanlarının 12 kontrollü örnek üzerinde birleştirilmesi
- Mevcut BERTurk modelinin test ve görülmemiş meslek ayrımlarında ölçülmesi
- Tam yanıt metni tekrarlarının bölümler arasında denetlenmesi
- 127.0.0.1 üzerinde çalışan yerel arayüz ve model API'si
- Tekrarlanabilir API smoke testleri; son çalıştırmada 5 test geçti
- `requirements.txt` ile sabitlenmiş çalışma zamanı paketleri
- PDF, DOCX, TXT ve MD CV metinlerini geçici ve yerel olarak okuma; CV'yi model girdisinden ayrı tutma
- Kullanım, gizlilik ve model sınırlarının belgelenmesi

## Model ölçümleri

| Bölüm | Yanıt sayısı | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Test | 4.941 | 0,9664 | 0,9665 |
| Görülmemiş meslek testi | 12.285 | 0,9735 | 0,9735 |

Bu puanlar bağımsız cevap genellemesi göstermez: eğitim bölümünde yalnızca 16 farklı yanıt metni vardır; test ve görülmemiş meslek bölümlerindeki her yanıt metni eğitimde birebir yer alır. Modelin gerçek, yeni aday yanıtlarında başarısı kanıtlanmamıştır.

## Veri ve insan değerlendirmesi

12 kontrollü sentetik örneğin 5'inde R1/R2 aynı puanı verdi. 7 anlaşmazlık R3 tarafından çözüldü. Nihai etiket dağılımı 8 Mükemmel, 3 Ortalama ve 1 Zayıf'tır. Bu küçük pilot, etiketleyiciler arası güvenilirlik iddiasını desteklemez.

Ana veri seti O*NET tabanlı sentetik sorular ve tekrar eden sentetik cevap şablonları içerir. Gerçek cevap veri alanı boş. Veri kartı kaynak, lisans ve üretim sınırlamalarını açıklar.

## Kurulum ve tekrar doğrulama

Proje ZIP'i `.venv` klasörünü içermez. `requirements.txt` içindeki paketler kurulduktan sonra `python app/server.py` ile uygulama başlatılır. API kontrolleri `python -m unittest discover -s tests -v` komutuyla yeniden çalıştırılabilir. Son doğrulamada sağlık kontrolü, pozisyon/soru API'si, CV metin önizlemesi, form kontrolleri ve mevcut modelden gerçek tahmin alındı.

## Güvenli kullanım notu

KOBİK AI bu teslimde eğitim/geri bildirim amaçlı teknik prototiptir. Aday seçme, sıralama, eleme veya işe alım kararı için kullanılmamalıdır. Gerçek aday verilerinin eklenmesi için geçerli izin, anonimleştirme ve bağımsız değerlendirme gerekir.
