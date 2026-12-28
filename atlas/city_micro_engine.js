/* ==========================================================================
   On Ufuk Ötesi — Etkileşimli Harita Akışı ve Şehir İnceleme Motoru
   ========================================================================== */

(function (global) {
  "use strict";

  const FRAME_RATIO = 120.0 / 8192.0;
  const R_UNIT_NORM = 0.5 * (1.0 - 2.0 * FRAME_RATIO);
  const TILE_SZ = 1024;

  // Bit-exact match to Python js_hash_str / js_mulberry32 so hitboxes align pixel-for-pixel with baked buildings!
  function hashStr(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h >>> 0;
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function polarToNorm(rNorm, thetaDeg) {
    const rad = (thetaDeg * Math.PI) / 180.0;
    return {
      u: 0.5 + rNorm * R_UNIT_NORM * Math.cos(rad),
      v: 0.5 + rNorm * R_UNIT_NORM * Math.sin(rad),
    };
  }

  function normToScreen(u, v, cam, w, h) {
    const baseSize = Math.min(w, h) * cam.zoom;
    return {
      x: w * 0.5 + (u - cam.camX) * baseSize,
      y: h * 0.5 + (v - cam.camY) * baseSize,
      baseSize,
    };
  }

  const KM_ANCHORS = [
    [0.0, 0],
    [0.102, 18000],
    [0.114, 20000],
    [0.242, 240000],
    [0.296, 8500000],
    [0.318, 58000000],
    [0.422, 82000000],
    [0.532, 124000000],
    [0.640, 166000000],
    [0.674, 184000000],
    [0.728, 206000000],
    [0.896, 242000000],
    [1.414, 290000000],
  ];

  function rNormToKm(r) {
    if (r <= 0) return 0;
    for (let i = 1; i < KM_ANCHORS.length; i++) {
      const [r0, k0] = KM_ANCHORS[i - 1];
      const [r1, k1] = KM_ANCHORS[i];
      if (r <= r1) return k0 + ((r - r0) / (r1 - r0)) * (k1 - k0);
    }
    return KM_ANCHORS[KM_ANCHORS.length - 1][1];
  }

  function localKmPerNormUnit(rNorm) {
    const r0 = Math.max(0, rNorm - 0.008);
    const r1 = rNorm + 0.008;
    return Math.max(1, rNormToKm(r1) - rNormToKm(r0)) / ((r1 - r0) * R_UNIT_NORM);
  }

  function computeTravelMetrics(p1, p2) {
    const steps = 24;
    let totalKm = 0;
    let prev = { x: (p1.u - 0.5) / R_UNIT_NORM, y: (p1.v - 0.5) / R_UNIT_NORM };
    for (let i = 1; i <= steps; i++) {
      const t = i / steps;
      const cur = {
        x: (p1.u + (p2.u - p1.u) * t - 0.5) / R_UNIT_NORM,
        y: (p1.v + (p2.v - p1.v) * t - 0.5) / R_UNIT_NORM,
      };
      const midR = Math.hypot((prev.x + cur.x) * 0.5, (prev.y + cur.y) * 0.5);
      totalKm += Math.hypot(cur.x - prev.x, cur.y - prev.y) * R_UNIT_NORM * localKmPerNormUnit(midR);
      prev = cur;
    }
    const maxR = Math.max(
      Math.hypot((p1.u - 0.5) / R_UNIT_NORM, (p1.v - 0.5) / R_UNIT_NORM),
      Math.hypot((p2.u - 0.5) / R_UNIT_NORM, (p2.v - 0.5) / R_UNIT_NORM)
    );
    const convYrs = totalKm < 30000 ? totalKm / 48000 : totalKm < 350000 ? totalKm / 190000 : totalKm / 1020000;
    const foldDays = (convYrs * 365.25) / 32.0;
    const phaseHours = Math.max(0.2, totalKm / 2600000);

    const fmtDur = (yrs) => {
      if (yrs >= 10) return `${yrs.toFixed(0)} yıl (onyıllar)`;
      if (yrs >= 1.0) return `${yrs.toFixed(1)} yıl`;
      const mo = yrs * 12;
      if (mo >= 1.0) return `${mo.toFixed(1)} ay`;
      const d = yrs * 365.25;
      return d >= 1 ? `${d.toFixed(0)} gün` : `${Math.max(1, Math.round(d * 24))} saat`;
    };
    const fmtDays = (d) =>
      d >= 365 ? `${(d / 365.25).toFixed(1)} yıl` : d >= 30 ? `${(d / 30).toFixed(1)} ay` : d >= 1 ? `${d.toFixed(1)} gün` : `${Math.max(1, Math.round(d * 24))} saat`;
    const fmtHours = (hr) => (hr >= 48 ? `${(hr / 24).toFixed(1)} gün` : hr >= 1 ? `${hr.toFixed(1)} saat` : `${Math.max(1, Math.round(hr * 60))} dk`);
    const kmFmt =
      totalKm >= 1e6 ? `${(totalKm / 1e6).toFixed(2)} M km` : totalKm >= 1e3 ? `${Math.round(totalKm).toLocaleString("tr-TR")} km` : `${totalKm.toFixed(1)} km`;

    return {
      km: totalKm,
      kmLabel: kmFmt,
      conventional: fmtDur(convYrs),
      foldSubspace: fmtDays(foldDays),
      phaseDrive: fmtHours(phaseHours),
      beyondKnown: maxR > 0.422,
    };
  }

  const BLDG_TYPES = {
    imperial_capital: ["İmparatorluk Sarayı", "Başlonca Salonu", "Yüksek Rasathane", "Büyük Kütüphane", "Kraliyet Darphanesi", "Taç Kışlası", "Haritacı Konağı", "Sarnıç Kubbesi", "Tüccar Hanı", "Zanaatkâr Evi", "Eczahane", "Tahıl Ambarı", "Kemerli Çarşı", "Katedral Avlusu"],
    port_city: ["Liman Gümrüğü", "Tersane Sundurması", "Denizci Hanı", "Fener Evi", "Palamar Deposu", "Tuz Ambarı", "Yelken Atölyesi", "Kaptan Konağı", "Balık Pazarı", "Rıhtım Evi", "Seyir Bürosu"],
    fortress_citadel: ["İç Kale Burcu", "Muhafız Kışlası", "Cephanelik", "Demirhane", "Gözetleme Kulesi", "Zindan Girişi", "Komuta Salonu", "Erzak Mahzeni", "Sancak Evi"],
    dimensional_gate: ["Katlama Kontrol Kulesi", "Kızıl-Aether Denge Odası", "Geçiş Gümrüğü", "Mühür Arşivi", "Sondaj Barakası", "Kervan Bekleme Hanı", "Rezonans Ocağı"],
    market_town: ["Pazar Bedesteni", "Kervansaray", "Taş Değirmen", "Fırın Evi", "Nalbant Dükkânı", "Kasaba Konağı", "Kumaşçı Evi", "Aşhane", "Çiftlik Evi", "Kuyu Meydanı"],
    ancient_ruin: ["Çökük Sütun Salon", "Yosunlu Kemer", "Sessiz Sunak", "Kırık Dikilitaş", "Eski Sarnıç", "Terk Edilmiş Kule", "Gömülü Avlu"],
    collapsed_ruin: ["Çökmüş Taş Konak", "Yıkık Gözetleme Burcu", "Yosunlu Avlu Duvarı", "Kırık Su-Kemeri Ayağı", "Çatısız Lonca Salonu", "Devrik Sütun Meydanı", "Terk Edilmiş Kışla"],
    frontier_outpost: ["Sınır Kulesi", "Keşif Çadır-Konağı", "İşaret Feneri", "Kuru Erzak Deposu", "Nöbet Kulübesi", "Pusulacı Evi"],
    ruin_sanctuary: ["Kadim Dikilitaş", "Keşif Sunağı", "Yosunlu Kemer", "Gözlem Çadırı", "Taş Sütun", "Eski İşaret Taşı"],
  };

  const DISTRICTS_BY_STYLE = {
    aurelian_imperial: ["Taç Mahallesi", "Mermer Avlu", "Altın Çarşı", "Doğu Surları", "Bahçeli Yaka", "Loncalar Semti"],
    brasshaven_clockwork: ["Çark Mahallesi", "Bakır Çarşı", "Döküm Semti", "Rıhtım Kıyısı", "Saat Meydanı"],
    heliopolis_sandstone: ["Güneş Avlusu", "Kumul Kapısı", "Vaha Semti", "Ziyafet Çarşısı", "Bakır Kubbe"],
    pyroclast_basalt: ["Bazalt Hisar", "Kül Çarşısı", "Demir Yaka", "Köz Kulesi", "Siyah Kapı"],
    maritime_canal: ["Rıhtım Semti", "Tersane Adası", "Kanalboyu", "Fener Ucu", "Büyük Köprü"],
    amplified_terrace: ["Üst Teras", "Kaya Yaka", "Rüzgâr Kapısı", "Kızıl Set", "Asma Avlu"],
    farlands_cliff: ["Balpeteği Seti", "Yosun Duvar", "Sınır Gözü", "Sisli Rıhtım", "Taş Kemer"],
    ouroboria_quartz_gold: ["Kuvars Terası", "Altın Kubbe", "Prizma Avlusu", "Yıldız Kapısı", "Gök İskelesi"],
    corrupted_runic: ["Rünlü Yaka", "Sarmal Kemer", "Gölge Avlu", "Kızıl Yarık", "Eski Eşik"],
  };

  // --- 60 FPS Yalnızca Görünür Alan (Viewport-Only) Karo Piramidi ---
  class AtlasTilePyramid {
    constructor(baseUrl) {
      this.baseUrl = baseUrl || "./public/tiles_v10";
      this.cache = new Map();
      this.pending = new Map();
      this.maxCache = 64;
      this.maxConcurrent = 4;
      this.activeLevel = 0;
      this.lastCamSig = "";
      this.lastMoveTs = 0;
      this.settleTimer = 0;
      this._grainPattern = null;
    }

    _getGrainPattern(ctx) {
      if (this._grainPattern) return this._grainPattern;
      const sz = 128;
      const cv = document.createElement("canvas");
      cv.width = sz;
      cv.height = sz;
      const g = cv.getContext("2d");
      const img = g.createImageData(sz, sz);
      const d = img.data;
      let s = 133791;
      for (let i = 0; i < d.length; i += 4) {
        s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
        const v = (s >>> 24) & 255;
        d[i] = v;
        d[i + 1] = v;
        d[i + 2] = v;
        d[i + 3] = 22;
      }
      g.putImageData(img, 0, 0);
      this._grainPattern = ctx.createPattern(cv, "repeat");
      return this._grainPattern;
    }

    hasSparse(z, tx, ty) {
      if (z <= 5) return true;
      const atlasMap = global.ATLAS_TILES || global.TP_TILES;
      const mp = atlasMap && atlasMap[z];
      if (mp) return mp.has(`${tx}_${ty}`);
      if (z === 6 && global.Z6_TILES) return global.Z6_TILES.has(`${tx}_${ty}`);
      return false;
    }

    _abortPendingNotIn(neededKeys) {
      for (const [k, rec] of this.pending.entries()) {
        if (!neededKeys.has(k)) {
          rec.aborted = true;
          rec.img.onload = null;
          rec.img.onerror = null;
          rec.img.src = "";
          this.pending.delete(k);
          this.cache.delete(k);
        }
      }
    }

    _startFetch(z, x, y, onLoad) {
      const key = `${z}/${x}/${y}`;
      if (this.cache.has(key) || this.pending.has(key)) return;
      if (this.pending.size >= this.maxConcurrent) return;
      const img = new Image();
      img.decoding = "async";
      const rec = { img, loaded: false, failed: false, aborted: false, lastUsed: performance.now(), z, x, y };
      img.onload = () => {
        this.pending.delete(key);
        if (rec.aborted) return;
        rec.loaded = true;
        rec.lastUsed = performance.now();
        if (onLoad) onLoad();
      };
      img.onerror = () => {
        this.pending.delete(key);
        rec.failed = true;
      };
      this.cache.set(key, rec);
      this.pending.set(key, rec);
      img.src = `${this.baseUrl}/${z}/${x}_${y}.webp?v=1001`;
    }

    _prune(keepKeys) {
      if (this.cache.size <= this.maxCache) return;
      const evictable = [];
      for (const [k, rec] of this.cache.entries()) {
        if (rec.z === 0 || keepKeys.has(k) || this.pending.has(k)) continue;
        evictable.push([k, rec.lastUsed]);
      }
      evictable.sort((a, b) => a[1] - b[1]);
      const dropN = Math.min(evictable.length, this.cache.size - this.maxCache);
      for (let i = 0; i < dropN; i++) this.cache.delete(evictable[i][0]);
    }

    _drawAncestor(ctx, z, tx, ty, dx, dy, tilePx) {
      for (let pz = z - 1; pz >= 0; pz--) {
        const shift = z - pz;
        const ptx = tx >> shift;
        const pty = ty >> shift;
        const prec = this.cache.get(`${pz}/${ptx}/${pty}`);
        if (prec && prec.loaded) {
          prec.lastUsed = performance.now();
          const sub = 1 << shift;
          const sx = ((tx % sub) / sub) * TILE_SZ;
          const sy = ((ty % sub) / sub) * TILE_SZ;
          const sw = TILE_SZ / sub;
          ctx.drawImage(prec.img, sx, sy, sw, sw, dx, dy, tilePx + 0.6, tilePx + 0.6);
          return true;
        }
      }
      return false;
    }

    draw(ctx, cam, w, h, onLoad) {
      const now = performance.now();
      const dpr = Math.min(global.devicePixelRatio || 1, 2);
      const sizePx = Math.min(w, h) * cam.zoom;
      const effSize = sizePx * dpr;
      const tl = normToScreen(0, 0, cam, w, h);

      let z = Math.ceil(Math.log2(Math.max(1, effSize / TILE_SZ)));
      if (z < 0) z = 0;
      if (z > 14) z = 14;

      // Detect rapid zoom/pan so we avoid throwing away intermediate HTTP fetches
      const sig = `${z}:${cam.zoom.toFixed(2)}:${cam.camX.toFixed(5)}:${cam.camY.toFixed(5)}`;
      if (sig !== this.lastCamSig) {
        this.lastCamSig = sig;
        this.lastMoveTs = now;
        if (this.settleTimer) clearTimeout(this.settleTimer);
        this.settleTimer = setTimeout(() => {
          this.settleTimer = 0;
          if (onLoad) onLoad();
        }, 85);
      }
      const isSettled = !cam.dragging && (now - this.lastMoveTs >= 70 || z <= 3);

      // Strict visible viewport frustum ONLY (ZERO off-screen preloading!)
      const gridN = 1 << z;
      const tileU = 1.0 / gridN;
      const visU0 = Math.max(0, cam.camX - (w * 0.502) / sizePx);
      const visU1 = Math.min(1, cam.camX + (w * 0.502) / sizePx);
      const visV0 = Math.max(0, cam.camY - (h * 0.502) / sizePx);
      const visV1 = Math.min(1, cam.camY + (h * 0.502) / sizePx);

      const x0 = Math.max(0, Math.floor(visU0 * gridN));
      const x1 = Math.min(gridN - 1, Math.floor(visU1 * gridN));
      const y0 = Math.max(0, Math.floor(visV0 * gridN));
      const y1 = Math.min(gridN - 1, Math.floor(visV1 * gridN));

      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = cam.dragging ? "low" : "high";
      const tilePx = sizePx * tileU;
      let anyDrawn = false;
      let allCovered = true;
      let maxRenderedZ = 0;
      const neededKeys = new Set(["0/0/0"]);
      const fetchQueue = [];

      if (!this.cache.has("0/0/0") && !this.pending.has("0/0/0")) {
        this._startFetch(0, 0, 0, onLoad);
      }

      for (let ty = y0; ty <= y1; ty++) {
        for (let tx = x0; tx <= x1; tx++) {
          const dx = tl.x + tx * tilePx;
          const dy = tl.y + ty * tilePx;
          if (dx + tilePx < 0 || dy + tilePx < 0 || dx > w || dy > h) continue;

          let cz = z;
          let cx = tx;
          let cy = ty;
          while (cz > 5 && !this.hasSparse(cz, cx, cy)) {
            cz -= 1;
            cx >>= 1;
            cy >>= 1;
          }

          const key = `${cz}/${cx}/${cy}`;
          neededKeys.add(key);
          const rec = this.cache.get(key);

          if (rec && rec.loaded) {
            rec.lastUsed = now;
            if (cz === z) {
              ctx.drawImage(rec.img, dx, dy, tilePx + 0.6, tilePx + 0.6);
            } else {
              const shift = z - cz;
              const sub = 1 << shift;
              const sx = ((tx % sub) / sub) * TILE_SZ;
              const sy = ((ty % sub) / sub) * TILE_SZ;
              const sw = TILE_SZ / sub;
              ctx.drawImage(rec.img, sx, sy, sw, sw, dx, dy, tilePx + 0.6, tilePx + 0.6);
            }
            if (cz > maxRenderedZ) maxRenderedZ = cz;
            anyDrawn = true;
          } else {
            if (!rec && isSettled) {
              const tcx = (cx + 0.5) / (1 << cz);
              const tcy = (cy + 0.5) / (1 << cz);
              const dist2 = (tcx - cam.camX) * (tcx - cam.camX) + (tcy - cam.camY) * (tcy - cam.camY);
              fetchQueue.push({ z: cz, x: cx, y: cy, dist2 });
            }
            if (this._drawAncestor(ctx, z, tx, ty, dx, dy, tilePx)) {
              anyDrawn = true;
            } else {
              allCovered = false;
            }
          }
        }
      }

      // Immediately cancel any in-flight tile downloads that scrolled off-screen!
      this._abortPendingNotIn(neededKeys);

      // Enqueue ONLY visible viewport tiles closest to screen center first (max 4 concurrent!)
      if (isSettled && fetchQueue.length > 0 && this.pending.size < this.maxConcurrent) {
        fetchQueue.sort((a, b) => a.dist2 - b.dist2);
        const seen = new Set();
        for (let i = 0; i < fetchQueue.length && this.pending.size < this.maxConcurrent; i++) {
          const item = fetchQueue[i];
          const k = `${item.z}/${item.x}/${item.y}`;
          if (seen.has(k)) continue;
          seen.add(k);
          this._startFetch(item.z, item.x, item.y, onLoad);
        }
      }

      // Subtle 0.1ms pre-baked micro-grain overlay when zoomed deep past sparse tiles (zero lag!)
      if (!cam.dragging && z >= 8 && maxRenderedZ < z) {
        const pat = this._getGrainPattern(ctx);
        if (pat) {
          ctx.save();
          ctx.globalCompositeOperation = "overlay";
          ctx.globalAlpha = 0.24;
          ctx.fillStyle = pat;
          ctx.fillRect(0, 0, w, h);
          ctx.restore();
        }
      }

      this._prune(neededKeys);
      this.activeLevel = maxRenderedZ || Math.min(z, 5);
      return anyDrawn && allCovered;
    }
  }

  // --- Main Engine ---
  class CityMicroEngine {
    constructor() {
      this.tiles = new AtlasTilePyramid("./public/tiles_v10");
      this.blueprints = new Map();
      this.clueIndex = new Map();
      this.routeAnglesByPoi = new Map();
    }

    bindGazetteer(gazetteer) {
      this.gazetteer = gazetteer;
      this.clueIndex.clear();
      this.routeAnglesByPoi.clear();
      this.blueprints.clear();

      for (const f of gazetteer.mysterious_figures || []) {
        for (const cl of f.rumor_clues || []) {
          if (!this.clueIndex.has(cl.poi_id)) this.clueIndex.set(cl.poi_id, []);
          this.clueIndex.get(cl.poi_id).push({ figure: f, clue: cl });
        }
      }

      const byId = new Map();
      for (const e of gazetteer.entries || []) byId.set(e.id, e);
      for (const rt of gazetteer.world_routes || []) {
        if (rt.type === "fold_arc") continue;
        const pts = rt.points || [];
        if (pts.length < 2) continue;
        if (byId.has(rt.a) && byId.has(rt.b)) {
          const p0 = polarToNorm(pts[0][0], pts[0][1]);
          const p1 = polarToNorm(pts[1][0], pts[1][1]);
          const q1 = polarToNorm(pts[pts.length - 1][0], pts[pts.length - 1][1]);
          const q0 = polarToNorm(pts[pts.length - 2][0], pts[pts.length - 2][1]);
          if (!this.routeAnglesByPoi.has(rt.a)) this.routeAnglesByPoi.set(rt.a, []);
          if (!this.routeAnglesByPoi.has(rt.b)) this.routeAnglesByPoi.set(rt.b, []);
          this.routeAnglesByPoi.get(rt.a).push(Math.atan2(p1.v - p0.v, p1.u - p0.u));
          this.routeAnglesByPoi.get(rt.b).push(Math.atan2(q0.v - q1.v, q0.u - q1.u));
        }
      }
    }

    getBlueprint(poi) {
      if (this.blueprints.has(poi.id)) return this.blueprints.get(poi.id);
      if (poi.is_earth_city || !poi.urban_class) return null;

      const rng = mulberry32(hashStr(poi.id));
      const uclass = poi.urban_class;
      const desiredR = {
        imperial_capital: 0.0031,
        regional_city: 0.0020,
        port_city: 0.0019,
        fortress_citadel: 0.0014,
        dimensional_gate: 0.0013,
        market_town: 0.0012,
        frontier_outpost: 0.0009,
        ancient_ruin: 0.0014,
        collapsed_ruin: 0.0017,
        ruin_sanctuary: 0.0011,
      }[uclass] || 0.0012;

      const maxLandR = poi.land_radius_norm ? Math.max(0.0010, Math.min(0.0040, poi.land_radius_norm * 0.92)) : desiredR;
      const cityR = Math.min(desiredR, maxLandR * 1.15);
      const isCoastal = !!poi.is_coastal && uclass !== "ancient_ruin" && uclass !== "collapsed_ruin" && uclass !== "ruin_sanctuary";
      const seaRad = ((poi.sea_azimuth_deg || 0) * Math.PI) / 180.0;

      const sides = uclass === "fortress_citadel" ? 6 : uclass === "dimensional_gate" ? 8 : uclass === "collapsed_ruin" ? 12 : 14;
      rng(); // rot_off
      for (let i = 0; i < sides; i++) rng();

      let gateAngles = (this.routeAnglesByPoi.get(poi.id) || []).filter((_, idx) => idx < 5);
      if (gateAngles.length < 3) {
        const baseG = isCoastal ? seaRad + Math.PI : rng() * Math.PI * 2;
        for (let k = gateAngles.length; k < 4; k++) gateAngles.push(baseG + (k * Math.PI) / 2 + (rng() - 0.5) * 0.4);
      }

      if (uclass !== "ancient_ruin" && uclass !== "collapsed_ruin" && uclass !== "frontier_outpost" && uclass !== "ruin_sanctuary") {
        const fCount = uclass === "imperial_capital" ? 20 : uclass === "regional_city" ? 12 : 8;
        for (let i = 0; i < fCount; i++) {
          const a = rng() * Math.PI * 2;
          if (isCoastal && Math.abs(Math.atan2(Math.sin(a - seaRad), Math.cos(a - seaRad))) < 1.05) continue;
          rng(); rng(); rng(); rng(); rng();
        }
      }

      if (isCoastal && uclass !== "frontier_outpost" && uclass !== "ruin_sanctuary" && uclass !== "collapsed_ruin") {
        const pCount = uclass === "port_city" ? 5 : uclass === "imperial_capital" ? 4 : 2;
        for (let p = 0; p < pCount; p++) { rng(); rng(); rng(); rng(); }
      }

      const distNames = DISTRICTS_BY_STYLE[poi.arch_style] || DISTRICTS_BY_STYLE.aurelian_imperial;
      const typePool = BLDG_TYPES[uclass] || BLDG_TYPES.market_town;
      const targetCount = {
        imperial_capital: 680, regional_city: 360, port_city: 300, fortress_citadel: 140,
        dimensional_gate: 120, market_town: 125, frontier_outpost: 48, ancient_ruin: 70,
        collapsed_ruin: 85, ruin_sanctuary: 12,
      }[uclass] || 110;

      const centerTitle =
        uclass === "dimensional_gate" ? "Kızıl Katlama Kemeri ve Portal Meydanı"
        : uclass === "imperial_capital" ? `${poi.name_tr.split("—")[0].trim()} Büyük Sarayı`
        : uclass === "fortress_citadel" ? "İç Hisar ve Zindan Kulesi"
        : uclass === "port_city" ? "Denizciler Lonca Konağı"
        : uclass === "collapsed_ruin" ? "Çökmüş Merkez Kale ve Yosunlu Avlu"
        : uclass === "ruin_sanctuary" ? "Kadim Anomali Sunağı ve Gözlem Noktası"
        : uclass === "ancient_ruin" ? "Kadim Merkez Sunağı"
        : "Başmeydan ve Lonca Evi";

      const buildings = [{
        id: `${poi.id}_center`,
        x: 0, y: 0,
        w: cityR * (uclass === "dimensional_gate" ? 0.24 : uclass === "ruin_sanctuary" ? 0.16 : 0.20),
        h: cityR * (uclass === "dimensional_gate" ? 0.24 : uclass === "ruin_sanctuary" ? 0.16 : 0.16),
        ang: gateAngles[0] || 0,
        dome: (uclass === "imperial_capital" || uclass === "dimensional_gate" || poi.arch_style === "ouroboria_quartz_gold") && uclass !== "collapsed_ruin",
        name_tr: centerTitle,
        district_tr: distNames[0],
        kind_tr: uclass === "dimensional_gate" ? "Boyutsal Geçit" : uclass === "collapsed_ruin" ? "Yıkık Harabe Anıtı" : uclass === "ruin_sanctuary" ? "Keşif Anıtı" : "Merkez Anıt",
        clue: null,
      }];

      const ringsN = uclass === "imperial_capital" ? 8 : uclass === "regional_city" || uclass === "port_city" ? 6 : uclass === "ruin_sanctuary" ? 2 : uclass === "collapsed_ruin" ? 5 : 4;
      let bIdx = 0;
      for (let ri = 1; ri <= ringsN && buildings.length < targetCount; ri++) {
        const ringRad = cityR * (0.20 + (ri / (ringsN + 0.5)) * 0.66);
        const circ = 2 * Math.PI * ringRad;
        const stepSz = cityR * (uclass === "imperial_capital" ? 0.062 : uclass === "ruin_sanctuary" ? 0.28 : 0.080);
        const slots = Math.max(6, Math.floor(circ / stepSz));
        for (let si = 0; si < slots && buildings.length < targetCount; si++) {
          const a = (si / slots) * Math.PI * 2 + ri * 0.19;
          let onRoad = false;
          for (let g = 0; g < gateAngles.length; g++) {
            if (Math.abs(Math.atan2(Math.sin(a - gateAngles[g]), Math.cos(a - gateAngles[g]))) < 0.085) { onRoad = true; break; }
          }
          if (onRoad) continue;
          if (isCoastal && Math.abs(Math.atan2(Math.sin(a - seaRad), Math.cos(a - seaRad))) < 0.58 && ri >= ringsN - 1) continue;
          if ((uclass === "ancient_ruin" || uclass === "collapsed_ruin" || uclass === "ruin_sanctuary") && rng() < 0.45) continue;
          if (rng() < 0.14) continue;

          const jr = ringRad + (rng() - 0.5) * cityR * 0.04;
          const bw = cityR * (uclass === "ruin_sanctuary" ? 0.065 + rng() * 0.045 : 0.036 + rng() * 0.040);
          const bh = bw * (0.58 + rng() * 0.48);
          const ang = a + Math.PI * 0.5 + (rng() - 0.5) * 0.08;
          const isDome = ((ri <= 2 && rng() < 0.14) || (poi.arch_style === "heliopolis_sandstone" && rng() < 0.18)) && uclass !== "collapsed_ruin";
          const kindTr = typePool[Math.floor(rng() * typePool.length)];
          rng(); // roof color idx match
          const distTr = distNames[Math.floor(((a + Math.PI) / (2 * Math.PI)) * distNames.length) % distNames.length];
          bIdx++;
          buildings.push({
            id: `${poi.id}_b${bIdx}`,
            x: Math.cos(a) * jr, y: Math.sin(a) * jr,
            w: bw, h: bh, ang, dome: isDome,
            name_tr: `${kindTr} #${bIdx}`,
            district_tr: distTr,
            kind_tr: kindTr,
            clue: null,
          });
        }
      }

      const clues = this.clueIndex.get(poi.id) || [];
      for (let c = 0; c < clues.length; c++) {
        const entry = clues[c];
        const pickIdx = Math.min(buildings.length - 1, 1 + ((c * 17 + Math.floor(buildings.length * 0.28)) % Math.max(1, buildings.length - 1)));
        const tb = buildings[pickIdx];
        tb.w *= 1.45;
        tb.h *= 1.45;
        tb.dome = true;
        tb.name_tr = entry.clue.building_name_tr;
        tb.district_tr = entry.clue.district_name_tr;
        tb.kind_tr = entry.figure.status_type === "famous_vanished" ? "Gizem İpucu (Ünlü Kayıp)" : "Gizem İpucu (Bilinmeyen)";
        tb.clue = entry;
      }

      const bp = { poi, cityR, buildings, clues };
      this.blueprints.set(poi.id, bp);
      return bp;
    }

    // Lightweight transparent overlays ONLY (cities/buildings themselves are ALREADY BAKED into the 32K/64K tiles!)
    drawCityOverlays(ctx, cam, w, h, hoveredBuildingId, selectedBuildingId, highlightCharId) {
      if (!this.gazetteer || cam.zoom < 6.0) return;
      const sizePx = Math.min(w, h) * cam.zoom;
      const entries = this.gazetteer.entries || [];

      ctx.save();
      for (let i = 0; i < entries.length; i++) {
        const poi = entries[i];
        if (poi.is_earth_city || !poi.urban_class) continue;
        const n = polarToNorm(poi.r_norm, poi.theta_deg);
        const s = normToScreen(n.u, n.v, cam, w, h);
        const padPx = 0.008 * sizePx;
        if (s.x < -padPx * 2 || s.y < -padPx * 2 || s.x > w + padPx * 2 || s.y > h + padPx * 2) continue;

        const bp = this.getBlueprint(poi);
        if (!bp) continue;
        const rPx = bp.cityR * sizePx;

        const showLabels = !cam.layers || cam.layers.labels !== false;

        // 1. Scale-adaptive classic engraved city crest title at z=4..6 (where overview labels fade out)
        if (showLabels && cam.zoom >= 7.5 && cam.zoom <= 90) {
          const cname = poi.name_tr.split("—")[0].trim();
          ctx.font = poi.urban_class === "imperial_capital" ? "700 14px Georgia, serif" : "700 12px Georgia, serif";
          ctx.textAlign = "center";
          ctx.strokeStyle = "rgba(6, 14, 24, 0.92)";
          ctx.lineWidth = 3.5;
          ctx.strokeText(cname, s.x, s.y - rPx - 8);
          ctx.fillStyle = poi.urban_class === "imperial_capital" ? "#f5e396" : "#eef4fa";
          ctx.fillText(cname, s.x, s.y - rPx - 8);
        }

        // 2. Highlight ring on hovered/selected baked building & pulsing beacon on Mysterious Figure Clue Buildings
        if (cam.zoom >= 14) {
          for (let b = 0; b < bp.buildings.length; b++) {
            const bl = bp.buildings[b];
            const isHov = hoveredBuildingId === bl.id;
            const isSel = selectedBuildingId === bl.id;
            const isCharHi = highlightCharId && bl.clue && bl.clue.figure.id === highlightCharId;
            if (!isHov && !isSel && !bl.clue) continue;

            const bx = s.x + bl.x * sizePx;
            const br = Math.max(6, Math.max(bl.w, bl.h) * sizePx * 0.62);
            const by = s.y + bl.y * sizePx - br * 0.25;

            if (isHov || isSel) {
              ctx.beginPath();
              ctx.arc(bx, by, br + 3, 0, Math.PI * 2);
              ctx.strokeStyle = "#fff2a8";
              ctx.lineWidth = isSel ? 2.6 : 1.8;
              ctx.stroke();
            }
            if (bl.clue) {
              const col = bl.clue.figure.status_type === "famous_vanished" ? "#e8d482" : "#67d4ea";
              ctx.beginPath();
              ctx.arc(bx, by, br * (isCharHi ? 1.55 : 1.15), 0, Math.PI * 2);
              ctx.strokeStyle = col;
              ctx.lineWidth = isCharHi ? 2.8 : 1.6;
              ctx.stroke();
              if (showLabels && (cam.zoom >= 36 || isCharHi || isHov || isSel)) {
                ctx.font = "700 11px system-ui, sans-serif";
                ctx.textAlign = "center";
                const tw = ctx.measureText(bl.name_tr).width;
                ctx.fillStyle = "rgba(8, 16, 28, 0.90)";
                ctx.beginPath();
                ctx.roundRect(bx - tw * 0.5 - 6, by - br - 22, tw + 12, 18, 4);
                ctx.fill();
                ctx.fillStyle = col;
                ctx.fillText(bl.name_tr, bx, by - br - 9);
              }
            }
          }
        }
      }
      ctx.restore();
    }

    hitTestBuilding(sx, sy, cam, w, h) {
      if (!this.gazetteer || cam.zoom < 14.0) return null;
      const sizePx = Math.min(w, h) * cam.zoom;
      const entries = this.gazetteer.entries || [];
      for (let i = 0; i < entries.length; i++) {
        const poi = entries[i];
        if (poi.is_earth_city || !poi.urban_class) continue;
        const n = polarToNorm(poi.r_norm, poi.theta_deg);
        const s = normToScreen(n.u, n.v, cam, w, h);
        if (Math.hypot(sx - s.x, sy - s.y) > 0.0085 * sizePx) continue;
        const bp = this.getBlueprint(poi);
        if (!bp) continue;
        const lx = (sx - s.x) / sizePx;
        const ly = (sy - s.y) / sizePx;
        let best = null;
        let bestD = 1e9;
        for (let b = 0; b < bp.buildings.length; b++) {
          const bl = bp.buildings[b];
          const lyAdj = ly + Math.max(bl.w, bl.h) * 0.22;
          const hitR = Math.max(bl.w, bl.h) * 1.02;
          const d = Math.hypot(lx - bl.x, lyAdj - bl.y);
          if (d <= hitR && d < bestD) { bestD = d; best = bl; }
        }
        if (best) return { poi, building: best, blueprint: bp };
      }
      return null;
    }

    drawHorizonFog(ctx, cam, w, h, enabled) {
      if (!enabled) return;
      const c = normToScreen(0.5, 0.5, cam, w, h);
      const sizePx = Math.min(w, h) * cam.zoom;
      const rFarOut = 0.422 * R_UNIT_NORM * sizePx;
      const rEdge = 1.6 * R_UNIT_NORM * sizePx;
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, w, h);
      ctx.arc(c.x, c.y, rFarOut, 0, Math.PI * 2, true);
      const grd = ctx.createRadialGradient(c.x, c.y, rFarOut * 0.96, c.x, c.y, Math.min(rEdge, rFarOut * 2.2));
      grd.addColorStop(0.0, "rgba(18, 28, 44, 0.0)");
      grd.addColorStop(0.08, "rgba(22, 30, 44, 0.72)");
      grd.addColorStop(0.55, "rgba(14, 20, 32, 0.86)");
      grd.addColorStop(1.0, "rgba(10, 14, 24, 0.92)");
      ctx.fillStyle = grd;
      ctx.fill("evenodd");
      if ((!cam.layers || cam.layers.labels !== false) && cam.zoom < 4.0) {
        ctx.font = "700 13px Georgia, serif";
        ctx.textAlign = "center";
        ctx.fillStyle = "rgba(232, 217, 124, 0.88)";
        ctx.fillText("FAR LANDS ÖTESİ · İNSANLIK TARAFINDAN BİLİNMEYEN UFUK", c.x, c.y - rFarOut - 22);
        ctx.fillText("74.000.000 KM — CİHAZSIZ ULAŞILMASI ONYILLAR SÜRER", c.x, c.y + rFarOut + 26);
      }
      ctx.restore();
    }

    drawScaleBar(ctx, w, h, cam) {
      if (w <= 820 && (cam.codexOpen || cam.drawerOpen || cam.rulerMode)) return;
      const rCenter = Math.hypot((cam.camX - 0.5) / R_UNIT_NORM, (cam.camY - 0.5) / R_UNIT_NORM);
      const kmPerPx = localKmPerNormUnit(rCenter) / (Math.min(w, h) * cam.zoom);
      const targetKm = kmPerPx * 105;
      const nice = [0.001, 0.002, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000, 250000, 500000, 1000000, 2500000, 5000000, 10000000, 25000000, 50000000];
      let chosen = nice[nice.length - 1];
      for (let i = 0; i < nice.length; i++) {
        if (nice[i] >= targetKm * 0.6) { chosen = nice[i]; break; }
      }
      const barPx = Math.max(48, Math.min(w <= 480 ? 116 : 168, chosen / kmPerPx));
      const lbl = chosen >= 1e6 ? `${(chosen / 1e6).toFixed(chosen % 1e6 === 0 ? 0 : 1)} Milyon km` : chosen >= 1 ? `${Math.round(chosen).toLocaleString("tr-TR")} km` : `${Math.round(chosen * 1000)} m`;

      const x0 = w > 820 && cam.drawerOpen ? 382 : 20;
      const y0 = h - 24;
      ctx.save();
      ctx.fillStyle = "rgba(8, 17, 30, 0.80)";
      ctx.strokeStyle = "rgba(232, 212, 130, 0.28)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(x0 - 8, y0 - 22, barPx + 20, 32, 9);
      ctx.fill();
      ctx.stroke();
      ctx.strokeStyle = "#e8d482";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(x0, y0 - 2);
      ctx.lineTo(x0, y0 + 3);
      ctx.lineTo(x0 + barPx, y0 + 3);
      ctx.lineTo(x0 + barPx, y0 - 2);
      ctx.stroke();
      ctx.font = "600 11px ui-monospace, Menlo, monospace";
      ctx.fillStyle = "#eef3f8";
      ctx.textAlign = "left";
      ctx.fillText(lbl, x0 + 2, y0 - 6);
      ctx.restore();
    }

    drawMinimap(ctx, w, h, cam, rasterSrc) {
      if (w < 960 || cam.zoom < 1.8 || cam.codexOpen) {
        this._miniRect = null;
        return;
      }
      const sz = 108;
      const x0 = w - sz - 16;
      const y0 = 68;
      ctx.save();
      ctx.fillStyle = "rgba(8, 17, 30, 0.86)";
      ctx.strokeStyle = "rgba(232, 212, 130, 0.48)";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(x0 - 3, y0 - 3, sz + 6, sz + 6, 10);
      ctx.fill();
      ctx.stroke();
      if (rasterSrc) ctx.drawImage(rasterSrc, x0, y0, sz, sz);
      const sizePx = Math.min(w, h) * cam.zoom;
      const uSpan = w / sizePx;
      const vSpan = h / sizePx;
      const rx = x0 + (cam.camX - uSpan * 0.5) * sz;
      const ry = y0 + (cam.camY - vSpan * 0.5) * sz;
      ctx.strokeStyle = "#67d4ea";
      ctx.lineWidth = 1.6;
      ctx.strokeRect(Math.max(x0, rx), Math.max(y0, ry), Math.max(4, Math.min(sz, uSpan * sz)), Math.max(4, Math.min(sz, vSpan * sz)));
      ctx.restore();
      this._miniRect = { x0, y0, sz };
    }

    minimapClickToNorm(sx, sy) {
      if (!this._miniRect) return null;
      const { x0, y0, sz } = this._miniRect;
      if (sx < x0 || sx > x0 + sz || sy < y0 || sy > y0 + sz) return null;
      return { u: (sx - x0) / sz, v: (sy - y0) / sz };
    }
  }

  global.CityMicroEngine = CityMicroEngine;
  global.TEN_HORIZONS_METRICS = { rNormToKm, computeTravelMetrics };
})(window);
