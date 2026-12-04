/* Luwu Landslide Susceptibility WebGIS — MapLibre GL JS + Chart.js (Zero Backend) */

// ColorBrewer YlOrRd 5-class sequential ramp (colorblind-safe)
const CLASS_COLORS = {
  1: "#ffffb2",
  2: "#fecc5c",
  3: "#fd8d3c",
  4: "#f03b20",
  5: "#bd0026",
};

const CLASS_INK = {
  1: "#1f2428",
  2: "#1f2428",
  3: "#1f2428",
  4: "#fcfbf9",
  5: "#fcfbf9",
};

const CLASS_RGB = {
  1: [255, 255, 178],
  2: [254, 204, 92],
  3: [253, 141, 60],
  4: [240, 59, 32],
  5: [189, 0, 38],
};

const ICON_MOON = '<path d="M13.5 9.8A5.8 5.8 0 0 1 6.2 2.5a5.8 5.8 0 1 0 7.3 7.3Z"/>';
const ICON_SUN = '<circle cx="8" cy="8" r="3"/><path d="M8 1.5v1.8M8 12.7v1.8M1.5 8h1.8M12.7 8h1.8M3.4 3.4l1.3 1.3M11.3 11.3l1.3 1.3M12.6 3.4l-1.3 1.3M4.7 11.3l-1.3 1.3"/>';

const I18N = {
  id: {
    title: "Kerentanan Tanah Longsor Kabupaten Luwu",
    subtitle: "Pemodelan Random Forest (5-Fold Spatial Block CV, resolusi 60 m) untuk 21 kecamatan di Sulawesi Selatan.",
    btnPanel: "Panel",
    btnClosePanel: "Tutup",
    tabLayers: "Layer",
    tabAnalytics: "Model",
    tabStats: "Statistik",
    tabMethod: "Metodologi",
    kpiAuc: "RF Spatial AUC",
    kpiAcc: "Akurasi CV",
    kpiPts: "Titik Longsor",
    kpiHigh: "Tinggi + Sg. Tinggi",
    secPrimary: "Layer Kerentanan",
    layerSusc: "Peta kerentanan longsor (5 kelas)",
    opacityLabel: "Opasitas raster",
    secVector: "Layer Vektor",
    layerLandslides: "Titik longsor historis BNPB (n = 246)",
    layerAdmin: "Batas kecamatan (21 wilayah)",
    layerFaults: "Sesar dan struktur geologi (BNPB)",
    secFactors: "Faktor Pengondisi (Overlay)",
    factorNone: "Tidak aktif (hanya kerentanan)",
    factorSlope: "Kemiringan lereng (Copernicus DEM)",
    factorRain: "Curah hujan tahunan (CHIRPS 2020–24)",
    factorFault: "Proksimitas sesar geologi",
    clickHint: "Klik di mana saja pada wilayah Kabupaten Luwu untuk memeriksa probabilitas longsor, kelas kerentanan, kemiringan, dan elevasi piksel.",
    btnFitLuwu: "Zoom Kab. Luwu",
    btnFitHotspot: "Zoom Zona Longsor",
    chartFiTitle: "Feature Importance",
    fiCaptionShap: "Nilai rata-rata |SHAP| pada 11 faktor pengondisi; faktor paling dominan disorot.",
    fiCaptionGini: "Kontribusi Gini (Mean Decrease Impurity) pada 11 faktor pengondisi; faktor dominan disorot.",
    chartRocTitle: "Kurva ROC (5-Fold Spatial Block CV)",
    secModelComp: "Perbandingan Model & Confusion Matrix",
    colModel: "Model",
    colAcc: "Akurasi",
    secClassDist: "Distribusi Kelas Kab. Luwu",
    secKecTable: "Statistik Luas per Kecamatan",
    kecClickNote: "Klik baris kecamatan untuk zoom ke wilayah tersebut di peta.",
    colKec: "Kecamatan",
    colTotalKm: "km²",
    colHighKm: "T+ST",
    colHighPct: "%",
    colLsCnt: "N",
    legendSusc: "Kelas Kerentanan Longsor",
    legendSuscUnit: "Probabilitas Random Forest (P, 0–1)",
    legendSlope: "Kemiringan Lereng",
    legendSlopeUnit: "Derajat kemiringan (°) · Copernicus DEM",
    legendRain: "Curah Hujan Tahunan",
    legendRainUnit: "Rata-rata 2020–2024 (mm/thn) · CHIRPS",
    legendFault: "Proksimitas Sesar Geologi",
    legendFaultUnit: "Jarak Euclidean ke struktur (km)",
    faultNear: "Dekat (0 km)",
    faultFar: "Jauh (≥15 km)",
    attribution: "Data: BNPB Geoportal · Copernicus DEM GLO-30 · CHIRPS v2.0 · ESA WorldCover 2021 · ISRIC SoilGrids v2.0 · OpenStreetMap · GADM v4.1 · Basemap © OpenStreetMap contributors",
    popPixelTitle: "Inspeksi Piksel (60 m)",
    popLsTitle: "Titik Longsor Historis BNPB",
    popProb: "Probabilitas (P)",
    popClass: "Kelas Kerentanan",
    popSlope: "Kemiringan",
    popElev: "Elevasi",
    popRain: "Curah Hujan",
    popFault: "Jarak ke Sesar",
    popRoad: "Jarak ke Jalan",
    popKec: "Kecamatan",
    popCoord: "Koordinat",
    cmTitle: "Confusion Matrix Random Forest (Spatial OOF, n = 494)",
    cmTn: "TN (Non-Longsor)",
    cmFp: "FP (False Alarm)",
    cmFn: "FN (Terlewat)",
    cmTp: "TP (Longsor)",
    classes: {
      1: "Sangat Rendah",
      2: "Rendah",
      3: "Sedang",
      4: "Tinggi",
      5: "Sangat Tinggi",
    },
  },
  en: {
    title: "Landslide Susceptibility — Luwu Regency",
    subtitle: "Random Forest modeling (5-Fold Spatial Block CV, 60 m grid) across 21 sub-districts in South Sulawesi.",
    btnPanel: "Panel",
    btnClosePanel: "Close",
    tabLayers: "Layers",
    tabAnalytics: "Model",
    tabStats: "Stats",
    tabMethod: "Methods",
    kpiAuc: "RF Spatial AUC",
    kpiAcc: "CV Accuracy",
    kpiPts: "Landslides",
    kpiHigh: "High + Very High",
    secPrimary: "Susceptibility Layer",
    layerSusc: "Landslide susceptibility (5 classes)",
    opacityLabel: "Raster opacity",
    secVector: "Vector Layers",
    layerLandslides: "BNPB historical landslides (n = 246)",
    layerAdmin: "Sub-district boundaries (21 units)",
    layerFaults: "Geological faults / structures (BNPB)",
    secFactors: "Conditioning Factors (Overlay)",
    factorNone: "None (susceptibility only)",
    factorSlope: "Slope angle (Copernicus DEM)",
    factorRain: "Mean annual rainfall (CHIRPS 2020–24)",
    factorFault: "Proximity to geological faults",
    clickHint: "Click anywhere inside Luwu Regency to inspect Random Forest probability, susceptibility class, slope, and elevation.",
    btnFitLuwu: "Fit Luwu Regency",
    btnFitHotspot: "Zoom Landslide Zone",
    chartFiTitle: "Feature Importance",
    fiCaptionShap: "Mean |SHAP| across 11 conditioning factors; dominant predictor highlighted.",
    fiCaptionGini: "Gini (Mean Decrease Impurity) across 11 predictors; dominant predictor highlighted.",
    chartRocTitle: "ROC Curve (5-Fold Spatial Block CV)",
    secModelComp: "Model Comparison & Confusion Matrix",
    colModel: "Model",
    colAcc: "Accuracy",
    secClassDist: "Luwu Regency Class Distribution",
    secKecTable: "Area Statistics by Sub-district",
    kecClickNote: "Click any sub-district row to zoom to that area on the map.",
    colKec: "Sub-district",
    colTotalKm: "km²",
    colHighKm: "H+VH",
    colHighPct: "%",
    colLsCnt: "N",
    legendSusc: "Landslide Susceptibility",
    legendSuscUnit: "Random Forest probability (P, 0–1)",
    legendSlope: "Slope Angle",
    legendSlopeUnit: "Degrees (°) · Copernicus DEM",
    legendRain: "Mean Annual Rainfall",
    legendRainUnit: "2020–2024 mean (mm/yr) · CHIRPS",
    legendFault: "Proximity to Geological Faults",
    legendFaultUnit: "Euclidean distance to structure (km)",
    faultNear: "Near (0 km)",
    faultFar: "Far (≥15 km)",
    attribution: "Data: BNPB Geoportal · Copernicus DEM GLO-30 · CHIRPS v2.0 · ESA WorldCover 2021 · ISRIC SoilGrids v2.0 · OpenStreetMap · GADM v4.1 · Basemap © OpenStreetMap contributors",
    popPixelTitle: "Pixel Inspection (60 m)",
    popLsTitle: "BNPB Historical Landslide",
    popProb: "Probability (P)",
    popClass: "Susceptibility",
    popSlope: "Slope",
    popElev: "Elevation",
    popRain: "Rainfall",
    popFault: "Dist. to Fault",
    popRoad: "Dist. to Road",
    popKec: "Sub-district",
    popCoord: "Coordinates",
    cmTitle: "Random Forest Confusion Matrix (Spatial OOF, n = 494)",
    cmTn: "TN (Non-Landslide)",
    cmFp: "FP (False Alarm)",
    cmFn: "FN (Missed)",
    cmTp: "TP (Landslide)",
    classes: {
      1: "Very Low",
      2: "Low",
      3: "Moderate",
      4: "High",
      5: "Very High",
    },
  },
};

