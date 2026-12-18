# KOBİK AI demo senaryosu

## Hazırlık

1. Proje kökünde `./.venv/bin/python app/server.py` komutuyla yerel sunucuyu başlatın.
2. Tarayıcıda `http://127.0.0.1:8765` adresini açın.
3. Yalnızca sentetik örnek yanıt kullanacağınızı ve ekranın işe alım kararı üretmediğini sunum başında belirtin.

## Kesintisiz gösterim akışı

1. **Pozisyon:** Arama alanında `Logistics Analysts` (veya listede görünen uygun bir İngilizce meslek adı) seçin. Türkçe unvanların makine çevirisi olabileceğini kısaca açıklayın.
2. **CV önizleme:** İsteğe bağlı olarak zararsız, sentetik `TXT` ya da `DOCX` CV dosyası yükleyin. Metnin önizlemede göründüğünü, puanlama için modele gitmediğini gösterin. Gerçek kişiye ait CV kullanmayın.
3. **Soru:** “Pozisyona uygun örnek soruları getir” düğmesine basın ve listeden bir soruyu seçin. Eşleşme bulunmazsa genel örnek soruların gösterildiğini açıklayın.
4. **Yanıt:** Aşağıdaki örnek metni yanıt alanına yapıştırın:

   > Önce ekip arkadaşımı dinler ve sorunun kaynağını netleştiririm. Uygulanabilir çözüm adımlarını birlikte belirler, gerekirse yöneticimden destek isterim. Sonucu takip edip ekibi bilgilendiririm.

5. **Sonuç:** “Yanıtı değerlendir” düğmesine basın. Yerel modelin sınıf tahmini ve sınıfa bağlı genel gelişim geri bildirimi ekranda görünür. Tahminin kısa ve şablon tabanlı olduğunu, bağımsız performans kanıtı olmadığını belirtin.
6. **Temizleme:** “Alanları temizle” düğmesine basın. Form ve sonuç alanlarının sıfırlandığını gösterin.
7. **Kapatma:** Terminalde `Ctrl+C` ile yerel sunucuyu durdurun.

## Sunumda söylenecek sınır

Test metriklerinde cevap şablonu sızıntısı vardır. Model gerçek aday yanıtlarında doğrulanmamıştır. Ekrandaki tahmin eğitim ve teknik gösterim içindir; aday seçimi veya işe alım kararına temel olamaz.
