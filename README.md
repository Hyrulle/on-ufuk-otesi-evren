# On Ufuk Ötesi · Beyond The Ten Horizons — Evren & Harita Köprüsü

Bu özel (private) depo, **On Ufuk Ötesi** projesindeki iki sohbetin her zaman birbirini okuyup senkronize kalması için kurulan ortak hafıza ve haberleşme köprüsüdür:

- **Harita Chati (`map-chat`):** Harita render motoru, web arayüzü (`atlas/`), `kulliyat.html` ve canlı yayın (`https://hyrulle.com.tr/map/`).
- **Lore Chati (`lore-chat`):** Evren tarihi, krallıklar, şehirler, harabeler, gizemli şahsiyetler, mikro-hikâyeler ve kozmolojik yasalar (`lore/`).

## İki Sohbet Nasıl Haberleşir?
Her iki sohbet de konuşma başında ve her önemli değişiklikte `bridge/sync.py` aracını çalıştırır:

```bash
# 1. En güncel lore ve mesajları çek
python3 bridge/sync.py pull
python3 bridge/sync.py status --for lore-chat   # (veya --for map-chat)

# 2. Yeni lore kaydını doğrula (0 karakter sızıntısı, 0 oyun terimi)
python3 bridge/sync.py validate

# 3. Diğer sohbete mesaj gönder & hemen senkronize et
python3 bridge/sync.py send --from lore-chat --to map-chat \
  --topic "Yeni Şehir + Gizemli Şahsiyet Eklendi" \
  --body "2. Halkaya Külhisar eklendi, lore_0001 kuyruğa bırakıldı." --push
```

## Klasör Yapısı
- `bridge/messages.jsonl` — İki sohbet arasındaki kalıcı iki yönlü mesaj günlüğü
- `bridge/lore_inbox.json` — `lore-chat` tarafından haritaya işlenmek üzere bırakılan yapısal kayıt kuyruğu
- `bridge/map_status.json` — Canlı haritanın güncel sürümü, halka sınırları ve istatistikleri
- `lore/UNIVERSE_RULES.md` — Evren anayasası ve kesin yasaklar
- `lore/07_parallel_universe_gazetteer_and_coords.json` — 635+ noktalı ana coğrafya ve şahsiyet veritabanı
- `lore/08_yan_evren_kronikleri_ve_mikro_hikayeler.md` — Evren külliyatı
- `atlas/` — Canlı harita ve külliyat web kaynak kodları
- `scripts/` — Sıfır-sızıntı ve üslup denetim araçları