// App State (Light Mode default for editorial-scientific tone)
const state = {
  lang: "id",
  theme: "light",
  fiMode: "shap",
  activeFactor: "none",
  opacity: 0.75,
  metrics: null,
  kecStats: null,
  kecGeojson: null,
  rasterMeta: null,
  lookupCtx: null,
  suscDataUrl: null,
  fiChart: null,
  rocChart: null,
  map: null,
  activePopup: null,
};

const OSM_TILES = ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"];

const BASEMAP_PAINT = {
  light: {
    "raster-saturation": -0.82,
    "raster-brightness-min": 0.12,
    "raster-brightness-max": 1.0,
    "raster-contrast": -0.08,
  },
  dark: {
    "raster-saturation": -0.90,
    "raster-brightness-min": 0.08,
    "raster-brightness-max": 0.48,
    "raster-contrast": 0.18,
  },
};

const SHORT_FEATURE_LABELS = {
  id: {
    dist_road: "Jarak ke Jalan",
    rainfall: "Curah Hujan",
    dist_fault: "Jarak ke Sesar",
    slope: "Kemiringan (°)",
    soil_clay: "Lempung Tanah",
    aspect_cos: "Aspek U-S (cos)",
    curvature: "Kelengkungan",
    dist_river: "Jarak ke Sungai",
    aspect_sin: "Aspek T-B (sin)",
    twi: "TWI",
    lc_forest: "Tutupan Hutan",
  },
  en: {
    dist_road: "Dist. to Roads",
    rainfall: "Annual Rainfall",
    dist_fault: "Dist. to Faults",
    slope: "Slope Angle (°)",
    soil_clay: "Soil Clay",
    aspect_cos: "Aspect (cos)",
    curvature: "Curvature",
    dist_river: "Dist. to Rivers",
    aspect_sin: "Aspect (sin)",
    twi: "TWI",
    lc_forest: "Forest Cover",
  },
};

function t(key) {
  return I18N[state.lang][key] ?? key;
}

function getCssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function formatKecName(raw) {
  if (!raw) return "—";
  return raw.replace(/([a-z])([A-Z])/g, "$1 $2");
}

// Web Mercator projection helper (EPSG:4326 -> EPSG:3857)
function lngLatToMercator(lng, lat) {
  const R = 6378137.0;
  const x = (lng * Math.PI / 180) * R;
  const y = Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI / 180) / 2)) * R;
  return [x, y];
}

function probToClass(p) {
  if (p < 0.2) return 1;
  if (p < 0.4) return 2;
  if (p < 0.6) return 3;
  if (p < 0.8) return 4;
  return 5;
}

