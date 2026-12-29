# GAFTI-5 — Kokpit

**[V5 iç mekânı ve ölçümleri](V5.md)** · [Pilot görüşü](GAFTI-5-V5-pilot.png) · [İki katın kesiti](GAFTI-5-V5-kesit.png)

Aşağıdaki başlangıç tarifleri V2 arşivine aittir. V5'te arka geçiş açık, cam saydam ve pilot koltuğunun tabanı sabittir.

**İlk iş, V2 gövdesinin içinde makine dairesinden pilot koltuğuna kadar kesintisiz bir yol kurmak.** Oyuncu arka platformdan içeri girecek, alt katta robotu çalıştıracak, iç merdivenden köprüye çıkacak ve ön camdan dışarıyı görecek.

[Robotun genel tasarımı](ROBOT.md) · [Blender kaynağı](GAFTI-5-V2.blend) · [Ön görünüm](GAFTI-5-V2.png) · [Arka görünüm](GAFTI-5-V2-arka.png) · [Dış modelin Three.js önizlemesi](GAFTI-5-V2.html)

## İlk prototipin Blender adımları

1. `/home/mami/Projects/alabama/GAFTI-5-V2.blend` dosyasını aç. V1 ve V2'yi koru. Yeni çalışmayı `GAFTI-5-Kokpit-01.blend` adıyla ayrı kaydet.
2. İç mekânı mevcut gövdeye bağla. İç ve dış mekân aynı ölçekte, aynı sahnede kalacak. Gövde döndüğünde pilot, merdiven ve konsollar onunla birlikte hareket etmeli.
3. Önce geçişleri, göz hizasını ve görüşü sade geometrilerle doğrula. İlk incelemede pilot koltuğundan, alt kat girişinden ve iki katı gösteren bir kesitten render sun. Ayrıntılı panel modellemesinden önce kullanıcı onayını bekle.
4. Önizleme ortamı Three.js, aktarım biçimi GLB. Godot daha sonra ele alınacak. V2 HTML dosyası dış modelin statik kopyasını içeriyor. Kokpiti görmek için yeni modelle ayrı bir önizleme üretmek gerekir.

**Bu aşamada pilotun elleri, ayakları ve gövdesi modellenmeyecek.** Joystickler, pedallar, anahtarlar ve koltuk fiziksel olarak yer alacak. Blender'daki 1,80 m manken yalnızca ölçek kontrolü içindir.

## V2 içinde kullanılabilir alan

Aşağıdaki değerler Blender'da V2'nin kayıtlı pozunda ölçüldü. Birim metre. Dünya eksenlerinde yukarı +Z, robotun önü −Y, arkası +Y. Pilot öne bakarken solu +X, sağı −X. Önden çekilen renderda yönler ters görünür.

| Yer | Döşeme Z | Tavan Z | Net yükseklik |
|---|---:|---:|---:|
| Alt kat merkezi | 8,90 | 11,32 | 2,42 |
| Üst kat merkezi | 11,50 | 13,94 | 2,44 |
| Ön kapsül, merkez hattı, Y = −2,60 | 11,53 | 13,35 | 1,82 |
| Cam önü, merkez hattı, Y = −3,60 | 11,53 | 13,28 | 1,75 |

- Merkezde yan duvarların iç yüzleri X = ±2,245. Arka duvarın iç yüzü Y = 2,56. Alt katın ön duvarı merkezde yaklaşık Y = −1,97. Bunlar kesit ölçüleridir. Alan köşelere ve buruna doğru daralır.
- **Ön kapsül oturarak kullanıma uygun.** Koltuktan kalkış alanını yüksek tavanlı bölümde bırak. Pilotun başı, üst panel ve cam siperi arasındaki açıklığı yandan kontrol et.
- **İç merdiven boşluğu pilotun sol arkasında.** Döşeme açıklığı yaklaşık X = 1,11–2,245 ve Y = 1,22–2,56 arasında. Mevcut boşluğu kullan. Dışarıdaki `Servis merdiveni` iki katı birbirine bağlamıyor.
- **Arka platformun yüzeyi Z = 8,89.** Alt kat eşiğiyle yükseklik farkı yaklaşık 1 cm. Arka duvar kapalı. Kapı paneli ile arkasındaki duvarda gerçek geçiş açılmalı. Platformun iniş hattını bacaklar ve sırt donanımıyla birlikte kontrol et.
- **Ön cam şu anda opak.** `Köprü • Ön kapsül` içindeki cam yüzeylerini ayır. `10 | Vizör` malzemesi sensörlerde de kullanılıyor. Yalnızca cam için ayrı bir şeffaf malzeme kullan. İçeriden dışarıyı, dışarıdan pilot koltuğunu kontrol et.
- `Gövde • Dönüş yatağı` ana taşıyıcıdır. Mevcut döşemeler ve duvarlar aynı nesnenin içinde. Yeni bir döşeme eklemeden önce kesiti incele. Hareket edecek kontrolleri ayrı nesneler olarak ve doğru dönüş merkezleriyle tut.

