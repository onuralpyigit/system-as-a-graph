# Yazılım Gereksinimleri Şartnamesi (SRS): Sayısal Sistem Modeli (DSM)

> Bu belge [SRS.md](SRS.md)'nin Türkçe karşılığıdır. Esas (normatif) metin İngilizce SRS.md'dir. İster kimlikleri, numaraları ve bölüm yapısı birebir aynıdır. SRS.md'deki her değişiklik bu belgeye aynı çekme isteğinde (pull request) işlenir.

## 1. Giriş

### 1.1 Amaç

Sayısal Sistem Modeli (DSM), yazılım yoğun bir sistemin statik ve mimari bir dijital ikizidir. Sistemin yapısını ve ilişkilerini, sistem uygulamalarını fiilen çalıştırmaksızın bir düğüm-ilişki çizgesi olarak modeller:

* **Düğümler** sistem varlıklarıdır: yazılım birimleri, arakatman ve haberleşme servisleri, işlemci ve konsol birimleri, ağ bileşenleri, topicler ve mesajlar.
* **İlişkiler** bu varlıklar arasındaki bağımlılık, konuşlanma, yayımlama ve tüketme bağıntılarıdır.

Davranışsal analiz de bileşenlerin koşumuyla yapılmaz. Saha kayıtlarından veya Senaryo Üretecinden türetilen Analitik Değerlendirme Verisi bu modelin üzerine bindirilir.

DSM'nin birincil amacı **tasarım aşamasında mimari doğrulamadır**. Şunları statik olarak denetler:

* yapısal ve döngüsel bağımlılıklar;
* yayımcı/tüketici eşleşmeleri;
* topic servis kalitesi (QoS) uygunluğu;
* donanım kapasitesi uygunluğu (CPU çekirdeği, RAM, ağ bant genişliği);
* mimari kurallara aykırı tasarım örüntüleri;
* tasarlanan mimari ile saha verisinde gözlemlenen çalışma-zamanı yapısı arasındaki mimari sapma (architectural drift).

DSM ayrıca **kurgusal senaryoları** destekler. Kullanıcı bir Çalışma Modeli üzerinde, yapısal bütünlüğü bozmadan düğüm ve ilişki ekleyip çıkarır veya öznitelikleri değiştirir. DSM bir varlığın devre dışı kalmasının, mesaj yoğunluğunun artmasının veya bant genişliğinin daralmasının bağımlı varlıklara nasıl yayıldığını analitik olarak değerlendirir.

Son olarak DSM, aday yazılım birimlerini hedef ortama ulaşmadan önce, bir üretim dağıtım hattı (pipeline) içinde **kurulum uygunluğu açısından değerlendirir**.

### 1.2 Bileşenler

**Tablo 1. Bileşenler ve ister sayıları**

| § | Bileşen | Kimlik | Rol | İster |
|---|---|---|---|---|
| 4 | Model Veri Üreteci | MDG | Kaynak verileri alır ve Model Kurulum Verisi dosyasını üretir | 22 |
| 5 | Senaryo Üreteci | SCG | Kullanıcı tanımlı senaryolardan sentetik veri üretir | 7 |
| 6 | Saha Veri Yöneticisi | FDM | Sistem Saha Kayıtlarını depolar ve sunar | 6 |
| 7 | Analitik Veri Yöneticisi | ADM | Saha veya sentetik veriden Analitik Değerlendirme Verisi üretir | 6 |
| 8 | Sistem Model Yöneticisi | SMM | Çekirdek Sistem Modelini oluşturur ve Analitik Değerlendirme Verisini ona bağlar | 20 |
| 9 | Tasarım Doğrulama Motoru | DVE | Kullanıcı ve otomasyon arayüzü; doğrulama, analiz ve değerlendirme | 58 |
| | **Toplam** | | | **119** |

Veri akışı aşağıdaki gibidir:

```
MDG ──Model Kurulum Verisi──▶ SMM ◀──Analitik Değerlendirme Verisi── ADM ◀── FDM (Sistem Saha Kayıtları)
                              │                                        ◀── SCG (sentetik veri)
                              ▼
                             DVE  (MDG, SCG, FDM, ADM ve SMM'yi yönetir; Çekirdek Sistem Modelini okur)
```

---

## 2. Kurallar