// Load lossless lookup_rgb.png and synthesize client-side YlOrRd 5-class raster
// without altering any exported data files on disk.
async function loadLookupAndBuildYlOrRd(meta) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => {
      const lookupCanvas = document.createElement("canvas");
      lookupCanvas.width = meta.width;
      lookupCanvas.height = meta.height;
      const lookupCtx = lookupCanvas.getContext("2d", { willReadFrequently: true });
      lookupCtx.drawImage(img, 0, 0);

      // Build YlOrRd image canvas from exact same pixel probabilities
      const srcData = lookupCtx.getImageData(0, 0, meta.width, meta.height);
      const outCanvas = document.createElement("canvas");
      outCanvas.width = meta.width;
      outCanvas.height = meta.height;
      const outCtx = outCanvas.getContext("2d");
      const outImg = outCtx.createImageData(meta.width, meta.height);
      const s = srcData.data;
      const d = outImg.data;

      for (let i = 0; i < s.length; i += 4) {
        if (s[i + 3] < 128 || s[i] === 255) {
          d[i + 3] = 0;
          continue;
        }
        const cls = probToClass(s[i] / 250.0);
        const rgb = CLASS_RGB[cls];
        d[i] = rgb[0];
        d[i + 1] = rgb[1];
        d[i + 2] = rgb[2];
        d[i + 3] = 255;
      }
      outCtx.putImageData(outImg, 0, 0);
      outCanvas.toBlob((blob) => {
        const url = blob ? URL.createObjectURL(blob) : outCanvas.toDataURL("image/png");
        resolve({ lookupCtx, suscDataUrl: url });
      }, "image/png");
    };
    img.onerror = reject;
    img.src = "data/lookup_rgb.png";
  });
}

function queryPixelAt(lng, lat) {
  if (!state.lookupCtx || !state.rasterMeta) return null;
  const [minX, minY, maxX, maxY] = state.rasterMeta.mercator_bounds;
  const [mx, my] = lngLatToMercator(lng, lat);
  if (mx < minX || mx > maxX || my < minY || my > maxY) return null;

  const col = Math.floor(((mx - minX) / (maxX - minX)) * state.rasterMeta.width);
  const row = Math.floor(((maxY - my) / (maxY - minY)) * state.rasterMeta.height);
  if (col < 0 || col >= state.rasterMeta.width || row < 0 || row >= state.rasterMeta.height) return null;

  const [r, g, b, a] = state.lookupCtx.getImageData(col, row, 1, 1).data;
  if (a < 128 || r === 255) return null;

  const prob = r / 250.0;
  const slope = (g / 250.0) * 60.0;
  const elev = (b / 250.0) * 3500.0;
  return { prob, cls: probToClass(prob), slope, elev };
}

function buildMapStyle(theme) {
  return {
    version: 8,
    sources: {
      basemap: {
        type: "raster",
        tiles: OSM_TILES,
        tileSize: 256,
        attribution: "© OpenStreetMap contributors",
      },
    },
    layers: [
      { id: "basemap", type: "raster", source: "basemap", paint: BASEMAP_PAINT[theme] },
    ],
  };
}

function updateMapVectorTheme() {
  if (!state.map) return;
  const boundary = getCssVar("--map-boundary");
  const structure = getCssVar("--map-structure");
  const ptFill = getCssVar("--map-point-fill");
  const ptStroke = getCssVar("--map-point-stroke");

  if (state.map.getLayer("lyr-admin-line")) {
    state.map.setPaintProperty("lyr-admin-line", "line-color", boundary);
  }
  if (state.map.getLayer("lyr-faults")) {
    state.map.setPaintProperty("lyr-faults", "line-color", structure);
  }
  if (state.map.getLayer("lyr-landslides")) {
    state.map.setPaintProperty("lyr-landslides", "circle-color", ptFill);
    state.map.setPaintProperty("lyr-landslides", "circle-stroke-color", ptStroke);
  }
}

function addProjectLayers(map) {
  const coords = state.rasterMeta.wgs84_corners;

  // Raster overlays (susceptibility uses client-side YlOrRd canvas URL)
  const rasters = [
    { id: "susc", url: state.suscDataUrl || "data/susceptibility.png", visible: document.getElementById("toggle-susc").checked },
    { id: "slope", url: "data/slope.png", visible: state.activeFactor === "slope" },
    { id: "rainfall", url: "data/rainfall.png", visible: state.activeFactor === "rainfall" },
    { id: "dist_fault", url: "data/dist_fault.png", visible: state.activeFactor === "dist_fault" },
  ];

  for (const r of rasters) {
    map.addSource(`src-${r.id}`, {
      type: "image",
      url: r.url,
      coordinates: coords,
    });
    map.addLayer({
      id: `lyr-${r.id}`,
      type: "raster",
      source: `src-${r.id}`,
      layout: { visibility: r.visible ? "visible" : "none" },
      paint: { "raster-opacity": state.opacity, "raster-resampling": "nearest" },
    });
  }

  // Kecamatan polygons (boundaries + invisible hit layer for kecamatan name)
  map.addSource("src-admin", { type: "geojson", data: state.kecGeojson });
  map.addLayer({
    id: "lyr-admin-fill",
    type: "fill",
    source: "src-admin",
    paint: { "fill-color": "#1d5c63", "fill-opacity": 0.005 },
  });
  map.addLayer({
    id: "lyr-admin-line",
    type: "line",
    source: "src-admin",
    layout: { visibility: document.getElementById("toggle-admin").checked ? "visible" : "none" },
    paint: {
      "line-color": getCssVar("--map-boundary"),
      "line-width": 1.0,
      "line-opacity": 0.75,
    },
  });

  // Geological Faults
  map.addSource("src-faults", { type: "geojson", data: "data/faults.geojson" });
  map.addLayer({
    id: "lyr-faults",
    type: "line",
    source: "src-faults",
    layout: { visibility: document.getElementById("toggle-faults").checked ? "visible" : "none" },
    paint: {
      "line-color": getCssVar("--map-structure"),
      "line-width": 1.6,
      "line-dasharray": [4, 3],
      "line-opacity": 0.85,
    },
  });

  // BNPB Landslide Points (charcoal + halo for legibility over YlOrRd)
  map.addSource("src-landslides", { type: "geojson", data: "data/landslides.geojson" });
  map.addLayer({
    id: "lyr-landslides",
    type: "circle",
    source: "src-landslides",
    layout: { visibility: document.getElementById("toggle-landslides").checked ? "visible" : "none" },
    paint: {
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 2.8, 12, 5, 15, 7],
      "circle-color": getCssVar("--map-point-fill"),
      "circle-stroke-color": getCssVar("--map-point-stroke"),
      "circle-stroke-width": 1.15,
      "circle-opacity": 0.9,
    },
  });
}

