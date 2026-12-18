# Kobikin mülakat veri seti — sürüm 1.0

## İçerik

20.000 standart soru kaydı, 640 yasak soru tanıma/yeniden yazma kaydı ve toplam **20.640 JSONL kaydı** üretildi. Her kayıtta üç sentetik aday yanıtı bulunur: excellent, average ve weak. Toplam 61.920 puanlanmış yanıt vardır. 599 farklı O*NET-SOC mesleği kullanılmıştır.

Teslim dosyaları:

- `train.jsonl`, `val.jsonl`, `test.jsonl`: Meslek grupları ayrık; görülen meslekler arasında oran 80/10/10.
- `heldout_test.jsonl`: Ayrı, yalnızca görülmemiş mesleklerden oluşan bölüm.
- `occupations_crosswalk.csv`: O*NET kodu, unvan, sektör ve varsa ESCO/MYK eşlemesi.
- `counterfactual_pairs.jsonl`: Aynı soru ve yanıt puanlarını farklı aday profil metniyle eşleyen 50 çift (100 satır).
- `DATASET_CARD.md`, `DAGILIM_RAPORU.md`.

## Kaynaklar, sürüm ve lisans

- **O*NET Database 31.1, Aralık 2026.** Resmî [O*NET Database](https://www.onetcenter.org/database.html) sayfasından indirilen `occupation_data.csv` (1.016 meslek satırı), `task_statements.csv` (18.838 görev satırı), `essential_skills.csv` (18.200 satır), `knowledge.csv` (60.060 satır) ve `abilities.csv` (94.640 satır) kullanıldı. Görev kimlikleri (`Task ID`) JSONL içindeki yetkinlik referanslarında tutulur. O*NET 31.1 indirilebilir verisi CC BY 4.0 lisanslıdır. Atıf: “This page includes information from the O*NET 31.1 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O*NET® is a trademark of USDOL/ETA.” Türetilen içerikte değişiklik olduğu belirtilmelidir.
- **ESCO v1.2.1** (son güncelleme 10.12.2025): [meslek sınıflandırması](https://esco.ec.europa.eu/en/classification/occupation_main), [API](https://esco.ec.europa.eu/en/use-esco/use-esco-services-api/esco-web-service-api). Önceki pilotta doğrulanan 8 meslek eşlemesi korunmuştur. Bu üretimde 599 mesleğin tamamı ESCO API’sinde tek tek aranıp doğrulanmadı; URI/ISCO alanları doğrulanmayan mesleklerde boş bırakılmış, güven `low` yazılmıştır. Bu nedenle CSV, tam ESCO çapraz tablosu değildir.
- **MYK**: [Ulusal Meslek Standardı portalı](https://portal.myk.gov.tr/). Sadece önceki kaynak kontrolünde doğrulanan İş Makinesi Bakım ve Onarımcısı `13UMS0368-4`, Seviye 4 referansı eşlenmiştir. Diğer roller için MYK standardı uydurulmamıştır. EQF seviyesi eşlemesi bu sürümde yapılmadı.

O*NET’in Work Activities, Work Context, Work Styles ve Technology Skills dosyaları bu çalışmada indirilemedi; üretim O*NET görev cümleleri, temel beceriler, bilgi ve yetenek tablolarına dayanır. İndirilemeyen tabloları kullanılmış gibi göstermiyoruz.

## Üretim yöntemi ve bilinen sınırlılıklar

Kaynak görev metni İngilizcedir. Her JSONL kaydı tam O*NET görev kimliğini ve `task_source_excerpt_en` alanında kaynak görev cümlesini saklar. Türkçe soru, kaynak cümlenin birebir çevirisi değildir; KOBİ bağlamında göreve dayalı sentetik senaryodur. Türkçe unvanlar otomatik sözlük eşlemesiyle çevrilmiştir ve insan dil incelemesi görmemiştir. `machine_translated: true` bu nedenle otomatik/insan onaysız metin üretimini belirtir; çeviri kalitesi garanti edilmez.

Yanıtlar doğal insan görüşmesi yanıtı olarak LLM ile tek tek yazılmamış; şablon tabanlı sentetik yanıtlardır. Her soruda mükemmel/orta/zayıf cevap, kanıt alıntısı, gerekçe, puan ve 1/3/5 rubrik çapaları bulunur. Yanıt çeşitliliği ve doğallığı sınırlıdır; gerçek aday verisi değildir ve insan kalite incelemesi olmadan doğrudan üretim modeline verilmemelidir.

640 negatif örnek (%3,1) medeni durum, hamilelik/aile planı, din, etnik köken, siyasi görüş, sendika üyeliği, sağlık/engellilik, yaş ve ana dil/köken gibi yasak/özel bilgi sorularını reddedip işle ilgili alternatife yönlendirir. Bu hukuki örnekler sentetiktir; hukuk görüşü değildir. İş hukuku ve KVKK için uzman incelemesi gerekir.

`counterfactual_pairs.jsonl` 50 eşlenmiş çiftten oluşur. Aynı soru, yanıt ve puanlar profil cümlesi değiştirilerek tekrar edilir; bu eşitlik yapısal olarak sağlanmıştır, model çıktılarına dayalı istatistiksel fairness testi değildir. `human_review_sample: true` alanı kayıtların rastgele %5’ini (1.032 kayıt) incelemeye işaretler.

N-gram/embedding tekrar eşiği ölçülmedi; exact duplicate soru kontrolü uygulandı. Aynı görev için kullanılan soru kalıpları sınırlı olduğundan anlamsal tekrar riski sürer. Veri ABD O*NET görev taksonomisinden türetilmiştir; Türkiye'deki mevzuat, görev kapsamı, MYK standardı veya KOBİ uygulamasıyla eşdeğer kabul edilmemelidir.

## Sürüm

- `1.0.0`, oluşturma tarihi: 2026-12-16 (Europe/Istanbul)
- Soru/yanıt içeriği sentetiktir; kaynak görevler ve kodlar O*NET atıf yükümlülükleriyle kullanılır.
