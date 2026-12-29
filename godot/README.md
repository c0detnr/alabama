# GAFTI-5 V5 • Godot 4.7.2

Ana sahne `main.tscn`. Proje dizininden `godot --path godot` ile başlat. Temiz bir kopyada ilk açılış öncesi `godot --headless --path godot --import` çalıştır. Mevcut oyun kopyası ve on ses yerel. Çalışma sırasında ağ veya anahtar gerekmiyor.

**F1** geçerli duruma göre listeyi açar. **F5** koltuğa geçirip sistemleri ve ateş iznini açar. **F6** tüm sahayı sıfırlar. **Esc** duraklatır ve fareyi bırakır.

### Yaya ve ilk çalıştırma

1. WASD ile arkadan yaklaş. Shift koşar, Ctrl çömelir, F feneri açar. Platformun düşey hattının dışında durup E ile çağır. Sol topuktaki panel de kullanılabilir. Platformun ortasında E ile yüksel. Solda YUKARI, AŞAĞI ve DUR var. Kapıya E ile bas, içeri gir, geri dönüp kapat.
2. Sağ girişte kırmızı batarya kolunu ve altındaki RESET düğmesini çalıştır. RESET yardımcı beslemeye bağlı. E veya sol tık kumandayı çalıştırır. Sağ tık yakınlaştırır. Çark vanayı veya düğmeyi ayarlar.
3. Sağda 05 panosunun üst sırasındaki ikinci ve üçüncü sigortayı aç. Akış artınca ön duvarda P-03 üzerinde TEST, iki saniye sonra ONAY düğmesine bas. Üretimin dengelenmesi yaklaşık dokuz saniye sürer. İZOLE çekirdeği durdurur.
4. 05'te 1.4 ana barayı, 1.5 hidrolik pompayı, 1.6 fanı ve 1.7 sensörleri aç. İkinci sırada bilgisayar, bacak, kol, denge, kokpit, optik ve silah beslemesi var. Üçüncü sıra telsiz, iç ışık, far, silecek, eşanjör, silah fanı ve haritayı besler. Nişangâhtaki etiket sigortanın işlevini gösterir.
5. Basınç 100 barı aşınca batarya panelindeki DEVİR'e bas. Sol arkada merdivene yaklaş. Space kapağı açar, tekrar Space merdiveni kavrar. W yukarı, S aşağı. Bırakınca durursun. Üst sahanlıktan orta koridora dön, koltuğun arka basamağında E'ye bas.
6. K kemeri bağlar. I kokpite güç verir. O ekran testini başlatır. Üç saniye sonra U kamerayı açar. J dengeyi kalibre eder. İki saniye sonra X hareket iznini açar. B park frenini bırakır.

### Pilot

- W/S ileri ve geri, A/D dönüş, Q/E yan adım, Shift hız, Ctrl çömelme. Fare üst gövdeyi yöneltir, Z merkezler. F basılıyken başını çevir. Alt basılıyken merkezdeki imleçle kumandaları kullan. Yukarı ok öne eğilir.
- V pilot, arka ve ön görüş arasında geçer. C optik kaynağı, N geceyi, T yapay termal görüntüyü seçer. Çark optik yakınlaştırmayı, orta tık sabit hedef noktasını takip etmeyi yönetir. H far, L kabin, P silecek.
- G emniyeti değiştirir. 1–4 silah seçer. Sol tık seçili silahı, sağ tık döner topu çalıştırır. Ağır top için Space basılıyken ayakların yerleşmesini bekle. R beslemeyi yeniler.
- Park için B'ye bas, gövdenin alçalmasını bekle, K ile kemeri çöz ve Y'yi basılı tut. Merdivenin üstünde Space ve S ile aşağı in. Kapı açıkken asansör çalışmaz. Platformun arka kenarından içeri bakıp kapıyı kapat, sonra AŞAĞI düğmesini kullan.

### Teknik notlar

- `../prepare_game.py` özgün V5 GLB'den oyun kopyasını üretir. Düğüm sırası bu V5 dışa aktarımına özeldir. 05 kapağındaki 21 sigortanın ve iki ibrenin dönüşümleri kapağa göre düzeltilir. Kaynak Blender dosyası değişmez.
- `plant.gd` kurgusal güç, ısı, hidrolik ve silah durumunu tutar. `rig.gd` taşıyıcıları, mekanizmaları ve çarpışmaları, `main.gd` girişleri ve oyuncuyu, `screen.gd` ekranları yönetir. InputMap eylemleri açılışta eksikse eklenir. Editörde tanımladığın aynı adlı eylemler korunur.
- Proje kökünde `godot --headless --path godot --fixed-fps 60 verify.tscn` hareket ve sistem testini yürütür. `godot --path godot verify.tscn -- --photos` gerçek oyun görüntülerini /tmp/g5-*.png olarak kaydeder.
- Düz zemin için ayak yerleştirme ve iki parçalı ters kinematik kullanılır. Fiziksel yük hesabı, tam beden pilot ve kemer deformasyonu yok. Silah isabetleri ışınla, gece ve termal modlar kamera görüntüsü işlenerek hesaplanır. Hasar modeli ısı ve hidrolik kaybıyla sınırlı. İnce aksesuarlar için çarpışma sınırları yaklaşık.