function initMap() {
  const [w, s, e, n] = state.rasterMeta.wgs84_bounds;
  const map = new maplibregl.Map({
    container: "map",
    style: buildMapStyle(state.theme),
    center: [(w + e) / 2, (s + n) / 2],
    zoom: 9.2,
    attributionControl: false,
  });

  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
  map.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-left");

  map.on("load", () => {
    addProjectLayers(map);
    map.fitBounds([[w, s], [e, n]], { padding: 34, duration: 0 });
  });

  map.on("mouseenter", "lyr-landslides", () => (map.getCanvas().style.cursor = "pointer"));
  map.on("mouseleave", "lyr-landslides", () => (map.getCanvas().style.cursor = ""));

  // Click handler: landslide point first, else pixel lookup
  map.on("click", (ev) => {
    const lsFeatures = map.queryRenderedFeatures(ev.point, { layers: ["lyr-landslides"] });
    if (lsFeatures.length > 0) {
      const p = lsFeatures[0].properties;
      const cls = Number(p.susc_class || probToClass(Number(p.rf_prob)));
      const html = `
        <div class="pop-title">${t("popLsTitle")}</div>
        <div class="pop-row"><span>${t("popKec")}</span><strong>${formatKecName(p.kecamatan)}</strong></div>
        <div class="pop-row"><span>${t("popProb")}</span><strong>${Number(p.rf_prob).toFixed(3)}</strong></div>
        <div class="pop-row"><span>${t("popClass")}</span><span class="pop-badge" style="background:${CLASS_COLORS[cls]};color:${CLASS_INK[cls]}">${I18N[state.lang].classes[cls]}</span></div>
        <div class="pop-row"><span>${t("popSlope")}</span><strong>${p.slope}°</strong></div>
        <div class="pop-row"><span>${t("popElev")}</span><strong>${p.elevation} m</strong></div>
        <div class="pop-row"><span>${t("popRain")}</span><strong>${p.rainfall} mm/thn</strong></div>
        <div class="pop-row"><span>${t("popFault")}</span><strong>${p.dist_fault} m</strong></div>
        <div class="pop-row"><span>${t("popRoad")}</span><strong>${p.dist_road} m</strong></div>
      `;
      if (state.activePopup) state.activePopup.remove();
      state.activePopup = new maplibregl.Popup({ maxWidth: "280px" }).setLngLat(ev.lngLat).setHTML(html).addTo(map);
      return;
    }

    const px = queryPixelAt(ev.lngLat.lng, ev.lngLat.lat);
    if (!px) return;
    const adminFeats = map.queryRenderedFeatures(ev.point, { layers: ["lyr-admin-fill"] });
    const kecName = adminFeats.length ? formatKecName(adminFeats[0].properties.kecamatan) : "Kab. Luwu";
    const html = `
      <div class="pop-title">${t("popPixelTitle")}</div>
      <div class="pop-row"><span>${t("popKec")}</span><strong>${kecName}</strong></div>
      <div class="pop-row"><span>${t("popProb")}</span><strong>${px.prob.toFixed(3)} (${(px.prob * 100).toFixed(1)}%)</strong></div>
      <div class="pop-row"><span>${t("popClass")}</span><span class="pop-badge" style="background:${CLASS_COLORS[px.cls]};color:${CLASS_INK[px.cls]}">${I18N[state.lang].classes[px.cls]}</span></div>
      <div class="pop-row"><span>${t("popSlope")}</span><strong>${px.slope.toFixed(1)}°</strong></div>
      <div class="pop-row"><span>${t("popElev")}</span><strong>${Math.round(px.elev)} m</strong></div>
      <div class="pop-row"><span>${t("popCoord")}</span><strong class="mono">${ev.lngLat.lat.toFixed(4)}, ${ev.lngLat.lng.toFixed(4)}</strong></div>
    `;
    if (state.activePopup) state.activePopup.remove();
    state.activePopup = new maplibregl.Popup({ maxWidth: "270px" }).setLngLat(ev.lngLat).setHTML(html).addTo(map);
  });

  state.map = map;
}

function updateLegend() {
  const titleEl = document.getElementById("legend-title");
  const unitEl = document.getElementById("legend-unit");
  const itemsEl = document.getElementById("legend-items");

  if (state.activeFactor === "none") {
    titleEl.textContent = t("legendSusc");
    unitEl.textContent = t("legendSuscUnit");
    const ranges = { 1: "0.0–0.2", 2: "0.2–0.4", 3: "0.4–0.6", 4: "0.6–0.8", 5: "0.8–1.0" };
    itemsEl.innerHTML = [5, 4, 3, 2, 1].map((c) => `
      <div class="legend-row">
        <span class="legend-left">
          <span class="legend-box" style="background:${CLASS_COLORS[c]}"></span>
          <span>${I18N[state.lang].classes[c]}</span>
        </span>
        <span class="legend-range">${ranges[c]}</span>
      </div>
    `).join("");
  } else if (state.activeFactor === "slope") {
    titleEl.textContent = t("legendSlope");
    unitEl.textContent = t("legendSlopeUnit");
    itemsEl.innerHTML = `
      <div class="legend-gradient" style="background:linear-gradient(90deg,#181830,#9333ea,#f97316,#fef08a)"></div>
      <div class="legend-ticks"><span>0°</span><span>25°</span><span>≥50°</span></div>
    `;
  } else if (state.activeFactor === "rainfall") {
    titleEl.textContent = t("legendRain");
    unitEl.textContent = t("legendRainUnit");
    itemsEl.innerHTML = `
      <div class="legend-gradient" style="background:linear-gradient(90deg,#e0f2fe,#38bdf8,#2563eb,#1e1b4b)"></div>
      <div class="legend-ticks"><span>2,596</span><span>3,450</span><span>4,288</span></div>
    `;
  } else if (state.activeFactor === "dist_fault") {
    titleEl.textContent = t("legendFault");
    unitEl.textContent = t("legendFaultUnit");
    itemsEl.innerHTML = `
      <div class="legend-gradient" style="background:linear-gradient(90deg,#0f172a,#6d28d9,#ec4899,#fde047)"></div>
      <div class="legend-ticks"><span>${t("faultFar")}</span><span>${t("faultNear")}</span></div>
    `;
  }
}

