# KOBİK Mülakat Cevabı Değerlendirme Protokolü

## Amaç ve kapsam

Bu protokol, bir adayın belirli bir mülakat sorusuna verdiği cevabın **soru ve pozisyon için gerekli yetkinlikleri ne ölçüde gösterdiğini** değerlendirmek içindir. Dil modeli puanı tek başına işe alım kararı veya aday eleme kararı olarak kullanılmamalıdır.

Mevcut sentetik veri seti (16 benzersiz cevap şablonu; her şablon tek bir kalite etiketiyle eşleşiyor) eğitim hattı ve yazılım entegrasyonu için kullanılabilir. Bu veriyle elde edilen skorlar yalnızca sentetik şablon veri üzerindeki teknik sonuçlardır; gerçek aday cevaplarına genelleme kanıtı sayılmaz.

## Değerlendirme öncesi

Her örnekte aşağıdakiler bulunmalıdır:

- Mülakat sorusu
- Pozisyon veya meslek
- Ölçülmek istenen, pozisyonla ilgili yetkinlik(ler)
- Cevap için geçerli değerlendirme ölçütleri
- Aday cevabının tam metni

Değerlendirici önce soruyu, pozisyonu ve ölçütleri okur; cevabı bunlara göre puanlar. Cevabın uzunluğu tek başına kalite göstergesi değildir. Yazım biçimi, aksan, lehçe, kişilik izlenimi veya korunan kişisel özellikler puanlanmamalıdır. Dilin açıklığı yalnızca cevabın anlaşılmasını etkilediğinde dikkate alınır.

## Üç sınıflı rubrik

| Sınıf | Puan | Ölçülebilir karar ölçütleri |
|---|---:|---|
| **Weak** | 1 | Cevap sorunun temel isteğini karşılamaz ya da büyük ölçüde konu dışıdır; ilgili yetkinliğe dair kullanılabilir kanıt sunmaz; önemli iddialar belirsiz veya kendi içinde çelişkilidir. |
| **Average** | 2 | Cevap soruyu kısmen veya genel olarak yanıtlar; en az bir ilgili nokta içerir fakat somut eylem, bağlam veya sonuç kanıtı sınırlıdır; gerekli yetkinliğin yalnızca bir bölümünü gösterir. |
| **Excellent** | 3 | Cevap sorunun isteğini doğrudan karşılar; pozisyonla ilgili yetkinliği somut eylem veya örneklerle destekler; adayın katkısı ve sonuç anlaşılırdır; iddialar tutarlı ve soruya uygundur. |

### Sınır durumları

- Sadece akıcı, uzun veya kendinden emin olması cevabı Excellent yapmaz.
- Kısa fakat doğrudan ve yeterli kanıt içeren cevap, ölçütleri karşılıyorsa Excellent olabilir.
- Adayın ilgili deneyimi yoksa, makul bir varsayımsal yaklaşım soruya uygunsa kanıt olarak değerlendirilebilir; varsayımsal olduğu gerekçede belirtilir.
- Cevapta kanıt bulunmaması ile adayın yetkin olmadığını varsaymak aynı şey değildir. Puan yalnızca verilen cevaba ilişkindir.
- Sorunun kendisi ayrımcı, hukuka aykırı veya işle ilgisiz bilgi istiyorsa bunu bu üçlü cevap kalite puanına karıştırmayın. Soruyu ayrı güvenlik/uygunluk iş akışına yönlendirin.

## Etiketleme akışı

1. Her cevabı iki değerlendirici birbirinden bağımsız puanlar.
2. Her değerlendirici sınıfı ve kısa, soruya/ölçüte dayalı gerekçeyi kaydeder.
3. Puanlar farklıysa üçüncü değerlendirici veya uzlaşma oturumu nihai etiketi belirler; ilk iki puan da saklanır.
4. Etiketleme başlamadan önce küçük bir pilot tur yapılır. Anlaşmazlık örnekleri incelenerek rubrik netleştirilir ve sürümü artırılır.
5. Tutarlılık, sınıf bazlı anlaşma ve uygun bir değerlendiriciler arası uyum ölçüsüyle raporlanır. Uyum düşükse model eğitiminden önce rubrik ve örnekler gözden geçirilir.

## İnsan incelemesi veri şeması

Her satır tek bir soru-cevap değerlendirmesidir. JSONL'de her satır aşağıdaki alanları içermelidir:

