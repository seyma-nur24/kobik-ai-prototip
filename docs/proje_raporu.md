# KOBİK AI proje raporu

## Özet

KOBİK AI, Türkçe mülakat sorularına verilen yanıtları sınıflandıran ve genel gelişim geri bildirimi gösteren yerel bir teknik prototiptir. Proje, mevcut BERTurk modelini arayüze bağlar. Sistem aday seçmez, sıralamaz veya işe alım kararı vermez.

## Amaç ve kapsam

Amaç; pozisyon için örnek soru sunan, isteğe bağlı CV metnini yerel olarak önizleten, kullanıcının seçtiği mülakat yanıtına model tahmini ve kısa gelişim önerisi veren bir akışı göstermektir. CV içeriği modele gönderilmez. Yeni veri toplama ve model eğitimi bu teslimin kapsamına alınmamıştır.

## Yöntem ve veri

Soru havuzu O*NET tabanlı sentetik mülakat soruları ile tekrarlanan sentetik yanıt şablonlarından oluşur. Kaynak ve üretim ayrıntıları `data/kobikin_veri_seti_v1/DATASET_CARD.md` dosyasındadır. Kontrollü insan değerlendirmesi 12 örneği içerir: 5 örnekte R1/R2 uzlaşmış, 7 uyuşmazlığı R3 çözmüştür. Nihai dağılım 8 Excellent, 3 Average ve 1 Weak'tir. Bu küçük pilot genellenebilir değerlendirici güvenilirliği göstermez.

## Model ve ölçüm

Mevcut BERTurk sınıflandırıcısı `Soru: ... [SEP] Cevap: ...` metnini alır ve Weak, Average veya Excellent sınıfı üretir. Mevcut ağırlıklar korunmuştur.

| Bölüm | n | Accuracy | Macro F1 |
| --- | ---: | ---: | ---: |
| Test | 4.941 | 0,9664 | 0,9665 |
| Görülmemiş meslek testi | 12.285 | 0,9735 | 0,9735 |

Bu skorlar bağımsız yanıt genellemesini kanıtlamaz. Eğitim verisinde 16 farklı yanıt metni bulunur; değerlendirme bölümlerindeki tüm cevap metinleri eğitimde birebir yer alır. Model yeni gerçek aday yanıtlarında doğrulanmamıştır. Ayrıntılar `results/model_degerlendirme_raporu.md` içindedir.

## Mimari ve gizlilik

Arayüz ve Python HTTP sunucusu aynı bilgisayarda, yalnızca `127.0.0.1` üzerinde çalışır. Sunucu model dosyalarını yerel diskten yükler. Pozisyon soru eşleştirmesi yerel sentetik havuzdan yapılır. PDF, DOCX, TXT ve MD CV içeriği önizleme için çıkarılır; CV ve yanıt saklanmaz ve bir ağ servisine gönderilmez. PDF çıkarımı macOS PDFKit kullanır.

## Sınırlılıklar ve sorumlu kullanım

Sentetik cevap tekrarları ölçüm sonuçlarını şişirir. Pozisyon başlıklarının bir bölümü makine çevrisidir. Gelişim önerisi sınıf temelli genel metindir; ayrıntılı yetkinlik ölçümü olarak yorumlanmamalıdır. Prototip eğitim ve teknik gösterim içindir. İşe alım, eleme veya aday sıralama kararında kullanılmamalıdır. Gerçek aday verisiyle değerlendirme için izinli, anonimleştirilmiş ve bağımsız bir veri kümesi gerekir.

## Çalıştırma ve doğrulama

Kurulum `README.md` içinde, API testleri `tests/test_server_api.py` içindedir. `python -m unittest discover -s tests -v` komutu beş API ve akış kontrolünü çalıştırır.
