# KOBİK AI yerel prototipi

## Başlatma

1. Terminalde KOBİK AI klasörüne geçin.
2. `./.venv/bin/python app/server.py` komutunu çalıştırın.
3. Tarayıcıda `http://127.0.0.1:8765` adresini açın.
4. Pozisyonu yazın veya listeden seçin ve örnek soruları getirin.
5. Bir soru seçip yanıt metnini girin. “Yanıtı değerlendir” model tahminini ve genel gelişim önerisini gösterir.
6. CV eklemek isterseniz PDF, DOCX, TXT veya MD dosyası seçin. Metin yalnızca formda önizlenir; puanlamaya katılmaz.
7. Oturumu bitirirken “Alanları temizle”yi seçin. Sunucu terminalinde `Ctrl+C` ile uygulamayı kapatın.

## Sonuçların anlamı

Ekrandaki Zayıf, Ortalama veya Mükemmel etiketi mevcut BERTurk modelinin tahminidir. Gelişim önerisi genel ve rubriğe dayalıdır. Bu sonuç adayın uygunluğunu veya işe alınıp alınmamasını göstermez.

Model, tekrarlanan sentetik cevap metinleriyle eğitilmiştir ve gerçek aday cevaplarında bağımsız olarak doğrulanmamıştır. Test başarısı gibi sunulmamalıdır.

## Gizlilik ve sınırlar

Uygulama yalnızca yerel bilgisayarda çalışır. CV dosyası için çıkarılan metin ve mülakat yanıtı kalıcı olarak yazılmaz veya bir ağ servisine gönderilmez. CV, eğitim/deneyim ayrıntıları ve aday kimliği modele verilmez. Dosyayı seçmek istemezseniz CV'den gerekli bilgileri elle not edebilirsiniz.

PDF metni macOS PDFKit tarafından çıkarılır. Taranmış, görüntü tabanlı veya parola korumalı PDF'lerde metin bulunamayabilir; bu durumda metni DOCX/TXT olarak yükleyin. Uygulama, PDF'i OCR ile işlemez.