```json
{
  "example_id": "anonim-benzersiz-kimlik",
  "source_group_id": "aynı-görev-veya-kaynak-için-sabit-grup-kimliği",
  "occupation": "pozisyon",
  "question": "mülakat sorusu",
  "competencies": ["ölçülen yetkinlik"],
  "rubric_version": "kobik-interview-v1",
  "answer_text": "aday cevabı",
  "ratings": [
    {"annotator_id": "anonim-degerlendirici-1", "label": "average", "score": 2, "rationale": "Ölçüte dayalı kısa gerekçe."},
    {"annotator_id": "anonim-degerlendirici-2", "label": "excellent", "score": 3, "rationale": "Ölçüte dayalı kısa gerekçe."}
  ],
  "final_label": "average",
  "final_score": 2,
  "adjudication_note": "Uyuşmazlık çözüldüyse kısa karar gerekçesi; değilse null."
}
```

`final_label` izin verilen değerleri `weak`, `average`, `excellent`; `final_score` sırasıyla 1, 2, 3'tür. Değerlendirici kimlikleri ad-soyad yerine anonim kod olmalıdır. Gerekçeler, cevaptan ve ölçütten kanıt göstermeli; yeni hassas kişisel bilgi eklememelidir.

## Veri bölme ve sızıntı önleme

- Önce tam veri üzerinde birebir ve normalize edilmiş soru/cevap tekrarları bulunur. Normalizasyon en azından Unicode tutarlılığı, boşluk ve büyük-küçük harf farklarını ele alır; özgün metin korunur.
- Aynı `source_group_id`, görev, soru ailesi veya kaynak dokümandan gelen örnekler tek bir bölüme atanır.
- Birebir aynı veya kopyalanmış cevaplar eğitim ve değerlendirme bölümleri arasında paylaşılmaz. Çok benzer cevaplar için yakın kopya taraması ayrıca raporlanır.
- Gruplar ayrıldıktan sonra sınıf ve pozisyon kapsamı kontrol edilir. Grup koşulunu bozarak sınıf dengesini yapay biçimde düzeltmeyin. Bir sınıf değerlendirme bölümünde temsil edilemiyorsa, o splitten makro F1/genelleme iddiası çıkarmayın.
- Test bölümü model ve eşik seçimi sırasında açılmaz; son değerlendirme için kilitli tutulur. Model veya rubrik değişirse yeni sürüm ve yeni test örnekleri kullanılır.
- Mevcut sentetik sette az sayıda şablon ve Weak/Average başına yalnızca ikişer şablon bulunduğundan, şablon bazlı holdout güvenilir ana test oluşturmaz.
- Gerçekçi genelleme değerlendirmesi için yeni, çeşitli ve insan tarafından etiketlenmiş cevaplar toplanmalıdır. Bu cevaplar önceki sentetik eğitim örneklerinden ve şablonlarından bağımsız olmalıdır.

## Raporlama

Her deneyde veri kaynağı ve sürümü, örnek/grup sayısı, sınıf dağılımı, tekrar kontrolleri, bölme yöntemi ve modelin hangi veriler üzerinde eğitildiği açıkça yazılır. En azından macro F1, sınıf bazında precision/recall/F1, karışıklık matrisi ve etiketleyiciler arası uyum raporlanır. Sentetik şablon testleri gerçek cevaplarda başarı gibi sunulmaz.

## İnsan etiketleri ile model tahminlerini ayırma

İnsan değerlendirmeleri veri kaynağıdır; model çıktıları bunların yerine yazılmaz. Her değerlendirme çalışmasında insanın nihai etiketi ve gerekçesi sabit tutulur. Model tahmini, model sürümü, tahmin zamanı ve varsa olasılıkları ayrı bir tahmin çıktısında `example_id` ile eşleştirilir. Test tahminleri insan etiketiyle karşılaştırılarak ölçülür; test etiketi model girdisine, eğitim hedefine veya eşik seçimine sızdırılmaz. Raporlarda insan etiketlerinin nasıl üretildiği ile model performansı ayrı başlıklarda verilir.

## Eksik kaynak kimlikleri ve yakın kopyalar

`source_group_id` bilinmiyorsa kimlik uydurulmaz; alan eksik olarak işaretlenir ve örnek exact/near-duplicate eşleştirmesiyle yine grup sızıntısına karşı kontrol edilir. Yakın kopya adayları otomatik benzerlik eşiğiyle işaretlenebilir, ancak farklı adayların bağımsız ve anlamlı cevapları yalnızca benzer göründükleri için silinmez. Nihai birleştirme kararı ve kullanılan kural sürümü deney kaydında belirtilir.
