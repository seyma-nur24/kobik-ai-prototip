# Kontrollü örnekler: puanlama kapanış raporu

- Toplam örnek: 12
- R1 ve R2 aynı puanı verdi: 5/12 (%41,7)
- R3 uzlaşma puanı verdi: 7 anlaşmazlık
- Nihai etiket dağılımı: mükemmel 8, ortalama 3, zayıf 1
- Nihai JSONL, her değerlendiricinin puan ve gerekçesini ayrı saklar. Beş ortak kararda R1/R2 etiketi, yedi anlaşmazlıkta R3 etiketi nihai etiket olarak kullanılmıştır.
- Bu 12 kayıt kontrollü sentetik örnektir; gerçek aday yanıtı ya da üretim için yeterli eğitim verisi değildir.

## Mevcut model sonuçları ve kısıtlar

Mevcut BERTurk kontrol noktası, eğitimde kullanılan soru-cevap metin birleştirme biçimiyle değerlendirildi. Kilitli testte 4,941 cevap için accuracy 0.966, macro F1 0.967; görülmemiş meslek testinde 12,285 cevap için accuracy 0.973, macro F1 0.974 elde edildi.

Ancak veri bölümleri bağımsız değil: train içinde yalnızca 16 benzersiz cevap metni var; testteki 4,941 ve heldout_test'teki 12,285 cevabın metni train'de birebir bulunuyor. Bu nedenle yüksek skorlar yeni cevaplara veya gerçek aday yanıtlarına genelleme kanıtı sayılamaz. Bu veri setinde cevap şablonları bölümler arasında tekrar ettiği için, geçerli bir bağımsız test kurmak üzere yanıt çeşitliliği olan yeni veriye ihtiyaç var.

Bu 12 kontrollü örnekle yeniden eğitim yapmadım; örnek sayısı küçük ve nihai sınıflar dengesiz. Güvenilir kullanım için farklı, izinli ve insan etiketli gerçek yanıtlardan bağımsız eğitim ve değerlendirme kümeleri toplanmalı; ardından model yeniden eğitilip yeni kilitli testte ölçülmelidir.

## Sınırlamalar

5/12 tam puan uyumu küçük kontrollü örneklemde düşük ön uyuma işaret eder. Bu oran yalnızca özetleyicidir; 12 kayıtla değerlendiriciler arası güvenilirlik hakkında güçlü sonuç çıkarılamaz. R1 gerekçelerinin bir kısmı genel kaldığından, rubrik eğitimi ve gerekçe kalitesi iyileştirilmelidir.
