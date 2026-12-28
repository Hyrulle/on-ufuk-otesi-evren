# On Ufuk Ötesi — Evren Kuralları ve Kanon Rehberi

Bu belge **Harita Chati (`map-chat`)** ve **Lore Chati (`lore-chat`)** için ortak anayasadır. Her iki sohbet de yeni şehir, krallık, şahsiyet, hikâye veya olay eklerken bu kurallara kesinlikle uyar.

## 1. On Eşmerkezli Halka Yapısı (Kanonsal Yarıçaplar `r_norm`)
| Halka | Adı | `r_norm` Aralığı | Ölçek & Yolculuk Yasası | İnsanlığın Bilgisi |
|---|---|---|---|---|
| 1 | **Günümüz Dünyası (Gizli Merkez)** | `0.000 – 0.114` | Gerçek Dünya (~40.000 km çevre), 4 Buzul Kapısı; evrenin `%97` yaşam/reenkarnasyon akışının döndüğü özel merkez | **Buzul Ötesi’nce bilinmez; herkes orayı yalnızca Kuzey Kutbu gibi donmuş buzullar sanır** |
| 2 | **Vahşi Orta Dünya (Ana Dünya / Ana Kıta)** | `0.114 – 0.242` | ~240.000 km; kadim ormanlar, 52 doğal iç göl, 48 yıkılmış harabe şehir, büyük krallıklar | Bilinen ana kıtalar (1. Halka bilinmediği için halk buraya "Ana Dünya / Ana Kıta" der) |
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

## 4. Gizli Merkez, Buzul Ötesi Varoluş ve Halkaların Kökeni (*World Terror* Kanonu)
- **1. Halka’nın Gizliliği ve "Ana Dünya" Adı:** 1. Halka (Günümüz Dünyası) evrende özel bir merkezdir ve Buzul Ötesi’ndeki hiç kimse buranın varlığını bilmez; herkes Büyük Buzul Duvarı’nın iç tarafını Kuzey Kutbu gibi uçsuz bucaksız, cansız bir donmuş buzul sahanlığı sanır. Bu nedenle 2. Halka’daki uygarlıklar kendi yaşadıkları topraklara **"Ana Dünya"** veya **"Ana Kıta"** derler.
- **Yaşlanmazlık ve Üç-Kademeli Beden Çürüme Yasası:** Büyük Buzul Duvarı’nın ötesinde (1. Halka dışında) insanlar yaşlanarak ölmez. Savaş, felaket veya şiddetle ölen bedenlerin akıbeti üç kesin fiziksel kurala tabidir:
  1. **Tek parça ve açıkta / taş, buz ya da mahzen üzerindeyse (toprakla örtülmemişse):** Beden **hiç çürümez**; çağlar boyunca ilk günkü gibi bozulmadan kalır.
  2. **Parçalandıysa (savaşta bölünmüş veya ağır tahrip olmuşsa):** Ancak **80–90 yıl** içinde çürüyüp dağılır.
  3. **Parçalanmadıysa (tek parça) ve topraktaysa / toprağa gömülmüşse:** Ancak **120–200 yıl** sonra yavaşça toprağa karışır.
- **Doğum Oranı ve Tek Yönlü Kozmik Vana (`%97` / `%3`):** Buzul Ötesi’nde doğum oranları yok denecek kadar düşüktür (nadir doğal doğumlara *Kıvılcım-Doğan* denir). Buradaki nüfus ya 1. Halka’da öldükten sonra Buzul Ötesi’nde **reenkarne olarak** uyanır, ya da evren kendi dengesindeki eksikleri tamamlamak için yeni insanları doğrudan var eder. Ancak bu varoluş/reenkarnasyon akışının **%97’si yine 1. Halka’da** gerçekleşir. Vana tek yönlüdür: Buzul Ötesi’nde bir kez ölündüğünde **Tek-Nefes Yasası** mutlak biçimde işler ve ikinci şans yoktur.
- **Yaşlanmazlığın Toplumsal Sonuçları:** Kısır nüfus yapısı nadir yenilenme kaynakları uğruna savaşlar doğurur; çağlardır yaşayan **Kıdemliler** ile %3’lük akışla gelen **Yeni-Uyananlar** arasında kasten çıkarılan kıtlıklarla körüklenen iç savaşlar yaşanır; müebbet hapis kelime anlamıyla sonsuzluk olduğundan altı ebedî zindan mimarisi ve *Hasat Şenliği Kan-Tuzakları* geliştirilmiştir.
- ***World Terror* ve Halkaların Oluşumu:** Eşmerkezli halkalar, ilk adı bilinmeyen kadim bir mucidin yaptığı ve başlangıçta her şeye kadir olan devasa cihazın, kötü ellere geçmesin diye Yedi Kişilik Kadim Konsey tarafından yok edilmeye çalışılırken hasar görüp yıkımsal bir güce dönüşmesiyle (**World Terror**) ortaya çıkmıştır. Cihaz ateşlendiğinde Buzul Duvarı’nın ötesindeki dünya **saniyenin onda biri (`0,1 sn`)** hızında dışarıya itilir (Buzul Duvarı 1. Halka’yı darbe kalkanı olarak korur); evren açılan boşluğu anında yeni ve farklı yeryüzü biçimleriyle doldurur, dışa savrulan eski çağ dünyası ise parçalanıp evrenin kendini dengelemesiyle dış halka olarak sabitlenir (**her halka bir önceki çağdan geriye kalan enkazdır**). Scholia bilginlerinin "uzaklıkla uzay dokusunun çözülmesi" kuramı aslında bu kümülatif şok izlerinin yanlış yorumudur. Her dönem savaş ve yıkımla son bulur; dış halkalarda cihaz çalıştıktan sonra kimsenin sağ kalamayacağı düşünülür (*en azından öyle bilinir*, fakat 3.–10. Halkalarda ve tüm halkaların altındaki **Hayalet Katmanlar / Alt-Tabaka**’da gizli sağ kalanlar vardır). **Bu gerçeği tüm evrende bilenlerin sayısı asla beşi geçmez.**

