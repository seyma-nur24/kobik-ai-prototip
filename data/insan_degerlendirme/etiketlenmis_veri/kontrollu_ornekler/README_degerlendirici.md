# Değerlendirici akışı

`r1_kuyruk.jsonl` kullanıcı tarafından puanlandı. `r2_kuyruk.jsonl` ikinci değerlendiriciye verilecek 12 kaydın kör kopyasıdır; R1 ve AI taslak etiketlerini içermez. R2 her cevaba bağımsız puan ve kısa gerekçe girmeli; bu dosya R1/AI sonuçları gösterilmeden değerlendirilmelidir.

`veri_kalite_raporu/r1_ai_karsilastirma.jsonl` yalnızca AI taslağı ile R1 arasındaki farkları gösterir. AI taslağı ikinci insan değildir. Farklılıklar R2 bağımsız değerlendirmesinden sonra uzlaşma için incelenir; otomatik nihai etiket değildir.

Nihai veri oluşturma betiği iki insan değerlendiricinin etiket ve gerekçeleri dolu olup eşleşmesini şart koşar; farklı etiketler uzlaşma gerektirir. Sentetik örnekler, gerçek aday seçimi veya işe alım kararı için kullanılmamalıdır.
