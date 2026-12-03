# Yazılım Test Tanımı (STD): Sayısal Sistem Modeli (DSM)

> Bu belge [STD.md](STD.md)'nin Türkçe karşılığıdır. Esas (normatif) metin İngilizce STD.md'dir. Test durumu kimlikleri, ister kimlikleri ve bölüm yapısı birebir aynıdır. STD.md'deki her değişiklik bu belgeye aynı çekme isteğinde işlenir.

Bu belge, CSCI'ın [SRS](../requirements/SRS.tr.md)'yi karşıladığını gösteren yeterlilik test durumlarını tanımlar:

* Her test durumu, [SDD §3](../design/SDD.tr.md#3-ayrıntılı-tasarım)'teki bir tasarım öğesini veya onun bir parçasını sınar.
* Her test durumu prosedürünü ve beklenen sonucunu belirtir.
* Her test durumu, kendisini hâlihazırda kapsayan otomatik testleri listeler.

Bir kabul eşiği hâlâ açık bir tasarım noktasına bağlıysa, test durumu yalnızca mekanik olarak doğrulanabilen davranışı kontrol eder ve erteleyen tasarım noktasını belirtir ([ADR Yol Haritası §6.1](../design/ADR-ROADMAP.md#61-deferred-design-points--adr)). Eşik değeri uydurmaz.

**Kurallar:**
* Test durumu kimlikleri `TC-<bileşen>-NN` biçimindedir. Kararlıdırlar; yeni bir test durumu bir sonraki boş numarayı alır.
* **Otomasyon** satırı, test durumunu hâlihazırda kapsayan pytest modüllerini adlandırır. Yollar, önekinin belirttiği gibi `mdg/tests/` veya `dve/tests/`'e görelidir. ⬜ henüz otomatik kapsama olmadığını gösterir.
* Test stratejisi, sahte (fake) adaptörler ve kalite kapıları [ADR-0021](../design/adr/0021-test-strategy-and-quality-gates.md)'dedir.

**Tablo 1. Test durumu dağılımı**

| Bileşen | Test durumu | Otomatik (en az kısmen) |
|---|---|---|
| MDG | 6 | 6 |
| SCG | 3 | 0 |
| FDM | 3 | 0 |
| ADM | 3 | 0 |
| SMM | 8 | 0 |
| DVE | 19 | 3 |
| **Toplam** | **42** | **9** |

---

## 1. MDG: Model Veri Üreteci

**TC-MDG-01: Veri kaynağı konfigürasyonu** (MDG.2–4)
1. Dört kaynak tipinin (CMDB, kaynak kodu deposu, paket deposu, ağ topolojisi) her biri için bir konfigürasyon tanımlayın ve kaydedin: tip, ad, erişim yöntemi, adres, kimlik bilgileri.
2. Yeniden yükleyin: her konfigürasyon geri alınır ve düzenlenebilir. Hiçbir kimlik bilgisi bir Model Kurulum Verisi dosyasında veya hata kaydında yer almaz.
3. Ağ topolojisi: önce yapılandırılan kaynaktan otomatik olarak, sonra elle girişle alın.

*Beklenen:* dört kaynak tipinin tümü kalıcı olarak saklanır; her iki topoloji yöntemi de çalışır.
*Otomasyon:* `mdg/test_config.py`, `dve/services/test_data_source_service.py`, `dve/test_api.py` (bağlanma, reddedilen kimlik bilgileri). Eksikler: oturumlar arası kaydetme, paket deposu, elle topoloji.

**TC-MDG-02: Konfigürasyon verisi alımı** (MDG.5–9, 18)
1. Projeleri, bir projenin platformlarını ve bir platformun sürümlerini alın. Yürürlükteki sürüm işaretlidir.
2. Sırayla eksik veri, erişim hatası ve format uyumsuzluğu enjekte edin. Her biri veri alımını hata durumu ile işaretler.

*Beklenen:* bağlam verileri yürürlükteki sürüm işaretli olarak alınır ve her arıza bir hata durumu üretir.
*Otomasyon:* `mdg/services/test_acquire_project_context.py`, `mdg/adapters/test_mysql_config_management_repository.py`, `dve/test_api.py` (projeler, platformlar, sürümler). Eksik: format uyumsuzluğunun ayrı bir durum olarak ele alınması.

**TC-MDG-03: Envanter ve aday sürümler** (MDG.10–12)
1. Bir bağlamın Yazılım Birimi Sürüm Envanterini kaydedin.
2. Bir birimin mevcut sürümlerini Paket Deposundan listeleyin ve birini aday olarak seçin.
3. Adayı uygulayın. Aday yalnızca kendi biriminin yerini alır veya onu ekler; diğer her birim sürümünü korur.

*Beklenen:* envanter doğrudur ve adaylar diğer birimleri bozmadan uygulanır.
*Otomasyon:* `mdg/domain/test_inventory.py`, `mdg/services/test_build_software_unit_inventory.py`, `dve/test_api.py` (birimler, birim sürümleri, adaylar). Eksik: sürümler şu anda kaynak kodu deposu etiketlerinden geliyor.

**TC-MDG-04: Kaynak alımı** (MDG.13–15, 19)
1. Envanterdeki birimlerin kaynak kodunu, kurulum betiklerini ve konfigürasyon dosyalarını alın. Her dosya için ad, yol, paket/sürüm ve zaman damgası kaydedilir.
2. Zorunlu bir dosyayı kaldırın: veri alımı "eksik veri" raporlar.
3. Sırayla erişim, yetki ve bütünlük hatası enjekte edin. Her biri raporlanır ve kayıt altına alınır.

*Beklenen:* dosyalar meta verileriyle alınır ve her arıza raporlanır.
*Otomasyon:* `mdg/services/test_acquire_source_code.py`, `mdg/adapters/test_git_source_code_repository.py`, `mdg/adapters/test_mandatory_files.py`, `mdg/adapters/test_gmake_build_runner.py`.

**TC-MDG-05: Doğrulama ve birleştirme** (MDG.1, 20–22)
1. Tüm zorunlu alanları içeren kaynak verisi gönderin: kontrol başarılıdır.
2. Zorunlu bir alanı kaldırın: durum, neden, kaynak adı ve tipi, bağlam (sistem sürümü dahil) ve zaman içeren bir hata kaydı yazılır.
3. Dosyayı kaydedin. Dosya; bağlamı, adayları işaretli envanteri, dosya kayıtlarını, çıkarılan içeriği ve hata kayıtlarını içerir. Kontrolden geçemeyen veri, hata kaydı üzerinden tanınabilir.

*Beklenen:* her çalıştırma için tek, eksiksiz ve izlenebilir bir Model Kurulum Verisi dosyası.
*Otomasyon:* `mdg/services/test_check_mandatory_fields.py`, `mdg/services/test_produce_model_setup_data.py`, `mdg/domain/test_model_setup_data.py`, `mdg/adapters/test_filesystem_model_setup_data_store.py`, `mdg/test_mdg.py`. Eksik: hata kayıtlarında sistem sürümü.

**TC-MDG-06: İçerik çıkarımı** (MDG.16–17)
1. MDG.16'nın her maddesini bildiren bir tohum veri (seed) üzerinde üretim çalıştırın:
   * varlıklar ve ilişkiler;
   * çekirdek tahsisi, işletim sistemi ayarları ve çalışma-zamanı konfigürasyonu;
   * Lifespan dahil dört QoS parametresi;
   * topic içerik tanımları;
   * birim kapasiteleri.
2. Her madde dosyada yer alır.
3. Tohum veriden bir maddeyi kaldırın: madde eksik olarak işaretlenir ve yerine üretilmiş bir değer konmaz.

*Beklenen:* içerik eksiksizdir ve eksik maddeler işaretlenir.
*Otomasyon:* `mdg/domain/test_model_setup_data_graph.py` ve `mdg/adapters/test_{system_repo,ansible_repo,source_code,type_support,message_file}_parser.py`; bunlar varlıkları, ilişkileri, Lifespan hariç QoS'u ve bant genişliğini kapsar. Eksikler [SRS-TRACE §2](../requirements/SRS-TRACE.md#2-model-setup-data-content-needed-downstream)'te listelenmiştir.

---

## 2. SCG: Senaryo Üreteci

**TC-SCG-01: Senaryo girdileri** (SCG.1, 3, 6): hiçbir saha kaydı yokken kapsam, tür, aralık, yoğunluk ve veri türlerini girin. Girdiler çıktıyla birlikte izlenebilir şekilde kaydedilir. *Otomasyon:* ⬜

**TC-SCG-02: Sentetik veri üretimi** (SCG.2, 4): TC-SCG-01'den veri üretin. Veri, Model Kurulum Verisindeki topic ve mesaj şemasına, alan adlandırmasına ve değer aralıklarına (MDG.16.5) uyar ve bir simülasyon süreci tarafından kullanılabilir ([DP-11](../design/ADR-ROADMAP.md#61-deferred-design-points--adr)). *Otomasyon:* ⬜

**TC-SCG-03: Çıktı kaydı ve aktarım** (SCG.5, 7): çıktı senaryo adını, üretim zamanını ve bağlamı taşır; ADM onu alabilir. *Otomasyon:* ⬜

---

## 3. FDM: Saha Veri Yöneticisi

**TC-FDM-01: Yükleme** (FDM.2, 5): bağlamıyla geçerli bir kayıt yükleyin; kabul edilir. Ardından her birinde tek bir arıza olan üç kayıt yükleyin: uyumsuz format, bütünlük hatası, eksik alan. Her biri reddedilir ve raporlanır. *Otomasyon:* ⬜

**TC-FDM-02: Katalog** (FDM.3–4): her kayıt kaynağını, yükleme zamanını ve bağlamını taşır. Kayıtlar beş ölçütün her birine göre listelenebilir, aranabilir ve seçilebilir. *Otomasyon:* ⬜

**TC-FDM-03: Depo ve kapasite** (FDM.1, 6): birden fazla platformdan gelen kayıtlar tek bir depoda tutulur. Deponun disk kapasitesi DP-15 boyutlandırmasını karşılar ([ADR-0020](../design/adr/0020-performance-and-observability.md)). *Otomasyon:* ⬜

---

## 4. ADM: Analitik Veri Yöneticisi

**TC-ADM-01: Saha kaydı alımı** (ADM.2, 5): kayıtları FDM'den alın. Uyumsuz formatta bir kayıt ve okunamayan bir kayıt enjekte edin: ikisi de raporlanır ve alım devam eder. *Otomasyon:* ⬜

**TC-ADM-02: Sentetik veri alımı** (ADM.3, 6): veriyi SCG'den alın. Uyumsuz format, okunamayan veri ve eksik alan enjekte edin: her biri raporlanır. *Otomasyon:* ⬜

**TC-ADM-03: Birleştirme ve aktarım** (ADM.1, 4)
1. Saha kayıtlarından ve ayrıca sentetik veriden Analitik Değerlendirme Verisi üretin.
2. Her kayıt varlığı veya ilişkisiyle ilişkilendirilir ve kaynak türü ve bağlamıyla etiketlenir.
3. İki kaynak tek bir veri kümesinde asla karışmaz ve SMM ikisini de alır.

Format DP-12 / ADR-0012 §1 ile belirlenir. *Otomasyon:* ⬜

---

## 5. SMM: Sistem Model Yöneticisi

**TC-SMM-01: Model inşası** (SMM.1–5, 9–10)
1. TC-MDG-05'ten geçerli bir dosya gönderin. Önce kontroller çalışır, ardından model bağlamı için oluşturulur.
2. Önce eksik varlıklı, sonra geçersiz ilişkili bir dosya gönderin: her biri raporlanır.
3. Model kaydı dosyayı, oluşturma zamanını, bağlamı ve durumu (`building` → `ready` veya `failed`) tutar.

*Otomasyon:* ⬜

**TC-SMM-02: Şema** (SMM.6–8): 13 düğüm türünün, 8 ilişki türünün ve 5 öznitelik grubunun tümü temsil edilebilir ve sorgulanabilir. *Otomasyon:* ⬜

**TC-SMM-03: Model erişimi** (SMM.17–18): DVE düğümleri, ilişkileri ve bağlı veriyi INT-IF-05 üzerinden okur ve bu yol üzerinden yazamaz. *Otomasyon:* ⬜

**TC-SMM-04: Eşzamanlılık** (SMM.19–20)
1. İki oturum aynı modeli aynı anda okur ve yazar; bütünlük ve sorgu tutarlılığı korunur.
2. Bir dağıtım hattı işlemi ile bir kullanıcı analizi aynı anda birbirini etkilemeden çalışır.

Yük hedefi DP-16 / ADR-0006 ile belirlenir. *Otomasyon:* ⬜

**TC-SMM-05: Aday model** (SMM.11): her kurulum değerlendirmesi, aday ile diğer birimlerden oluşan kendi modelini alır. İki eşzamanlı değerlendirme yalıtılmış kalır. *Otomasyon:* ⬜

**TC-SMM-06: Analitik veri girdisi** (SMM.12): TC-ADM-03'ten gelen veri kabul edilir. *Otomasyon:* ⬜

**TC-SMM-07: Eşleştirme ve bağlama** (SMM.13–15)
1. Veriyi bağlamıyla birlikte TC-SMM-01'in modeline bağlayın.
2. Kayıtlar düğüm ve ilişkileriyle eşleşir ve veri kaynağı korunur.
3. Modelin kendi düğüm ve ilişkileri sonrasında değişmemiştir.

*Otomasyon:* ⬜

**TC-SMM-08: Eşleşmeyen kayıtlar** (SMM.16): eşleşen düğümü olmayan bir kayıt ekleyin ve bir düğümü kayıtsız bırakın. İkisi de raporlanır. *Otomasyon:* ⬜

---

## 6. DVE: Tasarım Doğrulama Motoru

### 6.1 Operasyonlar ve görselleştirme

**TC-DVE-01: Oturum ve kimlik doğrulama** (DVE.1–4)
1. Geçerli LDAP kimlik bilgileriyle giriş yapın: erişim kullanıcının rolü dahilinde verilir. Geçersiz kimlik bilgileriyle giriş yapın: erişim reddedilir.
2. Rolün yetkilendirmediği bir işlemi deneyin: reddedilir (DP-31).
3. Bir bağlam seçin: yürürlükteki sürüm belirgin şekilde gösterilir.

*Otomasyon:* `dve/test_api.py` (giriş, oturum, CSRF, korumalar), `dve/adapters/test_ldap_directory_service.py`. Eksik: rol uygulaması.

**TC-DVE-02: Veri kaynakları ve Model Kurulum Verisi iş akışı** (DVE.5–9)
1. Her kaynak erişilebilirlik durumunu ve son kontrol zamanını gösterir. Bir kaynağı erişilemez yapın: yenileme aralığı (DP-32) içinde durum değişir.
2. Bağlamın dosyalarını listeleyin ve birini seçin. Bağlama ait harici bir dosya ekleyin: kabul edilir. Başka bir bağlama ait bir dosya ekleyin: reddedilir.
3. Adaylı ve adaysız bir üretim başlatın. Üretimi devam ediyor → başarılı yoluyla ve enjekte ettiğiniz bir arıza yoluyla izleyin. Bir çalıştırmayı iptal edin: "iptal edildi" ile biter.
4. Eksik veri, erişim, yetki, format ve bütünlük hatası enjekte edin. Her biri hata kaydıyla birlikte gösterilir.

*Otomasyon:* `dve/test_api.py` (bağlanma, dosyalar, yükleme, çalıştırma, görev durumu, iptal), `dve/services/test_task_service.py`, `dve/adapters/test_multiprocessing_task_runner.py`, `dve/adapters/test_in_memory_task_log.py`, `dve/domain/test_task_status.py`. Eksik: son kontrol zamanı ve yenileme.

**TC-DVE-03: Analitik veri iş akışı** (DVE.14–19): saha kayıtlarını seçin ve kayıtları belirleyin; ardından sentetik veriyi seçin ve senaryo girdilerini girin. İki üretimi de başlatıp izleyin; hataları görünürdür. Bağlı verinin bağlamı ve eşleşme durumu gösterilir. *Otomasyon:* ⬜

**TC-DVE-04: Çalışma Modeli** (DVE.13): bir Çalışma Modeli türetin. Bir düğüm ekleyin, bir ilişki kaldırın ve bir özniteliği değiştirin: Çekirdek Sistem Modeli değişmez. Bütünlüğü bozacak bir düzenleme reddedilir. Doğrulama Çalışma Modeli üzerinde çalışır. *Otomasyon:* ⬜

**TC-DVE-05: Model oluşturma ve gezinme** (DVE.10–12)
1. Seçilen dosyadan bir model oluşturun; sonuç başarılı veya başarısız olarak gösterilir.
2. Bir varlık arayın ve tür, proje, platform, sürüm ve birime göre ayrı ayrı filtreleyin.
3. Yakınlaştırın, kaydırın, seçin ve öznitelikleri gösterin.

*Otomasyon:* ⬜ (`graph.js`'in Model Kurulum Verisi çizgesi üzerinde elle kontrolü)

**TC-DVE-06: Bulgular ve raporlar** (DVE.45–51)
1. Her bulgu sınıflandırılır (DP-08) ve DVE.46'nın yedi alanını taşır.
2. Neden-sonuç bağları gösterilir. Sıralama ve filtreleme listelenen her boyutta çalışır.
3. Kesintiye uğrayan bir işlem nedenini, aşamasını ve zamanını kaydeder. Bir simülasyon senaryo meta verisini kaydeder.
4. Özet ve detaylı raporlar DVE.51'in on iki alanını içerir. Rapor formatı DP-13 ile belirlenir.

*Otomasyon:* ⬜

**TC-DVE-07: Otomasyon arayüzü** (DVE.52–54): CLI'dan bir istek, bir yapı aracından bir istek gönderin. Her iki istemci de durumu görür; etkileşimli bir kullanıcı da görür. İki eşzamanlı istek birbirini etkilemez. *Otomasyon:* `dve/test_api.py` (REST görev yolları), `dve/adapters/test_multiprocessing_task_runner.py` (eşzamanlı çalıştırmalar). Eksik: henüz CLI yok.

### 6.2 Yapısal doğrulama

Kural aileleri ADR-0016'dan gelir. Bir aile `approved` olana kadar test, eşikleri değil, yapılandırılmış kurallara karşı tespit mekaniğini kontrol eder.

**TC-DVE-08: Doğrulama yürütücüsü ve yapısal bütünlük** (DVE.20–22, 31–32): bir model üzerinde çalıştırın; modelin sonrasında değişmediğini ve Analitik Değerlendirme Verisine ihtiyaç duyulmadığını kontrol edin. Bağımlılıklar, haberleşme ve çalışma-zamanı ilişkileri analiz edilir. Bir döngü ile kopuk, eksik, geçersiz ve eşleşmeyen birer ilişki enjekte edin: her biri tespit edilir. *Otomasyon:* ⬜

**TC-DVE-09: Topic QoS** (DVE.23, DP-01): Durability, Reliability, Lifespan ve Transport Priority'nin her biri için bir uygun olmayan değer. Her biri işaretlenir. *Otomasyon:* ⬜

**TC-DVE-10: Yayımcı/tüketici eşleştirme** (DVE.24): yayımcısı olmayan bir topic, tüketicisi olmayan bir topic ve içerik tanımları farklı aynı isimli topicler. Her biri tespit edilir. *Otomasyon:* ⬜

**TC-DVE-11: Haberleşme tutarlılığı** (DVE.25, DP-02): tutarlı bir dış haberleşme geçer. Bir özniteliği tutarsız yapıldığında işaretlenir. *Otomasyon:* ⬜

**TC-DVE-12: Kaynak tahsisi** (DVE.26–30; DP-03–06, DP-33)
1. Yük dengelemeyi kontrol edin.
2. Her birini ayrı ayrı oluşturun ve tespit edildiğini kontrol edin: çekirdek taşması, çakışan çekirdekler, adanmış çekirdeği olmayan yüksek performanslı bir birim, işletim sistemi ayarı uyumsuzluğu, bellek yanlış tahsisi ve çekirdek, işletim sistemi ve çalışma-zamanı ayarları arasında bir çekişme.

*Otomasyon:* ⬜

**TC-DVE-13: Mimari kurallar** (DVE.33, DP-07): bilinen ihlal edici bir örüntü içeren bir model. İhlal tespit edilir. *Otomasyon:* ⬜

### 6.3 Davranışsal analiz

**TC-DVE-14: Simülasyon analizi** (DVE.34–39), sentetik veri kullanarak:
1. Akış metriklerini kontrol edin.
2. Bir öğeyi devre dışı bırakın ve etkisini kontrol edin.
3. Yoğunluğu artırın ve yayımlama davranışını değiştirin; etkileri kontrol edin.
4. Bir arıza, yük, kesinti ve bant genişliği daralması enjekte edin. Her biri için etkilenen öğeler ve yayılım yolu bulunur.
5. En öndeki varlıklar gösterge olarak gösterilir.

*Otomasyon:* ⬜

**TC-DVE-15: Saha analizi** (DVE.40–41, 43–44), saha verisi kullanarak: DVE.41'in altı konusunun her biri, ardından olaylar, ardından en öndeki varlık göstergeleri. *Otomasyon:* ⬜

**TC-DVE-16: Sapma** (DVE.42): Çekirdek Sistem Modeline karşı üç durum oluşturun: çalışma zamanında gözlemlenmeyen bir varlık, gözlemlenen ama modellenmemiş bir varlık ve öznitelikleri farklı bir varlık. Her biri tespit edilir. *Otomasyon:* ⬜

### 6.4 Kurulum uygunluk değerlendirmesi

**TC-DVE-17: Uygunluk değerlendirmesi ve puanlama** (DVE.55–56, DP-14): bir aday kendi modeli (SMM.11) üzerinde dört başlık altında değerlendirilir. Her kural sonucu kimliğini, başlığını, önem derecesini, ağırlığını, kabul kriterini ve bloke edici olma durumunu taşır; bir puan ve skor sınıfı üretilir. *Otomasyon:* ⬜

**TC-DVE-18: Bloke edici karar** (DVE.57)
1. Kritik bir bulgu, puan yüksek olsa bile sonucu "uygun değil" yapar.
2. Bloke edici bir kuralın ihlali de aynısını yapar.
3. Durdurma kararı otomasyon istemcisine ulaşır.

*Otomasyon:* ⬜

**TC-DVE-19: Çok birimli değerlendirme** (DVE.58, DP-23): bağımsız işlem kimlikleri altında üç birim. Her biri kendi puanını, sınıfını, bloke edici bulgularını ve kararını alır; toplu bir sonuç üretilir ve tümü makine tarafından okunabilir. *Otomasyon:* ⬜

---

## 7. İster İzlenebilirliği

Her SRS isteri en az bir test durumu tarafından kapsanır.

| Test durumu | SDD öğesi (§) | SRS |
|---|---|---|
| TC-MDG-01 | Veri kaynağı konfigürasyonu (3.1) | MDG.2–4 |
| TC-MDG-02 | Konfigürasyon verisi alımı (3.1) | MDG.5–9, 18 |
| TC-MDG-03 | Envanter yöneticisi (3.1) | MDG.10–12 |
| TC-MDG-04 | Kaynak alımı (3.1) | MDG.13–15, 19 |
| TC-MDG-05 | Doğrulama ve birleştirme (3.1) | MDG.1, 20–22 |
| TC-MDG-06 | İçerik çıkarımı (3.1) | MDG.16–17 |
| TC-SCG-01 | Senaryo girdi yöneticisi (3.2) | SCG.1, 3, 6 |
| TC-SCG-02 | Sentetik veri üreteci (3.2) | SCG.2, 4 |
| TC-SCG-03 | Senaryo çıktı kaydedicisi (3.2) | SCG.5, 7 |
| TC-FDM-01 | Kayıt yükleme yöneticisi (3.3) | FDM.2, 5 |
| TC-FDM-02 | Kayıt kataloğu (3.3) | FDM.3–4 |
| TC-FDM-03 | Saha kayıtları deposu (3.3) | FDM.1, 6 |
| TC-ADM-01 | Saha kaydı alımı (3.4) | ADM.2, 5 |
| TC-ADM-02 | Senaryo verisi alımı (3.4) | ADM.3, 6 |
| TC-ADM-03 | Analitik veri birleştiricisi (3.4) | ADM.1, 4 |
| TC-SMM-01 | Model inşa motoru (3.5) | SMM.1–5, 9–10 |
| TC-SMM-02 | Şema yöneticisi (3.5) | SMM.6–8 |
| TC-SMM-03 | Model erişim sağlayıcı (3.5) | SMM.17–18 |
| TC-SMM-04 | Eşzamanlılık yöneticisi (3.5) | SMM.19–20 |
| TC-SMM-05 | Aday model oluşturucu (3.5) | SMM.11 |
| TC-SMM-06 | Analitik veri bağlayıcı (3.5) | SMM.12 |
| TC-SMM-07 | Analitik veri bağlayıcı (3.5) | SMM.13–15 |
| TC-SMM-08 | Analitik veri bağlayıcı (3.5) | SMM.16 |
| TC-DVE-01 | Oturum ve kimlik doğrulama (3.6.1) | DVE.1–4 |
| TC-DVE-02 | Veri kaynağı izleyicisi; Model Kurulum Verisi iş akışı (3.6.1) | DVE.5–9 |
| TC-DVE-03 | Analitik veri iş akışı (3.6.1) | DVE.14–19 |
| TC-DVE-04 | Çalışma Modeli düzenleyicisi (3.6.1) | DVE.13 |
| TC-DVE-05 | Model iş akışı ve gezinme (3.6.1) | DVE.10–12 |
| TC-DVE-06 | Bulgular ve raporlar (3.6.1) | DVE.45–51 |
| TC-DVE-07 | Otomasyon arayüzü (3.6.1) | DVE.52–54 |
| TC-DVE-08 | Doğrulama yürütücüsü; yapısal bütünlük doğrulayıcısı (3.6.2) | DVE.20–22, 31–32 |
| TC-DVE-09 | Topic QoS doğrulayıcısı (3.6.2) | DVE.23 |
| TC-DVE-10 | Yayımcı/tüketici eşleştiricisi (3.6.2) | DVE.24 |
| TC-DVE-11 | Haberleşme tutarlılığı doğrulayıcısı (3.6.2) | DVE.25 |
| TC-DVE-12 | Kaynak tahsisi doğrulayıcısı (3.6.2) | DVE.26–30 |
| TC-DVE-13 | Mimari kural doğrulayıcısı (3.6.2) | DVE.33 |
| TC-DVE-14 | Simülasyon analiz motoru (3.6.3) | DVE.34–39 |
| TC-DVE-15 | Saha verisi analiz motoru (3.6.3) | DVE.40–41, 43–44 |
| TC-DVE-16 | Sapma tespit edici (3.6.3) | DVE.42 |
| TC-DVE-17 | Uygunluk değerlendiricisi; kural puanlayıcısı (3.6.4) | DVE.55–56 |
| TC-DVE-18 | Bloke edici karar motoru (3.6.4) | DVE.57 |
| TC-DVE-19 | Değerlendirme orkestratörü (3.6.4) | DVE.58 |

Aşağıdaki test durumlarının kabul kriterleri açık bir tasarım noktasını beklemektedir:
* TC-SCG-02 (DP-11);
* TC-FDM-03 (DP-15);
* TC-ADM-03 (DP-12);
* TC-SMM-04 (DP-16);
* TC-DVE-01 (DP-31) ve TC-DVE-02 (DP-32);
* TC-DVE-06 (DP-08, DP-13);
* TC-DVE-09, 11–13 (DP-01–07, DP-33);
* TC-DVE-17 (DP-14) ve TC-DVE-19 (DP-23).
