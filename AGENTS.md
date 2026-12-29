# GAFTI-5 modelleme standardı

Bu proje altındaki tüm iç ve dış mekân modellerinde **yüksek ayrıntılı askeri gerçekçilik** hedefle. Low-poly modelleme yapma. `ROBOT.md` ve `KOKPIT.md` içindeki eski “az poligon”, “düşük poligon” ve “stilize gerçekçilik” hedefleri artık geçersiz. Bu belgeleri ölçek, mekanik düzen ve oynanış için kullan.

## Görsel yön

- Tasarımın yaklaşık %70’i günümüz askeri araçlarından, %30’u yakın gelecek endüstriyel teknolojisinden beslensin. DCS kokpitlerindeki okunabilirlik ve malzeme ayrıntısını kalite referansı olarak kullan. GAFTI-5'in özgün kimliğini koru.
- Ağırlığı ve ölçeği modelin kendisi anlatsın. V2 duruşunda robot anten ucuna kadar 16,85 m. Kapıları, basamakları, tutamakları ve bakım alanlarını 1,80 m insan ölçeğinde kontrol et.
- Ana silueti, asimetrik silah düzenini, eklem merkezlerini ve iki katlı iç hacmi koru. İç ve dış mekân aynı fiziksel gövdeyi paylaşsın. Yeni parçaları ilgili taşıyıcıya bağla.

## Geometri ve mekanik

- Basit hacimleri yalnızca geçici yerleşim ve açıklık kontrolünde kullan. Kenarları yuvarlatılmış kutuları veya çıplak silindirleri bitmiş parça olarak teslim etme.
- Önce parçanın görevini, yükü nereye aktardığını, nasıl bağlandığını ve bakım için nasıl söküldüğünü belirle. Kesitleri, et kalınlığını, birleşim yerlerini ve hareket boşluklarını buna göre modelle.
- Zırhta bindirmeli plakalar, gömme kapaklar ve bağlantı yuvaları kullan. Eklemlerde yatak, pim, piston, hortum ve koruyucuların birbirine nasıl bağlandığı görülsün. Kabloların iki ucu ve sabitleme noktaları belli olsun.
- Silueti, gölgeyi veya yakın bakışta derinliği etkileyen ayrıntıları geometriyle oluştur. Eğrisel yüzeylerde köşelenme ve gölgelendirme kırıkları bırakma. Düz yüzeyleri rastgele vida, çizgi ve havalandırma ızgaralarıyla doldurma.

## Malzeme ve kullanım izleri

- Mat haki, grafit, karartılmış çelik ve ham metal ağırlıklı çalış. Soluk kehribar işaretleri ve ikaz renklerini işlevlerine göre kullan. Parlak plastik görünümünden, iri renkli düğmelerden ve dekoratif neonlardan kaçın.
- Boyalı zırh, işlenmiş metal, kauçuk, cam ve döşeme için ayrı PBR yüzeyleri kur. Pürüzlülük, yansıma ve yüzey dokusunu yakın planda kontrol et.
- Aşınmayı kullanım biçimine göre dağıt. Basamakta boya kaybı, tutamakta parlatılmış yüzey, mafsalda gres, egzoz çevresinde kurum, onarılan plakada kaynak ve ton farkı beklenir. Her kenara aynı hasarı uygulama.

## Kokpit

- V4'teki sabit pilot koltuğunu ve kesintisiz U biçimli konsolu koru. Yan tablalar öne doğru alçalarak gösterge göğsüne bağlansın. Hareketli kumandalar kendi dönüş merkezlerine sahip ayrı parçalar olarak kalsın.
- Kadranlarda cam, metal çerçeve, ölçek, birim ve ibreyi ayrı katmanlar olarak işle. Kumandalarda kavrama yüzeyi, kademe, konum işareti, okunaklı etiket ve gerektiğinde emniyet kapağı kullan.
- Pilotun normal, alçak, sağa ve sola kaymış bakışlarında ekranları, analog göstergeleri ve alt tuşları kontrol et. Görüş sorununu yalnızca kamerayı değiştirerek gizleme.

## Çalışma ve onay

1. Başlamadan önce güncel Blender sahnesini ve ilgili renderları incele. Önceki sürümleri koru, yeni çalışmayı ayrı sürümde kaydet.
2. Yüksek ayrıntılı kaynak modeli koru. Oyun optimizasyonunu ölçülen performans ihtiyacına göre ayrı bir kopyada yap. Poligon azaltma, LOD ve dokuya aktarma işlemleri kaynak modeli değiştirmesin.
3. Her önemli aşamada gerçek Blender renderlarını göster. Dış modelde ön ve arka üç çeyrek görünüş, insan ölçeği ve değişen parçanın yakın planını sun. Kokpitte pilot bakışını, genel yerleşimi ve enstrüman yakın planını göster.
4. Görselleri kendin incele. Birleşim, çakışma, ölçek, görüş ve malzeme sorunlarını düzelt. GLB veya Three.js önizlemesi ürettiysen onu da açıp kontrol et. Çalışmayan mekanizmaları ve temsili ekran verilerini açıkça belirt.
5. **Kullanıcının açık onayını almadan sonraki önemli modelleme aşamasına geçme.** Kullanıcı yalnızca fikir, plan veya prompt istiyorsa kod yazma ve modeli değiştirme.