## Görsel dil

**Sonradan modernize edilmiş eski bir savaş makinesi.** Orijinal donanımda koyu boyalı metal, analog basınç ve sıcaklık göstergeleri, mekanik şalterler, sigorta panoları ve eski telsiz bulunur. Yeni ekranlar eski panelin üzerine adaptörlerle takılmış gibi görünür. Kablo kanalları ve ek bağlantılar bu değişimin izlerini taşır.

Alt kat dar, daha karanlık ve gürültülü. Üst katta pilotun dikkatini cam, göstergeler ve alarm ışıkları toplar. Kaynak modelde yüksek ayrıntılı askeri gerçekçilik hedeflenir. Ayrıntıyı oyuncunun yakın gördüğü ve kullandığı parçalara ayır. Bir analog göstergeye bağlı ölçüm hattı sağlamsa, dijital ekran arızalandığında oyuncu o değeri hâlâ okuyabilsin.

## Kat yerleşimi

### Alt kat — makine dairesi

Giriş arka platformdan. Kapı açılınca ilk bakışta batarya şalteri ve acil aydınlatma görülebilmeli. Açılış sırasını mekâna yansıtmak için aşağıdaki yerleşim öneriliyor.

| Bölge | Donanım |
|---|---|
| Giriş yanı | Ana batarya şalteri, sigortalar, acil aydınlatma, tahliye kilidi |
| Bir yan duvar | Kurgusal güç çekirdeği durum panosu, elektrik dağıtımı, kontrol bilgisayarı |
| Karşı duvar | Soğutma pompaları, borular, hidrolik basınç ve sıcaklık göstergeleri |
| Merdiven yanı | Sensör kontrolü, kumanda devri, tutunma kolları |
| Orta geçiş | Kapıdan panolara ve merdivene açık yürüyüş hattı |

Oyuncu savaş sırasında rutin bir uyarı için kat değiştirmek zorunda kalmasın. Alt kata geri dönüş büyük arıza, yerinde müdahale veya tahliye gibi anlamlı durumlara ayrılsın.

### Üst kat — köprü

Önerilen yerleşim pilotun bakış yönüne göre çizildi. Öncelik camdan görüş, koltuğa erişim ve merdiven çıkışının açık kalması.

```text
                    ÖN CAM  (−Y)
                 Durum göstergeleri
       ┌──────────┬────────────┬──────────┐
       │  Hasar   │ Kamera ve  │ Silah ve │
       │ sistemler│ hedefleme  │ mühimmat │
       └──────────┴────────────┴──────────┘
                    Pedallar
       Sol joystick  KOLTUK   Sağ joystick
       Hareket                Nişan ve silah

       Harita                 Telsiz
       İç merdiven            Sistem panosu
                   ARKA  (+Y)
```

- **Sol el tarafı** — Yön ve adım joysticki, hareket izni kolu, denge, dur ve kilitle.
- **Sağ el tarafı** — Gövde yöneltme ve nişan joysticki, silah seçimi, kapaklı ateş izni, emniyet ve tetikler.
- **Pedallar** — Yan adım ve ağırlık aktarımı. İlk sürümde pilotun ayakları görünmeden kullanılacak.
- **Ön konsol** — Solda bölgesel hasar ve sistemler, merkezde kamera, mesafe ve hedefleme, sağda mühimmat, sıcaklık ve besleme. Ekran altı düğmelerin güncel işlevi hemen üstlerinde yazsın.
- **Durum şeridi** — Denge, hareket izni, sabitleme ve kritik uyarılar. Camın alt görüşünü kapatmasın.
- **Cam** — Doğrudan görüş, fiziksel silecek ve yedek kamera birlikte düşünülmeli. Pilotun kol ve namluları hangi açılarda görebildiği ilk renderda sınanacak.

**Henüz onaylanmamış fikirler** — Giriş için geri kayan süspansiyonlu koltuk, açılır joystick kolları, kemer ve tavan paneli. Tavan paneline iç ve dış ışıklar, silecek, kamera, gece görüşü, havalandırma ve yangın söndürme alınabilir. Ön kapsül alçak olduğu için önce baş mesafesini ve görüşü dene. Koltuğun hareketi veya kemer, açılış için henüz zorunlu bir adım değil.