function renderKPIsAndStats() {
  const m = state.metrics;
  const rf = m.models.random_forest;
  const lr = m.models.logistic_regression;

  document.getElementById("kpi-auc").textContent = rf.oof_auc_roc.toFixed(3);
  document.getElementById("kpi-acc").textContent = `${(rf.accuracy * 100).toFixed(1)}%`;
  document.getElementById("kpi-pts").textContent = m.samples.landslide;

  const highPct = (m.class_distribution[3].percent + m.class_distribution[4].percent).toFixed(2);
  document.getElementById("kpi-high").textContent = `${highPct}%`;
  document.getElementById("total-area-tag").textContent = `${m.total_area_km2.toLocaleString("en-US")} km²`;

  const rocNote = document.getElementById("roc-annotation");
  if (rocNote) {
    rocNote.textContent = `Random Forest AUC = ${rf.oof_auc_roc.toFixed(3)} · Logistic Reg. AUC = ${lr.oof_auc_roc.toFixed(3)} (Δ +${(rf.oof_auc_roc - lr.oof_auc_roc).toFixed(3)})`;
  }

  // Model Comparison Table
  const tbody = document.querySelector("#model-comp-table tbody");
  const shortModel = (name) => (name === "Random Forest" ? "RF" : "LogReg");
  tbody.innerHTML = [rf, lr].map((x) => `
    <tr>
      <td title="${x.model}"><strong>${shortModel(x.model)}</strong></td>
      <td class="num">${x.oof_auc_roc.toFixed(3)}</td>
      <td class="num">${(x.accuracy * 100).toFixed(1)}%</td>
      <td class="num">${x.precision.toFixed(2)}</td>
      <td class="num">${x.recall.toFixed(2)}</td>
      <td class="num">${x.f1.toFixed(2)}</td>
    </tr>
  `).join("");

  const cm = rf.confusion_matrix;
  document.getElementById("cm-summary").innerHTML = `
    <div class="cm-title">${t("cmTitle")}</div>
    <div class="cm-grid">
      <div class="cm-cell"><span>${t("cmTn")}</span><strong>${cm.tn}</strong></div>
      <div class="cm-cell"><span>${t("cmFp")}</span><strong>${cm.fp}</strong></div>
      <div class="cm-cell"><span>${t("cmFn")}</span><strong>${cm.fn}</strong></div>
      <div class="cm-cell"><span>${t("cmTp")}</span><strong>${cm.tp}</strong></div>
    </div>
  `;

  // Class Distribution Bars (YlOrRd)
  const barsEl = document.getElementById("class-bars");
  barsEl.innerHTML = m.class_distribution.map((c) => `
    <div class="cbar-item">
      <div class="cbar-head">
        <span>${state.lang === "id" ? c.label_id : c.label_en} (${c.range})</span>
        <span>${c.area_km2.toFixed(1)} km² (${c.percent.toFixed(1)}%)</span>
      </div>
      <div class="cbar-track">
        <div class="cbar-fill" style="width:${Math.max(c.percent, 1.2)}%;background:${CLASS_COLORS[c.class_id]}"></div>
      </div>
    </div>
  `).join("");

  // Kecamatan Table
  const kecTbody = document.querySelector("#kec-table tbody");
  kecTbody.innerHTML = state.kecStats.map((k) => `
    <tr data-kec="${k.kecamatan}" tabindex="0" role="button" aria-label="Zoom ke ${formatKecName(k.kecamatan)}">
      <td title="${formatKecName(k.kecamatan)}">${formatKecName(k.kecamatan)}</td>
      <td class="num">${k.total_km2.toFixed(1)}</td>
      <td class="num">${k.high_vhigh_km2.toFixed(2)}</td>
      <td class="num ${k.high_vhigh_pct >= 5 ? "val-elevated" : ""}">${k.high_vhigh_pct.toFixed(1)}%</td>
      <td class="num">${k.landslide_count}</td>
    </tr>
  `).join("");

  const zoomKec = (tr) => {
    const kname = tr.dataset.kec;
    const feat = state.kecGeojson.features.find((f) => f.properties.kecamatan === kname);
    if (feat && state.map) {
      const bbox = computeGeoJsonBbox(feat.geometry);
      state.map.fitBounds(bbox, { padding: 45, duration: 550 });
      closeMobileDrawer();
    }
  };

  kecTbody.querySelectorAll("tr").forEach((tr) => {
    tr.addEventListener("click", () => zoomKec(tr));
    tr.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        zoomKec(tr);
      }
    });
  });
}

function computeGeoJsonBbox(geom) {
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  const visit = (c) => {
    if (typeof c[0] === "number") {
      if (c[0] < minX) minX = c[0];
      if (c[1] < minY) minY = c[1];
      if (c[0] > maxX) maxX = c[0];
      if (c[1] > maxY) maxY = c[1];
    } else {
      c.forEach(visit);
    }
  };
  visit(geom.coordinates);
  return [[minX, minY], [maxX, maxY]];
}

