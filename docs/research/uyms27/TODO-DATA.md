# UYMS 2027: Sizden gereken bilgiler ve ölçümler

Bildiride `\TODO{...}` ile işaretli her boşluk aşağıdaki maddelerden birine karşılık gelir.
Yalnızca **paylaşılabilir (releasable)** bilgileri yazın. Kesin sayı veremediğiniz yerlerde aralık ("yaklaşık 3–4 kişi-ay") yeterlidir.

## A. İç prototipte koşulacak deneyler (§6)

`fault-injection/README.md` adımlarını iç prototipte uygulayın ve oluşan `out/results.csv` dosyasını paylaşın. Dosyada konfigürasyon içeriği yoktur, yalnızca operatör, profil, çıkış kodu, kural ve süre bulunur.

- [ ] A1. 5 platform profili × K tohum (öneri K=5) için temiz konfigürasyonlar üretildi mi? Profil başına yaklaşık |V| ve |E| değerleri.
- [ ] A2. `adapter.py` iç tanımlayıcı şemasına uyarlandı (hangi alanlar eşlendi, kısa not).
- [ ] A3. `run.py` çıktısı `results.csv`.
- [ ] A4. Gecikme ölçümü: Middleware'26 tablosundaki değerler (15.53–100.16 s) hâlâ geçerli mi? Hangi makinede, hangi sürümle ölçüldü? Yeniden ölçüm yapılamıyorsa bu tablo bildiriden çıkarılacak.
- [ ] A5. Prototipte **gerçekte** çalışan kurallar ve kapsamları. Aşağıdaki tabloyu doğrulayın ya da düzeltin:

| Kural | Durum (uygulandı / daha dar / yalnız tanımlı) | Not |
|---|---|---|
| RxO dayanıklılık/güvenilirlik eşleşmesi | ? | topic düzeyi mi, uç-nokta düzeyi mi? |
| PARTITION eşleşmesi | ? | |
| Düğüm başına CPU çekirdek kapasitesi | ? | |
| Çekirdek maskesi çakışmazlığı | yalnız tanımlı | |
| Topic sürekliliği (yetim topic) | ? | |
| Şema eşleşmesi | daha dar (topic adı) | alan düzeyi yok |
| Döngüsel bağımlılık (Tarjan SCC) | ? | |
| Delta-farkında kapı + muafiyet kaydı | ? | imza gerçekten var mı? |
| Çıkış kodları 0/1/2 anlamları | ? | |

## B. Konfigürasyon erişim engelleri: somut kanıt (§7)

- [ ] B1. Prototipin geliştirilmesine harcanan toplam emek (kişi-ay) ve bunun ne kadarının **veri toplama/temizleme** için harcandığı.
- [ ] B2. Konfigürasyon bilgisinin dağıldığı kaynak sayısı ve biçimler (ör. "QoS bilgisi 3 biçimde: XML profil, C++ pragma, başlangıç betiği").
- [ ] B3. Elle hazırlanan JSON tanımlayıcı sayısı ve bir platform için hazırlama süresi.
- [ ] B4. Erişim/onay süreçleri: hangi veri için kimden onay gerekti, ne kadar sürdü, sonuç ne oldu (verildi, reddedildi, beklemede).
- [ ] B5. Kurumsal engeller: güvenlik sınıflandırması, ayrı sürüm kontrolü, tersane arşivleri, CMDB'nin programatik erişime kapalı olması. Her biri için bir cümlelik somut örnek.
- [ ] B6. Bu engellerin benimsemeye etkisi (ör. "kapı yalnız X dalında, uyarı kipinde çalışıyor").

## C. Yeniden düzenleme / hata önleme örnekleri (§7)

- [ ] C1. Tanı kipinin (baseline grafı) gerçek bir platformda bulduğu en az **bir** somut bulgu (ör. "N adet yetim topic, M SCC döngüsü; şu kadarı giderildi"). Varlık adları anonimleştirilebilir.
- [ ] C2. Varsa CI kapısının bir aday sürümü durdurduğu ya da uyarı ürettiği gerçek bir olay.
- [ ] C3. Yoksa bunu açıkça belirteceğiz. Uydurma örnek **kullanılmayacak**.

## D. Biçim

- [ ] D1. UYMS 2027 resmi şablonu ve sayfa sınırı (gelince bildiri şablona taşınacak).
- [ ] D2. Yazar listesi ve kurum bilgileri aynı mı kalıyor? Adların Türkçe yazımı (İbrahim, Yiğit, Karagöz, Ömer Kürşat Uçarer, Erşen/Ersen?) ve ARMERKOM birim adı teyit edilmeli. Bildiride şimdilik ASCII yazım var.
- [ ] D3. Teşekkür bölümündeki yapay zekâ beyanı genişletildi ("dil düzenlemesi ve deney düzeneğinin kodlanması"). Uygun mu?
- [ ] D4. Sayılar değişince metindeki Türkçe ekleri kontrol edin (ör. `%\FIrecall'ünü`, `\FIneedless'inde`).
- [ ] D5. Yeniden üretilebilirlik için kalıcı adres (ör. Zenodo DOI). Düzenek ve oyuncak kapı paylaşılabilir mi?
- [ ] D6. [8] (RASSE 2025) DOI'sinin yayımlanmış kayıtla aynı olduğunu teyit edin.

## E. Bildiride iç prototiple teyit edilecek iddialar

- [ ] E1. Kapı kararı yalnız konu **kritiklik sınıfına** (emniyet/görev/yardımcı) mı bağlı? Sayısal QoS ağırlıkları kapı kararına giriyor mu? (§3 "Kritiklik")
- [ ] E2. Muafiyet kaydında kriptografik imza var mı? (Middleware'26 sürümü "imzalı" diyordu. Yeni metin yalnız "onaylı ve süreli" diyor.)
- [ ] E3. Kapalı-arıza (exit 2 → hattı durdur) kipi gerçekten emniyet dallarında açık mı?
