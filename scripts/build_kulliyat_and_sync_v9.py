#!/usr/bin/env python3
"""
build_kulliyat_and_sync_v7.py
=============================
Builds the brand-free v7 Turkish Worldbook web page (`kulliyat.html`) referencing all 8 new
v7 Architectural & Crisp-Farlands showcase plates (`plate_v7_01..08_*.webp?v=901`),
48 Wild Middle-earth Collapsed Ruin Cities, 36 Extended Farlands Chronicles, and 30 Mysterious Figures,
and syncs `gazetteer_data.js`, `on_ufuk_otesi_yan_evren_kulliyati.md`, and `ten_horizons_interactive_atlas.html`.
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
    ("plate_v9_01_aurelia_10m.webp", "Aurelia — Taç-Ocak İmparatorluk Başkenti (1 cm : 10 m)", "2. Halka · Aurelia", "r2_aurelia", 3600,
     "Haç planlı baş-katedral, çift kuleli sur kapıları, amfitiyatro, L/U/T avlulu konaklar ve kiremitli çatılarıyla 1 cm : 10 m ölçeğinde başkent dokusu."),
    ("plate_v9_02_wild_forest_road_ruin.webp", "Vahşi Orta Dünya — Harabe Şehir, Kadim Orman ve İç Göl", "2. Halka · Yıkık Gölhisar", "ruin_r2_eldermere", 2200,
     "Gedikli taş surlar, odaları seçilen çatısız harabe konaklar, moloz yığınları, avluların içine büyümüş kadim çam-meşe ormanları ve doğal iç göl kıyısı."),
    ("plate_v9_03_mountain_depths_10m.webp", "Tektonik Sıradağ Derinlikleri — Vadiler, Kaya Katmanları ve Buzul Yarıkları", "2. Halka · Sıradağ Kuşağı", "r2_karstheim", 1800,
     "Yönlü gölge dökümlü sarp dağ vadileri, oyulmuş buzul çanakları, tabakalı granit kaya katmanları ve tektonik fay kırıkları."),
    ("plate_v9_04_farlands_caverns_10m.webp", "Far Lands Boşlukları — Çok Katlı Petek Kuyuları ve Taş Köprüler", "4. Halka · Kuzey Far Lands", "fl4_northern_breach", 1800,
     "Keskin 90° petek duvarları, kademeli iç kaya basamakları, karanlık uçurum boşlukları ve boşlukları aşan dar taş geçitler."),
    ("plate_v9_05_farfarlands_sine_voids.webp", "Far Far Lands — Basamaklı Sinüs Kanyonları ve Spagetti Yarıkları", "5. Halka · Şerit Denizi", "fl5_sine_monastery", 1400,
     "Basamaklı sinüs sırtları arasındaki karanlık geçitler, keskin spagetti kaya şeritleri ve batık kiklop sütunları."),
    ("plate_v9_06_ouroboria_acropolis.webp", "Ouroboria — İlk Mimarların Yüzen Altın Akropolü", "8. Halka · Ouroboria", "r8_imperial_acropolis", 2200,
     "Dış Hiçlik üzerinde asılı mermer-altın başkent, çok direkli liman kalyonları ve rıhtım iskeleleri."),
    ("plate_v9_07_outer_void_skeletons.webp", "Büyük Dış Hiçlik — 14 Dev Yaratık İskeleti", "9. Halka · Büyük Dış Hiçlik", "r9_first_leviathan", 68,
     "Karanlık dış okyanus boyunca yarı-batık uzanan devasa omurga ve kaburga kafesleri."),
    ("plate_v9_08_crimson_maw_spirals.webp", "Bozuk Ufuk — Dişli Kızıl Yarık ve Rünlü Sarmallar", "10. Halka · Bozuk Ufuk", "r10_maw_crimson_abyss", 68,
     "Bozuk Ufuk sınırındaki dişli kızıl uçurum ve hiperbolik rün köprüleri."),
]


def inline_md(text: str) -> str:
    esc = html.escape(text)
    esc = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*(.+?)\*", r"<em>\1</em>", esc)
    esc = re.sub(r"`(.+?)`", r"<code>\1</code>", esc)
    return esc


def md_to_html_blocks(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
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
                    '<div class="table-wrap thin-scroll"><table class="lore-table"><thead><tr>'
                    + "".join(f"<th>{inline_md(c)}</th>" for c in rows[0])
                    + "</tr></thead><tbody>"
                    + "".join("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
                    + "</tbody></table></div>"
                )
            continue
        if s == "---":
            out.append('<hr class="lore-hr" />')
        elif s.startswith("### "):
            out.append(f'<h3 class="ch-h3">{html.escape(s[4:])}</h3>')
        elif s.startswith("## "):
            out.append(f'<h2 class="ch-h2">{html.escape(s[3:])}</h2>')
        elif s.startswith("# "):
            pass
        elif s.startswith(("- ", "* ")):
            out.append(f'<p class="ch-bullet">• {inline_md(s[2:])}</p>')
        else:
            out.append(f'<p class="ch-p">{inline_md(s)}</p>')
        i += 1
    return "\n".join(out)


def main() -> None:
    gaz_path = SWARM_DIR / "07_parallel_universe_gazetteer_and_coords.json"
    gaz = json.loads(gaz_path.read_text(encoding="utf-8"))

    gaz.pop("vision_plates", None)
    for e in gaz.get("entries", []):
        e.pop("vision_img", None)

    out_json_txt = json.dumps(gaz, ensure_ascii=False, separators=(",", ":"))
    gaz_path.write_text(json.dumps(gaz, indent=2, ensure_ascii=False), encoding="utf-8")
    (WS_DIR / "public" / "gazetteer.json").write_text(out_json_txt, encoding="utf-8")
    (WS_DIR / "gazetteer_data.js").write_text(f"window.GAZETTEER_DATA = {out_json_txt};\n", encoding="utf-8")
    print(f"Synced gazetteer_data.js ({len(out_json_txt)/1024:.1f} KB)")

    wb_md = (SWARM_DIR / "08_yan_evren_kronikleri_ve_mikro_hikayeler.md").read_text(encoding="utf-8")
    idx_ch4 = wb_md.find("## Bölüm IV")
    prose_part = wb_md[:idx_ch4].strip() if idx_ch4 > 0 else wb_md
    idx_ch1 = prose_part.find("## Bölüm I")
    if idx_ch1 > 0:
        prose_part = prose_part[idx_ch1:]
    prose_html = md_to_html_blocks(prose_part)

    total_pois = len(gaz["entries"])
    total_figs = len(gaz.get("mysterious_figures", []))
    total_routes = len(gaz.get("world_routes", []))
    total_lakes = len(gaz.get("v6_lakes", []))
    wild_ruins = [e for e in gaz["entries"] if e.get("urban_class") == "collapsed_ruin" and e.get("ring") in (2, 3)]
    ext_farlands = [e for e in gaz["entries"] if e.get("is_v6_farlands_lore")]

    showcase_cards_html = "\n".join(
        f'''        <article class="plate-card">
          <a href="./public/{img}?v=901" target="_blank" rel="noopener"><img src="./public/{img}?v=901" alt="{html.escape(title)}" loading="lazy" /></a>
          <div class="plate-meta">
            <div>
              <strong>{html.escape(title)}</strong>
              <div class="poi-sub" style="color:var(--cyan);">{html.escape(sub)}</div>
              <p class="poi-story" style="font-size:12.5px;">{html.escape(desc)}</p>
            </div>
            <a class="btn" href="./#poi={poi_id}&z={z_jump}">Haritada Keşfet →</a>
          </div>
        </article>'''
        for img, title, sub, poi_id, z_jump, desc in SHOWCASE_PLATES
    )

    farlands_lore_cards = "\n".join(
        f'''        <article class="poi-card">
          <div>
            <div class="poi-sub">Halka {e["ring"]} · {html.escape(e["label_en"])} · (R={e["r_norm"]:.3f}, θ={e["theta_deg"]:.1f}°)</div>
            <h4>{html.escape(e["name_tr"])}</h4>
            <div class="poi-sub" style="color:var(--cyan);">{html.escape(e.get("biome", ""))}</div>
            <p class="poi-story">{html.escape(e.get("story_tr", ""))}</p>
          </div>
          <div><a class="btn" href="./#poi={html.escape(e["id"])}&z=48">Uzatılmış Far Lands'te Gör →</a></div>
        </article>'''
        for e in ext_farlands
    )

    ruin_cards = "\n".join(
        f'''        <article class="poi-card">
          <div>
            <div class="poi-sub">Halka {e["ring"]} · YIKILMIŞ HARABE ŞEHİR · (R={e["r_norm"]:.3f}, θ={e["theta_deg"]:.1f}°)</div>
            <h4>{html.escape(e["name_tr"])}</h4>
            <div class="poi-sub" style="color:var(--cyan);">{html.escape(e.get("biome", ""))}</div>
            <p class="poi-story">{html.escape(e.get("story_tr", ""))}</p>
          </div>
          <div><a class="btn" href="./#poi={html.escape(e["id"])}&z=220">Harabe Şehre Yakınlaş →</a></div>
        </article>'''
        for e in wild_ruins
    )

    kulliyat_html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <meta name="theme-color" content="#07111f" />
  <title>On Ufuk Ötesi — Külliyat, Harita Paftaları, Vahşi Orta Dünya Harabeleri ve {total_pois} Yerleşim</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='32' cy='32' r='30' fill='%2307152b' stroke='%23e8d97c' stroke-width='3'/%3E%3Ccircle cx='32' cy='32' r='9' fill='%231b5e9e' stroke='%23e8d97c' stroke-width='1.6'/%3E%3C/svg%3E" />
  <style>
    :root {{
      --bg: #060e1a;
      --card: rgba(14, 27, 46, 0.88);
      --card-hi: rgba(22, 41, 68, 0.96);
      --brass: #e8d482;
      --amber: #e2a45c;
      --border: rgba(232, 212, 130, 0.24);
      --text: #eef3f8;
      --muted: #9ab0c8;
      --cyan: #67d4ea;
      --target: 36px;
    }}
    @media (pointer: coarse) {{ :root {{ --target: 44px; }} }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html {{ container-type: scroll-state; scroll-padding-top: 72px; }}
    .thin-scroll {{ scrollbar-width: thin; scrollbar-color: rgba(200, 174, 72, 0.38) transparent; }}
    body {{
      margin: 0; background: var(--bg); color: var(--text);
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      line-height: 1.72; font-size: clamp(14.5px, 14px + 0.2vw, 16px);
      overflow-wrap: break-word;
      -webkit-font-smoothing: antialiased;
    }}
    :focus-visible {{ outline: 2px solid var(--brass); outline-offset: 2px; }}
    .topbar {{
      position: sticky; top: 0; z-index: 40;
      display: flex; align-items: center; gap: 10px;
      padding: max(8px, env(safe-area-inset-top, 0px)) max(14px, env(safe-area-inset-right, 0px)) 8px max(14px, env(safe-area-inset-left, 0px));
      background: rgba(8, 17, 30, 0.90); border-bottom: 1px solid var(--border);
      backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
      transition: transform 200ms ease;
    }}
    @container scroll-state((scrolled: bottom) and (scrollable: top)) {{
      .topbar {{ transform: translateY(-100%); }}
    }}
    .topbar.is-hidden:not(:focus-within) {{ transform: translateY(-100%); }}
    .topbar:focus-within {{ transform: none; }}
    .topbar-crest {{
      display: inline-flex; align-items: center; gap: 8px; flex-shrink: 0;
    }}
    .topbar h1 {{
      margin: 0; font-size: 13.5px; color: var(--brass); font-family: Georgia, serif;
      letter-spacing: 0.07em; white-space: nowrap;
    }}
    .nav-btns {{
      display: flex; flex-wrap: nowrap; align-items: center; gap: 6px;
      overflow-x: auto; scrollbar-width: none; -webkit-overflow-scrolling: touch;
      min-width: 0; flex: 1; justify-content: flex-end;
    }}
    .nav-btns::-webkit-scrollbar {{ display: none; }}
    .btn {{
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      min-height: var(--target); padding: 6px 12px; flex-shrink: 0; white-space: nowrap;
      border-radius: 999px; border: 1px solid var(--border); background: var(--card);
      color: var(--text); text-decoration: none; font-size: 12.5px; font-weight: 600; cursor: pointer;
      transition: background 140ms ease, border-color 140ms ease, color 140ms ease;
    }}
    .btn:hover {{ background: var(--card-hi); border-color: var(--brass); color: var(--brass); }}
    .btn-gold {{ background: rgba(200, 174, 72, 0.22); border-color: var(--brass); color: var(--brass); }}
    .wrap {{
      max-width: 1240px; margin: 0 auto;
      padding: 20px max(14px, env(safe-area-inset-right, 0px)) calc(56px + env(safe-area-inset-bottom, 0px)) max(14px, env(safe-area-inset-left, 0px));
    }}
    .hero-card {{
      background: linear-gradient(160deg, rgba(16, 33, 58, 0.94), rgba(9, 20, 37, 0.94));
      border: 1px solid var(--border); border-radius: 16px;
      padding: clamp(16px, 3vw, 26px); margin-bottom: 24px;
    }}
    .hero-card h2 {{
      margin: 0 0 8px; color: var(--brass); font-family: Georgia, serif;
      font-size: clamp(1.25rem, 1.05rem + 1vw, 1.75rem); text-wrap: balance;
    }}
    .hero-card p {{ text-wrap: pretty; }}
    .metrics-strip {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
    .metric-pill {{
      padding: 6px 12px; border-radius: 999px; background: rgba(6, 14, 26, 0.78);
      border: 1px solid rgba(103, 212, 234, 0.28); font-size: 12px; color: var(--cyan);
    }}
    .plates-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 275px), 1fr));
      gap: 14px; margin: 16px 0 30px;
    }}
    .plate-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px; overflow: hidden;
      display: flex; flex-direction: column;
    }}
    .plate-card img {{ width: 100%; aspect-ratio: 16/10; object-fit: cover; display: block; }}
    .plate-meta {{ padding: 13px 14px; font-size: 13px; flex: 1; display: flex; flex-direction: column; justify-content: space-between; gap: 10px; }}
    .plate-meta strong {{ display: block; color: var(--brass); margin-bottom: 3px; text-wrap: balance; }}
    .chapter-box {{
      background: var(--card); border: 1px solid var(--border); border-radius: 16px;
      padding: clamp(16px, 3vw, 28px); margin-bottom: 28px;
    }}
    .ch-h2 {{
      color: var(--brass); font-family: Georgia, serif;
      font-size: clamp(1.15rem, 1rem + 0.75vw, 1.45rem);
      margin: 26px 0 12px; border-bottom: 1px solid var(--border); padding-bottom: 8px;
      text-wrap: balance; scroll-margin-top: 72px;
    }}
    .ch-h2:first-child {{ margin-top: 0; }}
    .ch-h3 {{ color: var(--cyan); font-size: 16px; margin: 20px 0 8px; text-wrap: balance; }}
    .ch-p, .ch-bullet {{ margin: 0 0 13px; color: #e3ecf6; text-wrap: pretty; }}
    .lore-hr {{ border: 0; border-top: 1px solid var(--border); margin: 26px 0; }}
    .table-wrap {{ overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 14px 0 18px; border-radius: 10px; }}
    .lore-table {{ width: 100%; min-width: 540px; border-collapse: collapse; font-size: 13.5px; }}
    .lore-table th {{ text-align: left; padding: 9px 11px; background: rgba(200,174,72,0.16); color: var(--brass); border: 1px solid var(--border); }}
    .lore-table td {{ padding: 8px 11px; border: 1px solid rgba(154,176,200,0.18); color: #e3ecf6; vertical-align: top; }}
    .lore-table tbody tr:nth-child(even) {{ background: rgba(6,14,26,0.45); }}
    code {{ background: rgba(6, 13, 24, 0.8); padding: 2px 6px; border-radius: 5px; color: var(--cyan); font-size: 0.92em; overflow-wrap: anywhere; }}
    .ring-section {{ margin-top: 30px; }}
    .ring-ribbon {{
      background: linear-gradient(90deg, rgba(200,174,72,0.16), rgba(14,27,46,0.92));
      border: 1px solid var(--border); border-radius: 14px; padding: clamp(14px, 2.5vw, 20px); margin-bottom: 14px;
    }}
    .ring-ribbon h3 {{ margin: 0 0 6px; color: var(--brass); font-size: clamp(1rem, 0.95rem + 0.4vw, 1.2rem); }}
    .poi-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr)); gap: 12px; }}
    .poi-card {{
      background: var(--card); border: 1px solid rgba(154,176,200,0.18); border-radius: 13px;
      padding: 14px 16px; display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
    }}
    .poi-card.famous-card {{ border-color: rgba(232, 212, 130, 0.44); }}
    .poi-card.enigma-card {{ border-color: rgba(103, 212, 234, 0.36); }}
    .poi-card h4 {{ margin: 4px 0 2px; font-size: 15px; color: var(--brass); text-wrap: balance; }}
    .poi-sub {{ font-size: 11.5px; color: var(--muted); font-family: ui-monospace, monospace; }}
    .poi-story {{ font-size: 13.5px; color: #e5eef8; margin: 6px 0 0; text-wrap: pretty; }}
    .clue-row {{ margin-top: 7px; display: flex; flex-direction: column; gap: 6px; }}
    section[id] {{ scroll-margin-top: 68px; }}
    @media (max-width: 720px) {{
      .topbar h1 {{ display: none; }}
      .nav-btns {{ justify-content: flex-start; }}
    }}
  </style>
</head>
<body class="thin-scroll">
  <header class="topbar">
    <div class="topbar-crest">
      <a class="btn btn-gold" href="./">← Harita</a>
      <h1>ON UFUK ÖTESİ · KÜLLİYAT</h1>
    </div>
    <nav class="nav-btns" aria-label="Külliyat bölümleri">
      <a class="btn" href="#yakin-paftalar">Paftalar</a>
      <a class="btn" href="#vahsi-harabeler">{len(wild_ruins)} Harabe</a>
      <a class="btn" href="#farlands-lor">Far Lands</a>
      <a class="btn" href="#sahsiyetler">30 Gizem</a>
      <a class="btn" href="#paftalar">Bölgeler</a>
      <a class="btn" href="#tarih">Kozmoloji</a>
      <a class="btn" href="#fihrist">{total_pois} Yerleşim</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero-card">
      <h2>On Eşmerkezli Halka — Kadim Dünya Atlası ve Külliyat</h2>
      <p style="margin:0;color:var(--muted);">Merkezdeki Günümüz Dünyası'ndan Buzul Duvarı'na; tektonik sıradağlar, kadim ormanlar, {total_lakes} doğal iç göl ve {len(wild_ruins)} yıkılmış harabe şehirle dolu Vahşi Orta Dünya'dan keskin kırılmalı uzatılmış Far Lands kuşaklarına (+{len(ext_farlands)} yeni kronik), Ouroboria Altın Akropolü'nden Büyük Dış Hiçlik'teki 14 dev yaratık iskeletine, {total_routes} kervan-geçit hattına ve Bozuk Ufuk'a uzanan 1 cm : 10 metre ölçekli eksiksiz dünya kroniği.</p>
      <div class="metrics-strip">
        <span class="metric-pill">On Eşmerkezli Halka · 1 cm : 10 m Yüzey Ölçeği</span>
        <span class="metric-pill">{len(wild_ruins)} Yıkılmış Harabe Şehir &amp; {total_lakes} Doğal İç Göl</span>
        <span class="metric-pill">Uzatılmış Keskin Far Lands · {len(ext_farlands)} Derin Kronik</span>
        <span class="metric-pill">{total_pois} İsimli Diyar &amp; {total_figs} Gizemli Şahsiyet</span>
      </div>
    </section>

    <section id="yakin-paftalar">
      <h2 class="ch-h2">Seçkin Bölge ve Mimari Şehir Yakın Paftaları</h2>
      <div class="plates-grid">
{showcase_cards_html}
      </div>
    </section>

    <section id="vahsi-harabeler">
      <h2 class="ch-h2">Vahşi Orta Dünya — Kadim Ormanlar, {total_lakes} İç Göl ve {len(wild_ruins)} Yıkılmış Harabe Şehir</h2>
      <p class="ch-p">Buzul Duvarı ile Yükseltilmiş Kuşak arasında uzanan Orta Dünya artık yalnızca yaşayan başkentlerden ibaret değildir: tektonik dağ silsilelerinin, kadim karaçam ve meşe ormanlarının, {total_lakes} doğal iç gölün koynunda gedikli taş surları, devrilmiş kuleleri ve avlularında ağaçlar yeşermiş {len(wild_ruins)} terk edilmiş harabe şehir kalıcı olarak haritaya işlenmiştir.</p>
      <div class="poi-grid">
{ruin_cards}
      </div>
    </section>

    <section id="farlands-lor">
      <h2 class="ch-h2">Uzatılmış Keskin Far Lands Kuşağı — {len(ext_farlands)} Derin Lor Kronik Noktası</h2>
      <p class="ch-p">Klasik Far Lands (4. Halka), Far Far Lands (5. Halka) ve Farther Lands (6. Halka) genişletilmiş ve keskin 90° kırılmalı petek duvarları, basamaklı kanyon sırtları ve cetvel yarımadalarıyla baştan işlenmiştir. Bu devasa kırılma kuşağında yankı manastırları, bükülmüş sarnıç kuleleri, sinüs dalgası geçitleri ve kayıp keşif kampları yer alır.</p>
      <div class="poi-grid">
{farlands_lore_cards}
      </div>
    </section>

    <section id="sahsiyetler">
      <h2 class="ch-h2">30 Gizemli Şahsiyet — Kayıp Efsaneler ve Hiç Duyulmamış İsimler</h2>
      <div id="figuresMount" class="poi-grid"></div>
    </section>

    <section id="paftalar">
      <h2 class="ch-h2">Dört Ana Bölge Genel Paftaları</h2>
      <div class="plates-grid">
        <article class="plate-card">
          <a href="./public/plate_01_8k.webp?v=901" target="_blank" rel="noopener"><img src="./public/plate_01_8k.webp?v=901" alt="Pafta I: 1. ve 2. Halkalar" loading="lazy" /></a>
          <div class="plate-meta"><div><strong>Pafta I — 1. ve 2. Halkalar</strong>Günümüz Dünyası, Dört Buzul Kapısı, Tektonik Sıradağlar, Vahşi Orta Dünya Ormanları, 52 İç Göl ve 48 Yıkılmış Harabe Şehir.</div></div>
        </article>
        <article class="plate-card">
          <a href="./public/plate_02_8k.webp?v=901" target="_blank" rel="noopener"><img src="./public/plate_02_8k.webp?v=901" alt="Pafta II: 3-6. Halkalar" loading="lazy" /></a>
          <div class="plate-meta"><div><strong>Pafta II — 3–6. Halkalar</strong>Amplified Kızıl Pençe Kayalıkları ve Uzatılmış Keskin Far Lands — Petek Duvarları, Basamaklı Sırtlar, Spagetti Kıyıları ve Batık Sütunlar.</div></div>
        </article>
        <article class="plate-card">
          <a href="./public/plate_03_8k.webp?v=901" target="_blank" rel="noopener"><img src="./public/plate_03_8k.webp?v=901" alt="Pafta III: 7. ve 8. Halkalar" loading="lazy" /></a>
          <div class="plate-meta"><div><strong>Pafta III — 7. ve 8. Halkalar</strong>Kromatik Prizma Kırılma Eşiği, Yüz-Namlulu Yörünge Bataryası ve Ouroboria Yüzen Akropolü.</div></div>
        </article>
        <article class="plate-card">
          <a href="./public/plate_04_8k.webp?v=901" target="_blank" rel="noopener"><img src="./public/plate_04_8k.webp?v=901" alt="Pafta IV: 9. ve 10. Halkalar" loading="lazy" /></a>
          <div class="plate-meta"><div><strong>Pafta IV — 9. ve 10. Halkalar</strong>14 Dev Yaratık İskeletli Büyük Dış Hiçlik, Taşlaşmış Eller Vadisi, Rünlü Sarmal Köprüler ve Kızıl Spagetti Yarığı.</div></div>
        </article>
      </div>
    </section>

    <section id="tarih" class="chapter-box">
      {prose_html}
    </section>

    <section id="fihrist">
      <h2 class="ch-h2">Bölüm IV — Halka Halka {total_pois} Coğrafi Nokta, Harabe, Şehir ve Gerçek Dünya Fihristi</h2>
      <div id="ringsMount"></div>
    </section>
  </main>

  <script src="./gazetteer_data.js?v=901"></script>
  <script>
    (() => {{
      const data = window.GAZETTEER_DATA || window.TEN_HORIZONS_GAZETTEER;
      if (!data) return;
      const esc = (s) => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

      const fMount = document.getElementById("figuresMount");
      for (const f of (data.mysterious_figures || [])) {{
        const c = document.createElement("article");
        const isFam = f.status_type === "famous_vanished";
        c.className = "poi-card " + (isFam ? "famous-card" : "enigma-card");
        const cluesHtml = (f.rumor_clues || []).map((cl, idx) => `
          <a class="btn" style="font-size:11.5px;justify-content:space-between;" href="./#char=${{encodeURIComponent(f.id)}}&poi=${{encodeURIComponent(cl.poi_id)}}&z=920">
            <span>İpucu ${{idx+1}}: ${{esc(cl.building_name_tr)}}</span><span>→</span>
          </a>`).join("");
        c.innerHTML = `
          <div>
            <div class="poi-sub" style="color:${{isFam ? "var(--brass)" : "var(--cyan)"}};">${{isFam ? "ÜNLÜ KAYIP" : "HİÇ DUYULMAMIŞ"}} · ${{esc(f.era_tr || "Bilinmiyor")}}</div>
            <h4>${{esc(f.name_tr)}}</h4>
            <div class="poi-sub">${{esc(f.epithet_tr)}}</div>
            <p class="poi-story">${{esc(f.legend_tr)}}</p>
            <div class="poi-sub" style="margin-top:6px;color:var(--cyan);">Son İz: ${{esc(f.known_region_tr)}}</div>
          </div>
          <div class="clue-row">${{cluesHtml}}</div>`;
        fMount.appendChild(c);
      }}

      const mount = document.getElementById("ringsMount");
      for (const rm of data.rings) {{
        const entries = data.entries.filter((e) => e.ring === rm.ring);
        const core = entries.filter((e) => !e.is_secondary_city && !e.is_earth_city);
        const extra = entries.filter((e) => e.is_secondary_city || e.is_earth_city);
        const sec = document.createElement("section");
        sec.className = "ring-section";
        sec.innerHTML = `
          <div class="ring-ribbon">
            <div class="poi-sub">R = ${{rm.r_in.toFixed(3)}} → ${{rm.r_out.toFixed(3)}} · ${{esc(rm.scale_km_range || "")}} · ${{entries.length}} Nokta</div>
            <h3>${{esc(rm.name_tr)}}</h3>
            <p style="margin:0;font-size:13.5px;color:#d8e4f2;">${{esc(rm.essay_tr || rm.summary_tr)}}</p>
          </div>
          <div class="poi-grid" id="rg_${{rm.ring}}"></div>
        `;
        mount.appendChild(sec);
        const grid = sec.querySelector(`#rg_${{rm.ring}}`);
        for (const e of core.concat(extra.filter((_, idx) => idx < 60))) {{
          const card = document.createElement("article");
          card.className = "poi-card";
          const zTarget = e.urban_class === "collapsed_ruin" ? "&z=220" : (e.urban_class ? "&z=320" : "");
          card.innerHTML = `
            <div>
              <div class="poi-sub">${{esc(e.label_en)}} · (R=${{e.r_norm.toFixed(3)}}, θ=${{e.theta_deg.toFixed(1)}}°)</div>
              <h4>${{esc(e.name_tr)}}</h4>
              <div class="poi-sub" style="color:var(--cyan);">${{esc(e.biome)}}</div>
              <p class="poi-story">${{esc(e.story_tr)}}</p>
            </div>
            <div>
              <a class="btn" href="./#poi=${{encodeURIComponent(e.id)}}${{zTarget}}">Haritada Yakınlaştır →</a>
            </div>`;
          grid.appendChild(card);
        }}
        if (extra.length > 60) {{
          const note = document.createElement("div");
          note.className = "poi-sub";
          note.style.padding = "12px";
          note.textContent = `+${{extra.length - 60}} ek şehir/istasyon canlı haritada aranabilir ve yakınlaştırılarak gezilebilir.`;
          grid.appendChild(note);
        }}
      }}

      if (!CSS.supports("container-type", "scroll-state")) {{
        const bar = document.querySelector(".topbar");
        let lastY = window.scrollY;
        window.addEventListener("scroll", () => {{
          const maxY = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
          const y = Math.max(0, Math.min(window.scrollY, maxY));
          if (y === lastY) return;
          if (bar) bar.classList.toggle("is-hidden", y > lastY && y > bar.offsetHeight + 16);
          lastY = y;
        }}, {{ passive: true }});
      }}
    }})();
  </script>
</body>
</html>
"""
    (WS_DIR / "kulliyat.html").write_text(kulliyat_html, encoding="utf-8")
    print(f"Wrote v9 kulliyat.html ({len(kulliyat_html)/1024:.1f} KB)")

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
    s_html = idx_txt.replace('<link rel="stylesheet" href="./styles.css?v=711" />', f"<style>{css_txt}</style>")
    s_html = s_html.replace('<script src="./gazetteer_data.js?v=901"></script>', f"<script>{gaz_js}</script>")
    s_html = s_html.replace('<script src="./atlas_manifest.js?v=901"></script>', f"<script>{am_js}</script>")
    s_html = s_html.replace('<script src="./city_micro_engine.js?v=901"></script>', f"<script>{eng_js}</script>")
    s_html = s_html.replace('<script src="./app.js?v=901"></script>', f"<script>{app_js}</script>")
    s_html = s_html.replace("./public/", "https://hyrulle.com.tr/map/public/")
    (ART_DIR / "ten_horizons_interactive_atlas.html").write_text(s_html, encoding="utf-8")
    print(f"Synced ten_horizons_interactive_atlas.html ({len(s_html)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
