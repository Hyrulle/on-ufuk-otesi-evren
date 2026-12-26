# On Ufuk Ötesi — Evren Kuralları ve Kanon Rehberi

Bu belge **Harita Chati (`map-chat`)** ve **Lore Chati (`lore-chat`)** için ortak anayasadır. Her iki sohbet de yeni şehir, krallık, şahsiyet, hikâye veya olay eklerken bu kurallara kesinlikle uyar.

## 1. On Eşmerkezli Halka Yapısı (Kanonsal Yarıçaplar `r_norm`)
| Halka | Adı | `r_norm` Aralığı | Ölçek & Yolculuk Yasası | İnsanlığın Bilgisi |
|---|---|---|---|---|
| 1 | **Günümüz Dünyası** | `0.000 – 0.114` | Gerçek Dünya (~40.000 km çevre), 4 Buzul Kapısı | Bilinen merkez |
| 2 | **Vahşi Orta Dünya (Ana Dünya)** | `0.114 – 0.242` | ~240.000 km; kadim ormanlar, 52 doğal iç göl, 48 yıkılmış harabe şehir, büyük krallıklar | Bilinen ana kıtalar |
| 3 | **Amplified (Yükseltilmiş Kuşak)** | `0.242 – 0.318` | ~8,5 Milyon km; normal gemiyle yıllar sürer, yalnızca **Kızıl-Damar Alt-Boyutu (1:32 katlama)** ile ulaşılır | Yalnızca yüksek kâşifler ve loncalar bilir |
| 4 | **Uzatılmış Far Lands** | `0.318 – 0.422` | 58–74 Milyon km; özel uzay-büküm cihazları olmadan **50–80 yıl (onyıllar)** sürer; keskin 90° petek boşlukları | Varlığı bilinir, dünyanın sonu sanılır |
| 5 | **Far Far Lands** | `0.422 – 0.532` | Basamaklı sinüs dalgalı kıtalar, spagetti kaya şeritleri, batık kiklop sütunları | **İnsanlık tarafından tamamen bilinmez** |
| 6 | **Farther Lands** | `0.532 – 0.640` | Dikey barkod yarıkları, sarkan sis duvarları, 360° Uçurum Şelalesi | **Tamamen bilinmez** |
| 7 | **İç Hiçlik (The Inner Void)** | `0.640 – 0.674` | Kromatik prizma kırılma eşiği, yörünge bataryaları | **Tamamen bilinmez** |
| 8 | **Ouroboria (Yılan-Bağlı Krallık)** | `0.674 – 0.728` | İlk Mimarların yüzen mermer-altın akropolü | **Tamamen bilinmez** |
| 9 | **Büyük Dış Hiçlik** | `0.728 – 0.896` | 14 dev ejder-leviathan iskeletinin yarı-batık uzandığı uçsuz karanlık okyanus | **Tamamen bilinmez** |
| 10 | **Bozuk Ufuk (Corrupted Horizon)** | `0.896 – 1.414` | Kızıl spagetti kemerleri, dişli kızıl yarık, hiperbolik rün köprüleri, taşlaşmış dev eller | **Tamamen bilinmez** |

## 2. Kesin Yasaklar (Otomatik Denetleyici Zorunlu!)
1. **Sıfır Kaynak İsim Sızıntısı:** Paralel evrende gerçek kaynak sunucu, oyuncu veya dış şehir isimleri asla kullanılmaz.
2. **Sıfır Oyun Mekaniği Jargonu:** Bu evren **karanlık fantezi + arkana bilim-kurgu** üslubundadır. Blok, oyun arayüzü veya mekanik terimleri yerine evren içi terimler kullanılır:
   - Kalıcı ölüm → **Tek-Nefes Yasası**
   - Uzay-büküm hapsi / duyusal kilit → **Uzay-Yoğunluğu Kilidi** (rün silindirleri ve rezonans kristalleriyle)
   - Can bağı / diriltme küresi → **Kuantum Bağ-Küreleri** (yüksek basınçlı akustik sütunlarda askıda)
   - Alt-boyut kestirmesi → **Kızıl-Damar Alt-Boyutu (1:32 katlama)**
3. **Otomatik Doğrulama:** Her değişiklikten sonra `python3 bridge/sync.py validate` çalıştırılmalı ve `0` ihlal vermelidir.
4. **Sıfır Marka/Teknoloji İzi:** Sitede veya lore metinlerinde 3. parti şirket/araç/donanım marka adları geçmez.

## 3. Şehirler, Gizemli Şahsiyetler ve Koordinatlar
- Yeni bir yer eklenirken `r_norm` (halkasına uygun), `theta_deg` (`-180..+180`), `ring` (`1..10`), `category` (`megabuild`, `ruin`, `continent`, `prison`, `gate`, `anomaly`, `ocean`, `micro_story`), `urban_class` (şehir/harabe ise) ve zengin Türkçe `story_tr` belirtilir.
- Gizemli şahsiyetler iki sınıfa ayrılır: `famous_vanished` (Ünlü ama nerede olduğu bilinmeyen) ve `unheard_enigma` (Hiç duyulmamış gizemli varlık). Her şahsiyetin haritada belirli şehir/yapılara bağlı `rumor_clues` ipuçları bulunabilir.

## 4. Buzul Ötesi Varoluş ve Halkaların Kökeni (*World Terror* Kanonu)
- **Yaşlanmazlık ve Bozulmayan Bedenler:** Büyük Buzul Duvarı’nın ötesinde (1. Halka dışında) insanlar yaşlanarak ölmez; savaş veya felaketle ölenlerin bedenleri ise Ana Dünya’daki gibi hızlıca çürümez, uzun yıllar hatta çağlar boyunca bozulmadan kalır.
- **Doğum Oranı ve Varoluş Akışı:** Buzul Ötesi’nde doğum oranları yok denecek kadar düşüktür. Buradaki insanlar ya Ana Dünya’da öldükten sonra Buzul Ötesi’nde yeniden bedenlenir (**reenkarne olur**), ya da evren kendi dengesindeki eksikleri tamamlamak için onları doğrudan var eder. Ancak bu varoluş/reenkarnasyon akışının **%97’si yine 1. Halka’da** gerçekleşir.
- ***World Terror* ve Halkaların Oluşumu:** Eşmerkezli halkalar, ilk adı bilinmeyen kadim bir mucidin yaptığı ve başlangıçta her şeye kadir olan devasa cihazın yok edilmeye çalışılırken hasar görüp yıkımsal bir güce dönüşmesiyle (**World Terror**) ortaya çıkmıştır. Cihaz ateşlendiğinde Buzul Ötesi dünya **saniyenin onda biri** hızında dışarıya itilir; evren açılan boşluğu anında yeni ve farklı yeryüzü biçimleriyle doldurur, dışa savrulan eski çağ dünyası ise parçalanıp evrenin kendini dengelemesiyle dış halka olarak sabitlenir (**her halka bir önceki çağdan geriye kalanlardır**). Her dönem savaş ve yıkımla son bulur; dış halkalarda cihaz çalıştıktan sonra kimsenin sağ kalamayacağı düşünülür (*en azından öyle bilinir*). **Bu gerçeği tüm evrende bilenlerin sayısı beşi geçmez.**

