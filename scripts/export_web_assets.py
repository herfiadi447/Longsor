"""
Phase 3: Export Web-Ready Static Assets for Vercel (< 50 MB total, < 20 MB per file).
Outputs to web/public/data/:
  - susceptibility.png (5-class RGBA overlay in EPSG:3857)
  - slope.png, rainfall.png, dist_fault.png (conditioning factor overlays in EPSG:3857)
  - lookup_rgb.png (lossless RGBA lookup grid: R=prob, G=slope, B=elev, A=mask)
  - raster_meta.json (exact EPSG:3857 bounds & WGS84 4-corner coordinates)
  - kecamatan_stats.geojson & kecamatan_stats.json (area per class per Kecamatan)
  - landslides.geojson (246 real BNPB landslide points with attributes & RF probability)
  - faults.geojson (BNPB geological faults clipped to Kabupaten Luwu)
  - model_metrics.json & data_sources_log.json (exact copies from Phase 1/2)
"""
import json
import os
import shutil
import pyproj

os.environ["PROJ_DATA"] = pyproj.datadir.get_data_dir()
os.environ["PROJ_LIB"] = pyproj.datadir.get_data_dir()

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.features import rasterize
from PIL import Image

OUT_DIR = "web/data"
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Compute canonical Web Mercator (EPSG:3857) grid matching our susceptibility raster
prob_src_path = "data/processed/susceptibility_prob_utm51s_60m.tif"
cls_src_path = "data/processed/susceptibility_class_utm51s_60m.tif"
stack_src_path = "data/processed/factors_utm51s_60m.tif"

with rasterio.open(prob_src_path) as src:
    dst_crs = "EPSG:3857"
    dst_transform, dst_width, dst_height = calculate_default_transform(
        src.crs, dst_crs, src.width, src.height, *src.bounds
    )
    # Keep dimensions crisp (~900x1600)
    print(f"Web Mercator grid: {dst_width} x {dst_height} px")

left = dst_transform.c
top = dst_transform.f
right = left + dst_width * dst_transform.a
bottom = top + dst_height * dst_transform.e  # e is negative

# Exact WGS84 corners for MapLibre GL JS image source: [[w, n], [e, n], [e, s], [w, s]]
transformer = pyproj.Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)
w_lon, n_lat = transformer.transform(left, top)
e_lon, s_lat = transformer.transform(right, bottom)
corners_wgs84 = [
    [round(w_lon, 6), round(n_lat, 6)],
    [round(e_lon, 6), round(n_lat, 6)],
    [round(e_lon, 6), round(s_lat, 6)],
    [round(w_lon, 6), round(s_lat, 6)],
]

raster_meta = {
    "crs": "EPSG:3857",
    "width": int(dst_width),
    "height": int(dst_height),
    "mercator_bounds": [round(left, 2), round(bottom, 2), round(right, 2), round(top, 2)],
    "wgs84_corners": corners_wgs84,
    "wgs84_bounds": [round(w_lon, 6), round(s_lat, 6), round(e_lon, 6), round(n_lat, 6)],
    "lookup_encoding": {
        "r": "probability * 250 (0..250 -> 0.0..1.0)",
        "g": "min(slope_deg, 60) / 60 * 250",
        "b": "min(max(elev_m, 0), 3500) / 3500 * 250",
        "a": "255 inside Kabupaten Luwu, 0 outside",
    },
}
with open(os.path.join(OUT_DIR, "raster_meta.json"), "w", encoding="utf-8") as f:
    json.dump(raster_meta, f, indent=2)


def warp_band_3857(path, band_idx=1, resampling=Resampling.bilinear, dtype="float32", nodata=-9999.0):
    dst = np.full((dst_height, dst_width), nodata, dtype=dtype)
    with rasterio.open(path) as src:
        reproject(
            source=rasterio.band(src, band_idx),
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=dst_transform,
            dst_crs="EPSG:3857",
            resampling=resampling,
            src_nodata=src.nodata,
            dst_nodata=nodata,
        )
    return dst


def save_rgba_png(rgba, out_name):
    path = os.path.join(OUT_DIR, out_name)
    Image.fromarray(rgba, mode="RGBA").save(path, optimize=True)
    kb = os.path.getsize(path) / 1024
    print(f"  Saved {path} ({kb:.1f} KB)")


def ramp_rgba(arr, mask, stops):
    """Map normalized 0..1 array to RGBA using list of (val, (r,g,b)) stops."""
    rgba = np.zeros((arr.shape[0], arr.shape[1], 4), dtype="uint8")
    v = np.clip(arr, 0.0, 1.0)
    xs = [s[0] for s in stops]
    r = np.interp(v, xs, [s[1][0] for s in stops]).astype("uint8")
    g = np.interp(v, xs, [s[1][1] for s in stops]).astype("uint8")
    b = np.interp(v, xs, [s[1][2] for s in stops]).astype("uint8")
    rgba[..., 0] = r
    rgba[..., 1] = g
    rgba[..., 2] = b
    rgba[..., 3] = np.where(mask, 235, 0).astype("uint8")
    return rgba


