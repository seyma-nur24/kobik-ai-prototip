# KOBİK AI

KOBİK AI, Türkçe mülakat sorularına verilen yanıtları incelemek için hazırlanmış yerel bir teknik prototiptir. Mevcut BERTurk kontrol noktasını kullanır ve yanıt kalitesi tahmini verir. Aday seçmez, sıralamaz veya işe alım kararı vermez.

## Kurulum ve yerel çalıştırma

Python 3.10 veya 3.11 önerilir. macOS'ta proje kök klasöründe:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app/server.py
```

Proje ZIP'i `.venv` klasörünü içermez. Model ve veri dosyaları ZIP'te bulunur. Kurulumdan sonra tarayıcıda `http://127.0.0.1:8765` adresini açın. Sunucuyu terminalde `Ctrl+C` ile kapatın. İlk değerlendirmede model yerel diskten yüklenir.

API ve form akışı kontrollerini çalıştırmak için:

```sh
python -m unittest discover -s tests -v
```

CV için PDF, DOCX, TXT ve MD kabul edilir. PDF metni macOS PDFKit ile çıkarılır. Dosya geçici olarak yerel bir dizine yazılır ve çıkarım bitince silinir. CV metni modele puanlama için gönderilmez; yanıt metni de diske kaydedilmez. Uygulama yalnızca `127.0.0.1` üzerinde dinler.

## Önemli sınırlar

- Modelin eğitim, test ve görülmemiş meslek bölümleri aynı 16 cevap metnini tekrar kullanır. Kilitli testteki 4.941 yanıtın ve görülmemiş meslek testindeki 12.285 yanıtın tamamı eğitimde birebir görülmüştür.
- Bu nedenle raporlanan test puanları yeni veya gerçek aday yanıtlarına genelleme kanıtı değildir.
- Adayın adı, CV'si, yaşı, eğitimi veya diğer profil bilgileri model puanına girmez.
- CV ve yanıtlar uygulamada saklanmaz. Sunucu erişim günlüğü yalnızca HTTP yolu ve istek türünü yazar.
- Üretilen puan yalnızca prototip gösterimidir; işe alım veya eleme amacıyla kullanılmamalıdır.
- Rol soru havuzu O*NET 31.1 görevlerinden türetilmiş sentetik içerik kullanır. Bazı Türkçe unvanlar makine çevirisidir.

## Proje dosyaları

- `app/server.py`: yerel web prototipi ve API
- `app/extract_pdf.swift`: PDFKit ile yerel metin çıkarımı
- `src/insan_nihai_veri_olustur.py`: R1, R2 ve R3 etiketlerini birleştirir
- `src/model_degerlendir.py`: test kümelerini değerlendirir ve tam cevap tekrarlarını denetler
- `data/insan_degerlendirme/nihai_veri/kontrollu_ornekler_nihai.jsonl`: 12 kontrollü insan değerlendirmesi
- `results/model_test_sonuclari.json`: mevcut modelin test sonuçları ve sızıntı denetimi
- `results/model_degerlendirme_raporu.md`: ölçümler ve sınırlamalar
- `data/kobikin_veri_seti_v1/DATASET_CARD.md`: kaynaklar, lisans, üretim yöntemi ve veri sınırları

## Veri ve kullanım kapsamı

Kaynak veri sentetiktir. Gerçek aday yanıtları için izinli ve anonimleştirilmiş örnekler `data/insan_degerlendirme/ham_veri/gercek_cevaplar/` klasörüne ancak gerekli izinler alındıktan sonra eklenebilir. Mevcut model teknik prototip olarak korunur; yeni veri toplama ve yeniden eğitim bu teslimin kapsamında değildir.