1. **İster kimlikleri.** Her isterin açık bir kimliği vardır: `<bileşen>.<n>`, örneğin `MDG.4`. Numaralı listeli bir isterin *m*. maddesi `<bileşen>.<n>.<m>` olarak anılır, örneğin `SMM.6.13`. Aralıklar `DVE.23–33` biçiminde yazılır. Kod ve belgeler isterleri `SRS MDG.4` biçiminde anar. Bileşen kimlikleri Türkçe belgelerde de İngilizcedir.
2. **Kararlı numaralandırma.** İster numaraları asla yeniden kullanılmaz veya kaydırılmaz. Yeni bir ister, bileşenindeki bir sonraki boş numarayı alır; yeni bir madde listenin sonuna eklenir. Geri çekilen bir ister numarasını korur ve *Silindi* olarak işaretlenir. Bölüm yerleşimi değişebilir, kimlikler değişmez.
3. **Bağlayıcı ifadeler.** "-ecektir/-acaktır" bir isteri belirtir. "En az" ifadesi, listelenen maddelerin zorunlu olduğunu ve tasarımın başka maddeler ekleyebileceğini anlatır.
4. **Ertelenen ayrıntılar.** `[TBD: DP-nn]` etiketi, kritik tasarım aşamasında belirlenecek bir ayrıntıyı gösterir. Bu ayrıntı, [ADR Yol Haritası §6.1](../design/ADR-ROADMAP.md#61-deferred-design-points--adr)'deki DP-nn tasarım noktası olarak izlenir.
5. **Bağlam.** "Bağlam", seçilen proje, platform ve sistem sürümü anlamına gelir (§3).
6. **İzlenebilirlik.** [SRS-TRACE.md](SRS-TRACE.md) bu kimlikleri önceki SRS sürümlerine, tasarım ve test belgelerine ve koda eşler.

---

## 3. Tanımlar

| Terim | Tanım |
|---|---|
| Analitik Değerlendirme Verisi (Analytical Evaluation Data) | ADM'nin Sistem Saha Kayıtlarından veya sentetik veriden ürettiği, bir Çekirdek Sistem Modelinin düğüm ve ilişkileriyle eşleştirilen ve davranışsal analizde kullanılan veri. |
| Aday sürüm (Candidate version) | Bir yazılım biriminin, hedef ortama kurulması değerlendirilen ve henüz seçilen sistem sürümünün parçası olmayan sürümü. |
| Bağlam (Context) | Bir işlemin, veri kümesinin veya modelin ait olduğu proje, platform ve sistem sürümü. |
| Bulgu (Finding) | Bir doğrulama, analiz veya değerlendirme işleminin tespit ettiği, DVE.46'daki alanlarla tanımlanan tek bir sonuç. |
| Çalışma Modeli (Working Model) | Bir Çekirdek Sistem Modelinin, kurgusal yapısal değişiklikler için kullanılan değiştirilebilir kopyası (DVE.13). |
| Çekirdek Sistem Modeli (Core System Model) | SMM'nin bir Model Kurulum Verisi dosyasından bir bağlam için oluşturduğu düğüm-ilişki modeli. DVE işlemleri onu değiştirmez. |
| Değerlendirme profili (Evaluation profile) | Bir kurulum uygunluk değerlendirmesinde uygulanan, ağırlıkları ve bloke edici olma durumlarıyla birlikte kontrol kuralları kümesi (DVE.56). |
| İşlem (Operation) | Bir üretimin, model oluşturmanın, doğrulamanın, analizin, simülasyonun veya değerlendirmenin tek bir yürütümü. Kendi işlem kimliği vardır. |
| İzlenebilir (Traceable) | Kaynağı, üretim veya yükleme zamanı, onu üreten kullanıcı veya işlem ve bağlamı ile birlikte kayıt altına alınmış. |
| Model Kurulum Verisi (Model Setup Data) | MDG'nin bir bağlam için ürettiği ve SMM'nin tükettiği, doğrulanmış kaynak verisi. Tek bir dosya olarak kaydedilir. |
| Otomasyon istemcisi (Automation client) | İşlem başlatan ve bu işlemlerin durumunu ve sonuçlarını okuyan etkileşimsiz istemci; örneğin bir yapı otomasyon aracı (Jenkins gibi) veya CLI. |
| Sentetik veri (Synthetic data) | SCG'nin saha kayıtları yerine senaryo girdilerinden ürettiği veri. |
| Sistem Saha Kayıtları (System Field Records) | Kurulu platformlardan toplanan ve FDM'nin depoladığı telemetri ve sistem veri kayıtları. |
| Üretim dağıtım hattı (Production deployment pipeline) | Yazılım birimlerini derleyip hedef ortama kuran ve DVE'yi bir otomasyon istemcisi üzerinden çağıran otomatik süreç. |
| Yazılım Birimi Sürüm Envanteri (Software Unit Version Inventory) | Bir bağlamda çalışan yazılım birimlerinin, aday sürümler dahil, sürümleriyle birlikte listesi. |
| Yürürlükteki sistem sürümü (Effective system version) | Konfigürasyon yönetimi veri tabanının bir proje ve platform için hâlen yürürlükte olarak işaretlediği sistem sürümü. |

---

## 4. Model Veri Üreteci (MDG)

MDG, Sayısal Sistem Modelinin oluşturulmasına esas verileri alır, kontrol eder ve SMM için bir Model Kurulum Verisi dosyası olarak kaydeder. DVE'nin çağırdığı bir kütüphane olarak çalışır (DVE.2).

### 4.1 Veri kaynakları

**MDG.1** MDG, Model Kurulum Verisini izlenebilir ve doğrulanabilir şekilde üretecek ve model inşasının (SMM) kullanımına sunacaktır.

**MDG.2** MDG, Model Kurulum Verisi üretimi için en az aşağıdaki dış veri kaynaklarına erişecek ve bu kaynaklardan alınan verileri izlenebilir şekilde tutacaktır:
1. Sistem konfigürasyon yönetimi veri tabanı,
2. Sistem yazılım birimleri ve kurulum betikleri kaynak kodu deposu,
3. Sistem Yazılım Birimleri Paket Deposu,
4. Sistem Ağ Topolojisi Veri Kaynağı.

**MDG.3** MDG, sistem ağ topolojisi verisini aşağıdaki yöntemlerden biriyle alacaktır:
1. Dış bir veri kaynağından (dosya, veri tabanı vb.) otomatik olarak [TBD: DP-09],
2. Kullanıcının elle girdiği ağ topolojisi parametrelerinden.

**MDG.4** MDG, her veri kaynağının kaynak tipini, kaynak adını, erişim yöntemini, bağlantı adresini ve bağlantı kimlik bilgilerini, kullanıcının tanımlayıp kaydedebileceği ayar bilgisi olarak yönetecektir. Kimlik bilgileri Model Kurulum Verisi dosyalarına veya hata kayıtlarına yazılmayacaktır.

### 4.2 Proje bağlamı ve envanter

**MDG.5** MDG, her veri alım işlemini tek bir bağlam (proje, platform ve sistem sürümü) için yürütecektir.

**MDG.6** MDG, konfigürasyon yönetimi veri tabanından mevcut projeleri alacaktır.

**MDG.7** MDG, konfigürasyon yönetimi veri tabanından seçilen projenin platformlarını alacaktır.

**MDG.8** MDG, konfigürasyon yönetimi veri tabanından seçilen proje ve platformun sistem sürümlerini alacaktır.

**MDG.9** MDG, alınan sistem sürümleri arasında yürürlükteki sistem sürümünü işaretleyecektir.

**MDG.10** MDG, seçilen bağlamda çalışan her yazılım biriminin adını ve sürümünü Yazılım Birimi Sürüm Envanteri olarak kayıt altına alacaktır.

**MDG.11** MDG, bir yazılım biriminin mevcut sürümlerini Sistem Yazılım Birimleri Paket Deposundan alacaktır. Kullanıcı aday sürümleri bu sürümler arasından seçer.

**MDG.12** MDG, Yazılım Birimi Sürüm Envanterini seçilen aday sürümlerle güncelleyecek ve kayıt altına alacaktır. Diğer her yazılım birimi, seçilen sistem sürümünde tanımlı sürümünde kalır.

### 4.3 Kaynak alımı

**MDG.13** MDG, Yazılım Birimi Sürüm Envanterindeki yazılım birimlerinin kaynak kodunu, kurulum betiklerini ve konfigürasyon dosyalarını kaynak kodu deposundan alacaktır.

**MDG.14** MDG, kaynak kodu deposundan alınan her dosya için dosya adını, dosya yolunu, paket/sürüm bilgisini ve güncelleme zaman damgasını kayıt altına alacaktır.

**MDG.15** MDG, kaynak kodu deposundan alınması zorunlu bir dosyanın eksik olması durumunda veri alım sürecini "eksik veri" durumu ile işaretleyecektir [TBD: DP-10].

### 4.4 İçerik çıkarımı

**MDG.16** MDG, alınan verilerden en az şunları çıkaracaktır:
1. SMM'nin düğüm olarak temsil ettiği sistem varlıkları (SMM.6),
2. SMM'nin temsil ettiği ilişkiler (SMM.7),
3. İşlemci çekirdek tahsisi, işletim sistemi ayarları ve çalışma-zamanı ortamı konfigürasyonları (SMM.8),
4. Her topicin Durability, Reliability, Lifespan ve Transport Priority QoS parametreleri,
5. Her topicin ve mesajın içerik tanımı (veri şeması, alan adları ve değer aralıkları),
6. Her Operatör Konsolu ve İşlemci Biriminin çekirdek sayısı, bellek boyutu ve ağ bant genişliği.

**MDG.17** MDG, MDG.16'daki maddelerden bir veri kaynağından alınamayanları eksik olarak işaretleyecek ve bunların yerine üretilmiş bir değer koymayacaktır.

### 4.5 Doğrulama ve hatalar

**MDG.18** MDG, konfigürasyon yönetimi veri tabanından alınan verilerde eksik veri, erişim hatası veya format uyumsuzluğu tespit ettiğinde veri alım sürecini hata durumu ile işaretleyecektir.

**MDG.19** MDG, kaynak kodu deposundan alınan dosyalarda oluşan erişim, yetki veya bütünlük hatalarını raporlayacak ve kayıt altına alacaktır.

**MDG.20** MDG, alınan veya elle girilen tüm kaynak verilerinde zorunlu alanların varlığını kontrol edecektir.

**MDG.21** MDG, MDG.15 ve MDG.18–20 tarafından tespit edilen her başarısızlık için durumu (eksik veri veya hata), nedeni, kaynak adını, kaynak tipini, bağlamı ve zamanı kayıt altına alacaktır.

### 4.6 Çıktı

**MDG.22** MDG, her veri alımının sonucunu en az aşağıdakileri içeren bir Model Kurulum Verisi dosyası olarak kaydedecektir:
1. Bağlam,
2. Aday sürümleri işaretlenmiş Yazılım Birimi Sürüm Envanteri,
3. Dosya kayıtları (MDG.14),
4. Çıkarılan içerik (MDG.16),
5. Kontrolden geçemeyen verinin tanınmasını sağlayan hata kayıtları (MDG.21).

---

## 5. Senaryo Üreteci (SCG)

SCG, kullanıcı tanımlı senaryolardan sentetik veri üretir; böylece davranışsal analiz saha kayıtları olmadan da yapılabilir.

**SCG.1** SCG, Sistem Saha Kayıtlarına ihtiyaç duymaksızın, kullanıcının belirlediği senaryo girdilerinden sentetik veri üretecektir.

**SCG.2** SCG, sistem genelindeki tüm simülasyon süreçlerinin veri kaynağı olacak ve bu süreçlerin kullandığı sentetik veriyi üretecektir [TBD: DP-11].

**SCG.3** SCG, kullanıcının her senaryo için en az kapsamı, türü, zaman aralığını, veri yoğunluğunu ve üretilecek veri türlerini belirleyebilmesini sağlayacaktır.

**SCG.4** SCG, yazılım birimlerinin topic ve mesaj veri şemasına, alan adlandırmasına ve değer aralıklarına (MDG.16.5) uygun sentetik veri üretecektir.

**SCG.5** SCG, ürettiği sentetik veriyi senaryo adı, üretim zamanı ve bağlam ile birlikte kayıt altına alacaktır.

**SCG.6** SCG, sentetik verinin üretiminde kullanılan kullanıcı girdilerini izlenebilir şekilde kayıt altına alacaktır.

**SCG.7** SCG, sentetik veriyi ADM'nin kullanımına sunacaktır.

---

## 6. Saha Veri Yöneticisi (FDM)

FDM, sistemin veri kayıt mekanizmasının kurulu platformlarda topladığı telemetri ve sistem veri kayıtlarını Sistem Saha Kayıtları olarak depolar.

**FDM.1** FDM, Sistem Saha Kayıtlarını merkezi olarak depolayacak ve yönetecektir.

**FDM.2** FDM, kullanıcının sahadan alınan telemetri ve sistem veri kayıtlarını yükleyebilmesini sağlayacak ve her yüklemeyi bağlamıyla ilişkilendirecektir.

**FDM.3** FDM, yüklenen her Sistem Saha Kaydını kayıt kaynağı, yükleme zamanı ve bağlamı ile birlikte izlenebilir şekilde kayıt altına alacaktır.

**FDM.4** FDM, kullanıcının Sistem Saha Kayıtlarını en az proje, platform, sistem sürümü, kayıt kaynağı ve yükleme zamanına göre listeleyebilmesini, arayabilmesini ve seçebilmesini sağlayacaktır.

**FDM.5** FDM, yükleme sırasında tespit edilen format uyumsuzluğu, bütünlük hatası veya eksik alan durumlarını raporlayacak ve kayıt altına alacaktır.

**FDM.6** FDM, disk kapasitesi kritik tasarım aşamasında belirlenecek bir depolama donanımı üzerinde çalışacaktır [TBD: DP-15].

---

## 7. Analitik Veri Yöneticisi (ADM)

ADM, Sistem Saha Kayıtlarını veya sentetik veriyi, SMM'nin bir Çekirdek Sistem Modeline bağlayabileceği Analitik Değerlendirme Verisine dönüştürür.

**ADM.1** ADM, Analitik Değerlendirme Verisini izlenebilir ve doğrulanabilir şekilde hazırlayacak ve SMM'nin kullanımına sunacaktır.

**ADM.2** ADM, Sistem Saha Kayıtlarını FDM'den alacaktır.

**ADM.3** ADM, sentetik veriyi SCG'den alacaktır.

**ADM.4** ADM, Sistem Saha Kayıtlarından veya sentetik veriden Analitik Değerlendirme Verisi üretecektir [TBD: DP-12]. Her kaydı tanımladığı sistem varlığı veya ilişkisiyle ilişkilendirecek ve veriyi veri kaynağı türü ve bağlamıyla etiketleyecektir.

**ADM.5** ADM, Sistem Saha Kayıtlarında tespit edilen format uyumsuzluğu veya okunamayan veri durumlarını raporlayacak ve kayıt altına alacaktır.

**ADM.6** ADM, sentetik veride tespit edilen format uyumsuzluğu, okunamayan veri veya eksik alan durumlarını raporlayacak ve kayıt altına alacaktır.

---

## 8. Sistem Model Yöneticisi (SMM)

SMM, bir Model Kurulum Verisi dosyasından Çekirdek Sistem Modelini oluşturur, Analitik Değerlendirme Verisini bu modele bağlar ve DVE'nin her ikisine de erişmesini sağlar.

### 8.1 Model inşası

**SMM.1** SMM, Model Kurulum Verisinden, sistemin yapısının ve ilişkilerinin statik analiz, doğrulama ve simülasyonda kullanılabilir bir düğüm-ilişki temsilini oluşturacaktır.

**SMM.2** SMM, MDG'nin ürettiği Model Kurulum Verisi dosyalarını girdi olarak kabul edecektir.

**SMM.3** SMM, bir Model Kurulum Verisi dosyasından Çekirdek Sistem Modeli oluşturmadan önce dosyanın formatını, şemasını, bütünlüğünü ve zorunlu alanlarını kontrol edecektir.

**SMM.4** SMM, kontrollerden geçen Model Kurulum Verisini düğüm-ilişki tabanlı bir Çekirdek Sistem Modeline dönüştürecektir.

**SMM.5** SMM, her Çekirdek Sistem Modelini bağlamıyla ilişkilendirecektir.

**SMM.6** SMM, en az aşağıdaki sistem varlıklarını düğüm olarak temsil edecektir:
1. Sistem,
2. Yazılım Segmenti,
3. Yazılım Kırılım Öğesi (CSCI),
4. Yazılım Komponenti (CSC),
5. Yazılım Birimi (CSU),
6. Rol,
7. Topic,
8. Mesaj,
9. Operatör Konsolu ve İşlemci Birimleri,
10. Ağ bileşenleri,
11. Arakatman Servisleri,
12. Haberleşme Teknolojilerine ait Servisler,
13. Kütüphane.

**SMM.7** SMM, en az aşağıdaki ilişki türlerini temsil edecektir:
1. Bir Operatör Konsolu veya İşlemci Biriminde koşma,
2. Bir Arakatman veya Haberleşme Servisini kullanma,
3. Veri yayımlama,
4. Veri tüketme,
5. Bir kütüphaneye veya yazılım birimine bağımlı olma,
6. Bir yazılım biriminin bir role atanması,
7. Sistem hiyerarşisinde içerilme (Sistem › Yazılım Segmenti › CSCI › CSC › CSU),
8. Bir Operatör Konsolu veya İşlemci Biriminin bir ağ bileşenine bağlanması.

**SMM.8** SMM, en az aşağıdakileri sorgulanabilir öznitelik olarak temsil edecektir:
1. Her yazılım biriminin işlemci çekirdek tahsisi,
2. Her Operatör Konsolu ve İşlemci Biriminin işletim sistemi ayarları,
3. Her yazılım biriminin çalışma-zamanı ortamı konfigürasyonu (JVM vb.),
4. Her topicin QoS parametreleri (MDG.16.4),
5. Her Operatör Konsolu ve İşlemci Biriminin çekirdek sayısı, bellek boyutu ve ağ bant genişliği.

**SMM.9** SMM, bir Çekirdek Sistem Modeli oluşturulurken tespit edilen eksik varlık ve geçersiz ilişki hatalarını raporlayacak ve kayıt altına alacaktır.

**SMM.10** SMM, her Çekirdek Sistem Modeli için kullanılan Model Kurulum Verisi dosyasını, oluşturma zamanını, bağlamı ve model durumunu ("oluşturuluyor" (`building`), "hazır" (`ready`) veya "başarısız" (`failed`)) kayıt altına alacaktır.

**SMM.11** SMM, her kurulum uygunluk değerlendirmesi için ayrı bir Çekirdek Sistem Modeli oluşturacaktır. Bu model, değerlendirilen aday sürümleri hedef sistem sürümündeki diğer yazılım birimleriyle birlikte kullanır.

### 8.2 Analitik veri bağlama

**SMM.12** SMM, ADM'nin ürettiği Analitik Değerlendirme Verisini girdi olarak kabul edecektir.

**SMM.13** SMM, Analitik Değerlendirme Verisini bağlamıyla ve bir Çekirdek Sistem Modeliyle ilişkilendirecektir. Kayıt, telemetri ve sentetik verileri karşılık gelen düğüm ve ilişkilerle eşleştirecek ve onlara bağlayacaktır.

**SMM.14** SMM, Analitik Değerlendirme Verisinin Sistem Saha Kayıtlarından mı yoksa sentetik veriden mi üretildiği bilgisini koruyacaktır.

**SMM.15** SMM, Analitik Değerlendirme Verisini Çekirdek Sistem Modelinin düğüm ve ilişkilerini değiştirmeksizin bağlayacak ve ikisini birbirinden ayrılabilir tutacaktır.

**SMM.16** SMM, Analitik Değerlendirme Verisinde hiçbir düğüm veya ilişkiyle eşleşmeyen kayıtları ve hiçbir kaydın eşleşmediği düğüm ve ilişkileri raporlayacak ve kayıt altına alacaktır.

### 8.3 Erişim ve eşzamanlılık

**SMM.17** SMM, her Çekirdek Sistem Modelini DVE'nin kullanımına sunacaktır.

**SMM.18** SMM, DVE'nin düğümlere, ilişkilere ve bunlara bağlanan Analitik Değerlendirme Verisine erişmesini sağlayacaktır.

**SMM.19** SMM, birden fazla kullanıcı oturumu aynı Çekirdek Sistem Modelini eşzamanlı olarak okuyup yazdığında model bütünlüğünü ve sorgu tutarlılığını koruyacaktır.

**SMM.20** SMM, üretim dağıtım hattı işlemlerini ve birden fazla kullanıcının analiz ve simülasyon işlemlerini [TBD: DP-16] eşzamanlı ve birbirinden bağımsız olarak yürütecektir.

---

## 9. Tasarım Doğrulama Motoru (DVE)

DVE, kullanıcıların ve otomasyon istemcilerinin diğer bileşenleri yönettiği arayüzdür. Model üzerindeki doğrulama, analiz ve değerlendirme işlemlerini de yürütür.

### 9.1 Erişim ve bağlam

**DVE.1** DVE, kullanıcının tasarım doğrulama, statik analiz ve değerlendirme işlemlerini yapmak için DSM bileşenleriyle etkileşime girmesini sağlayacak ve bu işlemlerin sonuçlarını sunacaktır.

**DVE.2** DVE, MDG, SCG, FDM, ADM ve SMM ile etkileşim kuracaktır.

**DVE.3** DVE, kullanıcıları kullanıcı adı ve parola ile tanımlı bir LDAP dizin servisi üzerinden doğrulayacaktır. Yalnızca doğrulanmış kullanıcıları kabul edecek ve her kullanıcıyı rolünün yetkilendirdiği işlemlerle sınırlayacaktır [TBD: DP-31].

**DVE.4** DVE, kullanıcının üzerinde çalışılacak proje, platform ve sistem sürümünü seçebilmesini sağlayacak ve seçilen proje ile platformun yürürlükteki sistem sürümünü belirgin şekilde gösterecektir.

**DVE.5** DVE, kullanılan her veri kaynağının erişilebilirlik durumunu, son kontrol zamanıyla birlikte ve belirli bir aralıkla yenileyerek gösterecektir [TBD: DP-32].

### 9.2 Model Kurulum Verisi işlemleri

**DVE.6** DVE, seçilen bağlamın Model Kurulum Verisi dosyalarını listeleyecek ve kullanıcının kullanılacak dosyayı seçebilmesini sağlayacaktır.

**DVE.7** DVE, kullanıcının başka bir yerde üretilmiş bir Model Kurulum Verisi dosyasını, dosyanın o bağlama ait bir Model Kurulum Verisi dosyası olduğunu kontrol ettikten sonra seçilen bağlama eklemesini sağlayacaktır.

**DVE.8** DVE, kullanıcının isteğe bağlı olarak aday sürümlerle (MDG.12) bir Model Kurulum Verisi üretimi başlatabilmesini ve bu üretimi iptal edebilmesini sağlayacaktır. Üretimin durumunu "devam ediyor", "başarılı", "başarısız" veya "iptal edildi" olarak gösterecektir.

**DVE.9** DVE, Model Kurulum Verisi üretimi sırasında tespit edilen eksik veri, erişim, yetki, format ve bütünlük hatalarını hata kayıtlarıyla (MDG.21) birlikte gösterecektir.

### 9.3 Model işlemleri

**DVE.10** DVE, kullanıcının seçilen Model Kurulum Verisi dosyasından bir Çekirdek Sistem Modeli oluşturmayı başlatabilmesini sağlayacak ve sonucu "başarılı" veya "başarısız" olarak gösterecektir.

**DVE.11** DVE, kullanıcının düğüm-ilişki yapısında bir sistem varlığı veya ilişkisi arayabilmesini ve sonuçları tür, proje, platform, sistem sürümü veya yazılım birimine göre filtreleyebilmesini sağlayacaktır.

**DVE.12** DVE, kullanıcının düğüm-ilişki yapısını yakınlaştırabilmesini, uzaklaştırabilmesini ve kaydırabilmesini, düğüm ve ilişki seçebilmesini ve bunların özniteliklerini görüntüleyebilmesini sağlayacaktır.

**DVE.13** DVE, kullanıcının bir Çekirdek Sistem Modelinden türetilmiş bir Çalışma Modeli üzerinde, yapısal bütünlüğü bozmadan yapısal değişiklikler yapabilmesini sağlayacaktır: en az düğüm ekleme ve çıkarma, ilişki ekleme ve çıkarma ve düğüm ve ilişki özniteliklerini güncelleme. Değiştirilen Çalışma Modeli üzerinde tasarım doğrulama ve analiz işlemlerini yürütecektir.

### 9.4 Analitik veri işlemleri

**DVE.14** DVE, kullanıcının Analitik Değerlendirme Verisinin veri kaynağını aşağıdakilerden biri olarak seçebilmesini sağlayacaktır:
1. Sistem Saha Kayıtları,
2. SCG'nin sağladığı sentetik veri.

**DVE.15** DVE, kaynak Sistem Saha Kayıtları olduğunda kullanıcının kullanılacak kayıtları seçebilmesini sağlayacaktır.

**DVE.16** DVE, kaynak sentetik veri olduğunda kullanıcının SCG.3'teki senaryo girdilerini girebilmesini sağlayacaktır.

**DVE.17** DVE, kullanıcının bir sentetik veri üretimini başlatabilmesini ve izleyebilmesini ve üretim sırasında oluşan hataları görüntüleyebilmesini sağlayacaktır.

**DVE.18** DVE, kullanıcının bir Analitik Değerlendirme Verisi üretimini başlatabilmesini ve izleyebilmesini ve üretim sırasında oluşan hataları görüntüleyebilmesini sağlayacaktır.

**DVE.19** DVE, bir Çekirdek Sistem Modeline bağlanan Analitik Değerlendirme Verisinin bağlamını ve kayıtlarının düğüm ve ilişkilerle eşleşme durumunu (SMM.16) gösterecektir.

### 9.5 Yapısal doğrulama

**DVE.20** DVE, tasarım doğrulama ve analiz işlemlerini Çekirdek Sistem Modelinin düğüm ve ilişkilerini değiştirmeksizin yürütecektir.

**DVE.21** DVE, Analitik Değerlendirme Verisi kullanmaksızın yalnızca Çekirdek Sistem Modeli üzerinde analiz yapabilecektir.

**DVE.22** DVE, Çekirdek Sistem Modeli üzerinde sistem varlıkları arasındaki yapısal bağımlılıkları, haberleşme bağlantılarını ve çalışma-zamanı ortamı ilişkilerini analiz edecektir.

**DVE.23** DVE, Çekirdek Sistem Modeli üzerinde topic QoS parametrelerini kurallara göre [TBD: DP-01] doğrulayacak ve en az aşağıdakilerdeki uyumsuzlukları tespit edecektir:
1. Durability (kalıcılık),
2. Reliability (güvenilirlik),
3. Lifespan (yaşam süresi),
4. Transport Priority (iletim önceliği).

**DVE.24** DVE, Çekirdek Sistem Modeli üzerinde topiclerin yayımcı ve tüketici eşleşmelerini doğrulayacak ve en az aşağıdakileri tespit edecektir:
1. Yayımcısı olmayan bir topic,
2. Tüketicisi olmayan bir topic,
3. İçerik tanımları birbirinden farklı olan aynı isimli topicler.

**DVE.25** DVE, Çekirdek Sistem Modeli üzerinde, kapsamdaki haberleşme servisleri için [TBD: DP-02], dış sistemler ile arakatman arasındaki her haberleşmenin kaynak, hedef, mesaj ve yön bilgilerinin karşılıklı tutarlılığını doğrulayacaktır.

**DVE.26** DVE, Çekirdek Sistem Modeli üzerinde yazılım birimlerinin Operatör Konsolu ve İşlemci Birimlerine dağılımını yük dengeleme kurallarına göre [TBD: DP-03] doğrulayacaktır.

**DVE.27** DVE, Çekirdek Sistem Modeli üzerinde yazılım birimlerinin işlemci çekirdek tahsisini kurallara göre [TBD: DP-04] doğrulayacak ve en az aşağıdakileri tespit edecektir:
1. Toplam tahsis edilen çekirdek sayısı çekirdek kapasitesini aşan bir İşlemci Birimi,
2. Birden fazla uygulamaya çakışacak şekilde tahsis edilmiş aynı çekirdekler,
3. Yüksek performansla çalışması gerekip adanmış çekirdeği olmayan bir uygulama.

**DVE.28** DVE, Çekirdek Sistem Modeli üzerinde Operatör Konsolu ve İşlemci Birimlerinin işletim sistemi ayarlarını kurallara [TBD: DP-05] ve işlemci çekirdek tahsisine göre doğrulayacaktır.

**DVE.29** DVE, Çekirdek Sistem Modeli üzerinde yazılım birimlerinin çalışma-zamanı ortamı konfigürasyonlarındaki bellek tahsis parametrelerini kurallara göre [TBD: DP-06] doğrulayacaktır.

**DVE.30** DVE, Çekirdek Sistem Modeli üzerinde işlemci çekirdek tahsisi, işletim sistemi ayarları ve çalışma-zamanı ortamı konfigürasyonları arasında kaynak çekişmesine veya darboğaza yol açabilecek tutarsızlıkları tespit edecektir [TBD: DP-33].

**DVE.31** DVE, Çekirdek Sistem Modeli üzerinde yazılım birimleri arasındaki döngüsel bağımlılıkları tespit edecektir.

**DVE.32** DVE, Çekirdek Sistem Modelinin düğümleri arasındaki kopuk, eksik, geçersiz veya eşleşmeyen yapısal ilişkileri tespit edecektir.

**DVE.33** DVE, Çekirdek Sistem Modeli üzerinde mimari kurallara [TBD: DP-07] aykırı tasarım örüntülerini tespit edecektir.

### 9.6 Simülasyon analizi

**DVE.34** DVE, sentetik veriden üretilen Analitik Değerlendirme Verisini kullanarak analiz yapabilecektir.

**DVE.35** DVE, sentetik veriden üretilen Analitik Değerlendirme Verisini kullanarak düğümler arasındaki mesaj akış yönünü, mesaj adedini, veri hacmini ve mesajlaşma sıklığını analiz edecektir.

**DVE.36** DVE, sentetik veriden üretilen Analitik Değerlendirme Verisini kullanarak bir düğüm veya ilişkinin devre dışı kalmasının Çekirdek Sistem Modeli üzerindeki etkilerini değerlendirecektir.

**DVE.37** DVE, sentetik veriden üretilen Analitik Değerlendirme Verisini kullanarak tasarım-zamanı trafik analizi yapacaktır. Simüle edilen yükün sistem varlıkları ve ilişkiler üzerindeki etkisini en az aşağıdaki durumlar için değerlendirecektir:
1. Topic veya mesaj yoğunluğunun artması,
2. Topic veya mesaj yayımlama ya da tüketme davranışının değişmesi.

**DVE.38** DVE, sentetik veriden üretilen Analitik Değerlendirme Verisini kullanarak simüle edilen arıza, yük, haberleşme kesintisi veya bant genişliği daralmasının bağımlı düğümlere nasıl yayıldığını belirleyecektir. Doğrudan ve dolaylı etkilenen düğüm ve ilişkileri ve yayılım yolunu tespit edecektir.

**DVE.39** DVE, bir simülasyondan en yüksek kaynak kullanımına sahip veya en yoğun mesajlaşan sistem varlıklarını belirleyecek ve bunları özet değerlendirme göstergeleri olarak sunacaktır.

### 9.7 Saha analizi

**DVE.40** DVE, Sistem Saha Kayıtlarından üretilen Analitik Değerlendirme Verisini kullanarak analiz yapabilecektir.

**DVE.41** DVE, Sistem Saha Kayıtlarından üretilen Analitik Değerlendirme Verisini kullanarak Çekirdek Sistem Modeli üzerinde en az aşağıdakileri analiz edecektir:
1. Operasyonel durum ve sağlık durumu,
2. İşlemci, bellek, depolama ve ağ kullanımı,
3. Hatalar, uyarılar, yeniden başlamalar ve zaman aşımları,
4. Mesaj akış yönü, mesaj adedi, veri hacmi ve mesajlaşma sıklığı,
5. Haberleşme gecikmesi, mesaj kaybı ve başarılı iletim oranları,
6. Topic yayımlama ve tüketme aktivitesi.

**DVE.42** DVE, Çekirdek Sistem Modelinin düğüm ve ilişkilerini Sistem Saha Kayıtlarından üretilen Analitik Değerlendirme Verisinde gözlemlenen çalışma-zamanı varlıkları ve ilişkileriyle karşılaştıracak ve en az aşağıdaki mimari sapma türlerini tespit edecektir:
1. Çekirdek Sistem Modelinde bulunup çalışma zamanında gözlemlenmeyen varlık ve ilişkiler,
2. Çalışma zamanında gözlemlenip Çekirdek Sistem Modelinde bulunmayan varlık ve ilişkiler,
3. Öznitelikleri Çekirdek Sistem Modeli ile çalışma-zamanı verisi arasında farklılık gösteren varlık ve ilişkiler.

**DVE.43** DVE, Sistem Saha Kayıtlarından üretilen Analitik Değerlendirme Verisinde düğüm ve ilişkilerle ilişkili olay kayıtlarını analiz edecektir.

**DVE.44** DVE, bir saha verisi analizinden en yüksek kaynak kullanımına sahip veya en yoğun mesajlaşan sistem varlıklarını belirleyecek ve bunları özet değerlendirme göstergeleri olarak sunacaktır.

### 9.8 Bulgular ve raporlar

**DVE.45** DVE, her tasarım doğrulama ve analiz sonucunu kurallara ve metriklere göre [TBD: DP-08] "uygun" veya "uygun değil" olarak sınıflandıracaktır.

**DVE.46** DVE, her bulguyu en az aşağıdakilerle birlikte sunacaktır:
1. Bulgu kimliği,
2. Bulgu türü,
3. Açıklama,
4. Etkilenen sistem varlığı veya ilişkisi,
5. İlgili doğrulama kuralı veya kabul kriteri,
6. Destekleyen veri veya kanıt,
7. Önem derecesi: bilgi, düşük, orta, yüksek veya kritik.

**DVE.47** DVE, aynı işleme ait ilişkili bulgular arasındaki neden-sonuç bağıntılarını kayıt altına alacak ve kullanıcıya gösterecektir.

**DVE.48** DVE, kullanıcının bulguları işlem türü, değerlendirme sonucu, bulgu türü, önem derecesi, proje, platform, sistem sürümü veya etkilenen düğüme göre sıralayabilmesini ve filtreleyebilmesini sağlayacaktır.

**DVE.49** DVE, başarısız olan her tasarım doğrulama, analiz veya simülasyon işleminin hata nedenini, kesintiye uğradığı aşamayı ve hata zamanını kayıt altına alacaktır.

**DVE.50** DVE, her simülasyon işlemi için senaryo adını, senaryo girdilerini, veri üretim zamanını ve bağlamı kayıt altına alacaktır.

**DVE.51** DVE, tasarım doğrulama, analiz ve simülasyon sonuçlarının özet veya detaylı raporunu dışa aktarılabilir bir dosya formatında [TBD: DP-13] üretecektir. Her rapor en az aşağıdakileri içerecektir:
1. Proje,
2. Platform,
3. Sistem sürümü,
4. Kullanılan Çekirdek Sistem Modeli,
5. Kullanılan Analitik Değerlendirme Verisi ve veri kaynağı,
6. İşlem kimliği ve işlem türü,
7. İşlem başlangıç ve bitiş zamanı,
8. Değerlendirme sonucu,
9. Bulgular,
10. Etkilenen düğüm ve ilişkiler,
11. Önem dereceleri,
12. Bulgulara ilişkin ek bilgiler.

### 9.9 Otomasyon

**DVE.52** DVE, kullanıcı arayüzünde sunulan analiz taleplerini yapı otomasyon araçlarından ve Komut Satırı Arayüzünden (CLI) de kabul edecektir.

**DVE.53** DVE, yürütülen her işlemin durumunu, işlemi hangi istemci başlatmış olursa olsun, hem etkileşimli kullanıcılara hem de otomasyon istemcilerine (örn. Jenkins) sunacaktır.

**DVE.54** DVE, analiz işlemlerini eşzamanlı ve birbirinden bağımsız olarak yürütecektir.

### 9.10 Kurulum uygunluk değerlendirmesi

**DVE.55** DVE, değerlendirme için oluşturulan Çekirdek Sistem Modeli (SMM.11) üzerinde bir yazılım biriminin hedef ortama kurulum uygunluğunu en az aşağıdaki başlıklar altında değerlendirecektir:
1. Yapısal ve mimari uygunluk,
2. Arayüz, topic ve haberleşme uygunluğu,
3. Bağımlılık ve entegrasyon uygunluğu,
4. Kaynak ve performans yeterliliği.

**DVE.56** DVE, kurulum uygunluk değerlendirmesinin her kontrol kuralını kural kimliği, değerlendirme başlığı, önem derecesi, ağırlık, kabul kriteri ve bloke edici olma durumu ile tanımlayacaktır. Kural sonuçlarını sınıflandıracak ve puanlayacaktır [TBD: DP-14].

**DVE.57** DVE, kritik bir bulgu veya değerlendirme profilindeki bloke edici bir kuralın ihlalini tespit ettiğinde, genel uygunluk puanı ne olursa olsun kurulum sonucunu "uygun değil" olarak belirleyecektir. Üretim dağıtım hattını durduran kararı otomasyon istemcisine iletecektir.

**DVE.58** DVE, bir üretim dağıtım hattında bir veya birden fazla yazılım biriminin kurulum uygunluk değerlendirmelerini birbirinden bağımsız işlem kimlikleriyle yürütecektir. Otomasyon istemcisine, makine tarafından işlenebilir bir biçimde [TBD: DP-23] şunları raporlayacaktır:
* her yazılım birimi için uygunluk puanı, skor sınıfı, bloke edici bulgular ve kurulum kararı;
* işlemin toplu sonucu.