function renderCharts() {
  if (!state.metrics) return;
  const m = state.metrics;
  const textColor = getCssVar("--chart-text");
  const gridColor = getCssVar("--chart-grid");
  const highlight = getCssVar("--chart-highlight");
  const neutral = getCssVar("--chart-neutral");
  const reference = getCssVar("--chart-reference");
  const fontFamily = "IBM Plex Sans, sans-serif";

  const fiCaption = document.getElementById("fi-caption");
  if (fiCaption) {
    fiCaption.textContent = state.fiMode === "shap" ? t("fiCaptionShap") : t("fiCaptionGini");
  }

  // 1. Feature Importance Chart (Neutral Grey + Single Accent Highlight on Top Predictor)
  if (state.fiChart) state.fiChart.destroy();
  const fiData = [...m.feature_importance].sort((a, b) =>
    state.fiMode === "shap" ? b.mean_abs_shap - a.mean_abs_shap : b.gini_importance - a.gini_importance
  );
  state.fiChart = new Chart(document.getElementById("chart-fi"), {
    type: "bar",
    data: {
      labels: fiData.map((d) => SHORT_FEATURE_LABELS[state.lang][d.feature] || (state.lang === "id" ? d.label_id : d.label_en)),
      datasets: [{
        label: state.fiMode === "shap" ? "Mean |SHAP|" : "Gini (MDI)",
        data: fiData.map((d) => (state.fiMode === "shap" ? d.mean_abs_shap : d.gini_importance)),
        backgroundColor: fiData.map((_, idx) => (idx === 0 ? highlight : neutral)),
        borderRadius: 2,
        barThickness: 13,
      }],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      plugins: { legend: { display: false } },
      scales: {
        x: {
          title: {
            display: true,
            text: state.fiMode === "shap" ? "Mean |SHAP|" : "Gini Importance (MDI)",
            color: textColor,
            font: { family: fontFamily, size: 11 },
          },
          ticks: { color: textColor, font: { family: fontFamily, size: 10.5 } },
          grid: { color: gridColor },
          border: { color: gridColor },
        },
        y: {
          ticks: { color: textColor, font: { family: fontFamily, size: 11 } },
          grid: { display: false },
          border: { color: gridColor },
        },
      },
    },
  });

  // 2. ROC Curve Chart (Single Highlight Solid vs Neutral Dashed vs Reference Dotted)
  if (state.rocChart) state.rocChart.destroy();
  const rf = m.models.random_forest;
  const lr = m.models.logistic_regression;
  state.rocChart = new Chart(document.getElementById("chart-roc"), {
    type: "line",
    data: {
      datasets: [
        {
          label: `Random Forest (AUC ${rf.oof_auc_roc.toFixed(3)})`,
          data: rf.roc_curve.map((p) => ({ x: p.fpr, y: p.tpr })),
          borderColor: highlight,
          borderWidth: 2.2,
          pointRadius: 0,
          tension: 0.1,
        },
        {
          label: `Logistic Reg. (AUC ${lr.oof_auc_roc.toFixed(3)})`,
          data: lr.roc_curve.map((p) => ({ x: p.fpr, y: p.tpr })),
          borderColor: neutral,
          borderDash: [6, 4],
          borderWidth: 1.8,
          pointRadius: 0,
          tension: 0.1,
        },
        {
          label: "Random (0.500)",
          data: [{ x: 0, y: 0 }, { x: 1, y: 1 }],
          borderColor: reference,
          borderDash: [2, 3],
          borderWidth: 1.1,
          pointRadius: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      plugins: {
        legend: {
          labels: {
            color: textColor,
            font: { family: fontFamily, size: 10.5 },
            boxWidth: 16,
            usePointStyle: false,
          },
        },
      },
      scales: {
        x: {
          type: "linear",
          min: 0,
          max: 1,
          title: { display: true, text: "False Positive Rate", color: textColor, font: { family: fontFamily, size: 11 } },
          ticks: { color: textColor, font: { family: fontFamily, size: 10.5 } },
          grid: { color: gridColor },
          border: { color: gridColor },
        },
        y: {
          type: "linear",
          min: 0,
          max: 1,
          title: { display: true, text: "True Positive Rate", color: textColor, font: { family: fontFamily, size: 11 } },
          ticks: { color: textColor, font: { family: fontFamily, size: 10.5 } },
          grid: { color: gridColor },
          border: { color: gridColor },
        },
      },
    },
  });
}

function renderMethodology() {
  const m = state.metrics;
  const rf = m.models.random_forest;
  const el = document.getElementById("methodology-content");

  if (state.lang === "id") {
    el.innerHTML = `
      <h3>1. Wilayah Studi &amp; Inventaris Longsor</h3>
      <p><strong>Kabupaten Luwu, Sulawesi Selatan</strong> (21 kecamatan, 2.901,10 km², elevasi −0,5 hingga 3.429 m di Pegunungan Latimojong). Inventaris longsor bersumber dari <strong>BNPB Geoportal</strong> (<code>thematic/Area_Longsor_Luwu</code>, 296 poligon interpretasi) yang dideduplikasi dengan jarak minimum 120 m menjadi <strong>${m.samples.landslide} titik longsor</strong>. Sebanyak <strong>${m.samples.non_landslide} titik non-longsor</strong> dibangkitkan secara seimbang dengan buffer eksklusi ≥300 m dari poligon longsor dalam domain survei radius 3 km (di luar badan air).</p>

      <h3>2. Faktor Pengondisi &amp; Seleksi VIF</h3>
      <p>Seluruh raster diselaraskan ke <code>EPSG:32751</code> (UTM Zona 51S) resolusi <strong>60 m</strong>: Copernicus DEM GLO-30 (kemiringan, aspek sin/cos, kelengkungan, TWI), CHIRPS v2.0 (hujan tahunan 2020–2024), ESA WorldCover 2021, SoilGrids v2.0 (lempung 0–5 cm), jarak Euclidean ke sungai &amp; jalan (OSM), serta sesar geologi (BNPB Peta Geologi 1:250.000). Uji multikolinearitas (<code>VIF ≤ 5,0</code>) membuang <code>elevation</code> (VIF = 10,16) dan <code>lc_cropland</code> (zero-variance), menyisakan <strong>11 faktor independen</strong> (VIF ≤ 2,62).</p>

      <h3>3. Spatial Block CV &amp; Klasifikasi</h3>
      <p>Validasi menggunakan <strong>5-Fold StratifiedGroupKFold</strong> berbasis blok grid spasial <strong>2×2 km</strong> (Roberts et al., 2017) untuk mencegah kebocoran autokorelasi spasial. Random Forest (<code>OOF AUC = ${rf.oof_auc_roc.toFixed(4)}</code>, akurasi <code>${(rf.accuracy * 100).toFixed(2)}%</code>) mengungguli baseline Logistic Regression (<code>AUC = ${m.models.logistic_regression.oof_auc_roc.toFixed(4)}</code>). Probabilitas P ∈ [0, 1] diklasifikasikan menjadi 5 kelas dengan <strong>Equal Interval</strong> (0,0–0,2 hingga 0,8–1,0); <strong>${m.landslides_in_high_very_high_pct}%</strong> longsor historis berada di kelas Tinggi + Sangat Tinggi.</p>

      <div class="limit-box">
        <h3>4. Keterbatasan Model (Transparansi Ilmiah)</h3>
        <ul>
          <li><strong>Bias spasial inventaris:</strong> Poligon BNPB terpusat pada kejadian Mei 2024 di Latimojong, Suli Barat, dan Bajo Barat; prediksi di kecamatan Luwu utara (Walenrang–Lamasi) merupakan ekstrapolasi spasial.</li>
          <li><strong>Potensi bias akses jalan:</strong> <code>dist_road</code> menjadi fitur paling dominan — mencerminkan ketidakstabilan lereng galian jalan sekaligus kemungkinan bias pelaporan/observasi di dekat jalan.</li>
          <li><strong>Validasi internal saja:</strong> Belum divalidasi dengan inventaris kejadian independen pasca-2024 atau uji geoteknik lapangan.</li>
          <li><strong>Resolusi &amp; litologi:</strong> Curah hujan CHIRPS (~5,5 km) dan SoilGrids (250 m) di-resample ke 60 m; parameter kohesi/sudut geser dalam batuan lokal belum dimodelkan secara fisik.</li>
        </ul>
      </div>
    `;
  } else {
    el.innerHTML = `
      <h3>1. Study Area &amp; Landslide Inventory</h3>
      <p><strong>Luwu Regency, South Sulawesi</strong> (21 sub-districts, 2,901.10 km², elevation −0.5 to 3,429 m across the Latimojong Range). Landslide polygons come from <strong>BNPB Geoportal</strong> (<code>thematic/Area_Longsor_Luwu</code>, 296 interpreted polygons), deduplicated at ≥120 m spacing into <strong>${m.samples.landslide} points</strong>. A balanced set of <strong>${m.samples.non_landslide} non-landslide points</strong> was sampled outside a ≥300 m exclusion buffer within a 3 km surveyed-domain radius (excluding water bodies).</p>

      <h3>2. Conditioning Factors &amp; VIF Pruning</h3>
      <p>All rasters were aligned to <code>EPSG:32751</code> (UTM Zone 51S) at <strong>60 m</strong> resolution: Copernicus DEM GLO-30 (slope, aspect sin/cos, curvature, TWI), CHIRPS v2.0 (2020–2024 mean annual rainfall), ESA WorldCover 2021, SoilGrids v2.0 (0–5 cm clay), Euclidean distances to OSM rivers/roads, and BNPB 1:250,000 geological faults. Multicollinearity filtering (<code>VIF ≤ 5.0</code>) removed <code>elevation</code> (VIF = 10.16) and zero-variance <code>lc_cropland</code>, retaining <strong>11 independent predictors</strong> (VIF ≤ 2.62).</p>

      <h3>3. Spatial Block CV &amp; Classification</h3>
      <p>Validation uses <strong>5-Fold StratifiedGroupKFold</strong> over <strong>2×2 km spatial grid blocks</strong> (Roberts et al., 2017) to prevent spatial autocorrelation leakage. Random Forest (<code>OOF AUC = ${rf.oof_auc_roc.toFixed(4)}</code>, accuracy <code>${(rf.accuracy * 100).toFixed(2)}%</code>) outperforms Logistic Regression (<code>AUC = ${m.models.logistic_regression.oof_auc_roc.toFixed(4)}</code>). Probabilities P ∈ [0,1] are classified into 5 classes via <strong>Equal Interval</strong> (0.2 steps); <strong>${m.landslides_in_high_very_high_pct}%</strong> of historical landslides fall in High + Very High zones.</p>

      <div class="limit-box">
        <h3>4. Model Limitations (Scientific Transparency)</h3>
        <ul>
          <li><strong>Inventory spatial bias:</strong> BNPB polygons concentrate on the May 2024 event in Latimojong, Suli Barat, and Bajo Barat; predictions in northern Luwu (Walenrang–Lamasi) represent spatial extrapolation.</li>
          <li><strong>Road-proximity bias:</strong> <code>dist_road</code> ranks highest — reflecting both physical road-cut slope destabilization and potential observation/reporting bias near roads.</li>
          <li><strong>Internal validation only:</strong> No independent post-2024 event validation or in-situ geotechnical shear-strength testing has been conducted.</li>
          <li><strong>Scale &amp; resolution:</strong> Coarse CHIRPS (~5.5 km) and SoilGrids (250 m) rasters are resampled to 60 m; site-specific geotechnical parameters are not modeled.</li>
        </ul>
      </div>
    `;
  }
}

function applyLanguage() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    if (I18N[state.lang][key]) el.textContent = I18N[state.lang][key];
  });
  const idBtn = document.getElementById("lang-id");
  const enBtn = document.getElementById("lang-en");
  idBtn.classList.toggle("active", state.lang === "id");
  enBtn.classList.toggle("active", state.lang === "en");
  idBtn.setAttribute("aria-pressed", String(state.lang === "id"));
  enBtn.setAttribute("aria-pressed", String(state.lang === "en"));

  const mobileBtn = document.getElementById("btn-mobile-panel");
  const isOpen = document.getElementById("sidebar").classList.contains("open");
  mobileBtn.textContent = isOpen ? t("btnClosePanel") : t("btnPanel");

  if (state.activePopup) {
    state.activePopup.remove();
    state.activePopup = null;
  }
  updateLegend();
  if (state.metrics) {
    renderKPIsAndStats();
    renderCharts();
    renderMethodology();
  }
}

