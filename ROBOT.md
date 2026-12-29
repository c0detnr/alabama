# GAFTI-5 — Oyun tasarımı ve model durumu

## 1. Tasarım özeti

**Güncel model [GAFTI-5-V5.blend](GAFTI-5-V5.blend).** [V5 inceleme ve ölçüler](V5.md) · [Çevrimdışı 3B](GAFTI-5-V5.html) · [Godot için GLB](GAFTI-5-V5.glb)

V5, V3 üzerinden üretilmiş iki katlı iç mekânı ve arka biniş sistemini içerir. V3, V2 dış gövdesini ve [iki katlı kokpitin](KOKPIT.md) 04 sürümünü aynı sahnede korur. Önceki sürümler ayrı dosyalarda duruyor.

### V3 dış model

[Ön görünüm](GAFTI-5-V3.png) · [Köprü ve servis platformu](GAFTI-5-V3-servis.png) · [Çevrimdışı 3B önizleme](GAFTI-5-V3.html) · [Oyun modeli](GAFTI-5-V3.glb)

Blender sahnesinde hangar, 1,80 m boyunda teknisyen ve Cycles ile çalışan aşınma malzemeleri bulunur. GLB yalnızca robotu ve iç mekânı içerir. Boya, metal ve kauçuk için temel PBR değerlerini kullanır. Dış donanım parçaları ait oldukları eklemlere bağlıdır. Poz sabittir.

[Üretim betiği](gafti_v3.py) Blender 5.3 ile çalışır. Kaynak olarak aynı klasördeki Kokpit 04 Blender dosyasını ve HTML önizlemesini kullanır. Komut mevcut V3 çıktılarını yeniden yazar. Elle düzenlenmiş V3 dosyalarını ayrı kaydet.

```bash
blender -b -noaudio GAFTI-5-Kokpit-04.blend --python-exit-code 1 -P gafti_v3.py
```

GAFTI-5, kurgusal bir nükleer güç çekirdeğiyle çalışan ağır bir savaş robotu. Oyuncu robotun içine girer, makine dairesinde sistemleri çalıştırır ve üst kattaki köprüden pilotaj yapar. Ana bakış açısı birinci şahıs.

Görsel hedef yüksek ayrıntılı askeri gerçekçilik. Güçlü bir siluet, okunaklı mekanik parçalar ve asimetrik saha onarımları hedefleniyor. Kokpitte eski analog sistemlerin yanına sonradan takılmış dijital ekranlar var. Pilotun elleri, ayakları ve vücut animasyonları şimdilik kapsam dışında. Pedallar ve joystickler kalacak.

### V2 dosyaları

- [Ön görünüm](GAFTI-5-V2.png) · [Arka görünüm](GAFTI-5-V2-arka.png) · [İlk görsel referans](referans.webp)
- [Three.js önizlemesi](GAFTI-5-V2.html) çevrimdışı açılır. [V2 GLB](GAFTI-5-V2.glb) 34 düğüm ve 62.445 üçgen içerir. Bu sayı yalnızca dış model için karşılaştırma değeridir.
- V2'de dış model, iki katın döşemeleri, iç merdiven boşluğu ve arka platform var. Kapı, cam ve mekanizmalar henüz oynanabilir değil. Aşağıdaki oyun sistemleri tasarım hedefleridir.
- İlk inceleme ortamı Three.js. Godot entegrasyonu sonraki aşamada. Her önemli modelleme aşamasında render gösterilip onay alındıktan sonra ilerlenir.

## 2. Ölçek

Ölçüler V2'nin bir ayağı önde, dizleri bükülü duruşuna aittir. İlk konuşmadaki 12 m yalnızca örnekti.

| Ölçü | V2 |
|---|---:|
| Taban ile anten ucu arası | 16,85 m |
| Dıştan dışa toplam genişlik | Yaklaşık 20,39 m |
| Namlu ve arka donanım dahil derinlik | Yaklaşık 14,96 m |
| Gövde merkezinde iç genişlik | 4,49 m |
| Alt kat merkezinde net yükseklik | 2,42 m |
| Üst kat merkezinde net yükseklik | 2,44 m |
| Ölçek mankeni | 1,80 m |

Kokpitin önünde tavan alçalır. [KOKPIT.md](KOKPIT.md) dosyasındaki kesit ölçülerini kullan. Poz değiştiğinde dünya koordinatları değişir, katların birbirine göre konumu korunur.

## 3. Dış tasarım ve mekanik düzen

### Siluet ve zırh