## 5. Dünya Oluşum Jeolojisi, On İki Krallık, Ticaret-Antlaşma Hukuku ve ARG Kayıt Düzeni
- **`0,1` Saniyelik Yeryüzü Oluşumu:** *World Terror* sonrası açılan halka boşluğu evren tarafından anında doldurulurken; magma vakum şokuyla soğuyup **mor-damarlı obsidyen** ve altıgen bazalt platoları (*Verdict Mesa*) oluşturur, *Büyük Buzul Duvarı* ile *Dünya-Sınırı Sıradağları* arasındaki akustik duran dalgalar bıçak sırtı alp zirvelerini dondurur, sıkışan buhar ceplerinin patlamasıyla **52 doğal iç göl** (`37` Ana Kıta, `15` Amplified) açılır ve yeni nehirler alttaki **Hayalet Katmanlar (Alt-Tabaka)** harabelerinin izini kopyalar (*Palimpsest Coğrafya*).
- **On İki Krallık ve Katlama Kapısı Tekeli (`6` Kapılı / `6` Kapısız Güç):** 2. Halka (Ana Dünya / Ana Kıta) saat yönünde 12 ana siyasi coğrafyaya ayrılır (`8` imparatorluk başkenti: *Aurelia, Brasshaven, Heliopolis, Brinewatch, Pyroclast, Virelia, Karstheim, Verdict Mesa*; `4` bölgesel deniz/sınır konfederasyonu: *Mercatoris, Pelagia, Chantry Isles, Umbrawood*). Yalnızca **6 krallık** (*Aurelia, Brasshaven, Heliopolis, Virelia, Karstheim, Verdict Mesa*) `1:32` **Kızıl-Damar Katlama Kapısı**’na sahiptir; kapısız 6 güç komşularıyla tahıl, maden veya geçiş beratı antlaşmaları yapmak zorundadır.
- **500 Rota, 3 Kara Kemeri, 3 Deniz Boğazı ve 299 Menzil:** Ana Kıta’nın kara ve demiryolu ağı üç büyük kara kemerine ayrılır ve üç açık deniz körfeziyle (*Doğu Leviathan Körfezi*, *Güney Açık Denizi*, *Batı Kaplan Körfezi*) kesilir; Güney Açık Denizi yüzeyde **Yunus-Akıntısı Deniz Otoyolu**, deniz tabanı altında **4-Saatlik Kriyo-Buz Kanalı** ve 3. Halka üzerinden **Kızıl-Damar Çevirmesi** ile aşılır. Yollar boyunca `299` menzil yerleşimi (`68 Han, 62 Kervansaray, 62 Menzil, 58 Değirmen, 49 Köy`) sıralanır.
- **Antlaşma Hukuku ve Karşı-Çürüme Ekonomisi:** Yüzyıllarca yaşayan hükümdarlar arasında kâğıt yeminler geçersizdir; barış **Bağ-Küresi Rehine Antlaşmaları**, **Ölü-Adam Mahzeni Paktları**, tarafsız gümrük kentleri (**Mercatoris** ve **Altıgen-Kapı**) ile **25 Yıllık İkiz-Dikilitaş Yoklamaları** sayesinde korunur. Üç-Kademeli Çürüme Yasası nedeniyle taş kentlerde açıkta kalan tek parça bedenleri eritmek için *Pyroclast Kalsinasyon Tuzları* ve *Hiçlik Defin Beratları* hayati ticaret kalemleridir.
- **Evren-İçi ARG İpucu ve Şifre Düzeni:** `03:17` hayalet manyetik katarları, Buzul Kapısı kara-kutu faz-sondaları, `46,25 Hz` Kızıl-Boğaz akustik sayı yayınları, yüzyıllık `1,0 sn` saat sıçramaları, `16 arşın` gözlemci-kilitli nirengi çiftleri, +8 harf kaydırmalı *Silinti Dili* ve öz-ad anahtarlı kurşun levhalar tüm külliyat ve harita ipuçlarında tutarlı biçimde korunur.

