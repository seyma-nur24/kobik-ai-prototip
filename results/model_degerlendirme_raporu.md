# BERTurk değerlendirme raporu

## Sonuçlar

| Bölüm | Cevap sayısı | Accuracy | Macro F1 | Zayıf F1 | Ortalama F1 | Mükemmel F1 |
|---|---:|---:|---:|---:|---:|---:|
| Test, görülen meslek grupları | 4,941 | 0.9664 | 0.9665 | 0.9505 | 0.9589 | 0.9902 |
| Test, görülmemiş meslek grupları | 12,285 | 0.9735 | 0.9735 | 0.9606 | 0.9652 | 0.9947 |

Karmaşıklık matrislerinde satırlar gerçek, sütunlar tahmin sınıfıdır. Sınıf sırası zayıf, ortalama, mükemmeldir.

Test matrisi: `[[1595, 49, 3], [85, 1562, 0], [29, 0, 1618]]`

Görülmemiş meslek matrisi: `[[3972, 116, 7], [167, 3928, 0], [36, 0, 4059]]`

## Yorum ve veri sızıntısı

Skorlar sentetik veri üzerindeki teknik ölçümlerdir. Veri denetiminde train bölümünde 16 benzersiz cevap metni bulundu. Test bölümündeki 4,941/4,941 cevabın ve görülmemiş meslek testindeki 12,285/12,285 cevabın metni train'de birebir yer alıyor. Bu, etiketlenen cevap şablonlarının bölümler arasında tekrar ettiğini gösterir; sonuçlar bağımsız genelleme başarısı olarak yorumlanmamalıdır.

Kilitli test etiketleri eğitim veya eşik seçiminde kullanılmadı. Mevcut model değişmeden tahmin üretildi. Protokole uygun yeni kıyaslama için birbirinden farklı cevap metinleri içeren ve insan tarafından etiketlenmiş yeni veri gerekir.