- Geniş, öne eğimli ve çok plakalı ana gövde.
- Göğsün ön-üst bölümünde zırhlı kokpit kapsülü.
- Kalın omuz zırhları; silah yuvaları ve servis kapakları.
- Eklem çevresinde görülebilir pistonlar, hidrolik hatlar ve koruyucu kapaklar.
- Mat, yıpranmış metal; çizik, kurum, yağ izi ve savaş hasarı.
- Tasarım temiz bir bilimkurgu prototipi değil, sahada onarılmış ve ağır hizmet görmüş makine gibi görünmeli.

### V2 dış modeli

- **Baş/gövde üstü:** sensörler, kameralar, antenler, uyarı lambaları.
- **Omuzlar:** roket podları ve dönebilen silah bağlantıları.
- **Kollar** — Pilotun solunda ısı kalkanlı ağır top ve geri tepme kızağı, sağında dıştan mühimmat şeritli dört namlulu silah var.
- **Bacaklar** — Açık pistonlar, hortumlar, farklı diz plakaları ve her ayakta ayrı modellenmiş üç parmak var.
- **Sırt** — Farklı yükseklikte fanlar, soğutma boruları, egzozlar, kırmızı ikaz lambaları, dış servis merdiveni ve asansör mekanizması var.
- **Gövde** — Ön kapsülde zırhlı siper, turuncu ışık şeridi ve asimetrik sensörler var. İç donanım sıradaki çalışma.

## 4. İç mekanik ve güç sistemi

### Nükleer güç çekirdeği

Robot uzun süre çalışmasını sağlayan kurgusal bir nükleer güç çekirdeğiyle çalışır. Çekirdek elektrik üretimini ve sistem yükünü besler. Tasarımın oyun tarafında önemli olan sonuçlar: yük artınca ısı yükselmesi, soğutma ihtiyacı, arıza uyarıları ve gücü hareket/silah/soğutma arasında yönetme.

Çekirdek günlük kullanımda oyuncunun sürekli elle müdahale ettiği bir parça değildir. Ön kontrol, izleme ve acil izolasyon yapılabilir; ciddi çekirdek arızaları önemli görev/kriz anlarıdır.

### Diğer sistemler

- **Soğutma:** güç ünitesini ve yoğun kullanılan silahları serin tutar.
- **Hidrolik:** kolları, bacakları ve ağır silah bağlantılarını hareket ettirir.
- **Elektrik ve veri hatları:** ekranları, kameraları, sensörleri ve kontrol bilgisayarını besler.
- **Mühimmat besleme:** her silahın ayrı besleme hattı olabilir; hasar ilgili silahı etkiler.
- **Yedek kontrol/güç:** sınırlı hareket veya görüşü sürdürmeye yarar; normal tam performans sağlamaz.

Sistemde arıza olduğunda oyuncu kokpit göstergelerinden etkilenen bölgeyi görür. Oyuncu gücü başka hatta aktarabilir, bir bölümü izole edebilir, yedek kameraya geçebilir veya aşırı ısıyı düşürmek için silah kullanımını sınırlayabilir.

## 5. Hareket karakteri

Robot hızlı ve kaygan bir araç gibi değil, ağırlığını taşıyan büyük bir makine gibi hareket eder.

- Adım atarken gövde ağırlık aktarır ve hafif gecikmeyle döner.
- Denge ve zemin eğimi hareket kararlarını etkiler.
- Ağır silah kullanırken çömelip sabitlenmek isabeti artırır; hareket kabiliyeti azalır.
- Hasarlı hidrolik veya eklem, ilgili uzuvun performansını etkiler.
- Oyuncu hareket iznini açar, ardından adım/yön komutu verir.

## 6. Silah düzeni

Silahlar kurgusal oyun ekipmanlarıdır; her birinin farklı rolü, ısı ve mühimmat davranışı vardır.

- **Ağır kol topu:** ana, güçlü ve ağır silah. Sabitleme ister; yoğun kullanım ısıyı artırır.
- **Çevik ikincil kol silahı:** daha kolay yönelir ve hareket hâlinde kullanılabilir; ağır hedeflere etkisi düşüktür.
- **Omuz roket podları:** sınırlı mühimmatlı salvo seçeneği.
- Silah seçimi, mühimmat seçimi, hedef işaretleme/kilitleme, ateş izni ve emniyet kontrolleri kokpitte bulunur.
- Silah ateş etmiyorsa arayüz sebebini açıkça gösterir: emniyette, gövde sabit değil, aşırı sıcak, besleme arızalı veya güç yetersiz.

## 7. Kokpit mimarisi

Kokpit **iki katlı, gezilebilir bir komuta köprüsü** olacak. [Kokpit tasarımında](KOKPIT.md) kat planı, görüş, etkileşimler ve ilk modelleme adımı açıklanıyor.