## Cold start

Soğuk çalıştırma kokpitin temel oyun döngülerinden biri. Hedef gerçekçi ile tam simülasyon arasında. Aşağıdaki sıra ana aşamaları gösterir. Her satırın tek bir tıklama olması gerekmiyor. İşlem sayısı ve süre henüz sabitlenmedi.

| Aşama | Oyuncu eylemi veya sistem olayı | Beklenen geri bildirim |
|---|---|---|
| 1 · Alt kat | Ana batarya şalterini kaldır | Kontaktör sesi, gerilim ibresi ve güç ışığı |
| 2 · Alt kat | Acil aydınlatma devreye girer | Giriş ve panel etiketleri görünür olur |
| 3 · Alt kat | Çekirdek ön kontrolünü başlat | Durum panosu hazır veya arızalı bölümü gösterir |
| 4 · Alt kat | Soğutma pompalarını aç | Pompa uğultusu, akış göstergesi ve hafif titreşim |
| 5 · Alt kat | Kontrol bilgisayarını aç | Açılış testi ve sistem listesi |
| 6 · Alt kat | Hidrolik basıncı yükselt | Analog ibre çalışma aralığına ilerler |
| 7 · Alt kat | Sensörleri ve kamera hatlarını etkinleştir, kumandayı köprüye devret | Hat durumları ve kumandanın hangi katta olduğu görünür |
| 8 · Geçiş | Merdivenden çık, pilot koltuğuna otur | Bakış pilotun göz hizasına yerleşir |
| 9 · Köprü | Sırayla açılan üç ekranı kontrol et | Hasar, görüntü ve silah durumu sayfaları gelir |
| 10 · Köprü | Denge kalibrasyonunu başlat | Eğim ve yük göstergeleri dengelenir |
| 11 · Köprü | Hareket izni kolunu çek | Kilitlerin açılma sesi ve hareket izni göstergesi |
| 12 · Köprü | Robot doğrulur ve yükü ayaklarına aktarır | Bakış yükselir, hidrolik sesi azalır, adım komutu hazır olur |

**Hareket izni ateş iznini açmaz.** Her kritik kontrolün ön koşulu, fiziksel konumu, göstergesi ve arızada vereceği mesaj tanımlanmalı. Örneğin hidrolik basınç yetersizse hareket kilitli kalır. Köprüde “Hidrolik basınç düşük” mesajı görünür ve alt kattaki ibre aynı durumu gösterir. Oyuncu sorunu giderince ilgili adımdan devam edebilir.

### Diğer çalıştırma modları

- **Sıcak başlatma** — Önceden hazır sistemleri koru. Yalnız eksik kontrolleri ve gereken izinleri iste.
- **Bekleme** — Kısa molalarda düşük güçte kal. Dönüşte sistemlerin durumunu göster ve gereken izinleri yeniden kontrol et.

Bu iki modda hangi hatların açık kalacağı henüz belirlenmedi. Her görevde tam açılışı tekrarlatmak gerekmiyor.

### Etkileşim ve uyarılar

İlk sürümde önerilen yöntem, bakılan kontrolün adını ve yapılabilecek işlemi göstermek. Şalterin konumu, ibre, ses ve ışık birlikte tepki versin. El animasyonu gerekmez. Kırmızı kritik tehlike, sarı uyarı, mavi geçiş veya soğutma, yeşil hazır anlamına gelir. Rengin yanında metin veya simge bulunur.

## İlk inceleme için kontrol listesi

- [ ] Platformdan alt kata geçiş açık. Merdiven iki döşemeyi bağlıyor ve üst çıkışta ayağa kalkılabiliyor.
- [ ] 1,80 m ölçekle panolara erişim, merdiven, koltuğa giriş ve baş mesafesi kontrol edildi.
- [ ] Pilot bakışından üç ekran okunuyor. Camdan dışarı, dışarıdan koltuk görünüyor. Kolların görüş alanındaki durumu gösterildi.
- [ ] Alt kattaki ilk çalıştırma kontrolleri ile köprüdeki hareket izninin yerleri belli.
- [ ] İlk yerleşimin renderları gösterildi. Kullanıcı onayı beklenecek.

Bu ilk aşamanın çıktısı mekânsal yerleşimdir. Çalışan açılış mantığı, hareketli asansör, arıza simülasyonu, sesler ve animasyonlar sonraki aşamalarda uygulanacak.
