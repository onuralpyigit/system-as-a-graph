# Yazılım Tasarım Tanımı (SDD): Sayısal Sistem Modeli (DSM)

> Bu belge [SDD.md](SDD.md)'nin Türkçe karşılığıdır. Esas (normatif) metin İngilizce SDD.md'dir. Bölüm numaraları ve ister kimlikleri birebir aynıdır. SDD.md'deki her değişiklik bu belgeye aynı çekme isteğinde işlenir. Kod, dosya ve tasarım-öğesi adları özgün (İngilizce) biçimiyle verilmiştir.

Bu belge [SRS](../requirements/SRS.tr.md)'yi karşılayan tasarımı tanımlar:

* §1 CSCI genelindeki kararları belirtir.
* §2 mimariyi verir: bileşenler, yürütme kavramı, arayüzler ve veri depoları.
* §3 her bileşenin ayrıntılı tasarımını verir.
* §4 her SRS isterini bir tasarım öğesine izler.

SRS sistemin ne yaptığını, bu SDD nasıl yaptığını tanımlar. [ADR'ler](ADR-ROADMAP.md) nedenini kayıt altına alır. Her bölüm, kendisini yöneten ADR'ye bağlantı verir.

**Durum işaretleri:** ✅ **Gerçekleştirildi**: öğe `8674af3` kodunda mevcuttur. 🔶 **Kısmi**: öğe sahte (mock) bir adaptörle veya belirtilen eksiklerle gerçekleştirilmiştir. ⬜ **Planlandı**: öğe bir ADR'de tasarlanmış ancak henüz gerçekleştirilmemiştir. İster bazında durum [SRS-TRACE §1](../requirements/SRS-TRACE.md#1-implementation-status)'tedir.

---

## 1. CSCI Genelindeki Tasarım Kararları

1. **Statik dijital ikiz.** CSCI, hedef sistemin yazılım birimlerini asla çalıştırmaz. Mimarinin düğüm-ilişki modelini oluşturur ve bu modeli analiz eder (SRS MDG.1, SMM.1).
2. **Ayrılabilir katmanlar.** Çekirdek Sistem Modeli, Model Kurulum Verisinden oluşturulan yapısal katmandır. Analitik Değerlendirme Verisi, saha kayıtlarından veya sentetik veriden oluşturulan davranışsal katmandır. SMM ikinciyi birinciye, birinciyi değiştirmeden bağlar; iki katman ayrılabilir kalır (SMM.15; [ADR-0012](adr/0012-analytical-evaluation-data.md)).
3. **Yıkıcı olmayan deneme.** Kurgusal (what-if) değişiklikler yalnızca bir Çalışma Modeli üzerinde yapılır, asla bir Çekirdek Sistem Modeli üzerinde yapılmaz (DVE.13, DVE.20; [ADR-0011](adr/0011-graph-store-and-model-instances.md)).
4. **Tek doğrulama ve hata kaydı örüntüsü.** Her veri alım yolu (konfigürasyon verisi, kaynak dosyalar, saha kayıtları, sentetik veri, Model Kurulum Verisi) format, bütünlük ve zorunlu alan kontrollerini çalıştırır. Her başarısızlığı tek ve ortak bir hata kaydı tipiyle kayıt altına alır: durum, neden, kaynak, bağlam ve zaman (MDG.21, FDM.5, ADM.5–6, SMM.3, SMM.9; [ADR-0009](adr/0009-model-data-file-and-error-records.md)).
5. **Bileşen başına portlar ve adaptörler.** Her bileşen dış sistemlere portlar üzerinden erişir. Testler sahte adaptörler enjekte eder ve bileşenler kalıcı yapıtları birbirlerine referansla iletir ([ADR-0003](adr/0003-ports-adapters-and-csc-integration.md)). `mdg` ve `dve`'de ✅.
6. **Bir işlem, bir alt süreç.** Her uzun süreli işlem kendi başlatılmış alt sürecinde (child process) çalışır. Durumu, ilerlemesi ve günlüğü her istemciye görünürdür (DVE.8, DVE.53–54, SMM.20; [ADR-0006](adr/0006-operation-execution-and-concurrency.md)). Model Kurulum Verisi üretimi için ✅.
7. **Çevrimdışı modüler monolit.** Tek bir `dsm` süreç ağacı, konteyner bulunmayan bir sunucuya CPython 3.9 wheelhouse'larından kurulur ([ADR-0004](adr/0004-deployment-and-repository-layout.md)). ✅

---

## 2. Mimari

### 2.1 Bileşenler

| Bileşen | Kimlik | Paket | Durum | SRS | SDD | Ana ADR'ler |
|---|---|---|---|---|---|---|
| Model Veri Üreteci | MDG | `mdg/` | 🔶 Kısmi | §4 | §3.1 | 0008, 0009 |
| Senaryo Üreteci | SCG | `scg/` | ⬜ Planlandı | §5 | §3.2 | 0013 |
| Saha Veri Yöneticisi | FDM | `fdm/` | ⬜ Planlandı | §6 | §3.3 | 0014 |
| Analitik Veri Yöneticisi | ADM | `adm/` | ⬜ Planlandı | §7 | §3.4 | 0012 |
| Sistem Model Yöneticisi | SMM | `smm/` | ⬜ Planlandı | §8 | §3.5 | 0010, 0011 |
| Tasarım Doğrulama Motoru | DVE | `dve/` | 🔶 Kısmi | §9 | §3.6 | 0005, 0015, 0016–0018 |

MDG, DVE'nin çağırdığı bir kütüphanedir. Kullanıcıların ve otomasyon istemcilerinin eriştiği tek süreç DVE'dir.

### 2.2 Yürütme kavramı

1. **MDG** bir bağlamın verilerini alır, kontrol eder ve bir Model Kurulum Verisi dosyası olarak kaydeder. ✅
2. **SMM** dosyayı kontrol eder ve ondan bir Çekirdek Sistem Modeli oluşturur. ⬜
3. Bağımsız olarak **SCG** bir senaryodan sentetik veri üretir, **FDM** ise yüklenen Sistem Saha Kayıtlarını depolar. ⬜
4. **ADM**, saha kayıtlarını veya sentetik veriyi (tek bir çalıştırmada asla ikisini birden değil) Analitik Değerlendirme Verisine dönüştürür. ⬜
5. **SMM** Analitik Değerlendirme Verisini Çekirdek Sistem Modeline bağlar ve onu hangi kaynağın ürettiğini kaydeder. ⬜
6. **DVE** kullanıcılar ve otomasyon istemcileri için her adımı yönetir ve model üzerinde doğrulama, analiz ve kurulum değerlendirmesi yürütür. 🔶 (yalnızca 1. adım)

**Şekil 1. Yürütme kavramı**

```mermaid
flowchart TD
    A["1. MDG: Model Kurulum Verisi dosyası"] --> B["2. SMM: Çekirdek Sistem Modeli"]
    C["3a. SCG: sentetik veri"] --> F["4. ADM: Analitik Değerlendirme Verisi"]
    E["3b. FDM: Sistem Saha Kayıtları"] --> F
    F --> G["5. SMM: Çekirdek Sistem Modeline bağlama"]
    B --> G
    G --> H["6. DVE"]
    H --> I["Yapısal doğrulama (DVE.20–33)"]
    H --> J["Simülasyon ve saha analizi (DVE.34–44)"]
    H --> K["Kurulum değerlendirmesi (DVE.55–58)"]
```

### 2.3 Arayüzler

**Tablo 1. Dış arayüzler**

| Kimlik | Arayüz | Yön | Bileşen | SRS | Gerçekleştirilen / karar verilen |
|---|---|---|---|---|---|
| EXT-IF-01 | Konfigürasyon yönetimi veri tabanı | Sorgu/yanıt | MDG | MDG.2.1, 5–9, 18 | ✅ PyMySQL (`MysqlConfigManagementRepository`); ADR-0008 |
| EXT-IF-02 | Kaynak kodu deposu | Gelen | MDG | MDG.2.2, 13–15, 19 | ✅ HTTPS üzerinden `git` CLI (`GitSourceCodeRepository`); ADR-0008 |
| EXT-IF-03 | Sistem Yazılım Birimleri Paket Deposu | Gelen | MDG | MDG.2.3, 11 | ⬜ HTTPS REST `IPackageRepository`; ADR-0008 |
| EXT-IF-04 | Ağ topolojisi veri kaynağı | Gelen (otomatik veya elle) | MDG | MDG.2.4, 3 | 🔶 EXT-IF-02 üzerinden klonlanan ansible deposu, sahte ayrıştırıcı; elle giriş planlandı; ADR-0008 |
| EXT-IF-05 | Sistem saha veri kayıt mekanizması | Gelen (yükleme) | FDM | FDM.2 | ⬜ HTTPS üzerinden dışa aktarım dosyası yükleme; ADR-0014 |
| EXT-IF-06 | LDAP dizin servisi | Sorgu/yanıt | DVE | DVE.3 | 🔶 sahte `LdapDirectoryService` (iki sabit kullanıcı); search-and-bind planlandı; ADR-0019 |
| EXT-IF-07 | Yapı otomasyon araçları / CLI | Çift yönlü | DVE | DVE.52–54, 57–58 | 🔶 REST API ✅, CLI istemcisi ⬜; ADR-0005 |

**Tablo 2. İç arayüzler**

| Kimlik | Arayüz | Yön | SRS | Gerçekleştirilen / karar verilen |
|---|---|---|---|---|
| INT-IF-01 | Model Kurulum Verisi aktarımı | MDG → SMM | MDG.22, SMM.2 | 🔶 çalışma alanı altında JSON dosyası (`FilesystemModelSetupDataStore`); SMM tüketicisi ⬜; ADR-0003, ADR-0009 |
| INT-IF-02 | Sentetik veri aktarımı | SCG → ADM | SCG.7, ADM.3 | ⬜ ADR-0003, ADR-0013 |
| INT-IF-03 | Saha kayıtları aktarımı | FDM → ADM | FDM.4, ADM.2 | ⬜ ADR-0003, ADR-0014 |
| INT-IF-04 | Analitik Değerlendirme Verisi aktarımı | ADM → SMM | ADM.4, SMM.12 | ⬜ ADR-0003, ADR-0012 |
| INT-IF-05 | Çekirdek Sistem Modeli erişimi | SMM → DVE | SMM.17–18 | ⬜ `ModelReader` cephesi; ADR-0003, ADR-0011 |

Her veri alım arayüzü kendi eksik veri, erişim, yetki, format ve bütünlük hatalarını raporlar (§1, karar 4). Protokol kararları [ADR Yol Haritası §6.1](ADR-ROADMAP.md#61-deferred-design-points--adr)'dedir (DP-17…DP-28).

### 2.4 Veri depoları

**Tablo 3. Veri depoları**

| Depo | İçerik | Sahibi | SRS | Teknoloji |
|---|---|---|---|---|
| Model Kurulum Verisi dosyası | Bir çalıştırmanın bağlamı, envanteri, dosya kayıtları, çıkarılan çizgesi ve hata kayıtları | MDG | MDG.22 | ✅ `<workspace>/<project>/<platform>/<version>/<run_id>/<project>_<platform>_<version>.json` konumunda JSON; sürümlü şema planlandı (ADR-0009) |
| Yazılım Birimi Sürüm Envanteri | Bağlam başına birim adı ve sürümü, adaylar işaretli | MDG | MDG.10, 12 | ✅ Model Kurulum Verisi dosyasının içinde; SQLite tablosu planlandı (ADR-0007) |
| İşlem kayıtları ve görev günlüğü | Her işlemin durumu, ilerlemesi ve günlüğü | DVE | DVE.8, 49, 53 | ✅ süreç ömrü boyunca bellekte (`InMemoryTaskLog`); SQLite planlandı (ADR-0006, ADR-0007) |
| Saha kayıtları deposu | Yüklenen Sistem Saha Kayıtları | FDM | FDM.1–4 | ⬜ dosyalar ve SQLite kataloğu (ADR-0014) |
| Çekirdek Sistem Modeli | Yapısal çizge ve türetilmiş bağımlılık görünümü | SMM | SMM.4–8 | ⬜ `IGraphStore` arkasında yerel bir çizge sunucusu (ADR-0010, ADR-0011) |
| Analitik Değerlendirme Verisi | Bir Çekirdek Sistem Modeline bağlı davranışsal katman | SMM | SMM.13–15 | ⬜ JSON Lines ve bir katman SQLite dosyası (ADR-0012) |
| Çalışma Modeli | Bir Çekirdek Sistem Modelinin değiştirilebilir kopyası | DVE | DVE.13 | ⬜ yalıtılmış çizge örneği (ADR-0011) |
| Bulgular, işlemler ve raporlar | Bulgular, neden-sonuç bağları, raporlar | DVE | DVE.45–51 | ⬜ SQLite `dsm.db` (ADR-0007) |

Her depo bağlama göre anahtarlanır. Analitik Değerlendirme Verisi ve bulgular geldikleri kaynağı (saha veya sentetik) korur.

---

## 3. Ayrıntılı Tasarım

### 3.1 MDG: Model Veri Üreteci (`mdg/`) 🔶

**Yapı.**
* `domain/` değer tiplerini içerir: `DataSourceConfig`, `ProjectContext`, `SoftwareUnitVersionInventory`, `AcquiredFile`, `ErrorRecord`, `ModelSetupData`, `ModelSetupDataGraph`.
* `ports/` arayüzleri içerir.
* `adapters/` bunların gerçekleştirimlerini içerir.
* `services/` kullanım senaryolarını içerir.
* `mdg/__init__.py` cephesi adaptörleri `mdg.ini`'den bağlar ve `produce_model_setup_data(...)` fonksiyonunu dışa açar.

**Üretim çalıştırması** (`services/produce_model_setup_data.py`, `ProduceModelSetupData.execute`):
1. bağlamı al;
2. envanteri oluştur ve adayları uygula;
3. sistem deposunu ve ansible deposunu klonla ve ayrıştır;
4. sistem deposunun adlandırdığı her birimi klonla, dosyalarını ve hatalarını kaydet;
5. isteğe bağlı olarak kodu yeniden üret, ardından her birimi ayrıştır;
6. type support ve mesaj dosyalarını ayrıştır;
7. zorunlu alan kontrollerini çalıştır;
8. çizgeyi oluştur ve dosyayı kaydet.

İlerleme, yüzde ve o anki aşamanın adı olarak raporlanır.

| Tasarım öğesi | Gerçekleştiren | SRS | Durum |
|---|---|---|---|
| **Veri kaynağı konfigürasyonu**: kaynak başına tip, ad, erişim yöntemi, adres ve kimlik bilgileri | `domain/data_source.py`; DVE `DataSourceService` tarafından oturum başına tutulur | MDG.2–4 | 🔶 henüz kaydedilemiyor; paket deposu ve elle topoloji planlandı |
| **Konfigürasyon verisi alımı**: projeler, platformlar, sürümler, yürürlük işareti, CMDB hataları | `ports/config_management_repository.py`, `adapters/config_management/mysql_config_management_repository.py`, `services/acquire_project_context.py` | MDG.5–9, 18 | ✅ (format uyumsuzluğu ayrı bir durum olarak ele alınmıyor) |
| **Envanter yöneticisi**: envanter, mevcut aday sürümler, uygulanan adaylar | `domain/inventory.py`, `services/build_software_unit_inventory.py`; sürümler şimdilik kaynak kodu deposu etiketlerinden | MDG.10–12 | 🔶 Paket Deposu adaptörü planlandı (ADR-0008) |
| **Kaynak alımı**: sürümünde klonlama, dosya kayıtları, zorunlu dosyalar, depo hataları | `ports/source_code_repository.py`, `adapters/source_code/{git_source_code_repository,mandatory_files,gmake_build_runner}.py`, `services/acquire_source_code.py` | MDG.13–15, 19 | ✅ |
| **İçerik çıkarımı**: varlıklar, ilişkiler, öznitelikler, QoS, içerik tanımları, kapasiteler | `ports/*_parser.py`, `adapters/source_data/{system_repo,ansible_repo,source_code,type_support,message_file}_parser.py` | MDG.16–17 | 🔶 dört ayrıştırıcı sahte; bazı değerler üretiliyor ([SRS-TRACE §2](../requirements/SRS-TRACE.md#2-model-setup-data-content-needed-downstream)) |
| **Doğrulama ve birleştirme**: zorunlu alanlar, hata kayıtları, çizge, dosya | `services/check_mandatory_fields.py`, `domain/error_record.py`, `domain/model_setup_data_graph.py`, `domain/model_setup_data.py`, `adapters/model_setup_data/filesystem_model_setup_data_store.py` | MDG.1, 20–22 | 🔶 hata kayıtlarında sistem sürümü yok |

**Sonraki adımlar** ([ADR-0008](adr/0008-model-data-acquisition.md), [ADR-0009](adr/0009-model-data-file-and-error-records.md)):
* sistem deposu, ansible deposu, type support ve mesaj dosyaları için gerçek ayrıştırıcılar;
* `IPackageRepository` adaptörü;
* elle topoloji girişi;
* üretilen değerler yerine eksik değer işaretleri;
* bütünlük özetli (hash) sürümlü dosya şeması;
* kaydedilen kaynak konfigürasyonları.

### 3.2 SCG: Senaryo Üreteci ⬜

| Tasarım öğesi | SRS |
|---|---|
| **Senaryo girdi yöneticisi**: kapsam, tür, aralık, yoğunluk ve veri türleri; çıktıyla birlikte kaydedilir | SCG.1, 3, 6 |
| **Sentetik veri üreteci**: simülasyon süreçleri için tohumlanmış (seeded), şemaya uygun veri | SCG.2, 4 |
| **Senaryo çıktı kaydedicisi**: çıktı ile senaryo adı, zaman ve bağlam; ADM'ye aktarım | SCG.5, 7 |

Tasarım: [ADR-0013](adr/0013-simulation-and-synthetic-data.md).

### 3.3 FDM: Saha Veri Yöneticisi ⬜

| Tasarım öğesi | SRS |
|---|---|
| **Saha kayıtları deposu**: DP-15'e göre boyutlandırılmış merkezi depolama | FDM.1, 6 |
| **Kayıt yükleme yöneticisi**: bağlamla yükleme, yükleme anında doğrulama | FDM.2, 5 |
| **Kayıt kataloğu**: kayıt başına kaynak, zaman ve bağlam; listeleme, arama ve seçme | FDM.3–4 |

Tasarım: [ADR-0014](adr/0014-field-records.md), [ADR-0020](adr/0020-performance-and-observability.md).

### 3.4 ADM: Analitik Veri Yöneticisi ⬜

| Tasarım öğesi | SRS |
|---|---|
| **Saha kaydı alımı**: FDM'den alma ve doğrulama | ADM.2, 5 |
| **Senaryo verisi alımı**: SCG'den alma ve doğrulama | ADM.3, 6 |
| **Analitik veri birleştiricisi**: her kaydı varlığı veya ilişkisiyle ilişkilendirme, kaynağı ve bağlamı etiketleme, SMM'ye aktarım | ADM.1, 4 |

Tasarım: [ADR-0012](adr/0012-analytical-evaluation-data.md) §1.

### 3.5 SMM: Sistem Model Yöneticisi ⬜

Çekirdek Sistem Modelinin iki görünümü vardır ([ADR-0010](adr/0010-system-model-graph-schema.md)):
* Model Kurulum Verisinden oluşturulan **yapısal görünüm**: SMM.6 düğümleri, SMM.7 ilişkileri ve SMM.8 öznitelikleri;
* **türetilmiş bağımlılık görünümü**: yapısal görünümden yeniden hesaplanan ve asla doğrudan düzenlenmeyen ağırlıklı `DEPENDS_ON` kenarları.

Her model, bir çizge deposunda yalıtılmış bir örnektir (temel, çalışma veya aday) ([ADR-0011](adr/0011-graph-store-and-model-instances.md)).

MDG'nin oluşturduğu Model Kurulum Verisi çizgesi, SMM.6–7'nin bazı kısımlarını şimdiden önceden modellemektedir ([SRS-TRACE §1.3](../requirements/SRS-TRACE.md#13-smm)).

| Tasarım öğesi | SRS |
|---|---|
| **Model inşa motoru**: dosyayı kontrol etme, bağlam başına model oluşturma, inşa hatalarını raporlama, model kaydını tutma | SMM.1–5, 9–10 |
| **Şema yöneticisi**: ADR-0010'a göre düğüm etiketleri, ilişkiler ve sorgulanabilir öznitelikler | SMM.6–8 |
| **Aday model oluşturucu**: her kurulum değerlendirmesi için ayrı bir model | SMM.11 |
| **Analitik veri bağlayıcı**: veriyi kabul etme, eşleştirme ve bağlama; kaynağı koruma; katmanları ayrı tutma; eşleşmeyen kayıtları raporlama | SMM.12–16 |
| **Model erişim sağlayıcı**: düğümler, ilişkiler ve bağlı veri üzerinde DVE için okuma cephesi | SMM.17–18 |
| **Eşzamanlılık yöneticisi**: iyimser revizyonlar ve sınıf başına işlem sınırları | SMM.19–20 |

### 3.6 DVE: Tasarım Doğrulama Motoru (`dve/`) 🔶

**Gerçekleştirilen yapı.**
* `dve/__init__.py` (`runtime()`) çalışma zamanını `dve.ini`'den bağlar.
* `dve/api.py` Flask API'sidir: oturumlar, CSRF, veri kaynağı bağlantısı, seçim, Model Kurulum Verisi dosyaları, üretim çalıştırmaları.
* Görev katmanı: `ports/task_runner.py` ve `adapters/multiprocessing_task_runner.py` üzerinde `services/task_service.py`. Görev çalıştırıcı her çalıştırma için bir alt süreç başlatır ve aynı anda çalışanların sayısını sınırlar; buna `adapters/in_memory_task_log.py` eşlik eder.
* `services/data_source_service.py` oturum başına kaynak bağlantılarını tutar.
* `adapters/ldap_directory_service.py` sahtedir.
* Operasyon Paneli, Flask'ın sunduğu tek bir sayfadır: `templates/index.html`, `static/app.js` ve vendor'lanmış AntV G6 üzerinde `static/graph.js` ([ADR-0015](adr/0015-operations-panel.md), [UXD](UXD.md)).
* `dsm` (`__main__.py`) sunucuyu başlatır.

#### 3.6.1 Operasyonlar ve görselleştirme

| Tasarım öğesi | Gerçekleştiren | SRS | Durum |
|---|---|---|---|
| **Oturum ve kimlik doğrulama**: LDAP ile giriş, roller, yürürlükteki sürüm işaretli bağlam seçimi | `api.py` `/api/login`, `/api/session`, `/api/projects…`; `ldap_directory_service.py` | DVE.1–4 | 🔶 sahte dizin; roller uygulanmıyor (DP-31) |
| **Veri kaynağı izleyicisi**: kaynak başına durum ve son kontrol zamanı | `/api/data-sources/connect/<source>`, kaynak kutucukları | DVE.5 | 🔶 yalnızca bağlanırken kontrol ediliyor (DP-32) |
| **Model Kurulum Verisi iş akışı**: dosyaları listeleme, seçme ve ekleme; üretimleri başlatma, iptal etme ve izleme; hataları gösterme | `/api/…/mdg-files`, `/api/mdg/run`, `/api/mdg/tasks/<id>`, `…/cancel` | DVE.6–9 | ✅ |
| **Model iş akışı ve gezinme**: modeli oluşturma; arama, filtreleme, yakınlaştırma, kaydırma, seçme, öznitelikleri gösterme | `static/graph.js` (şimdilik Model Kurulum Verisi çizgesi üzerinde) | DVE.10–12 | 🔶 oluşturma ⬜; gezinme Model Kurulum Verisi çizgesi üzerinde |
| **Çalışma Modeli düzenleyicisi**: açık, doğrulanan ve geri alınabilir düzenlemeler | ⬜ ADR-0011, ADR-0015 §2 | DVE.13 | ⬜ |
| **Analitik veri iş akışı**: kaynak seçme, kayıt seçme veya senaryo girdilerini girme, üretimleri izleme, bağlama durumunu gösterme | ⬜ ADR-0012–0015 | DVE.14–19 | ⬜ |
| **Bulgular ve raporlar**: sınıflandırma, bulgu alanları, neden-sonuç, sıralama/filtreleme, hata ve simülasyon kayıtları, raporlar | ⬜ ADR-0007, ADR-0016, ADR-0018 | DVE.45–51 | ⬜ |
| **Otomasyon arayüzü**: CLI ve yapı aracı istekleri, ortak durum, eşzamanlılık | REST API ✅, `multiprocessing_task_runner.py` ✅, CLI ⬜ (ADR-0005) | DVE.52–54 | 🔶 |

#### 3.6.2 Yapısal doğrulama ⬜

Her kontrol bir kuraldır: Git ile sürümlenen bir katalogda tutulan bir YAML kaydı ve saf Python bir `@check` fonksiyonu ([ADR-0016](adr/0016-verification-rules.md)). Kurallar, Analitik Değerlendirme Verisi olmadan, bir Çekirdek Sistem Modeli veya Çalışma Modeli üzerinde salt-okunur çalışır.

| Tasarım öğesi | SRS |
|---|---|
| **Doğrulama yürütücüsü**: salt-okunur, yalnızca Çekirdek Sistem Modeli, bağımlılık/haberleşme/çalışma-zamanı analizi | DVE.20–22 |
| **Topic QoS doğrulayıcısı** (`qos.yaml`) | DVE.23 |
| **Yayımcı/tüketici eşleştiricisi** (`structural.yaml`) | DVE.24 |
| **Haberleşme tutarlılığı doğrulayıcısı** (`communication.yaml`) | DVE.25 |
| **Kaynak tahsisi doğrulayıcısı** (`load_balancing`, `cpu_allocation`, `os_settings`, `memory`, `contention.yaml`) | DVE.26–30 |
| **Yapısal bütünlük doğrulayıcısı**: döngüler, kopuk veya eşleşmeyen ilişkiler (`structural.yaml`) | DVE.31–32 |
| **Mimari kural doğrulayıcısı** (`architecture.yaml`) | DVE.33 |

#### 3.6.3 Davranışsal analiz ⬜

| Tasarım öğesi | SRS |
|---|---|
| **Simülasyon analiz motoru**: akış metrikleri, devre dışı öğe, trafik, $G_{\text{pre}}/G_{\text{post}}$ üzerinde yayılım, en öndeki varlıklar ([ADR-0013](adr/0013-simulation-and-synthetic-data.md), [ADR-0017](adr/0017-propagation-and-drift.md)) | DVE.34–39 |
| **Saha verisi analiz motoru**: sağlık, kullanım, hatalar, akışlar, gecikme ve kayıp, yayımla/abone ol aktivitesi, olaylar, en öndeki varlıklar | DVE.40–41, 43–44 |
| **Sapma tespit edici**: Çekirdek Sistem Modeli ile gözlemlenen çalışma-zamanı topolojisinin karşılaştırılması ([ADR-0017](adr/0017-propagation-and-drift.md)) | DVE.42 |

#### 3.6.4 Kurulum uygunluk değerlendirmesi ⬜

| Tasarım öğesi | SRS |
|---|---|
| **Uygunluk değerlendiricisi**: dört başlık, aday model (SMM.11) üzerinde çalışır | DVE.55 |
| **Kural puanlayıcısı**: kural tanımı, ağırlıklı puanlama, skor sınıfı ([ADR-0018](adr/0018-installation-evaluation-and-reports.md)) | DVE.56 |
| **Bloke edici karar motoru**: kritik veya bloke edici durumda sonucu geçersiz kılma; dağıtım hattına durdurma kararı gönderme | DVE.57 |
| **Değerlendirme orkestratörü**: birim başına bir işlem kimliği; birim başına ve toplu, makine tarafından okunabilir sonuçlar ([ADR-0005](adr/0005-api-and-automation-contract.md) §3) | DVE.58 |

---

## 4. İster İzlenebilirliği

Her SRS isteri tam olarak bir satırda yer alır.

| SRS | Tasarım öğesi (§) |
|---|---|
| MDG.1, 20–22 | Doğrulama ve birleştirme (§3.1) |
| MDG.2–4 | Veri kaynağı konfigürasyonu (§3.1) |
| MDG.5–9, 18 | Konfigürasyon verisi alımı (§3.1) |
| MDG.10–12 | Envanter yöneticisi (§3.1) |
| MDG.13–15, 19 | Kaynak alımı (§3.1) |
| MDG.16–17 | İçerik çıkarımı (§3.1) |
| SCG.1, 3, 6 | Senaryo girdi yöneticisi (§3.2) |
| SCG.2, 4 | Sentetik veri üreteci (§3.2) |
| SCG.5, 7 | Senaryo çıktı kaydedicisi (§3.2) |
| FDM.1, 6 | Saha kayıtları deposu (§3.3) |
| FDM.2, 5 | Kayıt yükleme yöneticisi (§3.3) |
| FDM.3–4 | Kayıt kataloğu (§3.3) |
| ADM.1, 4 | Analitik veri birleştiricisi (§3.4) |
| ADM.2, 5 | Saha kaydı alımı (§3.4) |
| ADM.3, 6 | Senaryo verisi alımı (§3.4) |
| SMM.1–5, 9–10 | Model inşa motoru (§3.5) |
| SMM.6–8 | Şema yöneticisi (§3.5) |
| SMM.11 | Aday model oluşturucu (§3.5) |
| SMM.12–16 | Analitik veri bağlayıcı (§3.5) |
| SMM.17–18 | Model erişim sağlayıcı (§3.5) |
| SMM.19–20 | Eşzamanlılık yöneticisi (§3.5) |
| DVE.1–4 | Oturum ve kimlik doğrulama (§3.6.1) |
| DVE.5 | Veri kaynağı izleyicisi (§3.6.1) |
| DVE.6–9 | Model Kurulum Verisi iş akışı (§3.6.1) |
| DVE.10–12 | Model iş akışı ve gezinme (§3.6.1) |
| DVE.13 | Çalışma Modeli düzenleyicisi (§3.6.1) |
| DVE.14–19 | Analitik veri iş akışı (§3.6.1) |
| DVE.20–22 | Doğrulama yürütücüsü (§3.6.2) |
| DVE.23 | Topic QoS doğrulayıcısı (§3.6.2) |
| DVE.24 | Yayımcı/tüketici eşleştiricisi (§3.6.2) |
| DVE.25 | Haberleşme tutarlılığı doğrulayıcısı (§3.6.2) |
| DVE.26–30 | Kaynak tahsisi doğrulayıcısı (§3.6.2) |
| DVE.31–32 | Yapısal bütünlük doğrulayıcısı (§3.6.2) |
| DVE.33 | Mimari kural doğrulayıcısı (§3.6.2) |
| DVE.34–39 | Simülasyon analiz motoru (§3.6.3) |
| DVE.40–41, 43–44 | Saha verisi analiz motoru (§3.6.3) |
| DVE.42 | Sapma tespit edici (§3.6.3) |
| DVE.45–51 | Bulgular ve raporlar (§3.6.1) |
| DVE.52–54 | Otomasyon arayüzü (§3.6.1) |
| DVE.55 | Uygunluk değerlendiricisi (§3.6.4) |
| DVE.56 | Kural puanlayıcısı (§3.6.4) |
| DVE.57 | Bloke edici karar motoru (§3.6.4) |
| DVE.58 | Değerlendirme orkestratörü (§3.6.4) |