### Üst kat — köprüüstü ve savaş yönetimi

Ön bölümde pilot koltuğu ve ana konsol; çevresinde ayakta kullanılabilen harita, iletişim ve sistem panelleri bulunur. Savaş yönetimi burada yapılır.

### Alt kat — güç ve bakım bölümü

Nükleer güç izleme, soğutma, hidrolik, elektrik ve hasar kontrol panoları burada yer alır. Katlar arasında dik, tutunma kolları olan mekanik merdiven vardır. Makine hareket ederken merdiven titreşebilir.

### Pilot koltuğu ve ana kumandalar

Savaş uçağı ergonomisinden yararlanılır. Sık kullanılan kumandalar koltuğun çevresindedir. Kritik izinler fiziksel anahtarlardan verilir. Dijital ekranlar devre dışı kaldığında bağımsız analog göstergeler işe yaramaya devam eder.

- **Sol joystick:** yön ve adım komutları.
- **Sağ joystick:** gövde yöneltme ve nişan.
- **Ayak pedalları:** yan adım ve ağırlık aktarımı.
- **Hareket izni kolu:** bacak aktüatörlerini açar.
- **Denge düğmesi:** duruşu sabitler ve ağır silah kullanımını destekler.
- **Dur/kilitle düğmesi:** hareketi keser ve eklemleri kilitler.
- **Silah izni anahtarı:** silah ateş devrelerini açar/kapatır.

### Ön ekranlar

1. **Merkez ekran:** dış kamera görüntüsü, nişangâh, hedef işaretleri, mesafe ve çevre bilgisi.
2. **Sol ekran:** robot silueti üstünde zırh, bacak, kol, eklem, sensör ve kamera hasarı.
3. **Sağ ekran:** seçili silah, mühimmat, sıcaklık, besleme ve ateşe hazır olma durumu.

Ekranların altındaki fiziksel düğmeler bağlama göre değişir ve ekran üzerindeki etiketleri takip eder. Pilotun göz hizasına yakın durum şeridi robotun dengesini, hareket modunu ve silah sabitlemesini gösterir.

### Silah paneli

- Silah seçici: sol kol, sağ kol, omuz podu.
- Mühimmat seçimi ve kalan miktar.
- Hedef işaretleme/kilit düğmesi.
- Kapaklı ateş izni ve emniyet anahtarı.
- Sol/sağ silah tetikleri.
- Omuz podları salvo düğmesi.
- Besleme arızası sıfırlama kontrolü.
- Isı yükseldiğinde silah soğutma kontrolü.

### Seyir ve iletişim paneli

- Harita, rota ve görev noktaları.
- Bilinen tehdit işaretleri ve sensör taraması.
- Telsiz kanal seçimi (komuta/ekip/acil durum gibi kurgusal kanallar).
- İletişim gönderme kontrolü.
- Konum veya hedef işaretleme.
- Olay/arıza kaydı.

### Acil durum paneli

- **Duman:** kısa süreli savunma/görüş kesme.
- **Acil güç kesme:** hareket ve silah yükünü keser; çekirdeği olağan biçimde kapatma düğmesi değildir.
- **Yangın söndürme:** ilgili bölmeye söndürme sistemi uygular.
- **Yedek kamera:** ana görüntü hattı arızasında alternatif görüş.
- **Tahliye kilidi:** çıkış mekanizmasını serbest bırakır.

## 8. Cam, silecek ve aydınlatma

Köprüüstünün önünde kalın, zırhlı bir kokpit camı vardır. Dışarıyı camdan görmek mümkündür; kamera görüntüleri ekranlarda alternatif görüş ve sensör katmanları sağlar.

- Yağmur, çamur veya toz cam görüşünü azaltır.
- Fiziksel silecek kontrolüyle cam temizlenir.
- Cam hasarında görüş bozulabilir; oyuncu kamera görüntüsüne geçebilir.
- İç çalışma ışıkları ve panel aydınlatmaları vardır.
- Acil durumda kırmızı alarm ışıkları devreye girer.
- Dış projektörler ve çalışma lambaları ayrı kontrol edilir.
- Sistem açılışında ekran ve ışıklar sırayla çalışır.

## 9. Çalıştırma modları

Simülasyon derinliği gerçekçi ile tam simülasyon arasında. Sistemler birbirine bağlı çalışır. Oyuncu panelden hangi koşulun eksik olduğunu görebilir. Sabit bir işlem sayısı veya süre belirlenmedi.