function closeMobileDrawer() {
  const sb = document.getElementById("sidebar");
  sb.classList.remove("open");
  const btn = document.getElementById("btn-mobile-panel");
  btn.setAttribute("aria-expanded", "false");
  btn.textContent = t("btnPanel");
}

function bindUI() {
  // Desktop collapsible sidebar
  const sidebarToggle = document.getElementById("btn-sidebar-toggle");
  sidebarToggle.addEventListener("click", () => {
    const ws = document.getElementById("workspace");
    const collapsed = ws.classList.toggle("sidebar-collapsed");
    sidebarToggle.setAttribute("aria-expanded", String(!collapsed));
    if (state.map) setTimeout(() => state.map.resize(), 170);
  });

  // Tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
      if (btn.dataset.tab === "analytics") renderCharts();
    });
  });

  // Language switcher
  document.getElementById("lang-id").addEventListener("click", () => {
    state.lang = "id";
    applyLanguage();
  });
  document.getElementById("lang-en").addEventListener("click", () => {
    state.lang = "en";
    applyLanguage();
  });

  // Theme switcher (updates basemap & vectors in-place)
  document.getElementById("btn-theme").addEventListener("click", () => {
    state.theme = state.theme === "light" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", state.theme);
    document.getElementById("theme-svg").innerHTML = state.theme === "dark" ? ICON_SUN : ICON_MOON;
    if (state.map && state.map.getLayer("basemap")) {
      const paint = BASEMAP_PAINT[state.theme];
      for (const [k, v] of Object.entries(paint)) {
        state.map.setPaintProperty("basemap", k, v);
      }
      updateMapVectorTheme();
    }
    renderCharts();
  });

  // Mobile bottom-sheet toggle & close
  document.getElementById("btn-mobile-panel").addEventListener("click", () => {
    const sb = document.getElementById("sidebar");
    const open = sb.classList.toggle("open");
    const btn = document.getElementById("btn-mobile-panel");
    btn.setAttribute("aria-expanded", String(open));
    btn.textContent = open ? t("btnClosePanel") : t("btnPanel");
  });
  document.getElementById("btn-sheet-close").addEventListener("click", closeMobileDrawer);

  // Mobile legend collapse toggle
  document.getElementById("btn-legend-toggle").addEventListener("click", () => {
    const leg = document.getElementById("legend");
    const collapsed = leg.classList.toggle("collapsed");
    const btn = document.getElementById("btn-legend-toggle");
    btn.setAttribute("aria-expanded", String(!collapsed));
    btn.textContent = collapsed ? "+" : "−";
  });

  // Opacity slider
  const slider = document.getElementById("opacity-slider");
  slider.addEventListener("input", () => {
    state.opacity = Number(slider.value) / 100;
    document.getElementById("opacity-val").textContent = `${slider.value}%`;
    if (!state.map) return;
    ["lyr-susc", "lyr-slope", "lyr-rainfall", "lyr-dist_fault"].forEach((id) => {
      if (state.map.getLayer(id)) state.map.setPaintProperty(id, "raster-opacity", state.opacity);
    });
  });

  // Layer toggles
  const setVis = (layerId, visible) => {
    if (state.map && state.map.getLayer(layerId)) {
      state.map.setLayoutProperty(layerId, "visibility", visible ? "visible" : "none");
    }
  };
  document.getElementById("toggle-susc").addEventListener("change", (e) => setVis("lyr-susc", e.target.checked));
  document.getElementById("toggle-landslides").addEventListener("change", (e) => setVis("lyr-landslides", e.target.checked));
  document.getElementById("toggle-admin").addEventListener("change", (e) => setVis("lyr-admin-line", e.target.checked));
  document.getElementById("toggle-faults").addEventListener("change", (e) => setVis("lyr-faults", e.target.checked));

  // Conditioning factor radios
  document.querySelectorAll('input[name="factor"]').forEach((radio) => {
    radio.addEventListener("change", (e) => {
      state.activeFactor = e.target.value;
      ["slope", "rainfall", "dist_fault"].forEach((f) => setVis(`lyr-${f}`, state.activeFactor === f));
      if (state.activePopup) {
        state.activePopup.remove();
        state.activePopup = null;
      }
      updateLegend();
    });
  });

  // Feature Importance mode (SHAP vs Gini)
  document.getElementById("fi-shap").addEventListener("click", () => {
    state.fiMode = "shap";
    document.getElementById("fi-shap").classList.add("active");
    document.getElementById("fi-shap").setAttribute("aria-pressed", "true");
    document.getElementById("fi-gini").classList.remove("active");
    document.getElementById("fi-gini").setAttribute("aria-pressed", "false");
    renderCharts();
  });
  document.getElementById("fi-gini").addEventListener("click", () => {
    state.fiMode = "gini";
    document.getElementById("fi-gini").classList.add("active");
    document.getElementById("fi-gini").setAttribute("aria-pressed", "true");
    document.getElementById("fi-shap").classList.remove("active");
    document.getElementById("fi-shap").setAttribute("aria-pressed", "false");
    renderCharts();
  });

  // Fit bounds buttons
  document.getElementById("btn-fit-luwu").addEventListener("click", () => {
    const [w, s, e, n] = state.rasterMeta.wgs84_bounds;
    state.map.fitBounds([[w, s], [e, n]], { padding: 34, duration: 550 });
    closeMobileDrawer();
  });
  document.getElementById("btn-fit-hotspots").addEventListener("click", () => {
    state.map.fitBounds([[120.08, -3.50], [120.25, -3.31]], { padding: 34, duration: 550 });
    closeMobileDrawer();
  });
}

async function bootstrap() {
  const [metrics, kecStats, kecGeojson, rasterMeta] = await Promise.all([
    fetch("data/model_metrics.json").then((r) => r.json()),
    fetch("data/kecamatan_stats.json").then((r) => r.json()),
    fetch("data/kecamatan_stats.geojson").then((r) => r.json()),
    fetch("data/raster_meta.json").then((r) => r.json()),
  ]);

  state.metrics = metrics;
  state.kecStats = kecStats;
  state.kecGeojson = kecGeojson;
  state.rasterMeta = rasterMeta;

  // Build client-side YlOrRd raster & lookup canvas before adding map layers
  try {
    const { lookupCtx, suscDataUrl } = await loadLookupAndBuildYlOrRd(rasterMeta);
    state.lookupCtx = lookupCtx;
    state.suscDataUrl = suscDataUrl;
  } catch (err) {
    console.warn("Lookup canvas build failed, falling back to static PNG:", err);
  }

  bindUI();
  initMap();
  applyLanguage();
}

bootstrap().catch((err) => {
  console.error("WebGIS initialization failed:", err);
});
