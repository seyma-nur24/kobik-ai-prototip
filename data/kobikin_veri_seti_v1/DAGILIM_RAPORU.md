# Dağılım raporu — sürüm 1.0

## Hacim ve bölünme

| Bölüm | Soru kaydı | Meslek sayısı |
|---|---:|---:|
| train | 13.225 | 383 |
| val | 1.673 | 48 |
| test | 1.647 | 48 |
| heldout_test | 4.095 | 120 |
| **Toplam** | **20.640** | **599** |

Train/val/test, görülen mesleklerin 80/10/10 bölünmesidir. Held-out test meslekleri bu bölümlerde yoktur.

## Soru türü ve yanıt etiketleri

| Soru türü | Kayıt |
|---|---:|
| davranışsal (STAR) | 2.003 |
| durumsal (SJT) | 2.003 |
| teknik/bilgi | 2.002 |
| iş sağlığı ve güvenliği | 2.002 |
| pratik/uygulama | 2.000 |
| vaka | 2.001 |
| öğrenme çevikliği | 2.004 |
| problem çözme | 1.994 |
| müşteri ilişkileri | 1.994 |
| etik ikilem | 1.997 |
| yasak soru negatif | 640 (%3,1) |

Her kayıtta bir excellent (5), bir average (3) ve bir weak (1) yanıt vardır. Toplam 61.920 yanıt bulunur. Zorluk: kolay 6.667, orta 7.306, zor 6.667.

## Sektör dağılımı

| Sektör | Soru kaydı |
|---|---:|
| Eğitim | 2.003 |
| Üretim ve imalat | 1.712 |
| Mühendislik ve mimarlık | 1.336 |
| Yönetim ve işletme | 1.096 |
| Finans ve muhasebe | 1.019 |
| İnşaat | 983 |
| Bilişim | 984 |
| Sağlık | 1.405 |
| Bilim ve araştırma | 1.195 |
| Medya, sanat ve tasarım | 974 |
| Kişisel hizmetler | 982 |
| Ulaştırma ve lojistik | 976 |
| Makine ve teknik bakım | 981 |
| Ofis ve idari işler | 984 |
| Güvenlik ve koruma | 832 |
| Satış ve ticaret | 698 |
| Sağlık destek hizmetleri | 610 |
| Sosyal hizmetler | 482 |
| Yiyecek ve konaklama | 526 |
| Tarım ve hayvancılık | 369 |
| Temizlik ve bakım | 264 |
| Hukuk | 229 |

Sektörler O*NET-SOC ana kod gruplarından türetilen kaba kümelerdir; Türkiye NACE eşlemesi değildir.

## İnceleme ve fairness

- `human_review_sample: true`: 1.032 kayıt (%5).
- Karşı-olgusal dosya: 50 eşlenmiş çift / 100 satır.
- Soru tam tekrarları: dosya üretiminde meslek bağlamı soruya eklenmiştir; son tekrar ve n-gram raporu veri kartındaki sınırlılıklara tabidir.
- Meslek sızıntısı: train/val/test/heldout_test bölümleri arasında O*NET-SOC kesişimi yok.