- **Cold start (soğuk çalıştırma)** — Kapalı robota arka platformdan girilir. Alt katta batarya, çekirdek ön kontrolü, soğutma, bilgisayar, hidrolik ve sensörlerden sonra kumanda köprüye devredilir. Üst katta ekranlar kontrol edilir, denge kalibre edilir ve hareket izni verilir. Ateş izni ayrı kalır.
- **Sıcak başlatma** — Hazır durumda kalan sistemler korunur. Pilot eksik kontrolleri tamamlar.
- **Bekleme** — Kısa duraklamalarda robot düşük güçte kalır. Dönüşte gerekli sistemler ve izinler kontrol edilir.

[İki kattaki açılış akışı ve geri bildirimler](KOKPIT.md#cold-start) kokpit yerleşimine yön verir. Her görevde baştan başlatma zorunluluğu yoktur.

## 10. Göstergeler ve geri bildirim dili

- **Kırmızı:** kritik arıza veya çekirdek tehlikesi.
- **Sarı:** hasar, yüksek ısı veya azalan mühimmat.
- **Mavi:** açılış, geçiş veya soğutma süreci.
- **Yeşil:** sistem hazır.

Renk tek başına bilgi taşımasın; etiket, ikon ve sesli uyarı da kullanılsın. Hasar, güç, ısı, basınç ve kamera sorunları hem ilgili ekran/panoda hem de mümkün olduğunda fiziksel ses ve ışıkla oyuncuya bildirilir.

## 11. Görsel ve işitsel atmosfer

- Mat, koyu ve yıpranmış askeri/endüstriyel yüzeyler.
- Ekranlar modern ve okunaklı; çevrede görünür kablo, boru, piston, servis kapağı ve metal bağlantılar.
- Camda yağmur/toz, dış gövdede kurum ve savaş aşınması.
- İçeride sistemlere özgü sesler: fan, pompa, röle/kontaktör, hidrolik, alarm ve uzaktan gelen gövde darbeleri.
- Robot çalışmaya başladıkça kokpitin sesi, titreşimi ve ışığı artar.

## 12. Oynanış ilkeleri

- Kokpitte görünen önemli kontrollerin mümkün olduğunca işlevi olsun.
- Oyuncu her düğmeyi ezberlemek zorunda kalmasın; yakındaki etkileşim etiketi ve ekrandaki kısa açıklamalar yönlendirsin.
- Arızalarda yalnızca genel can çubuğu değil, etkilenen sistem ve bölge gösterilsin.
- Soğutma, hareket, silah kullanımı ve güç yükü arasında anlaşılır seçimler oluşsun.
- Oyuncunun alt kata inmesi cold start ve önemli bakım anlarında anlamlı olsun; rutin savaşta gereksiz merdiven inip çıkmaya zorlanmasın.
- İlk prototipte işlevsiz dekoratif düğme sayısı düşük tutulmalı.

## 13. İlk oynanabilir kapsam

Bu liste oynanabilir prototipin hedefidir. V5 mekânsal yerleşimi ve hareketli parçaları içerir. Oyun mantığı ayrı bir aşamadır.

1. V2 dış modelini ve mevcut eklem merkezlerini koruma.
2. İki katlı kokpitin gezilebilir blok modeli ve merdiveni.
3. Cold start akışı ve temel açılış geri bildirimleri.
4. Üç ana ekranın temel durum/hasar/silah sayfaları.
5. Hareket izni, denge, dur/kilitle ve temel joystick/pedal kontrolleri.
6. Silah izni, hedefleme ve en az bir çalışır silah.
7. Kokpit camı, silecek, iç ışık ve dış projektör kontrolü.
8. Güç ve sıcaklık uyarılarının temel sürümü.

Daha ayrıntılı arızalar, tam mühimmat çeşitleri, her servis panosunun bütün kontrolleri ve gelişmiş telsiz/harita özellikleri sonradan eklenebilir.

## 14. Açık tasarım kararları

Aşağıdakiler henüz sabitlenmedi; uygulama öncesi oyun ihtiyacına göre netleştirilmeli:

- Oyuncu tek pilot mu olacak, yoksa görevlerde başka mürettebat/AI bulunacak mı?
- Kokpit camından doğrudan görüş ne kadar kullanılacak; kamera ekranları ne kadar baskın olacak?
- Nükleer güç çekirdeğinin oyundaki arıza ve risk derinliği ne olacak?
- V2 silahlarının oyun içi mühimmat çeşitleri, kapasiteleri ve dengesi.
- Harita/telsiz sistemlerinin görev tasarımındaki kapsamı.
- Sıcak başlatma ve beklemede hangi alt sistemlerin açık kalacağı.