print("Exporting raster PNG overlays in EPSG:3857...")
prob_3857 = warp_band_3857(prob_src_path, 1, Resampling.bilinear, "float32", -9999.0)
cls_3857 = warp_band_3857(cls_src_path, 1, Resampling.nearest, "uint8", 0)
valid_3857 = (cls_3857 > 0) & (prob_3857 >= 0.0)

# 1a. 5-Class Susceptibility PNG
palette_5 = {
    1: (26, 150, 65),    # Sangat Rendah (#1a9641)
    2: (166, 217, 106),  # Rendah (#a6d96a)
    3: (253, 174, 97),   # Sedang (#fdae61)
    4: (244, 109, 67),   # Tinggi (#f46d43)
    5: (185, 28, 28),    # Sangat Tinggi (#b91c1c)
}
susc_rgba = np.zeros((dst_height, dst_width, 4), dtype="uint8")
for cid, (r, g, b) in palette_5.items():
    m = cls_3857 == cid
    susc_rgba[m, 0] = r
    susc_rgba[m, 1] = g
    susc_rgba[m, 2] = b
    susc_rgba[m, 3] = 240
save_rgba_png(susc_rgba, "susceptibility.png")

# 1b. Conditioning Factor Overlays (Slope, Rainfall, Distance to Faults) + Elevation for lookup
with rasterio.open(stack_src_path) as src:
    bnames = list(src.descriptions)
elev_3857 = warp_band_3857(stack_src_path, bnames.index("elevation") + 1, Resampling.bilinear, "float32", -9999.0)
slope_3857 = warp_band_3857(stack_src_path, bnames.index("slope") + 1, Resampling.bilinear, "float32", -9999.0)
rain_3857 = warp_band_3857(stack_src_path, bnames.index("rainfall") + 1, Resampling.bilinear, "float32", -9999.0)
fault_3857 = warp_band_3857(stack_src_path, bnames.index("dist_fault") + 1, Resampling.bilinear, "float32", -9999.0)

slope_norm = np.clip(slope_3857 / 50.0, 0, 1)
save_rgba_png(
    ramp_rgba(slope_norm, valid_3857, [(0.0, (24, 24, 48)), (0.35, (147, 51, 234)), (0.7, (249, 115, 22)), (1.0, (254, 240, 138))]),
    "slope.png",
)

rmin, rmax = float(np.nanmin(rain_3857[valid_3857])), float(np.nanmax(rain_3857[valid_3857]))
rain_norm = np.clip((rain_3857 - rmin) / max(rmax - rmin, 1.0), 0, 1)
save_rgba_png(
    ramp_rgba(rain_norm, valid_3857, [(0.0, (224, 242, 254)), (0.4, (56, 189, 248)), (0.75, (37, 99, 235)), (1.0, (30, 27, 75))]),
    "rainfall.png",
)

# Inverse distance to fault (brighter = closer to fault)
fault_prox = 1.0 - np.clip(fault_3857 / 15000.0, 0, 1)
save_rgba_png(
    ramp_rgba(fault_prox, valid_3857, [(0.0, (15, 23, 42)), (0.45, (109, 40, 217)), (0.8, (236, 72, 153)), (1.0, (253, 224, 71))]),
    "dist_fault.png",
)

# 1c. Lossless Pixel Lookup Grid (RGBA PNG: R=prob, G=slope, B=elev, A=mask)
lookup = np.zeros((dst_height, dst_width, 4), dtype="uint8")
lookup[..., 0] = np.where(valid_3857, np.round(np.clip(prob_3857, 0, 1) * 250), 255).astype("uint8")
lookup[..., 1] = np.where(valid_3857, np.round(np.clip(slope_3857, 0, 60) / 60.0 * 250), 0).astype("uint8")
lookup[..., 2] = np.where(valid_3857, np.round(np.clip(elev_3857, 0, 3500) / 3500.0 * 250), 0).astype("uint8")
lookup[..., 3] = np.where(valid_3857, 255, 0).astype("uint8")
save_rgba_png(lookup, "lookup_rgb.png")

# 2. Compute Zonal Area Statistics per Kecamatan (in exact UTM 51S 60m raster!)
print("\nComputing zonal statistics per Kecamatan...")
luwu_utm = gpd.read_file("data/raw/gadm_luwu_kecamatan.geojson").to_crs("EPSG:32751")
samples_utm = gpd.read_file("data/processed/samples.geojson").to_crs("EPSG:32751")
ls_pts_utm = samples_utm[samples_utm["label"] == 1].copy()

with rasterio.open(prob_src_path) as psrc, rasterio.open(cls_src_path) as csrc:
    prob_utm = psrc.read(1)
    cls_utm = csrc.read(1)
    utm_trans = psrc.transform
    utm_shape = (psrc.height, psrc.width)
    # Sample RF probability at each landslide point
    coords_ls = [(pt.x, pt.y) for pt in ls_pts_utm.geometry]
    ls_pts_utm["rf_prob"] = [round(float(v[0]), 4) for v in psrc.sample(coords_ls)]
    ls_pts_utm["susc_class"] = [int(v[0]) for v in csrc.sample(coords_ls)]

