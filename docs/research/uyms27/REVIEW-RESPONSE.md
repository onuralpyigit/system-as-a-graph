# Hakem yorumları → UYMS 2027 değişiklikleri

Middleware '26 Industry Track: iki "Weak reject" (Review #71A, #71B). UYMS'de cevap mektubu yok. Bu dosya hiçbir yorumun atlanmadığını izlemek için tutuluyor.

| # | Hakem | Yorum | Değişiklik | Bölüm |
|---|---|---|---|---|
| 1 | A | Alan terimleri ve kısaltmalar yoğun | Kısaltma sözlüğü tablosu; hiçbir kuralda kullanılmayan kısaltmalar çıkarıldı | §2 |
| 2 | A | Konfigürasyon → graf → sonuç gösteren çalışılmış örnek yok | Küçük tanımlayıcı → graf şekli → enjekte hata → ihlal → çıkış kodu | §5 |
| 3 | A | [8]'e göre yenilik belirsiz | "[8]'den devralınan / SaaG'de yeni" tablosu; katkılar [8]'e göre fark olarak yazıldı | §1, §3 |
| 4 | A, B | Kritiklik ağırlıkları ve önem rubriği karara katkısıyla gösterilmemiş | Ağırlık formalizmi tek cümleye indirildi. Rubriğin katkısı RQ3'te ölçülüyor (önem-körü kapı ile karşılaştırma) | §3, §6 |
| 5 | A, B | Tespit etkinliği kanıtı yok (TP/FP yok) | Kontrollü hata enjeksiyonu deneyi: RQ1 tespit, RQ2 yanlış pozitif, işlem başına Wilson %95 GA | §6 |
| 6 | A | Hedeflenen ve uygulanan yetenekler karışık | Tek bir üç durumlu yetenek tablosu (uygulandı / daha dar / yalnız tanımlı). "Beklenen kaçırma" operatörleri bu farkı ölçülebilir kılıyor | §4, §6 |
| 7 | A | Erişim engellerinde emek ve kurumsal engellere dair somut kanıt yok | Kişi-ay, kaynak/biçim sayısı, onay süreleri, benimseme etkisi (`TODO-DATA.md` B) | §7 |
| 8 | A | Yeniden düzenleme ve hata önleme faydaları örneksiz | En az bir somut tanı-kipi bulgusu (`TODO-DATA.md` C); yoksa iddia kaldırılıyor | §7 |
| 9 | B | Kıyas topolojileri üretilmiş; gecikme tek makinede bir ölçek sınıfı için geçerli | Geçerlilik tehditlerinde açıkça belirtildi | §8 |
| 10 | B | DEADLINE, LATENCY_BUDGET, LIVELINESS QoS skorunda yok | Ağırlıklar artık yalnız önem sıralamasında kullanılıyor; eksik politikalar kapsam dışı olarak listelendi | §3, §8 |
| 11 | B | Özet S1 senaryolarını dramatize ediyor ama yalnız bir kısmı çalışıyor | Özet yalnız uygulanan ve ölçülen kuralları iddia ediyor | Özet |
| 12 | B | Artefakt veya yeniden üretilebilirlik beyanı yok | Hata enjeksiyon düzeneği, operatörler, oyuncak profil ve oyuncak kapı yayımlanıyor; beyan eklendi | Artefakt |
| 13 | B | Formalizm ölçülebilir sonuca bağlanmıyor (düğüm ağırlıkları, kütüphane derecesi log'u) | Kaldırıldı ya da koda referansla tek satıra indirildi | §3 |
| 14 | B | Başlıkta köşeli parantez | "[Industry Track]" kaldırıldı | Başlık |

## İç tutarlılık düzeltmeleri (hakemlerden bağımsız)

- Middleware'26 tablosunda ● olarak işaretlenen RxO, CPU, şema ve PARTITION kurallarının iç prototipte gerçekten çalıştığı `TODO-DATA.md` A5 ile teyit edilecek. Teyit edilmeyen kural "yalnız tanımlı" olarak gösterilecek.
- Gecikme tablosu (15.53–100.16 s) yeniden ölçülmedikçe kullanılmayacak (`TODO-DATA.md` A4).
- Kaynakça tek tek doğrulandı. Çağrının 4. kabul koşulu var olmayan kaynaklara atıf yapan bildirilerin reddedileceğini söylüyor.
