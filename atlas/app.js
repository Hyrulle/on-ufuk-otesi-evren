/* ==========================================================================
   On Ufuk Ötesi (Beyond The Ten Horizons) — Etkileşimli Kadim Dünya Atlası
   ========================================================================== */

(() => {
  "use strict";

  const FRAME_RATIO = 120.0 / 8192.0;
  const R_UNIT_NORM = 0.5 * (1.0 - 2.0 * FRAME_RATIO);

  const CAT_NAMES_TR = {
    continent: "Kıta / Ana Bölge",
    megabuild: "Şehir / Liman / Anıt",
    ruin: "Yıkılmış Harabe Şehir",
    port: "Liman Kenti",
    fortress: "Sınır Hisarı",
    prison: "Kale / Zindan",
    anomaly: "Bozulma / Harabe",
    gate: "Kapı / Katlama Geçidi",
    ocean: "Okyanus / Hiçlik",
    micro_story: "Kasaba / Keşif Noktası",
  };

  const CAT_COLORS = {
    continent: "#e8d482",
    megabuild: "#f5b951",
    ruin: "#98a9a0",
    port: "#58b8d9",
    fortress: "#d99252",
    prison: "#de6b60",
    anomaly: "#e2a45c",
    gate: "#5ec498",
    ocean: "#67d4ea",
    micro_story: "#e6a667",
  };

  const canvas = document.getElementById("mapCanvas");
  const ctx = canvas.getContext("2d");
  const micro = new window.CityMicroEngine();

  const state = {
    gazetteer: { rings: [], entries: [], mysterious_figures: [] },
    filtered: [],
    filteredSet: new Set(),
    filteredFigures: [],
    enigmaTier: "all",
    selectedId: null,
    hoveredId: null,
    hoveredBuilding: null,
    selectedBuilding: null,
    highlightCharId: null,
    activeRing: 0,
    drawerOpen: false,
    codexOpen: false,
    layers: { labels: true, rings: true, pins: true, earth: true },
    fogEnabled: false,
    rulerMode: false,
    rulerPts: [],
    camX: 0.5,
    camY: 0.5,
    zoom: 1.0,
    minZoom: 0.88,
    maxZoom: 18000.0,
    dragging: false,
    dragStartX: 0,
    dragStartY: 0,
    dragMoved: false,
    pointers: new Map(),
    lastPinchDist: 0,
    rasterImg: null,
    labelsOverlayImg: null,
    fallbackCanvas: null,
    animFrame: 0,
  };

  const prefersReducedMotion = () =>
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function polarToNorm(rNorm, thetaDeg) {
    const rad = (thetaDeg * Math.PI) / 180.0;
    return {
      u: 0.5 + rNorm * R_UNIT_NORM * Math.cos(rad),
      v: 0.5 + rNorm * R_UNIT_NORM * Math.sin(rad),
    };
  }

  function bestDetailZoomForPoi(poi) {
    if (!poi) return 64;
    const pt = polarToNorm(poi.r_norm, poi.theta_deg);
    const atlasMap = window.ATLAS_TILES || window.TP_TILES;
    if (atlasMap) {
      const checkZ = (z) => {
        const set = atlasMap[z];
        if (!set) return false;
        const g = 1 << z;
        const tx = Math.max(0, Math.min(g - 1, Math.floor(pt.u * g)));
        const ty = Math.max(0, Math.min(g - 1, Math.floor(pt.v * g)));
        return set.has(`${tx}_${ty}`);
      };
      if (checkZ(14)) return 3600;
      if (checkZ(13)) return 2200;
      if (checkZ(12)) return 1400;
      if (checkZ(11)) return 920;
      if (checkZ(10)) return 520;
      if (checkZ(9)) return 320;
      if (checkZ(8)) return 180;
      if (checkZ(7)) return 110;
      if (checkZ(6)) return 64;
    }
    return poi.urban_class === "collapsed_ruin" ? 220 : 64;
  }

  function normToScreen(u, v) {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    const baseSize = Math.min(w, h) * state.zoom;
    return {
      x: w * 0.5 + (u - state.camX) * baseSize,
      y: h * 0.5 + (v - state.camY) * baseSize,
      baseSize,
    };
  }

  function screenToNorm(sx, sy) {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    const baseSize = Math.min(w, h) * state.zoom;
    const u = state.camX + (sx - w * 0.5) / baseSize;
    const v = state.camY + (sy - h * 0.5) / baseSize;
    const dx = (u - 0.5) / R_UNIT_NORM;
    const dz = (v - 0.5) / R_UNIT_NORM;
    return { u, v, rNorm: Math.hypot(dx, dz), thetaDeg: (Math.atan2(dz, dx) * 180.0) / Math.PI };
  }

  function detectRing(rNorm) {
    const rings = state.gazetteer.rings || [];
    for (let i = 0; i < rings.length; i++) {
      if (rNorm >= rings[i].r_in && rNorm <= rings[i].r_out) return rings[i];
    }
    return rings[rings.length - 1] || { ring: 10, name_tr: "10. Halka" };
  }

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function buildProceduralFallback() {
    const N = 512;
    const fc = document.createElement("canvas");
    fc.width = N;
    fc.height = N;
    const g = fc.getContext("2d");
    const cx = N * 0.5;
    const cy = N * 0.5;
    const fpx = N * FRAME_RATIO;
    const ru = 0.5 * (N - 2 * fpx);
    g.fillStyle = "#0b1e3d";
    g.fillRect(0, 0, N, N);
    const bands = [
      [0.890, "#0a1c3a"], [0.712, "#d9be5a"], [0.654, "#081833"], [0.614, "#699c62"],
      [0.526, "#084c96"], [0.428, "#5e7d58"], [0.336, "#06478f"], [0.258, "#315b38"],
      [0.244, "#054f9d"], [0.122, "#e6f0f2"], [0.110, "#054c96"],
    ];
    for (const [r, col] of bands) {
      g.beginPath();
      g.arc(cx, cy, ru * r, 0, Math.PI * 2);
      g.fillStyle = col;
      g.fill();
    }
    g.strokeStyle = "#b9ad1d";
    g.lineWidth = fpx * 2;
    g.strokeRect(0, 0, N, N);
    state.fallbackCanvas = fc;
  }

  function resizeCanvas() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    requestDraw();
  }

  function requestDraw() {
    if (!state.animFrame) {
      state.animFrame = requestAnimationFrame(() => {
        state.animFrame = 0;
        draw();
      });
    }
  }

  function drawCroppedWorldImg(img, tl, sizePx, w, h, alpha) {
    const iw = img.naturalWidth || img.width;
    const ih = img.naturalHeight || img.height;
    if (!iw || !ih || sizePx <= 0) return;
    const u0 = Math.max(0, (0 - tl.x) / sizePx);
    const v0 = Math.max(0, (0 - tl.y) / sizePx);
    const u1 = Math.min(1, (w - tl.x) / sizePx);
    const v1 = Math.min(1, (h - tl.y) / sizePx);
    if (u1 <= u0 || v1 <= v0) return;
    const sx = u0 * iw;
    const sy = v0 * ih;
    const sw = (u1 - u0) * iw;
    const sh = (v1 - v0) * ih;
    const dx = tl.x + u0 * sizePx;
    const dy = tl.y + v0 * sizePx;
    const dw = (u1 - u0) * sizePx;
    const dh = (v1 - v0) * sizePx;
    ctx.save();
    if (alpha < 1) ctx.globalAlpha = alpha;
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = state.dragging ? "low" : "high";
    ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh);
    ctx.restore();
  }

  function draw() {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    ctx.fillStyle = "#060e1a";
    ctx.fillRect(0, 0, w, h);

    // 1. Base Overview (cropped strictly to visible rect!) + Viewport-Only Tile Pyramid
    const tl = normToScreen(0, 0);
    const sizePx = tl.baseSize;
    const baseSrc = state.rasterImg || state.fallbackCanvas;
    if (baseSrc && state.zoom < 12) {
      drawCroppedWorldImg(baseSrc, tl, sizePx, w, h, 1.0);
    }
    const tilesCovered = micro.tiles.draw(ctx, state, w, h, requestDraw);
    if (!tilesCovered && baseSrc && state.zoom >= 12) {
      drawCroppedWorldImg(baseSrc, tl, sizePx, w, h, 1.0);
      micro.tiles.draw(ctx, state, w, h, requestDraw);
    }

    if (state.layers.labels && state.labelsOverlayImg && state.zoom < 22) {
      const alpha = state.zoom <= 10 ? 1.0 : Math.max(0, (22 - state.zoom) / 12);
      drawCroppedWorldImg(state.labelsOverlayImg, tl, sizePx, w, h, alpha);
    }

    const center = normToScreen(0.5, 0.5);
    const rUnitPx = sizePx * R_UNIT_NORM;

    // 2. Optional Ring Boundary Guides
    if (state.layers.rings && (state.gazetteer.rings || []).length) {
      ctx.save();
      for (const rm of state.gazetteer.rings) {
        const isHi = state.activeRing === rm.ring;
        if (rm.r_out <= 1.02) {
          ctx.beginPath();
          ctx.arc(center.x, center.y, rm.r_out * rUnitPx, 0, Math.PI * 2);
          ctx.strokeStyle = isHi
            ? "rgba(232, 217, 124, 0.85)"
            : rm.ring >= 4
            ? "rgba(214, 108, 108, 0.25)"
            : "rgba(140, 198, 232, 0.22)";
          ctx.lineWidth = isHi ? 2.2 : 1.0;
          ctx.setLineDash(isHi ? [] : [5, 6]);
          ctx.stroke();
        }
      }
      ctx.restore();
    }

    // 3. Transparent City Crest Labels & Baked-Building Selection / Clue Rings (Zero pop-in polygons!)
    micro.drawCityOverlays(
      ctx,
      state,
      w,
      h,
      state.hoveredBuilding ? state.hoveredBuilding.building.id : null,
      state.selectedBuilding ? state.selectedBuilding.building.id : null,
      state.highlightCharId
    );

    // 4. Epistemological Horizon Fog beyond Far Lands (Rings 5–10 Uncharted)
    micro.drawHorizonFog(ctx, state, w, h, state.fogEnabled);

    // 5. Interactive POI & Ring 1 Modern Earth City Pins
    if (state.layers.pins && state.zoom < 40) {
      const filteredSet = state.filteredSet;
      const entries = state.gazetteer.entries;
      for (let i = 0; i < entries.length; i++) {
        const e = entries[i];
        if (e.is_earth_city && !state.layers.earth) continue;
        if (e.is_earth_city && state.zoom < 3.6 && state.selectedId !== e.id) continue;
        if (e.is_secondary_city && state.zoom < 2.2 && state.selectedId !== e.id && state.filtered.length > 80) continue;

        const isMatch = filteredSet.has(e.id);
        if (!isMatch && state.zoom < 2.5) continue;
        if (e.map_tier === 3 && state.zoom < 1.55 && state.selectedId !== e.id && state.filtered.length > 60) continue;

        const u = e._u !== undefined ? e._u : polarToNorm(e.r_norm, e.theta_deg).u;
        const v = e._v !== undefined ? e._v : polarToNorm(e.r_norm, e.theta_deg).v;
        const s = normToScreen(u, v);
        if (s.x < -30 || s.y < -30 || s.x > w + 30 || s.y > h + 30) continue;

        const isSel = state.selectedId === e.id;
        const isHov = state.hoveredId === e.id;
        const fadeBaked = e.urban_class && state.zoom > 10 ? Math.max(0.08, 1 - (state.zoom - 10) / 16) : 1.0;

        const baseR = e.is_earth_city ? 2.8 : e.map_tier === 1 ? 5.0 : e.map_tier === 2 ? 4.0 : 3.0;
        const r = isSel ? baseR + 2.8 : isHov ? baseR + 1.8 : baseR;

        ctx.save();
        ctx.globalAlpha = (isMatch ? 0.94 : 0.24) * fadeBaked;

        if (isSel || isHov) {
          ctx.beginPath();
          ctx.arc(s.x, s.y, r + 5.0, 0, Math.PI * 2);
          ctx.strokeStyle = isSel ? "#e8d97c" : "#67d4ea";
          ctx.lineWidth = isSel ? 2.0 : 1.4;
          ctx.stroke();
        }

        ctx.beginPath();
        ctx.arc(s.x, s.y, r, 0, Math.PI * 2);
        ctx.fillStyle = e.is_earth_city ? "#8ee2ff" : CAT_COLORS[e.category] || "#e8d97c";
        ctx.fill();
        ctx.lineWidth = 1.2;
        ctx.strokeStyle = "#08121e";
        ctx.stroke();

        const showEarthLabel = e.is_earth_city && state.zoom >= 5.2 && (e.earth_kind === "metropolis" || e.earth_kind === "strait" || state.zoom >= 8.5);
        if (state.layers.labels && (isSel || isHov || showEarthLabel)) {
          ctx.globalAlpha = 0.96;
          ctx.font = e.is_earth_city ? "600 11px system-ui, sans-serif" : "600 12px system-ui, sans-serif";
          const lbl = e.name_tr.split("—")[0].trim();
          const tw = ctx.measureText(lbl).width;
          const bx = s.x - tw * 0.5 - 5;
          const by = s.y - r - 22;
          ctx.fillStyle = "rgba(8, 17, 30, 0.88)";
          ctx.strokeStyle = isSel ? "rgba(232,217,124,0.85)" : "rgba(159,178,200,0.35)";
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.roundRect(bx, by, tw + 10, 18, 5);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = isSel ? "#e8d97c" : e.is_earth_city ? "#b8efff" : "#eef3f8";
          ctx.fillText(lbl, bx + 5, by + 13);
        }
        ctx.restore();
      }
    }

    // 6. Distance & Travel-Time Ruler Overlay
    if (state.rulerPts.length > 0) {
      ctx.save();
      const s0 = normToScreen(state.rulerPts[0].u, state.rulerPts[0].v);
      ctx.fillStyle = "#ff6b6b";
      ctx.beginPath();
      ctx.arc(s0.x, s0.y, 6, 0, Math.PI * 2);
      ctx.fill();
      if (state.rulerPts.length >= 2) {
        const s1 = normToScreen(state.rulerPts[1].u, state.rulerPts[1].v);
        ctx.strokeStyle = "#ff857a";
        ctx.lineWidth = 2.4;
        ctx.setLineDash([8, 6]);
        ctx.beginPath();
        ctx.moveTo(s0.x, s0.y);
        ctx.lineTo(s1.x, s1.y);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = "#e8d97c";
        ctx.beginPath();
        ctx.arc(s1.x, s1.y, 6, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    // 7. Physical Scale Bar & Minimap
    micro.drawScaleBar(ctx, w, h, state);
    micro.drawMinimap(ctx, w, h, state, state.rasterImg || state.fallbackCanvas);
  }

  function animateCameraTo(targetU, targetV, targetZoom) {
    targetZoom = Math.min(state.maxZoom, Math.max(state.minZoom, targetZoom));
    if (prefersReducedMotion()) {
      state.camX = targetU;
      state.camY = targetV;
      state.zoom = targetZoom;
      updateBreadcrumb();
      requestDraw();
      return;
    }
    const startX = state.camX;
    const startY = state.camY;
    const startZ = Math.log(state.zoom);
    const endZ = Math.log(targetZoom);
    const t0 = performance.now();
    const dur = 480;
    function step(now) {
      const t = Math.min(1, (now - t0) / dur);
      const ease = 1 - Math.pow(1 - t, 3);
      state.camX = startX + (targetU - startX) * ease;
      state.camY = startY + (targetV - startY) * ease;
      state.zoom = Math.exp(startZ + (endZ - startZ) * ease);
      updateBreadcrumb();
      requestDraw();
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  function updateBreadcrumb() {
    const el = document.getElementById("breadcrumbBar");
    if (!el) return;
    const dx = (state.camX - 0.5) / R_UNIT_NORM;
    const dz = (state.camY - 0.5) / R_UNIT_NORM;
    const rN = Math.hypot(dx, dz);
    const rm = detectRing(rN);
    const km = window.TEN_HORIZONS_METRICS.rNormToKm(rN);
    const kmTxt = km >= 1e6 ? `${(km / 1e6).toFixed(1)}M km` : `${Math.round(km).toLocaleString("tr-TR")} km`;
    const scaleLbl = [
      "Kozmik Ölçek", "Ufuk Ölçeği", "Kıta Ölçeği", "Diyar Ölçeği", "Bölge Ölçeği",
      "Eyalet Ölçeği", "Şehir Ölçeği", "Mahalle Ölçeği", "Cadde Ölçeği", "Sokak Ölçeği",
      "Konak Ölçeği", "Yapı Ölçeği (1 cm : 50 m)", "Avlu Ölçeği (1 cm : 25 m)",
      "Kaya & Cephe Ölçeği (1 cm : 15 m)", "Mikro Yüzey Ölçeği (1 cm : 10 m)"
    ][micro.tiles.activeLevel] || "Bölge Ölçeği";
    const sel = state.selectedId ? state.gazetteer.entries.find((e) => e.id === state.selectedId) : null;
    const cityPart = sel && state.zoom >= 8 ? ` · ${sel.name_tr.split("—")[0].trim()}` : "";
    el.textContent = `Halka ${rm.ring} (${kmTxt})${cityPart} · ${scaleLbl} · ${state.zoom.toFixed(state.zoom >= 10 ? 0 : 1)}×`;
  }

  function selectPoi(id, fly = true, customZoom = null) {
    const entry = state.gazetteer.entries.find((e) => e.id === id);
    if (!entry) return;
    state.selectedId = entry.id;
    state.selectedBuilding = null;
    state.hoveredBuilding = null;
    const tip = document.getElementById("bldgTooltip");
    if (tip) tip.classList.add("hidden");

    try {
      window.history.replaceState(null, "", `#poi=${encodeURIComponent(entry.id)}`);
    } catch (_) {}

    document.querySelectorAll(".poi-item").forEach((el) => {
      el.classList.toggle("selected", el.dataset.id === entry.id);
    });

    const ringObj = state.gazetteer.rings.find((r) => r.ring === entry.ring);
    const badge = document.getElementById("codexRingBadge");
    badge.className = "codex-badge";
    badge.textContent = `${entry.ring}. HALKA` + (entry.ring >= 5 ? " · BİLİNMEYEN UFUK" : entry.is_earth_city ? " · GERÇEK DÜNYA" : "");
    document.getElementById("codexTitleTr").textContent = entry.name_tr;
    document.getElementById("codexTitleEn").textContent =
      entry.label_en + (entry.subtitle_en ? ` — ${entry.subtitle_en}` : "");

    const km = window.TEN_HORIZONS_METRICS.rNormToKm(entry.r_norm);
    const kmStr = km >= 1e6 ? `${(km / 1e6).toFixed(2)} Milyon km` : `${Math.round(km).toLocaleString("tr-TR")} km`;
    document.getElementById("codexCoords").textContent = `R=${entry.r_norm.toFixed(3)} · θ=${entry.theta_deg.toFixed(1)}°`;
    document.getElementById("codexCat").textContent = `${CAT_NAMES_TR[entry.category] || entry.category} · ${entry.substrate === "water" ? "Deniz" : "Kara"}`;
    document.getElementById("codexBiome").textContent = `${kmStr} · ${entry.biome}`;
    document.getElementById("codexStory").textContent = entry.story_tr;
    document.getElementById("codexRingSummary").textContent = ringObj
      ? `${ringObj.name_tr} (${ringObj.scale_km_range || ""}): ${ringObj.summary_tr}`
      : "";

    const visBox = document.getElementById("codexVisualBox");
    const visList = (window.LORE_VISUALS_BY_POI && window.LORE_VISUALS_BY_POI[entry.id]) || [];
    if (visBox && visList.length > 0) {
      const vp = visList[0];
      const vImg = document.getElementById("codexVisualImg");
      const vLink = document.getElementById("codexVisualLink");
      const vTitle = document.getElementById("codexVisualTitle");
      const vCap = document.getElementById("codexVisualCap");
      if (vImg) { vImg.src = vp.web_url; vImg.alt = vp.title_tr || entry.name_tr; }
      if (vLink) { vLink.href = vp.web_url; }
      if (vTitle) { vTitle.textContent = vp.title_tr || ""; }
      if (vCap) { vCap.textContent = vp.caption_tr || ""; }
      visBox.classList.remove("hidden");
    } else if (visBox) {
      visBox.classList.add("hidden");
    }

    const clueBox = document.getElementById("codexClueBox");
    const clues = micro.clueIndex.get(entry.id) || [];
    if (clues.length > 0) {
      clueBox.classList.remove("hidden");
      clueBox.innerHTML = clues
        .map(
          (c) =>
            `<div style="margin-bottom:4px;"><strong style="color:${
              c.figure.status_type === "famous_vanished" ? "#e8d482" : "#67d4ea"
            };">Gizem İpucu — ${escapeHtml(c.figure.name_tr)}:</strong> ${escapeHtml(c.clue.building_name_tr)} (${escapeHtml(
              c.clue.district_name_tr
            )})<br/><span style="color:#d8e2f0;">${escapeHtml(c.clue.clue_tr)}</span></div>`
        )
        .join("");
    } else {
      clueBox.classList.add("hidden");
    }

    document.getElementById("btnStreetZoom").style.display = entry.urban_class ? "inline-flex" : "none";
    openCodex();

    if (fly) {
      const n = polarToNorm(entry.r_norm, entry.theta_deg);
      const zDefault = entry.is_earth_city ? 12.0 : entry.urban_class ? 16.0 : entry.ring <= 3 ? 5.2 : 4.0;
      animateCameraTo(n.u, n.v, customZoom || Math.max(state.zoom, zDefault));
    } else {
      requestDraw();
    }
  }

  function selectBuilding(hit) {
    state.selectedBuilding = hit;
    const { poi, building } = hit;
    const badge = document.getElementById("codexRingBadge");
    badge.className = building.clue ? "codex-badge amber" : "codex-badge";
    badge.textContent = building.clue ? "GİZEMLİ İPUCU BİNASI" : `YAPI · ${poi.ring}. HALKA`;
    document.getElementById("codexTitleTr").textContent = building.name_tr;
    document.getElementById("codexTitleEn").textContent = `${poi.name_tr.split("—")[0].trim()} · ${building.district_tr}`;
    document.getElementById("codexCoords").textContent = `R=${poi.r_norm.toFixed(3)} · θ=${poi.theta_deg.toFixed(1)}°`;
    document.getElementById("codexCat").textContent = building.kind_tr;
    document.getElementById("codexBiome").textContent = `${building.district_tr} · ${(poi.arch_style || "").replace(/_/g, " ")}`;

    const visBoxB = document.getElementById("codexVisualBox");
    if (visBoxB) visBoxB.classList.add("hidden");

    const clueBox = document.getElementById("codexClueBox");
    if (building.clue) {
      const f = building.clue.figure;
      clueBox.classList.remove("hidden");
      clueBox.innerHTML = `<strong style="color:${f.status_type === "famous_vanished" ? "#e8d482" : "#67d4ea"};">${escapeHtml(
        f.name_tr
      )} (${escapeHtml(f.epithet_tr)})</strong><br/><span style="color:#dbe6f5;">${escapeHtml(
        building.clue.clue_tr
      )}</span><br/><em style="color:#9ab0c8;">Bölge: ${escapeHtml(f.known_region_tr)}</em>`;
      document.getElementById("codexStory").textContent = f.legend_tr;
    } else {
      clueBox.classList.add("hidden");
      document.getElementById("codexStory").textContent = `${poi.name_tr} şehrinin ${building.district_tr} mahallesinde, harita üzerine kalıcı olarak işlenmiş ${building.kind_tr} yapısıdır. ${poi.is_coastal ? "Liman rıhtımına ve dalgakıran iskelelerine komşudur." : "Ana kervan bulvarına doğrudan bağlanır."}`;
    }
    document.getElementById("codexRingSummary").textContent = `Üst Şehir: ${poi.name_tr}`;
    openCodex();
    requestDraw();
  }

  function applyFilters() {
    const q = document.getElementById("searchInput").value.trim().toLocaleLowerCase("tr");
    const rVal = parseInt(document.getElementById("ringSelect").value, 10) || 0;
    const cVal = document.getElementById("catSelect").value;

    state.filtered = state.gazetteer.entries.filter((e) => {
      if (e.is_earth_city && !state.layers.earth && rVal !== 1 && !q) return false;
      if (rVal > 0 && e.ring !== rVal) return false;
      if (cVal !== "all" && e.category !== cVal) return false;
      if (!q) return true;
      return (
        e.name_tr.toLocaleLowerCase("tr").includes(q) ||
        e.label_en.toLowerCase().includes(q) ||
        (e.subtitle_en || "").toLowerCase().includes(q) ||
        (e.story_tr || "").toLocaleLowerCase("tr").includes(q) ||
        (e.biome || "").toLowerCase().includes(q)
      );
    });
    state.filteredSet = new Set(state.filtered.map((e) => e.id));

    const listEl = document.getElementById("poiList");
    listEl.innerHTML = "";
    const shown = state.filtered.filter((_, idx) => idx < 180);
    for (const e of shown) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "poi-item" + (state.selectedId === e.id ? " selected" : "");
      btn.dataset.id = e.id;
      const clueTag = micro.clueIndex.has(e.id) ? " · ★ İpucu" : "";
      btn.innerHTML = `
        <div class="poi-item-top">
          <span>Halka ${e.ring} · ${escapeHtml(e.label_en)}</span>
          <span>${e.urban_class ? "Şehir" : "R=" + e.r_norm.toFixed(2)}${clueTag}</span>
        </div>
        <div class="poi-item-tr">${escapeHtml(e.name_tr)}</div>
        <div class="poi-item-meta">${CAT_NAMES_TR[e.category] || e.category} · ${e.is_earth_city ? "Gerçek Dünya" : e.ring >= 5 ? "Bilinmeyen Ufuk" : "Bilinen Bölge"}</div>
      `;
      btn.addEventListener("click", () => {
        if (window.innerWidth <= 820) collapseDrawer();
        selectPoi(e.id, true);
      });
      listEl.appendChild(btn);
    }
    if (state.filtered.length > shown.length) {
      const more = document.createElement("div");
      more.style.cssText = "text-align:center;font-size:11.5px;color:#9ab0c8;padding:6px;";
      more.textContent = `+${state.filtered.length - shown.length} yerleşim daha (aramayla daraltın)`;
      listEl.appendChild(more);
    }
    requestDraw();
  }

  function applyEnigmaFilters() {
    const q = document.getElementById("enigmaSearch").value.trim().toLocaleLowerCase("tr");
    const list = (state.gazetteer.mysterious_figures || []).filter((f) => {
      if (state.enigmaTier !== "all" && f.status_type !== state.enigmaTier) return false;
      if (!q) return true;
      return (
        f.name_tr.toLocaleLowerCase("tr").includes(q) ||
        f.epithet_tr.toLocaleLowerCase("tr").includes(q) ||
        f.legend_tr.toLocaleLowerCase("tr").includes(q) ||
        f.known_region_tr.toLocaleLowerCase("tr").includes(q)
      );
    });
    state.filteredFigures = list;
    const mount = document.getElementById("enigmaList");
    mount.innerHTML = "";
    for (const f of list) {
      const card = document.createElement("div");
      card.className =
        "poi-item enigma-card" +
        (f.status_type === "famous_vanished" ? " famous" : "") +
        (state.highlightCharId === f.id ? " selected" : "");
      const badge = f.status_type === "famous_vanished" ? "ÜNLÜ KAYIP" : "HİÇ DUYULMAMIŞ";
      const clueBtns = (f.rumor_clues || [])
        .map(
          (cl, idx) =>
            `<button class="clue-jump-btn" type="button" data-poi="${escapeHtml(cl.poi_id)}" data-char="${escapeHtml(
              f.id
            )}">İpucu ${idx + 1}: ${escapeHtml(cl.building_name_tr)} (${escapeHtml(cl.district_name_tr)}) →</button>`
        )
        .join("");
      card.innerHTML = `
        <div class="poi-item-top">
          <span style="color:${f.status_type === "famous_vanished" ? "#e8d482" : "#67d4ea"};">${badge}</span>
          <span>${escapeHtml(f.era_tr || "Kayıp")}</span>
        </div>
        <div class="poi-item-tr">${escapeHtml(f.name_tr)}</div>
        <div class="poi-item-meta" style="color:#b8cbe0;">${escapeHtml(f.epithet_tr)}</div>
        <div class="poi-item-meta" style="margin-top:4px;line-height:1.45;">${escapeHtml(f.legend_tr)}</div>
        <div class="clue-chip-list">${clueBtns}</div>
      `;
      card.querySelectorAll(".clue-jump-btn").forEach((b) => {
        b.addEventListener("click", (ev) => {
          ev.stopPropagation();
          state.highlightCharId = b.dataset.char;
          const poiObj = (state.gazetteer.entries || []).find((x) => x.id === b.dataset.poi);
          const zGo = bestDetailZoomForPoi(poiObj);
          try {
            window.history.replaceState(null, "", `#char=${encodeURIComponent(b.dataset.char)}&poi=${encodeURIComponent(b.dataset.poi)}&z=${zGo}`);
          } catch (_) {}
          if (window.innerWidth <= 820) collapseDrawer();
          selectPoi(b.dataset.poi, true, zGo);
          applyEnigmaFilters();
        });
      });
      mount.appendChild(card);
    }
  }

  function closePopover(el) {
    if (!el) return;
    if (typeof el.hidePopover === "function") {
      try { if (el.matches(":popover-open")) el.hidePopover(); } catch (_) {}
    }
    el.classList.remove("is-open");
  }

  function openDrawer() {
    if (window.innerWidth <= 820) closeCodex();
    closePopover(document.getElementById("ringsPopover"));
    closePopover(document.getElementById("toolsPopover"));
    document.getElementById("explorerDrawer").classList.remove("collapsed");
    const bd = document.getElementById("drawerBackdrop");
    if (bd && window.innerWidth <= 960) bd.classList.remove("hidden");
    const btn = document.getElementById("btnToggleDrawer");
    if (btn) {
      btn.classList.add("active");
      btn.setAttribute("aria-expanded", "true");
    }
    state.drawerOpen = true;
    requestDraw();
  }

  function collapseDrawer() {
    document.getElementById("explorerDrawer").classList.add("collapsed");
    const bd = document.getElementById("drawerBackdrop");
    if (bd) bd.classList.add("hidden");
    const btn = document.getElementById("btnToggleDrawer");
    if (btn) {
      btn.classList.remove("active");
      btn.setAttribute("aria-expanded", "false");
    }
    state.drawerOpen = false;
    requestDraw();
  }

  function openCodex() {
    if (window.innerWidth <= 820 && state.drawerOpen) collapseDrawer();
    document.getElementById("codexSheet").classList.remove("hidden");
    state.codexOpen = true;
    requestDraw();
  }

  function closeCodex() {
    document.getElementById("codexSheet").classList.add("hidden");
    state.codexOpen = false;
    requestDraw();
  }

  function findNearestPin(sx, sy) {
    if (!state.layers.pins || state.zoom >= 40) return null;
    const filteredSet = new Set(state.filtered.map((e) => e.id));
    let best = null;
    let bestDist = 18;
    for (const e of state.gazetteer.entries) {
      if (e.is_earth_city && (!state.layers.earth || state.zoom < 3.6)) continue;
      if (!filteredSet.has(e.id) && state.zoom < 2.5) continue;
      const n = polarToNorm(e.r_norm, e.theta_deg);
      const s = normToScreen(n.u, n.v);
      const d = Math.hypot(s.x - sx, s.y - sy);
      if (d < bestDist) { bestDist = d; best = e; }
    }
    return best;
  }

  function updateRulerCard() {
    const card = document.getElementById("rulerCard");
    const txt = document.getElementById("rulerText");
    const met = document.getElementById("rulerMetrics");
    if (!state.rulerMode) { card.classList.add("hidden"); return; }
    card.classList.remove("hidden");
    if (state.rulerPts.length === 0) {
      txt.innerHTML = "Ölçüm Modu Aktif — Haritada <strong>1. noktayı</strong> tıklayın.";
      met.innerHTML = "";
    } else if (state.rulerPts.length === 1) {
      txt.innerHTML = "Şimdi <strong>2. noktayı</strong> tıklayın (ör. Far Lands duvarı veya başka bir kıta).";
      met.innerHTML = "";
    } else {
      const m = window.TEN_HORIZONS_METRICS.computeTravelMetrics(state.rulerPts[0], state.rulerPts[1]);
      txt.innerHTML = `Gerçek Mesafe: <strong>${m.kmLabel}</strong>${m.beyondKnown ? " · <em>(İnsanlığın bilmediği ufuk!)</em>" : ""}`;
      met.innerHTML = `<span>Kalyon/Kervan: ${m.conventional}</span><span>Kızıl Alt-Boyut (1:32): ${m.foldSubspace}</span><span>Uzay-Büküm Cihazı: ${m.phaseDrive}</span>`;
    }
  }

  function updateTelemetry(sx, sy) {
    const pt = screenToNorm(sx, sy);
    const rm = detectRing(pt.rNorm);
    const km = window.TEN_HORIZONS_METRICS.rNormToKm(pt.rNorm);
    const kmStr = km >= 1e6 ? `${(km / 1e6).toFixed(1)}M km` : `${Math.round(km).toLocaleString("tr-TR")} km`;
    document.getElementById("telemetryBar").textContent =
      `R:${pt.rNorm.toFixed(3)} · ${kmStr} · Halka ${rm.ring} · ${state.zoom.toFixed(state.zoom >= 10 ? 0 : 1)}×`;
    updateBreadcrumb();
  }

  function bindInteractions() {
    window.addEventListener("resize", resizeCanvas);
    if (window.visualViewport) {
      window.visualViewport.addEventListener("resize", resizeCanvas);
    }

    // Progressive fallback for browsers lacking native Popover API
    if (!Object.hasOwn(HTMLElement.prototype, "popover")) {
      document.querySelectorAll("[popovertarget]").forEach((btn) => {
        btn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const id = btn.getAttribute("popovertarget");
          const pop = document.getElementById(id);
          if (!pop) return;
          const willOpen = !pop.classList.contains("is-open");
          document.querySelectorAll("[popover].is-open").forEach((p) => p.classList.remove("is-open"));
          if (willOpen) pop.classList.add("is-open");
        });
      });
      document.addEventListener("click", (ev) => {
        document.querySelectorAll("[popover].is-open").forEach((pop) => {
          if (!pop.contains(ev.target)) pop.classList.remove("is-open");
        });
      });
    }

    let _lastTeleAt = 0;
    const updateTelemetryThrottled = (sx, sy) => {
      const now = performance.now();
      if (now - _lastTeleAt < 65) return;
      _lastTeleAt = now;
      updateTelemetry(sx, sy);
    };

    canvas.addEventListener("wheel", (ev) => {
      ev.preventDefault();
      const rect = canvas.getBoundingClientRect();
      const sx = ev.clientX - rect.left;
      const sy = ev.clientY - rect.top;
      const before = screenToNorm(sx, sy);
      const factor = Math.exp(-ev.deltaY * 0.0016);
      state.zoom = Math.min(state.maxZoom, Math.max(state.minZoom, state.zoom * factor));
      const w = canvas.clientWidth;
      const h = canvas.clientHeight;
      const baseSize = Math.min(w, h) * state.zoom;
      state.camX = before.u - (sx - w * 0.5) / baseSize;
      state.camY = before.v - (sy - h * 0.5) / baseSize;
      updateTelemetryThrottled(sx, sy);
      requestDraw();
    }, { passive: false });

    canvas.addEventListener("pointerdown", (ev) => {
      canvas.setPointerCapture(ev.pointerId);
      state.pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
      if (state.pointers.size === 1) {
        state.dragging = true;
        state.dragMoved = false;
        state.dragStartX = ev.clientX;
        state.dragStartY = ev.clientY;
      } else if (state.pointers.size === 2) {
        const pts = Array.from(state.pointers.values());
        state.lastPinchDist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      }
    });

    canvas.addEventListener("pointermove", (ev) => {
      const rect = canvas.getBoundingClientRect();
      const sx = ev.clientX - rect.left;
      const sy = ev.clientY - rect.top;
      if (!state.dragging) updateTelemetryThrottled(sx, sy);

      if (state.pointers.has(ev.pointerId)) {
        const prev = state.pointers.get(ev.pointerId);
        const dx = ev.clientX - prev.x;
        const dy = ev.clientY - prev.y;
        state.pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
        if (state.pointers.size === 1 && state.dragging) {
          if (Math.hypot(ev.clientX - state.dragStartX, ev.clientY - state.dragStartY) > 5) state.dragMoved = true;
          const baseSize = Math.min(canvas.clientWidth, canvas.clientHeight) * state.zoom;
          state.camX -= dx / baseSize;
          state.camY -= dy / baseSize;
          requestDraw();
        } else if (state.pointers.size === 2) {
          state.dragMoved = true;
          const pts = Array.from(state.pointers.values());
          const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
          const midX = (pts[0].x + pts[1].x) * 0.5 - rect.left;
          const midY = (pts[0].y + pts[1].y) * 0.5 - rect.top;
          if (state.lastPinchDist > 10) {
            const before = screenToNorm(midX, midY);
            state.zoom = Math.min(state.maxZoom, Math.max(state.minZoom, state.zoom * (dist / state.lastPinchDist)));
            const w = canvas.clientWidth;
            const h = canvas.clientHeight;
            const baseSize = Math.min(w, h) * state.zoom;
            state.camX = before.u - (midX - w * 0.5) / baseSize;
            state.camY = before.v - (midY - h * 0.5) / baseSize;
            updateBreadcrumb();
            requestDraw();
          }
          state.lastPinchDist = dist;
        }
        return;
      }

      const tip = document.getElementById("bldgTooltip");
      if (ev.pointerType !== "touch" && state.zoom >= 14 && !state.rulerMode) {
        const bHit = micro.hitTestBuilding(sx, sy, state, canvas.clientWidth, canvas.clientHeight);
        state.hoveredBuilding = bHit;
        if (bHit) {
          canvas.style.cursor = "pointer";
          tip.classList.remove("hidden");
          tip.style.left = Math.min(canvas.clientWidth - 260, sx + 14) + "px";
          tip.style.top = Math.max(12, sy - 10) + "px";
          tip.innerHTML = `<strong>${escapeHtml(bHit.building.name_tr)}</strong><span>${escapeHtml(bHit.building.district_tr)} · ${escapeHtml(
            bHit.building.kind_tr
          )}${bHit.building.clue ? " · ★ " + escapeHtml(bHit.building.clue.figure.name_tr) : ""}</span>`;
          requestDraw();
          return;
        }
      } else {
        state.hoveredBuilding = null;
      }
      tip.classList.add("hidden");

      const hit = findNearestPin(sx, sy);
      const hid = hit ? hit.id : null;
      if (hid !== state.hoveredId) {
        state.hoveredId = hid;
        canvas.style.cursor = state.rulerMode ? "crosshair" : hid ? "pointer" : "grab";
        requestDraw();
      }
    });

    const endPointer = (ev) => {
      if (state.pointers.size === 1 && !state.dragMoved) {
        const rect = canvas.getBoundingClientRect();
        const sx = ev.clientX - rect.left;
        const sy = ev.clientY - rect.top;
        const mini = micro.minimapClickToNorm(sx, sy);
        if (mini) {
          animateCameraTo(mini.u, mini.v, state.zoom);
        } else if (state.rulerMode) {
          const p = screenToNorm(sx, sy);
          if (state.rulerPts.length >= 2) state.rulerPts = [];
          state.rulerPts.push({ u: p.u, v: p.v });
          updateRulerCard();
          requestDraw();
        } else {
          const bHit = state.zoom >= 14 ? micro.hitTestBuilding(sx, sy, state, canvas.clientWidth, canvas.clientHeight) : null;
          if (bHit) {
            selectBuilding(bHit);
          } else {
            const hit = findNearestPin(sx, sy);
            if (hit) selectPoi(hit.id, true);
          }
        }
      }
      state.pointers.delete(ev.pointerId);
      if (state.pointers.size === 0) state.dragging = false;
    };
    canvas.addEventListener("pointerup", endPointer);
    canvas.addEventListener("pointercancel", endPointer);

    document.getElementById("tabPoi").addEventListener("click", () => {
      document.getElementById("tabPoi").classList.add("active");
      document.getElementById("tabEnigma").classList.remove("active");
      document.getElementById("panePoi").classList.remove("hidden");
      document.getElementById("paneEnigma").classList.add("hidden");
    });
    document.getElementById("tabEnigma").addEventListener("click", () => {
      document.getElementById("tabEnigma").classList.add("active");
      document.getElementById("tabPoi").classList.remove("active");
      document.getElementById("paneEnigma").classList.remove("hidden");
      document.getElementById("panePoi").classList.add("hidden");
      applyEnigmaFilters();
    });

    document.getElementById("searchInput").addEventListener("input", applyFilters);
    document.getElementById("enigmaSearch").addEventListener("input", applyEnigmaFilters);
    document.getElementById("ringSelect").addEventListener("change", (ev) => {
      jumpToRing(parseInt(ev.target.value, 10) || 0, false);
      applyFilters();
    });
    document.getElementById("catSelect").addEventListener("change", applyFilters);

    const ringsPop = document.getElementById("ringsPopover");
    const toolsPop = document.getElementById("toolsPopover");

    document.querySelectorAll(".ring-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        const rv = parseInt(pill.dataset.ring, 10) || 0;
        document.getElementById("ringSelect").value = String(rv);
        jumpToRing(rv, true);
        applyFilters();
        closePopover(ringsPop);
      });
    });

    const syncLayerUi = (key) => {
      const on = !!state.layers[key];
      document.querySelectorAll(`.chip-toggle[data-layer="${key}"]`).forEach((c) => c.classList.toggle("on", on));
      if (key === "labels") {
        const btn = document.getElementById("btnToggleLabels");
        if (btn) {
          btn.classList.toggle("active", on);
          btn.setAttribute("aria-pressed", String(on));
        }
      }
    };

    const setLayerVisible = (key, visible) => {
      state.layers[key] = !!visible;
      syncLayerUi(key);
      if (key === "earth") applyFilters();
      requestDraw();
    };

    document.querySelectorAll(".chip-toggle[data-layer]").forEach((chip) => {
      chip.addEventListener("click", () => {
        const key = chip.dataset.layer;
        setLayerVisible(key, !state.layers[key]);
      });
    });

    const btnLabels = document.getElementById("btnToggleLabels");
    if (btnLabels) {
      btnLabels.addEventListener("click", () => setLayerVisible("labels", !state.layers.labels));
    }

    document.querySelectorAll(".chip-toggle[data-tier]").forEach((chip) => {
      chip.addEventListener("click", () => {
        state.enigmaTier = chip.dataset.tier;
        document.querySelectorAll(".chip-toggle[data-tier]").forEach((c) => c.classList.toggle("on", c === chip));
        applyEnigmaFilters();
      });
    });

    document.getElementById("btnToggleDrawer").addEventListener("click", () => {
      if (state.drawerOpen) collapseDrawer();
      else openDrawer();
    });
    const btnCloseDrawer = document.getElementById("btnCloseDrawer");
    if (btnCloseDrawer) btnCloseDrawer.addEventListener("click", collapseDrawer);
    const drawerBackdrop = document.getElementById("drawerBackdrop");
    if (drawerBackdrop) drawerBackdrop.addEventListener("click", collapseDrawer);

    document.getElementById("btnToggleRuler").addEventListener("click", (ev) => {
      state.rulerMode = !state.rulerMode;
      state.rulerPts = [];
      ev.currentTarget.classList.toggle("active", state.rulerMode);
      canvas.style.cursor = state.rulerMode ? "crosshair" : "grab";
      updateRulerCard();
      closePopover(toolsPop);
      requestDraw();
    });

    document.getElementById("btnToggleFog").addEventListener("click", (ev) => {
      state.fogEnabled = !state.fogEnabled;
      ev.currentTarget.classList.toggle("active", state.fogEnabled);
      closePopover(toolsPop);
      requestDraw();
    });

    document.getElementById("btnCloseCodex").addEventListener("click", closeCodex);

    document.getElementById("btnFocusPoi").addEventListener("click", () => {
      if (state.selectedId) selectPoi(state.selectedId, true, 16);
    });
    document.getElementById("btnStreetZoom").addEventListener("click", () => {
      if (!state.selectedId) return;
      const poiObj = (state.gazetteer.entries || []).find((x) => x.id === state.selectedId);
      selectPoi(state.selectedId, true, bestDetailZoomForPoi(poiObj));
    });

    const stepPoi = (dir) => {
      if (!state.filtered.length) return;
      const idx = state.filtered.findIndex((e) => e.id === state.selectedId);
      selectPoi(state.filtered[(idx + dir + state.filtered.length) % state.filtered.length].id, true);
    };
    document.getElementById("btnPrevPoi").addEventListener("click", () => stepPoi(-1));
    document.getElementById("btnNextPoi").addEventListener("click", () => stepPoi(1));

    document.getElementById("btnZoomIn").addEventListener("click", () => animateCameraTo(state.camX, state.camY, state.zoom * 1.65));
    document.getElementById("btnZoomOut").addEventListener("click", () => animateCameraTo(state.camX, state.camY, state.zoom / 1.65));
    document.getElementById("btnZoomReset").addEventListener("click", () => jumpToRing(0, true));

    const loreDlg = document.getElementById("loreDialog");
    document.getElementById("btnOpenLore").addEventListener("click", () => {
      closePopover(toolsPop);
      loreDlg.showModal();
    });
    document.getElementById("btnCloseLore").addEventListener("click", () => loreDlg.close());
    loreDlg.addEventListener("click", (ev) => {
      if (ev.target === loreDlg) loreDlg.close();
    });

    document.addEventListener("keydown", (ev) => {
      if (ev.key !== "Escape") return;
      closePopover(ringsPop);
      closePopover(toolsPop);
      if (state.drawerOpen) collapseDrawer();
      else if (state.codexOpen) closeCodex();
    });
  }

  function jumpToRing(ringNum, animate = true) {
    state.activeRing = ringNum;
    document.querySelectorAll(".ring-pill").forEach((p) => {
      p.classList.toggle("active", (parseInt(p.dataset.ring, 10) || 0) === ringNum);
    });
    if (!animate) return;
    if (ringNum === 0) { animateCameraTo(0.5, 0.5, 1.0); return; }
    const zMap = { 1: 6.2, 2: 3.1, 3: 2.3, 4: 2.0, 5: 1.8, 6: 1.65, 7: 1.5, 8: 1.4, 9: 1.12, 10: 1.0 };
    animateCameraTo(0.5, 0.5, zMap[ringNum] || 1.2);
  }

  function loadOverviewBackdrop() {
    const statusEl = document.getElementById("rasterStatus");
    const img4k = new Image();
    img4k.onload = () => {
      state.rasterImg = img4k;
      const tot = state.gazetteer.entries ? state.gazetteer.entries.length : 635;
      const lakes = (state.gazetteer.v6_lakes || []).length || 52;
      if (statusEl) statusEl.textContent = `${tot} Yerleşim · ${lakes} İç Göl`;
      requestDraw();
    };
    img4k.src = "./public/Beyond_The_Ten_Horizons_4K.jpg?v=1001";

    const lblImg = new Image();
    lblImg.onload = () => {
      state.labelsOverlayImg = lblImg;
      requestDraw();
    };
    lblImg.src = "./public/atlas_labels_overlay_4k.webp?v=1001";
  }

  function applyUrlHash() {
    const raw = (window.location.hash || "").replace(/^#/, "");
    if (!raw) return;
    const params = new URLSearchParams(raw);
    const poiId = params.get("poi");
    const charId = params.get("char");
    const zParam = parseFloat(params.get("z") || "0");
    const ringParam = parseInt(params.get("ring") || "0", 10);
    if (charId) {
      state.highlightCharId = charId;
      document.getElementById("tabEnigma").click();
    }
    if (poiId && state.gazetteer.entries.some((e) => e.id === poiId)) {
      selectPoi(poiId, true, zParam > 0 ? Math.min(state.maxZoom, zParam) : null);
    } else if (ringParam >= 1 && ringParam <= 10) {
      document.getElementById("ringSelect").value = String(ringParam);
      jumpToRing(ringParam, true);
      applyFilters();
    }
  }

  async function init() {
    collapseDrawer();
    buildProceduralFallback();
    bindInteractions();
    resizeCanvas();

    const embedded = window.GAZETTEER_DATA || window.TEN_HORIZONS_GAZETTEER;
    if (embedded) {
      state.gazetteer = embedded;
    } else {
      try {
        const resp = await fetch("./public/gazetteer.json?v=1001");
        state.gazetteer = await resp.json();
      } catch (_) {}
    }

    if (state.gazetteer && Array.isArray(state.gazetteer.entries)) {
      for (const e of state.gazetteer.entries) {
        const pt = polarToNorm(e.r_norm, e.theta_deg);
        e._u = pt.u;
        e._v = pt.v;
      }
    }

    micro.bindGazetteer(state.gazetteer);
    applyFilters();
    loadOverviewBackdrop();
    applyUrlHash();
    window.addEventListener("hashchange", applyUrlHash);
  }

  init();
})();
