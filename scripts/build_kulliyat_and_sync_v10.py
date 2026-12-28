#!/usr/bin/env python3
"""
build_kulliyat_and_sync_v10.py
=============================
Builds the mobile-first, guided list-oriented Turkish Worldbook (`kulliyat.html`)
with clean numbered directory navigation, native expandable `<details>` chapter/item lists,
instant global search, ring-by-ring accordion gazetteer, and 12 lazy-loaded showcase/regional plates.
Syncs `gazetteer_data.js`, `on_ufuk_otesi_yan_evren_kulliyati.md`, and `ten_horizons_interactive_atlas.html`.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ART_DIR = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "47f10059-f139-45b0-a2f7-3471ae8771ff"
)
SWARM_DIR = ART_DIR / "scratch" / "swarm_research"
WS_DIR = Path("/home/antigravity/ten-horizons-atlas")

SHOWCASE_PLATES = [
    ("plate_v10_01_aurelia_3d_buildings.webp", "Aurelia — 3B Ekstrüzyonlu İmparatorluk Başkenti", "2. Halka · Aurelia", "r2_aurelia", 3600,
     "Üç boyutlu katedral, çok katlı cepheli konaklar, silindirik sur kuleleri ve yönlü gölgeli caddeler."),
    ("plate_v10_02_ring3_sky_islands_voids.webp", "Amplified — Yüzen Gökyüzü Adaları ve Uçurumlar", "3. Halka · Parçalı Masalar", "r3_shattered_mesas", 1200,
     "Kademeli kaya terasları, asılı sivri alt kayalıklı yüzen adalar, şelaleler, sis bulutları ve uçurum boşlukları."),
    ("plate_v10_03_ring3_mistvault_crucible.webp", "Amplified — Sis-Mahzeni ve Çorak Yarıklar", "3. Halka · Çetin Topraklar", "r3_crucible_wastes", 1200,
     "Yüksek-kontrastlı gökyüzü adaları, asma taş köprüler ve derin vadi gölgelemeleri."),
    ("plate_v10_04_megastructures_pyramid.webp", "Çakal Piramidi — Uzaktan Görünen Dev Anıt", "2. Halka · Büyük Anıt", "r2_wonder_jackal_pyramid", 1600,
     "Geniş ölçekte dahi seçilebilen devasa 3B basamaklı piramit ve gölge geometrisi."),
    ("plate_v10_05_panopticon_obsidian_sea.webp", "Üç-Halkalı Zindan — Obsidyen Denizi Panoptikonu", "2. Halka · Ebedî Zindan", "r2_three_ring_prison", 1600,
     "İç içe üç dairesel bazalt sur, dev merkezi gözetleme kulesi ve deniz ortası gölge halkaları."),
    ("plate_v10_06_karstheim_3d_mountains_forest.webp", "Karstheim — 3B Dağ Vadileri ve Kadim Orman", "2. Halka · Karstheim", "r2_karstheim", 1800,
     "Yedi örnekli yönlü dağ gölgeleri, vadi ortam kararması, taş köprüler ve 3B surlu şehir dokusu."),
    ("plate_v10_07_farlands_3d_caverns.webp", "Far Lands — 3B Petek Duvarları ve Boşluklar", "4. Halka · Kuzey Far Lands", "fl4_honeycomb_abbey", 1800,
     "Keskin 90° petek duvarları, kademeli kaya basamakları ve derin gölgeli geçit boşlukları."),
    ("plate_v10_08_ouroboria_floating_acropolis.webp", "Ouroboria — 3B Yüzen Altın Akropol", "8. Halka · Ouroboria", "r8_imperial_acropolis", 2200,
     "Dış Hiçlik üzerinde asılı mermer-altın başkent, 3B anıtsal kuleler ve liman kalyonları."),
]

REGIONAL_PLATES = [
    ("plate_01_8k.webp", "Pafta I — 1. ve 2. Halkalar", "Günümüz Dünyası, Dört Buzul Kapısı, Vahşi Orta Dünya Ormanları, 52 İç Göl ve 48 Harabe Şehir."),
    ("plate_02_8k.webp", "Pafta II — 3–6. Halkalar", "Amplified Kızıl Pençe Kayalıkları ve Uzatılmış Keskin Far Lands kuşakları."),
    ("plate_03_8k.webp", "Pafta III — 7. ve 8. Halkalar", "Kromatik Prizma Kırılma Eşiği, Yüz-Namlulu Yörünge Bataryası ve Ouroboria Yüzen Akropolü."),
    ("plate_04_8k.webp", "Pafta IV — 9. ve 10. Halkalar", "14 Dev Yaratık İskeletli Büyük Dış Hiçlik, Taşlaşmış Eller Vadisi ve Kızıl Yarık."),
]


def inline_md(text: str) -> str:
    esc = html.escape(text)
    esc = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*(.+?)\*", r"<em>\1</em>", esc)
    esc = re.sub(r"`(.+?)`", r"<code>\1</code>", esc)
    return esc


def md_body_to_html(lines: list[str]) -> str:
    out: list[str] = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("|") and s.endswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                    continue
                rows.append(cells)
            if rows:
                out.append(
                    '<div class="table-wrap thin-scroll" tabindex="0" role="region" aria-label="Bilgi tablosu">'
                    '<table class="lore-table"><thead><tr>'
                    + "".join(f"<th>{inline_md(c)}</th>" for c in rows[0])
                    + "</tr></thead><tbody>"
                    + "".join("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
                    + "</tbody></table></div>"
                )
            continue
        if s.startswith("#### "):
            out.append(f'<p class="sub-head">{inline_md(s[5:])}</p>')
        elif s.startswith(("- ", "* ")):
            out.append(f'<p class="ch-bullet">• {inline_md(s[2:])}</p>')
        else:
            out.append(f'<p class="ch-p">{inline_md(s)}</p>')
        i += 1
    return "\n".join(out)


def parse_chapters_to_accordion_sections(prose_md: str) -> list[dict]:
    """Splits markdown prose by `## ` chapters and `### ` list items for clean mobile accordion UX."""
    chapters: list[dict] = []
    cur_ch: dict | None = None
    cur_item: dict | None = None

    for raw in prose_md.splitlines():
        s = raw.strip()
        if s.startswith("## "):
            cur_ch = {"title": s[3:].strip(), "intro": [], "items": []}
            chapters.append(cur_ch)
            cur_item = None
        elif s.startswith("### "):
            if cur_ch is None:
                cur_ch = {"title": "Genel", "intro": [], "items": []}
                chapters.append(cur_ch)
            cur_item = {"title": s[4:].strip(), "lines": []}
            cur_ch["items"].append(cur_item)
        else:
            if cur_item is not None:
                cur_item["lines"].append(raw)
            elif cur_ch is not None:
                cur_ch["intro"].append(raw)
    return chapters


def split_num_title(raw_title: str) -> tuple[str, str]:
    m = re.match(r"^(\d+\.\d+\.?|Bölüm\s+[IVX]+)\s*[—–:-]?\s*(.+)$", raw_title.strip())
    if m:
        return m.group(1).rstrip("."), m.group(2).strip()
    return "", raw_title.strip()


def render_chapter_accordion(ch: dict, sec_id: str, step_num: int, next_href: str, next_label: str, open_first: bool = False) -> str:
    intro_html = md_body_to_html(ch["intro"])
    rows = []
    for idx, it in enumerate(ch["items"]):
        code_badge, clean_t = split_num_title(it["title"])
        body_html = md_body_to_html(it["lines"])
        # Plain text preview snippet for search attribute
        plain_search = re.sub(r"<[^>]+>", " ", clean_t + " " + body_html).lower()
        plain_search = re.sub(r"\s+", " ", plain_search)[:320]
        is_open = " open" if (open_first and idx == 0) else ""
        badge_span = f'<span class="row-num">{html.escape(code_badge)}</span>' if code_badge else f'<span class="row-num">{idx + 1}</span>'
        rows.append(
            f'''      <details class="list-item" data-search="{html.escape(plain_search)}"{is_open}>
        <summary class="item-summary">
          {badge_span}
          <span class="item-title">{inline_md(clean_t)}</span>
        </summary>
        <div class="item-body">
          {body_html}
        </div>
      </details>'''
        )
    if not rows and intro_html:
        rows.append(f'      <div class="plain-block">{intro_html}</div>')
        intro_html = ""

    ch_heading = ch["title"]
    return f'''    <section id="{sec_id}" class="guided-section defer-block" aria-labelledby="{sec_id}-h">
      <div class="sec-head">
        <div class="sec-kicker">ADIM {step_num} · {len(ch["items"])} BAŞLIK</div>
        <h2 id="{sec_id}-h">{inline_md(ch_heading)}</h2>
        <div class="sec-actions">
          <button type="button" class="mini-btn js-toggle-all" data-target="{sec_id}-list" aria-expanded="false">Tümünü Aç</button>
        </div>
      </div>
      {f'<div class="sec-intro">{intro_html}</div>' if intro_html else ''}
      <div id="{sec_id}-list" class="accordion-list">
{chr(10).join(rows)}
      </div>
      <div class="next-step-bar">
        <a class="next-link" href="{next_href}">
          <span>Sıradaki Adım</span>
          <strong>{html.escape(next_label)} →</strong>
        </a>
      </div>
    </section>'''


def main() -> None:
    gaz_path = SWARM_DIR / "07_parallel_universe_gazetteer_and_coords.json"
    gaz = json.loads(gaz_path.read_text(encoding="utf-8"))

    gaz.pop("vision_plates", None)
    for e in gaz.get("entries", []):
        e.pop("vision_img", None)

    out_json_txt = json.dumps(gaz, ensure_ascii=False, separators=(",", ":"))
    gaz_path.write_text(json.dumps(gaz, indent=2, ensure_ascii=False), encoding="utf-8")
    (WS_DIR / "public" / "gazetteer.json").write_text(out_json_txt, encoding="utf-8")
    vis_manifest_path = WS_DIR / "public" / "visuals" / "manifest.json"
    vis_manifest = {"plates": []}
    vis_by_poi: dict[str, list[dict]] = {}
    if vis_manifest_path.exists():
        vis_manifest = json.loads(vis_manifest_path.read_text(encoding="utf-8"))
        for vp in vis_manifest.get("plates", []):
            web_path = vp["file"].replace("lore/visuals/", "./public/visuals/")
            entry = dict(vp)
            entry["web_url"] = f"{web_path}?v=1001"
            for pid in vp.get("poi_ids", []):
                vis_by_poi.setdefault(pid, []).append(entry)
    vis_man_txt = json.dumps(vis_manifest, ensure_ascii=False, separators=(",", ":"))
    vis_poi_txt = json.dumps(vis_by_poi, ensure_ascii=False, separators=(",", ":"))
    (WS_DIR / "gazetteer_data.js").write_text(
        f"window.GAZETTEER_DATA = {out_json_txt};\n"
        f"window.LORE_VISUALS_MANIFEST = {vis_man_txt};\n"
        f"window.LORE_VISUALS_BY_POI = {vis_poi_txt};\n",
        encoding="utf-8",
    )
    print(f"Synced gazetteer_data.js ({len(out_json_txt)/1024:.1f} KB + {len(vis_manifest.get('plates', []))} visual plates)")

    wb_md = (SWARM_DIR / "08_yan_evren_kronikleri_ve_mikro_hikayeler.md").read_text(encoding="utf-8")
    idx_ch4 = wb_md.find("## Bölüm IV")
    prose_part = wb_md[:idx_ch4].strip() if idx_ch4 > 0 else wb_md
    idx_ch1 = prose_part.find("## Bölüm I")
    if idx_ch1 > 0:
        prose_part = prose_part[idx_ch1:]

    chapters = parse_chapters_to_accordion_sections(prose_part)
    ch1 = chapters[0] if len(chapters) > 0 else {"title": "Bölüm I — Evren Yasaları", "intro": [], "items": []}
    ch2 = chapters[1] if len(chapters) > 1 else {"title": "Bölüm II — Yedi Çağ Kronolojisi", "intro": [], "items": []}
    ch3 = chapters[2] if len(chapters) > 2 else {"title": "Bölüm III — Büyük Güçler ve Mühendislik", "intro": [], "items": []}

    total_pois = len(gaz["entries"])
    total_figs = len(gaz.get("mysterious_figures", []))
    total_routes = len(gaz.get("world_routes", []))
    total_lakes = len(gaz.get("v6_lakes", []))
    wild_ruins = [e for e in gaz["entries"] if e.get("urban_class") == "collapsed_ruin" and e.get("ring") in (2, 3)]
    ext_farlands = [e for e in gaz["entries"] if e.get("is_v6_farlands_lore")]

    ch1_html = render_chapter_accordion(ch1, "yasalar", 1, "#kronoloji", "Adım 2: Yedi Çağ ve Evren Kronolojisi", open_first=False)
    ch2_html = render_chapter_accordion(ch2, "kronoloji", 2, "#gucler", "Adım 3: Büyük Güçler ve Teknoloji", open_first=False)
    ch3_html = render_chapter_accordion(ch3, "gucler", 3, "#sahsiyetler", "Adım 4: 30 Gizemli Şahsiyet", open_first=False)

    # Compact list rows for 48 Ruins & 36 Far Lands Chronicles (inside clean collapsible groups)
    ruin_rows = "\n".join(
        f'''        <details class="list-item" data-search="{html.escape((e['name_tr'] + ' ' + e.get('biome','') + ' ' + e.get('story_tr','')).lower()[:240])}">
          <summary class="item-summary">
            <span class="row-num">H{e["ring"]}</span>
            <span class="item-title">{html.escape(e["name_tr"])}</span>
            <span class="item-tag">Harabe</span>
          </summary>
          <div class="item-body">
            <div class="meta-line">{html.escape(e.get("biome", ""))} · R={e["r_norm"]:.3f}, θ={e["theta_deg"]:.1f}°</div>
            <p class="ch-p">{html.escape(e.get("story_tr", ""))}</p>
            <a class="map-jump" href="./#poi={html.escape(e["id"])}&z=220">Haritada Harabeye Git →</a>
          </div>
        </details>'''
        for e in wild_ruins
    )

    farlands_rows = "\n".join(
        f'''        <details class="list-item" data-search="{html.escape((e['name_tr'] + ' ' + e.get('label_en','') + ' ' + e.get('biome','') + ' ' + e.get('story_tr','')).lower()[:240])}">
          <summary class="item-summary">
            <span class="row-num">H{e["ring"]}</span>
            <span class="item-title">{html.escape(e["name_tr"])}</span>
            <span class="item-tag cyan">{html.escape(e["label_en"])}</span>
          </summary>
          <div class="item-body">
            <div class="meta-line">{html.escape(e.get("biome", ""))} · R={e["r_norm"]:.3f}, θ={e["theta_deg"]:.1f}°</div>
            <p class="ch-p">{html.escape(e.get("story_tr", ""))}</p>
            <a class="map-jump" href="./#poi={html.escape(e["id"])}&z=48">Haritada Far Lands'te Gör →</a>
          </div>
        </details>'''
        for e in ext_farlands
    )

    plates_strip_html = "\n".join(
        f'''        <article class="plate-card">
          <a href="./public/{img}?v=1001" target="_blank" rel="noopener">
            <img src="./public/{img}?v=1001" alt="{html.escape(title)}" width="400" height="250" loading="lazy" />
          </a>
          <div class="plate-meta">
            <div>
              <div class="meta-line cyan">{html.escape(sub)}</div>
              <strong>{html.escape(title)}</strong>
              <p class="plate-desc">{html.escape(desc)}</p>
            </div>
            <a class="map-jump" href="./#poi={poi_id}&z={z_jump}">Haritada Aç →</a>
          </div>
        </article>'''
        for img, title, sub, poi_id, z_jump, desc in SHOWCASE_PLATES
    )

    cat_labels = {
        "kingdom": "Krallık",
        "monument": "Dev Anıt",
        "battlefield": "Savaş Meydanı",
        "trade_prison_arg": "Gümrük & Anomali",
    }
    vis_cards = []
    for vp in vis_manifest.get("plates", []):
        web_path = vp["file"].replace("lore/visuals/", "./public/visuals/")
        pcat = vp.get("category", "kingdom")
        pids = vp.get("poi_ids", [])
        first_poi = pids[0] if pids else ""
        z_jump = 58 if vp.get("ring", 2) >= 9 else 320
        jump_html = f'<a class="map-jump" href="./#poi={html.escape(first_poi)}&z={z_jump}">Haritada Aç →</a>' if first_poi else ''
        vis_cards.append(
            f'''        <article class="plate-card js-vis-card" data-category="{html.escape(pcat)}">
          <a href="{html.escape(web_path)}?v=1001" target="_blank" rel="noopener">
            <img src="{html.escape(web_path)}?v=1001" alt="{html.escape(vp["title_tr"])}" width="640" height="360" loading="lazy" style="aspect-ratio:16/9;" />
          </a>
          <div class="plate-meta">
            <div>
              <div class="meta-line cyan">{vp.get("ring", 2)}. Halka · {html.escape(cat_labels.get(pcat, pcat))}</div>
              <strong>{html.escape(vp["title_tr"])}</strong>
              <p class="plate-desc">{html.escape(vp["caption_tr"])}</p>
            </div>
            {jump_html}
          </div>
        </article>'''
        )
    visual_archive_html = "\n".join(vis_cards)
    vis_count = len(vis_cards)

    regional_strip_html = "\n".join(
        f'''        <article class="plate-card">
          <a href="./public/{img}?v=1001" target="_blank" rel="noopener">
            <img src="./public/{img}?v=1001" alt="{html.escape(title)}" width="400" height="250" loading="lazy" />
          </a>
          <div class="plate-meta">
            <div>
              <strong>{html.escape(title)}</strong>
              <p class="plate-desc">{html.escape(desc)}</p>
            </div>
            <a class="map-jump" href="./public/{img}?v=1001" target="_blank" rel="noopener">Tam Görseli Aç ↗</a>
          </div>
        </article>'''
        for img, title, desc in REGIONAL_PLATES
    )

    kulliyat_html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <meta name="theme-color" content="#07111f" />
  <title>On Ufuk Ötesi — Külliyat Rehberi ve {total_pois} Yerleşim</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='32' cy='32' r='30' fill='%2307152b' stroke='%23e8d97c' stroke-width='3'/%3E%3Ccircle cx='32' cy='32' r='9' fill='%231b5e9e' stroke='%23e8d97c' stroke-width='1.6'/%3E%3C/svg%3E" />
  <style>
    :root {{
      --bg: #060e1a;
      --surface: #0c182a;
      --surface-hi: #13243e;
      --brass: #e8d482;
      --cyan: #67d4ea;
      --rose: #e67e88;
      --border: rgba(232, 212, 130, 0.22);
      --border-soft: rgba(154, 176, 200, 0.16);
      --text: #eef3f8;
      --muted: #9ab0c8;
      --target: 40px;
      --bar-h: 54px;
    }}
    @media (pointer: coarse) {{ :root {{ --target: 44px; }} }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html {{
      container-type: scroll-state;
      scroll-behavior: smooth;
      scroll-padding-top: calc(var(--bar-h) + 14px + env(safe-area-inset-top, 0px));
    }}
    @media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      font-size: clamp(15px, 14.5px + 0.2vw, 16.5px);
      line-height: 1.68;
      overflow-wrap: break-word;
      -webkit-font-smoothing: antialiased;
    }}
    :focus-visible {{ outline: 2px solid var(--brass); outline-offset: 2px; }}
    img {{ max-inline-size: 100%; block-size: auto; display: block; }}
    a {{ color: var(--cyan); }}
    :where(a, code) {{ overflow-wrap: anywhere; }}
    code {{
      background: rgba(6, 13, 24, 0.88);
      padding: 2px 6px;
      border-radius: 5px;
      color: var(--cyan);
      font-size: 0.9em;
    }}
    h1, h2, h3 {{ text-wrap: balance; }}
    p, li {{ text-wrap: pretty; }}

    /* Compact Single-Row Auto-Hiding Top Bar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 30;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      min-block-size: var(--bar-h);
      padding: max(6px, env(safe-area-inset-top, 0px)) max(12px, env(safe-area-inset-right, 0px)) 6px max(12px, env(safe-area-inset-left, 0px));
      background: rgba(7, 15, 28, 0.92);
      border-bottom: 1px solid var(--border);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      transition: transform 200ms ease;
    }}
    @container scroll-state((scrolled: bottom) and (scrollable: top)) {{
      .topbar {{ transform: translateY(-100%); }}
    }}
    .topbar.is-hidden:not(:focus-within) {{ transform: translateY(-100%); }}
    .topbar:focus-within {{ transform: none; }}
    .topbar-title {{
      margin: 0;
      font-family: Georgia, serif;
      font-size: 14.5px;
      letter-spacing: 0.06em;
      color: var(--brass);
      text-align: center;
      min-inline-size: 0;
      flex: 1;
    }}
    .pill-btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      min-block-size: var(--target);
      min-inline-size: var(--target);
      padding: 6px 13px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      text-decoration: none;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      flex-shrink: 0;
    }}
    .pill-btn:hover {{ background: var(--surface-hi); border-color: var(--brass); color: var(--brass); }}
    .pill-btn.gold {{ background: rgba(232, 212, 130, 0.16); border-color: var(--brass); color: var(--brass); }}

    /* Native Popover Quick-Jump Menu */
    .toc-popover {{
      margin: auto;
      inline-size: min(92vw, 380px);
      max-block-size: 82dvh;
      overflow-y: auto;
      padding: 14px;
      border-radius: 16px;
      border: 1px solid var(--border);
      background: #0b1628;
      color: var(--text);
      box-shadow: 0 22px 60px rgba(0, 0, 0, 0.65);
    }}
    .toc-popover::backdrop {{ background: rgba(2, 6, 14, 0.68); backdrop-filter: blur(4px); }}
    .toc-head {{
      display: flex; align-items: center; justify-content: space-between;
      padding-bottom: 10px; margin-bottom: 10px; border-bottom: 1px solid var(--border-soft);
    }}
    .toc-head strong {{ color: var(--brass); font-family: Georgia, serif; font-size: 15px; }}
    .toc-links {{ display: flex; flex-direction: column; gap: 6px; }}
    .toc-links a {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      min-block-size: 44px; padding: 9px 12px; border-radius: 10px;
      background: var(--surface); border: 1px solid var(--border-soft);
      color: var(--text); text-decoration: none; font-size: 14px; font-weight: 500;
    }}
    .toc-links a:hover {{ border-color: var(--brass); color: var(--brass); }}
    .toc-links small {{ color: var(--muted); font-size: 12px; }}

    /* Main Column */
    .wrap {{
      max-inline-size: 780px;
      margin: 0 auto;
      padding: 16px max(14px, env(safe-area-inset-right, 0px)) calc(76px + env(safe-area-inset-bottom, 0px)) max(14px, env(safe-area-inset-left, 0px));
    }}

    /* Welcome Hero & Search */
    .welcome {{
      margin-bottom: 16px;
    }}
    .welcome h1 {{
      margin: 0 0 6px;
      font-family: Georgia, serif;
      font-size: clamp(1.35rem, 1.15rem + 1vw, 1.85rem);
      color: var(--brass);
      line-height: 1.25;
    }}
    .welcome p {{
      margin: 0 0 14px;
      color: var(--muted);
      font-size: 14.5px;
    }}
    .search-box {{
      display: flex;
      align-items: center;
      gap: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 4px 10px;
    }}
    .search-box input {{
      flex: 1;
      min-inline-size: 0;
      min-block-size: var(--target);
      border: 0;
      background: transparent;
      color: var(--text);
      font-size: 15px;
      outline: none;
    }}
    .search-box input::placeholder {{ color: #7e96b0; }}
    .search-clear {{
      border: 0; background: transparent; color: var(--muted);
      min-inline-size: 36px; min-block-size: 36px; cursor: pointer; font-size: 16px;
    }}
    .search-results {{
      margin-top: 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .search-results[hidden] {{ display: none; }}
    .search-hit {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      min-block-size: 46px; padding: 10px 13px; border-radius: 10px;
      background: var(--surface-hi); border: 1px solid var(--border);
      color: var(--text); text-decoration: none;
    }}
    .search-hit strong {{ display: block; font-size: 14px; color: var(--brass); }}
    .search-hit span {{ display: block; font-size: 12px; color: var(--muted); }}

    /* Guided Step-by-Step Index List (Primary Entry UX) */
    .guide-label {{
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--cyan);
      margin: 18px 0 8px 2px;
    }}
    .guide-list {{
      display: flex;
      flex-direction: column;
      border-radius: 14px;
      border: 1px solid var(--border);
      background: var(--surface);
      overflow: hidden;
      margin-bottom: 26px;
    }}
    .guide-row {{
      display: flex;
      align-items: center;
      gap: 12px;
      min-block-size: 62px;
      padding: 12px 14px;
      text-decoration: none;
      color: var(--text);
      border-bottom: 1px solid var(--border-soft);
      transition: background 140ms ease;
    }}
    .guide-row:last-child {{ border-bottom: 0; }}
    .guide-row:hover {{ background: var(--surface-hi); }}
    .step-badge {{
      inline-size: 30px;
      block-size: 30px;
      border-radius: 999px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
      font-size: 13px;
      font-weight: 700;
      background: rgba(232, 212, 130, 0.16);
      border: 1px solid rgba(232, 212, 130, 0.45);
      color: var(--brass);
    }}
    .guide-copy {{ flex: 1; min-inline-size: 0; }}
    .guide-copy strong {{ display: block; font-size: 15px; color: var(--text); line-height: 1.3; }}
    .guide-copy small {{ display: block; font-size: 12.5px; color: var(--muted); line-height: 1.35; margin-top: 2px; }}
    .guide-count {{
      font-size: 11.5px;
      font-weight: 600;
      color: var(--cyan);
      background: rgba(103, 212, 234, 0.10);
      border: 1px solid rgba(103, 212, 234, 0.25);
      padding: 3px 8px;
      border-radius: 999px;
      white-space: nowrap;
      flex-shrink: 0;
    }}
    .chev {{ color: var(--muted); font-size: 18px; flex-shrink: 0; }}

    /* Below-the-Fold Performance Optimization */
    .defer-block {{
      content-visibility: auto;
      contain-intrinsic-size: auto none auto 420px;
    }}

    /* Guided Section Containers */
    .guided-section {{
      margin-top: 28px;
      padding-top: 18px;
      border-top: 1px solid var(--border-soft);
    }}
    .sec-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 10px;
    }}
    .sec-kicker {{
      inline-size: 100%;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: var(--cyan);
      text-transform: uppercase;
    }}
    .sec-head h2 {{
      margin: 0;
      font-family: Georgia, serif;
      font-size: clamp(1.15rem, 1.05rem + 0.55vw, 1.42rem);
      color: var(--brass);
      flex: 1;
      min-inline-size: 200px;
    }}
    .sec-intro {{
      background: rgba(12, 24, 42, 0.72);
      border-left: 3px solid var(--brass);
      border-radius: 0 10px 10px 0;
      padding: 10px 14px;
      margin-bottom: 12px;
      font-size: 14px;
      color: #d7e3f0;
    }}
    .sec-intro p:last-child {{ margin-bottom: 0; }}
    .mini-btn {{
      min-block-size: 36px;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border-soft);
      background: var(--surface);
      color: var(--muted);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }}
    .mini-btn:hover, .mini-btn.active {{
      border-color: var(--brass);
      color: var(--brass);
      background: rgba(232, 212, 130, 0.14);
    }}

    /* Native Accessible Accordion List (`<details>`) */
    .accordion-list {{
      display: flex;
      flex-direction: column;
      border-radius: 14px;
      border: 1px solid var(--border);
      background: var(--surface);
      overflow: hidden;
    }}
    details.list-item {{
      border-bottom: 1px solid var(--border-soft);
    }}
    details.list-item:last-child {{ border-bottom: 0; }}
    summary.item-summary {{
      list-style: none;
      display: flex;
      align-items: center;
      gap: 10px;
      min-block-size: 52px;
      padding: 12px 14px;
      cursor: pointer;
      user-select: none;
      transition: background 120ms ease;
    }}
    summary.item-summary::-webkit-details-marker {{ display: none; }}
    summary.item-summary:hover {{ background: var(--surface-hi); }}
    summary.item-summary::before {{
      content: "";
      inline-size: 10px;
      block-size: 10px;
      flex-shrink: 0;
      border-right: 2px solid var(--brass);
      border-bottom: 2px solid var(--brass);
      transform: rotate(-45deg);
      margin-inline-end: 2px;
    }}
    details.list-item[open] > summary.item-summary::before {{
      transform: rotate(45deg);
    }}
    @media (prefers-reduced-motion: no-preference) {{
      summary.item-summary::before {{ transition: transform 180ms ease; }}
      details.list-item::details-content {{
        interpolate-size: allow-keywords;
        overflow: clip;
        contain: layout;
        transition: block-size 220ms ease, content-visibility 220ms allow-discrete;
      }}
      details.list-item:not([open])::details-content {{ block-size: 0; }}
    }}
    .row-num {{
      font-family: ui-monospace, monospace;
      font-size: 11.5px;
      font-weight: 700;
      color: var(--brass);
      background: rgba(232, 212, 130, 0.12);
      border: 1px solid rgba(232, 212, 130, 0.28);
      padding: 2px 7px;
      border-radius: 6px;
      flex-shrink: 0;
    }}
    .item-title {{
      flex: 1;
      min-inline-size: 0;
      font-size: 14.5px;
      font-weight: 600;
      color: var(--text);
      line-height: 1.35;
    }}
    .item-tag {{
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
      background: rgba(232, 212, 130, 0.14);
      color: var(--brass);
      white-space: nowrap;
      flex-shrink: 0;
    }}
    .item-tag.cyan {{ background: rgba(103, 212, 234, 0.14); color: var(--cyan); }}
    .item-body {{
      padding: 2px 16px 16px 16px;
      background: rgba(6, 14, 26, 0.52);
      border-top: 1px solid rgba(154, 176, 200, 0.10);
    }}
    .ch-p, .ch-bullet {{ margin: 10px 0 0; color: #e2ecf6; font-size: 15px; }}
    .sub-head {{ margin: 14px 0 4px; color: var(--cyan); font-weight: 700; font-size: 14.5px; }}
    .meta-line {{ font-size: 12px; color: var(--muted); font-family: ui-monospace, monospace; margin-top: 8px; }}
    .meta-line.cyan {{ color: var(--cyan); margin-top: 0; }}
    .map-jump {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-block-size: 40px;
      margin-top: 10px;
      padding: 6px 13px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: rgba(232, 212, 130, 0.14);
      color: var(--brass);
      text-decoration: none;
      font-size: 13px;
      font-weight: 600;
    }}
    .map-jump:hover {{ background: rgba(232, 212, 130, 0.24); }}
    .clue-links {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
    .clue-links .map-jump {{ margin-top: 0; font-size: 12.5px; }}

    /* Filter Pills Row */
    .filter-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 10px;
    }}

    /* Tables */
    .table-wrap {{
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      margin: 12px 0;
      border-radius: 10px;
      border: 1px solid var(--border-soft);
    }}
    .lore-table {{ width: 100%; min-inline-size: 480px; border-collapse: collapse; font-size: 13.5px; }}
    .lore-table th {{ text-align: left; padding: 8px 10px; background: rgba(232, 212, 130, 0.14); color: var(--brass); border-bottom: 1px solid var(--border); }}
    .lore-table td {{ padding: 8px 10px; border-bottom: 1px solid var(--border-soft); color: #e2ecf6; vertical-align: top; }}

    /* Plates: Swipeable Horizontal Strip on Mobile, 2-col Grid on Desktop */
    .plates-strip {{
      display: flex;
      gap: 12px;
      overflow-x: auto;
      scroll-snap-type: x proximity;
      padding-bottom: 8px;
      -webkit-overflow-scrolling: touch;
    }}
    .plate-card[hidden] {{ display: none !important; }}
    .plate-card {{
      flex: 0 0 min(82vw, 310px);
      scroll-snap-align: start;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }}
    @media (min-width: 720px) {{
      .plates-strip {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        overflow-x: visible;
      }}
      .plate-card {{ flex: auto; }}
    }}
    .plate-card img {{ inline-size: 100%; aspect-ratio: 16 / 10; object-fit: cover; }}
    .plate-meta {{ padding: 12px 14px; flex: 1; display: flex; flex-direction: column; justify-content: space-between; gap: 8px; }}
    .plate-meta strong {{ display: block; color: var(--brass); font-size: 14.5px; margin-top: 2px; }}
    .plate-desc {{ margin: 5px 0 0; font-size: 13px; color: #d5e2f0; line-height: 1.5; }}

    /* Compact Ring Index Items */
    .poi-sublist {{ display: flex; flex-direction: column; gap: 8px; margin-top: 10px; }}
    .poi-row {{
      padding: 10px 12px;
      border-radius: 10px;
      background: var(--surface);
      border: 1px solid var(--border-soft);
    }}
    .poi-row-top {{ display: flex; align-items: baseline; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
    .poi-row-top strong {{ color: var(--brass); font-size: 14.5px; }}
    .poi-row-top span {{ font-size: 11.5px; color: var(--cyan); font-family: ui-monospace, monospace; }}
    .poi-row p {{ margin: 5px 0 0; font-size: 13.5px; color: #dbe7f4; }}
    .show-more-btn {{
      margin-top: 10px;
      inline-size: 100%;
      min-block-size: 44px;
      border-radius: 10px;
      border: 1px dashed var(--border);
      background: transparent;
      color: var(--brass);
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
    }}

    /* Guided Next-Step Footer Link */
    .next-step-bar {{ margin-top: 14px; }}
    .next-link {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      min-block-size: 50px;
      padding: 10px 14px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: linear-gradient(90deg, rgba(232, 212, 130, 0.12), rgba(12, 24, 42, 0.9));
      text-decoration: none;
      color: var(--text);
    }}
    .next-link span {{ font-size: 11.5px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}
    .next-link strong {{ font-size: 13.5px; color: var(--brass); text-align: right; }}

    /* Back-to-Top Floating Button */
    .back-top {{
      position: fixed;
      right: max(14px, env(safe-area-inset-right, 0px));
      bottom: max(16px, env(safe-area-inset-bottom, 0px));
      z-index: 25;
      min-block-size: 44px;
      min-inline-size: 44px;
      padding: 8px 14px;
      border-radius: 999px;
      border: 1px solid var(--brass);
      background: rgba(8, 17, 30, 0.94);
      color: var(--brass);
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
      opacity: 0;
      pointer-events: none;
      transition: opacity 180ms ease;
    }}
    .back-top.show {{ opacity: 1; pointer-events: auto; }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="pill-btn gold" href="./">← Harita</a>
    <div class="topbar-title">ON UFUK ÖTESİ · KÜLLİYAT</div>
    <button class="pill-btn" type="button" popovertarget="tocMenu" aria-label="Bölüm listesini aç">☰ Rehber</button>
  </header>

  <nav id="tocMenu" class="toc-popover" popover="auto" aria-label="Külliyat adımları">
    <div class="toc-head">
      <strong>Okuma Rehberi</strong>
      <button class="mini-btn" type="button" popovertarget="tocMenu" popovertargetaction="hide" aria-label="Menüyü kapat">✕</button>
    </div>
    <div class="toc-links">
      <a href="#baslangic"><span>0 · Başlangıç &amp; Arama</span><small>Yukarı</small></a>
      <a href="#yasalar"><span>1 · Evren Yasaları &amp; World Terror</span><small>{len(ch1["items"])} konu</small></a>
      <a href="#kronoloji"><span>2 · Yedi Çağ ve Tarih</span><small>{len(ch2["items"])} çağ</small></a>
      <a href="#gucler"><span>3 · Büyük Güçler &amp; Mühendislik</span><small>{len(ch3["items"])} konu</small></a>
      <a href="#sahsiyetler"><span>4 · 30 Gizemli Şahsiyet</span><small>{total_figs} kişi</small></a>
      <a href="#harabeler-farlands"><span>5 · Harabe Şehirler &amp; Far Lands</span><small>{len(wild_ruins) + len(ext_farlands)} kayıt</small></a>
      <a href="#paftalar"><span>6 · Yakın Paftalar &amp; Bölge Haritaları</span><small>{8 + vis_count + 4} görsel</small></a>
      <a href="#fihrist"><span>7 · Halka Halka Tüm Yerleşimler</span><small>{total_pois} yer</small></a>
    </div>
  </nav>

  <main id="baslangic" class="wrap">
    <section class="welcome">
      <h1>On Ufuk Ötesi — Külliyat Rehberi</h1>
      <p>Aşağıdaki sırayı takip ederek evreni adım adım okuyabilir, dilediğin başlığa dokunup açabilir veya arama kutusundan istediğin şehir, şahsiyet ya da yasayı anında bulabilirsin.</p>
      <div class="search-box" role="search">
        <input id="globalSearch" type="search" placeholder="Şehir, şahsiyet, World Terror, harabe ara..." aria-label="Külliyatta ara" />
        <button id="clearSearch" class="search-clear" type="button" aria-label="Aramayı temizle" hidden>✕</button>
      </div>
      <div id="searchResults" class="search-results" aria-live="polite" hidden></div>
    </section>

    <div class="guide-label">Nereden Başlamalıyım? · Adım Adım Liste</div>
    <nav class="guide-list" aria-label="Önerilen okuma sırası">
      <a class="guide-row" href="#yasalar">
        <span class="step-badge">1</span>
        <span class="guide-copy">
          <strong>Evren Yasaları &amp; Halkaların Kökeni</strong>
          <small>Yeniysen buradan başla: Gizli 1. Halka, Yaşlanmazlık, Çürüme Yasası ve World Terror</small>
        </span>
        <span class="guide-count">{len(ch1["items"])} konu</span>
        <span class="chev" aria-hidden="true">›</span>
      </a>
      <a class="guide-row" href="#kronoloji">
        <span class="step-badge">2</span>
        <span class="guide-copy">
          <strong>Yedi Çağ ve Evren Kronolojisi</strong>
          <small>Orta Dünya’nın kuruluşundan Sekizinci Çağ’ın eşiğine kadar tarih</small>
        </span>
        <span class="guide-count">{len(ch2["items"])} çağ</span>
        <span class="chev" aria-hidden="true">›</span>
      </a>
      <a class="guide-row" href="#gucler">
        <span class="step-badge">3</span>
        <span class="guide-copy">
          <strong>Büyük Güçler, Armalar ve Mühendislik</strong>
          <small>Krallıklar, loncalar ve uzay-büküm teknolojileri</small>
        </span>
        <span class="guide-count">{len(ch3["items"])} konu</span>
        <span class="chev" aria-hidden="true">›</span>
      </a>
      <a class="guide-row" href="#sahsiyetler">
        <span class="step-badge">4</span>
        <span class="guide-copy">
          <strong>30 Gizemli Şahsiyet &amp; İpuçları</strong>
          <small>15 ünlü kayıp efsane, 15 hiç duyulmamış varlık ve haritadaki izleri</small>
        </span>
        <span class="guide-count">{total_figs} kişi</span>
        <span class="chev" aria-hidden="true">›</span>
      </a>
      <a class="guide-row" href="#harabeler-farlands">
        <span class="step-badge">5</span>
        <span class="guide-copy">
          <strong>Harabe Şehirler &amp; Far Lands Kronikleri</strong>
          <small>{len(wild_ruins)} yıkılmış harabe şehir, {total_lakes} göl ve {len(ext_farlands)} Far Lands noktası</small>
        </span>
        <span class="guide-count">{len(wild_ruins) + len(ext_farlands)} kayıt</span>
        <span class="chev" aria-hidden="true">›</span>
      </a>
      <a class="guide-row" href="#paftalar">
        <span class="step-badge">6</span>
        <span class="guide-copy">
          <strong>3B Paftalar, 24 Evren Görseli &amp; Bölgeler</strong>
          <small>Şehir, orman, Alp dağı, Far Lands boşlukları ve dış ufuk görselleri</small>
        </span>
        <span class="guide-count">{8 + vis_count + 4} görsel</span>
        <span class="chev" aria-hidden="true">›</span>
      </a>
      <a class="guide-row" href="#fihrist">
        <span class="step-badge">7</span>
        <span class="guide-copy">
          <strong>Halka Halka Tüm Yerleşimler</strong>
          <small>1’den 10’a halka seç, hikâyesini oku ve tek dokunuşla haritada aç</small>
        </span>
        <span class="guide-count">{total_pois} yer</span>
        <span class="chev" aria-hidden="true">›</span>
      </a>
    </nav>

{ch1_html}

{ch2_html}

{ch3_html}

    <section id="sahsiyetler" class="guided-section defer-block" aria-labelledby="sahsiyetler-h">
      <div class="sec-head">
        <div class="sec-kicker">ADIM 4 · 15 ÜNLÜ KAYIP + 15 HİÇ DUYULMAMIŞ</div>
        <h2 id="sahsiyetler-h">30 Gizemli Şahsiyet</h2>
      </div>
      <div class="filter-row" role="group" aria-label="Şahsiyet filtresi">
        <button type="button" class="mini-btn active js-fig-filter" data-tier="all">Tümü (30)</button>
        <button type="button" class="mini-btn js-fig-filter" data-tier="famous_vanished">Ünlü Kayıplar (15)</button>
        <button type="button" class="mini-btn js-fig-filter" data-tier="unheard_enigma">Hiç Duyulmamış (15)</button>
      </div>
      <div id="figuresMount" class="accordion-list"></div>
      <div class="next-step-bar">
        <a class="next-link" href="#harabeler-farlands">
          <span>Sıradaki Adım</span>
          <strong>Adım 5: Harabe Şehirler &amp; Far Lands →</strong>
        </a>
      </div>
    </section>

    <section id="harabeler-farlands" class="guided-section defer-block" aria-labelledby="hf-h">
      <div class="sec-head">
        <div class="sec-kicker">ADIM 5 · {len(wild_ruins)} HARABE + {len(ext_farlands)} FAR LANDS</div>
        <h2 id="hf-h">Harabe Şehirler &amp; Far Lands Kronikleri</h2>
      </div>
      <div class="filter-row" role="group" aria-label="Kategori seçimi">
        <button type="button" class="mini-btn active js-hf-tab" data-panel="panel-ruins">Yıkılmış Harabeler ({len(wild_ruins)})</button>
        <button type="button" class="mini-btn js-hf-tab" data-panel="panel-farlands">Far Lands Kronikleri ({len(ext_farlands)})</button>
      </div>
      <div id="panel-ruins" class="accordion-list">
{ruin_rows}
      </div>
      <div id="panel-farlands" class="accordion-list" hidden>
{farlands_rows}
      </div>
      <div class="next-step-bar">
        <a class="next-link" href="#paftalar">
          <span>Sıradaki Adım</span>
          <strong>Adım 6: Yakın Paftalar &amp; Bölge Haritaları →</strong>
        </a>
      </div>
    </section>

    <section id="paftalar" class="guided-section defer-block" aria-labelledby="paftalar-h">
      <div class="sec-head">
        <div class="sec-kicker">ADIM 6 · GÖRSEL ARŞİV (SAĞA KAYDIR)</div>
        <h2 id="paftalar-h">Yakın Paftalar &amp; Bölge Haritaları</h2>
      </div>
      <div class="plates-strip">
{plates_strip_html}
      </div>
      <div class="guide-label" style="margin-top:20px;">24 Evren Görsel Arşivi (Krallıklar, Anıtlar, Savaşlar &amp; Anomaliler)</div>
      <div class="filter-row" role="group" aria-label="Görsel arşiv filtresi">
        <button type="button" class="mini-btn active js-vis-filter" data-cat="all">Tümü (24)</button>
        <button type="button" class="mini-btn js-vis-filter" data-cat="kingdom">Krallıklar (13)</button>
        <button type="button" class="mini-btn js-vis-filter" data-cat="monument">Dev Anıtlar (4)</button>
        <button type="button" class="mini-btn js-vis-filter" data-cat="battlefield">Savaş Meydanları (4)</button>
        <button type="button" class="mini-btn js-vis-filter" data-cat="trade_prison_arg">Gümrük &amp; Anomaliler (3)</button>
      </div>
      <div id="visualArchiveStrip" class="plates-strip">
{visual_archive_html}
      </div>
      <div class="guide-label" style="margin-top:20px;">Dört Ana Bölge Genel Paftaları</div>
      <div class="plates-strip">
{regional_strip_html}
      </div>
      <div class="next-step-bar">
        <a class="next-link" href="#fihrist">
          <span>Son Adım</span>
          <strong>Adım 7: Halka Halka {total_pois} Yerleşim Fihristi →</strong>
        </a>
      </div>
    </section>

    <section id="fihrist" class="guided-section defer-block" aria-labelledby="fihrist-h">
      <div class="sec-head">
        <div class="sec-kicker">ADIM 7 · 10 HALKA · {total_pois} COĞRAFİ NOKTA</div>
        <h2 id="fihrist-h">Halka Halka Yerleşim Fihristi</h2>
      </div>
      <div id="ringsMount" class="accordion-list"></div>
      <div class="next-step-bar">
        <a class="next-link" href="./">
          <span>Keşfe Hazır mısın?</span>
          <strong>Canlı Haritaya Dön (1 cm : 10 m) →</strong>
        </a>
      </div>
    </section>
  </main>

  <button id="backTop" class="back-top" type="button" aria-label="Sayfanın başına dön">↑ Liste</button>

  <script src="./gazetteer_data.js?v=1001"></script>
  <script>
    (() => {{
      const data = window.GAZETTEER_DATA || window.TEN_HORIZONS_GAZETTEER;
      const esc = (s) => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

      // 1. Expand / Collapse All buttons
      document.querySelectorAll(".js-toggle-all").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          const box = document.getElementById(btn.dataset.target);
          if (!box) return;
          const items = box.querySelectorAll(":scope > details.list-item");
          const openAll = btn.getAttribute("aria-expanded") !== "true";
          items.forEach((d) => {{ d.open = openAll; }});
          btn.setAttribute("aria-expanded", String(openAll));
          btn.textContent = openAll ? "Tümünü Kapat" : "Tümünü Aç";
        }});
      }});

      // 2. Close TOC popover when clicking a jump link
      const toc = document.getElementById("tocMenu");
      if (toc) {{
        toc.querySelectorAll("a").forEach((a) => {{
          a.addEventListener("click", () => {{ try {{ toc.hidePopover(); }} catch (_) {{}} }});
        }});
      }}

      // 3. Harabe / Far Lands switcher
      document.querySelectorAll(".js-hf-tab").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          document.querySelectorAll(".js-hf-tab").forEach((b) => b.classList.toggle("active", b === btn));
          document.getElementById("panel-ruins").hidden = btn.dataset.panel !== "panel-ruins";
          document.getElementById("panel-farlands").hidden = btn.dataset.panel !== "panel-farlands";
        }});
      }});

      // 3b. 24-plate visual archive category filter
      document.querySelectorAll(".js-vis-filter").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          document.querySelectorAll(".js-vis-filter").forEach((b) => b.classList.toggle("active", b === btn));
          const cat = btn.dataset.cat;
          document.querySelectorAll("#visualArchiveStrip .js-vis-card").forEach((card) => {{
            card.hidden = cat !== "all" && card.dataset.category !== cat;
          }});
        }});
      }});

      // 4. Populate 30 Mysterious Figures as Clean Expandable List Rows
      const fMount = document.getElementById("figuresMount");
      function renderFigures(tier) {{
        if (!data || !fMount) return;
        const figs = (data.mysterious_figures || []).filter((f) => tier === "all" || f.status_type === tier);
        fMount.innerHTML = figs.map((f, i) => {{
          const isFam = f.status_type === "famous_vanished";
          const clues = (f.rumor_clues || []).map((cl, idx) =>
            `<a class="map-jump" href="./#char=${{encodeURIComponent(f.id)}}&poi=${{encodeURIComponent(cl.poi_id)}}&z=920">İpucu ${{idx + 1}}: ${{esc(cl.building_name_tr)}} →</a>`
          ).join("");
          return `<details class="list-item">
            <summary class="item-summary">
              <span class="row-num">${{String(i + 1).padStart(2, "0")}}</span>
              <span class="item-title">${{esc(f.name_tr)}} <small style="color:var(--muted);font-weight:400;">— ${{esc(f.epithet_tr)}}</small></span>
              <span class="item-tag ${{isFam ? "" : "cyan"}}">${{isFam ? "Ünlü Kayıp" : "Bilinmeyen"}}</span>
            </summary>
            <div class="item-body">
              <div class="meta-line cyan">Son İz: ${{esc(f.known_region_tr)}} · Dönem: ${{esc(f.era_tr || "Bilinmiyor")}}</div>
              <p class="ch-p">${{esc(f.legend_tr)}}</p>
              <div class="clue-links">${{clues}}</div>
            </div>
          </details>`;
        }}).join("");
      }}
      renderFigures("all");
      document.querySelectorAll(".js-fig-filter").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          document.querySelectorAll(".js-fig-filter").forEach((b) => b.classList.toggle("active", b === btn));
          renderFigures(btn.dataset.tier);
        }});
      }});

      // 5. Populate 10 Rings Gazetteer as Lazy-Rendered Expandable Ring Rows (Fast on Mobile!)
      const rMount = document.getElementById("ringsMount");
      if (data && rMount) {{
        const PAGE_SZ = 20;
        for (const rm of data.rings) {{
          const allEntries = data.entries.filter((e) => e.ring === rm.ring);
          const core = allEntries.filter((e) => !e.is_secondary_city && !e.is_earth_city);
          const extra = allEntries.filter((e) => e.is_secondary_city || e.is_earth_city);
          const ordered = core.concat(extra);
          const det = document.createElement("details");
          det.className = "list-item";
          det.innerHTML = `
            <summary class="item-summary">
              <span class="row-num">H${{rm.ring}}</span>
              <span class="item-title">${{esc(rm.name_tr)}}</span>
              <span class="item-tag cyan">${{ordered.length}} yer</span>
            </summary>
            <div class="item-body">
              <div class="meta-line">R = ${{rm.r_in.toFixed(3)}} → ${{rm.r_out.toFixed(3)}} · ${{esc(rm.scale_km_range || "")}}</div>
              <p class="ch-p">${{esc(rm.summary_tr || rm.essay_tr || "")}}</p>
              <div class="poi-sublist"></div>
              <button type="button" class="show-more-btn" hidden>Daha Fazla Göster</button>
            </div>`;
          rMount.appendChild(det);

          let rendered = 0;
          const listBox = det.querySelector(".poi-sublist");
          const moreBtn = det.querySelector(".show-more-btn");
          const appendBatch = () => {{
            const endIdx = Math.min(ordered.length, rendered + PAGE_SZ);
            let htmlChunk = "";
            for (let k = rendered; k < endIdx; k++) {{
              const e = ordered[k];
              const zT = e.urban_class === "collapsed_ruin" ? "&z=220" : (e.urban_class ? "&z=320" : "");
              htmlChunk += `<div class="poi-row">
                <div class="poi-row-top">
                  <strong>${{esc(e.name_tr)}}</strong>
                  <span>${{esc(e.biome || e.label_en)}}</span>
                </div>
                <p>${{esc(e.story_tr)}}</p>
                <a class="map-jump" href="./#poi=${{encodeURIComponent(e.id)}}${{zT}}">Haritada Aç →</a>
              </div>`;
            }}
            listBox.insertAdjacentHTML("beforeend", htmlChunk);
            rendered = endIdx;
            const rem = ordered.length - rendered;
            moreBtn.hidden = rem <= 0;
            if (rem > 0) moreBtn.textContent = `Daha Fazla Göster (+${{rem}} yerleşim)`;
          }};
          moreBtn.addEventListener("click", appendBatch);
          det.addEventListener("toggle", () => {{
            if (det.open && rendered === 0) appendBatch();
          }});
        }}
      }}

      // 6. Instant Global Search Across Chapters, Figures, and 635 Places
      const searchIn = document.getElementById("globalSearch");
      const clearBtn = document.getElementById("clearSearch");
      const resBox = document.getElementById("searchResults");
      const chapterItems = Array.from(document.querySelectorAll("#yasalar details, #kronoloji details, #gucler details"));

      function runSearch() {{
        const q = (searchIn.value || "").trim().toLocaleLowerCase("tr");
        clearBtn.hidden = !q;
        if (q.length < 2) {{
          resBox.hidden = true;
          resBox.innerHTML = "";
          return;
        }}
        const hits = [];
        for (const d of chapterItems) {{
          const hay = d.dataset.search || "";
          if (hay.includes(q)) {{
            const title = d.querySelector(".item-title")?.textContent || "";
            const sec = d.closest("section")?.id || "yasalar";
            hits.push({{ title, sub: "Külliyat Bölümü — dokun ve aç", action: () => {{ d.open = true; d.scrollIntoView({{ behavior: "smooth", block: "start" }}); }}, href: "#" + sec }});
          }}
        }}
        if (data) {{
          for (const f of (data.mysterious_figures || [])) {{
            const hay = (f.name_tr + " " + f.epithet_tr + " " + f.legend_tr).toLocaleLowerCase("tr");
            if (hay.includes(q)) {{
              const firstPoi = f.rumor_clues?.[0]?.poi_id;
              hits.push({{
                title: f.name_tr + " — " + f.epithet_tr,
                sub: "Gizemli Şahsiyet · " + f.known_region_tr,
                href: firstPoi ? `./#char=${{encodeURIComponent(f.id)}}&poi=${{encodeURIComponent(firstPoi)}}&z=920` : "#sahsiyetler",
              }});
            }}
          }}
          for (const e of (data.entries || [])) {{
            const hay = (e.name_tr + " " + e.label_en + " " + (e.biome || "") + " " + (e.story_tr || "")).toLocaleLowerCase("tr");
            if (hay.includes(q)) {{
              const zT = e.urban_class === "collapsed_ruin" ? "&z=220" : (e.urban_class ? "&z=320" : "");
              hits.push({{
                title: e.name_tr,
                sub: `Halka ${{e.ring}} · ${{e.biome || e.label_en}} · Haritada aç`,
                href: `./#poi=${{encodeURIComponent(e.id)}}${{zT}}`,
              }});
            }}
            if (hits.length >= 24) break;
          }}
        }}
        resBox.hidden = false;
        if (!hits.length) {{
          resBox.innerHTML = `<div class="poi-row"><span style="color:var(--muted);">“${{esc(searchIn.value)}}” için sonuç bulunamadı.</span></div>`;
          return;
        }}
        resBox.innerHTML = "";
        const maxHits = Math.min(hits.length, 14);
        for (let hi = 0; hi < maxHits; hi++) {{
          const h = hits[hi];
          const a = document.createElement("a");
          a.className = "search-hit";
          a.href = h.href;
          a.innerHTML = `<div><strong>${{esc(h.title)}}</strong><span>${{esc(h.sub)}}</span></div><span class="chev">›</span>`;
          if (h.action) {{
            a.addEventListener("click", (ev) => {{ ev.preventDefault(); h.action(); }});
          }}
          resBox.appendChild(a);
        }}
      }}
      searchIn.addEventListener("input", runSearch);
      clearBtn.addEventListener("click", () => {{ searchIn.value = ""; runSearch(); searchIn.focus(); }});

      // 7. Auto-hide Topbar fallback + Back-to-Top button
      const bar = document.querySelector(".topbar");
      const backTop = document.getElementById("backTop");
      const useFallbackBar = !CSS.supports("container-type", "scroll-state");
      let lastY = window.scrollY;
      window.addEventListener("scroll", () => {{
        const maxY = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
        const y = Math.max(0, Math.min(window.scrollY, maxY));
        if (backTop) backTop.classList.toggle("show", y > 420);
        if (useFallbackBar && bar && y !== lastY) {{
          bar.classList.toggle("is-hidden", y > lastY && y > bar.offsetHeight + 16);
        }}
        lastY = y;
      }}, {{ passive: true }});
      if (backTop) backTop.addEventListener("click", () => window.scrollTo({{ top: 0, behavior: "smooth" }}));
    }})();
  </script>
</body>
</html>
"""
    (WS_DIR / "kulliyat.html").write_text(kulliyat_html, encoding="utf-8")
    print(f"Wrote mobile-first guided kulliyat.html ({len(kulliyat_html)/1024:.1f} KB)")

    md_extra = ["\n\n---\n\n## Bölüm V — 30 Gizemli Şahsiyet: Kayıp Efsaneler ve Hiç Duyulmamış İsimler\n"]
    for f in gaz.get("mysterious_figures", []):
        tier_tr = "Ünlü Kayıp" if f["status_type"] == "famous_vanished" else "Hiç Duyulmamış Gizem"
        md_extra.append(f"### {f['name_tr']} — *{f['epithet_tr']}* (`{tier_tr}`)\n")
        md_extra.append(f"{f['legend_tr']}\n\n**Son Bilinen İz:** {f['known_region_tr']}\n")
        for cl in f.get("rumor_clues", []):
            md_extra.append(f"- **İpucu (`{cl['poi_id']}` · {cl['district_name_tr']} — {cl['building_name_tr']}):** {cl['clue_tr']}")
        md_extra.append("")

    wb_base = wb_md.split("\n---\n\n## Bölüm VI")[0].strip()
    md_v7_sections = [
        "\n---\n\n## Bölüm VI — Uzatılmış Keskin Far Lands Kronikleri (36 Yeni Derin Lor Noktası)\n",
        *[f"- **{e['name_tr']}** (`{e['id']}`, Halka {e['ring']}, R={e['r_norm']:.3f}, θ={e['theta_deg']:.1f}°): {e['story_tr']}" for e in ext_farlands],
        f"\n---\n\n## Bölüm VII — Vahşi Orta Dünya: Kadim Ormanlar, {total_lakes} İç Göl ve {len(wild_ruins)} Yıkılmış Harabe Şehir\n",
        *[f"- **{e['name_tr']}** (`{e['id']}`, Halka {e['ring']}, R={e['r_norm']:.3f}, θ={e['theta_deg']:.1f}°): {e['story_tr']}" for e in wild_ruins],
    ]
    (SWARM_DIR / "08_yan_evren_kronikleri_ve_mikro_hikayeler.md").write_text(
        wb_base + "\n" + "\n".join(md_v7_sections) + "\n", encoding="utf-8"
    )
    full_md = wb_base + "\n" + "\n".join(md_extra) + "\n" + "\n".join(md_v7_sections) + "\n"
    (ART_DIR / "on_ufuk_otesi_yan_evren_kulliyati.md").write_text(full_md, encoding="utf-8")
    print(f"Wrote on_ufuk_otesi_yan_evren_kulliyati.md ({len(full_md)/1024:.1f} KB) & synced 08 MD")

    idx_txt = (WS_DIR / "index.html").read_text(encoding="utf-8")
    css_txt = (WS_DIR / "styles.css").read_text(encoding="utf-8")
    gaz_js = (WS_DIR / "gazetteer_data.js").read_text(encoding="utf-8")
    am_js = (WS_DIR / "atlas_manifest.js").read_text(encoding="utf-8") if (WS_DIR / "atlas_manifest.js").exists() else "window.ATLAS_TILES = {};\n"
    eng_js = (WS_DIR / "city_micro_engine.js").read_text(encoding="utf-8")
    app_js = (WS_DIR / "app.js").read_text(encoding="utf-8")
    s_html = idx_txt.replace('<link rel="stylesheet" href="./styles.css?v=1001" />', f"<style>{css_txt}</style>")
    s_html = s_html.replace('<script src="./gazetteer_data.js?v=1001"></script>', f"<script>{gaz_js}</script>")
    s_html = s_html.replace('<script src="./atlas_manifest.js?v=1001"></script>', f"<script>{am_js}</script>")
    s_html = s_html.replace('<script src="./city_micro_engine.js?v=1001"></script>', f"<script>{eng_js}</script>")
    s_html = s_html.replace('<script src="./app.js?v=1001"></script>', f"<script>{app_js}</script>")
    s_html = s_html.replace("./public/", "https://hyrulle.com.tr/map/public/")
    (ART_DIR / "ten_horizons_interactive_atlas.html").write_text(s_html, encoding="utf-8")
    print(f"Synced ten_horizons_interactive_atlas.html ({len(s_html)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