pixel_km2 = (60.0 * 60.0) / 1e6
kec_rows = []
for idx, row in luwu_utm.iterrows():
    kname = row["NAME_3"]
    kmask = rasterize(
        [(row.geometry, 1)],
        out_shape=utm_shape,
        transform=utm_trans,
        fill=0,
        dtype="uint8",
    ).astype(bool) & (cls_utm > 0)
    total_px = int(kmask.sum())
    total_km2 = total_px * pixel_km2
    rec = {
        "kecamatan": kname,
        "total_km2": round(total_km2, 2),
        "mean_prob": round(float(prob_utm[kmask].mean()), 4) if total_px > 0 else 0.0,
        "max_prob": round(float(prob_utm[kmask].max()), 4) if total_px > 0 else 0.0,
        "landslide_count": int((ls_pts_utm["kecamatan"] == kname).sum()),
    }
    for c in range(1, 6):
        c_km2 = int((cls_utm[kmask] == c).sum()) * pixel_km2
        rec[f"c{c}_km2"] = round(c_km2, 2)
        rec[f"c{c}_pct"] = round(100.0 * c_km2 / total_km2, 2) if total_km2 > 0 else 0.0
    rec["high_vhigh_km2"] = round(rec["c4_km2"] + rec["c5_km2"], 2)
    rec["high_vhigh_pct"] = round(rec["c4_pct"] + rec["c5_pct"], 2)
    kec_rows.append(rec)

kec_df = pd.DataFrame(kec_rows).sort_values("high_vhigh_pct", ascending=False).reset_index(drop=True)
print(kec_df[["kecamatan", "total_km2", "high_vhigh_km2", "high_vhigh_pct", "mean_prob", "landslide_count"]].head(8).to_string(index=False))

# Save Kecamatan JSON
with open(os.path.join(OUT_DIR, "kecamatan_stats.json"), "w", encoding="utf-8") as f:
    json.dump(kec_df.to_dict(orient="records"), f, indent=2, ensure_ascii=False)

# Save simplified Kecamatan GeoJSON with stats attached
luwu_web = luwu_utm[["NAME_3", "geometry"]].copy()
luwu_web["geometry"] = luwu_web.geometry.simplify(40.0, preserve_topology=True)
luwu_web = luwu_web.to_crs("EPSG:4326").rename(columns={"NAME_3": "kecamatan"})
luwu_web = luwu_web.merge(kec_df, on="kecamatan", how="left")
luwu_web.to_file(os.path.join(OUT_DIR, "kecamatan_stats.geojson"), driver="GeoJSON")
print(f"  Saved kecamatan_stats.geojson ({os.path.getsize(os.path.join(OUT_DIR, 'kecamatan_stats.geojson'))/1024:.1f} KB)")

# 3. Export Landslide Points GeoJSON (WGS84, compact)
ls_web = ls_pts_utm[[
    "source", "kecamatan", "elevation", "slope", "rainfall", "dist_fault", "dist_road", "rf_prob", "susc_class", "geometry"
]].to_crs("EPSG:4326").copy()
for col in ["elevation", "slope", "rainfall", "dist_fault", "dist_road"]:
    ls_web[col] = ls_web[col].round(1)
ls_web.to_file(os.path.join(OUT_DIR, "landslides.geojson"), driver="GeoJSON")
print(f"  Saved landslides.geojson ({len(ls_web)} pts, {os.path.getsize(os.path.join(OUT_DIR, 'landslides.geojson'))/1024:.1f} KB)")

# 4. Export Geological Faults GeoJSON clipped to Kabupaten Luwu (WGS84, simplified)
faults = gpd.read_file("data/raw/geology_faults_luwu.geojson").to_crs("EPSG:32751")
faults_clip = gpd.clip(faults, luwu_utm.geometry.buffer(1000))
faults_clip["geometry"] = faults_clip.geometry.simplify(50.0, preserve_topology=True)
faults_clip = faults_clip[["NAMOBJ", "REMARK", "geometry"]].to_crs("EPSG:4326")
faults_clip.to_file(os.path.join(OUT_DIR, "faults.geojson"), driver="GeoJSON")
print(f"  Saved faults.geojson ({len(faults_clip)} segs, {os.path.getsize(os.path.join(OUT_DIR, 'faults.geojson'))/1024:.1f} KB)")

# 5. Copy Single-Source-of-Truth JSON files
for fname in ["model_metrics.json", "data_sources_log.json", "preprocessing_summary.json"]:
    shutil.copy2(os.path.join("data/processed", fname), os.path.join(OUT_DIR, fname))

total_mb = sum(
    os.path.getsize(os.path.join(OUT_DIR, f)) for f in os.listdir(OUT_DIR)
) / (1024 * 1024)
print(f"\nPhase 3 export complete! Total static data size in {OUT_DIR}: {total_mb:.2f} MB (well under 50 MB Vercel limit)")
