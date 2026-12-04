"""
Phase 1 Preprocessing:
1. Reproject and align all conditioning factor rasters to EPSG:32751 (UTM 51S) at 60 m resolution.
2. Derive Slope, Aspect (sin/cos), Curvature, and TWI (D8 flow accumulation) from Copernicus DEM.
3. Compute Euclidean distance rasters to OSM rivers, OSM roads, and BNPB geological faults.
4. Deduplicate BNPB landslide polygons -> points (min 120 m spacing) and generate balanced
   non-landslide points (min 300 m buffer from landslide polygons, within 15 km of surveyed zone,
   inside Kabupaten Luwu land area).
5. Save aligned factor stack and extracted sample table.
"""
import json
import os
import pyproj

# Avoid Windows PostgreSQL/PostGIS PROJ_LIB conflict with rasterio/pyproj
os.environ["PROJ_DATA"] = pyproj.datadir.get_data_dir()
os.environ["PROJ_LIB"] = pyproj.datadir.get_data_dir()

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt, generic_filter, gaussian_filter
from shapely.geometry import Point
from shapely.ops import unary_union

os.makedirs("data/processed", exist_ok=True)
TARGET_CRS = "EPSG:32751"
RES = 60.0  # meters

# 1. Load Kabupaten Luwu boundary in UTM 51S
luwu = gpd.read_file("data/raw/gadm_luwu_kecamatan.geojson").to_crs(TARGET_CRS)
luwu_union = unary_union(luwu.geometry)
minx, miny, maxx, maxy = luwu.total_bounds

# Snap grid to 60 m multiples with 1-pixel padding
left = np.floor(minx / RES) * RES - RES
right = np.ceil(maxx / RES) * RES + RES
bottom = np.floor(miny / RES) * RES - RES
top = np.ceil(maxy / RES) * RES + RES

width = int(round((right - left) / RES))
height = int(round((top - bottom) / RES))
transform = from_origin(left, top, RES, RES)
print(f"Target Grid: {TARGET_CRS} | {width} x {height} px @ {RES}m | bounds=({left},{bottom},{right},{top})")

# Mask of Kabupaten Luwu (1 inside, 0 outside)
luwu_mask = rasterize(
    [(geom, 1) for geom in luwu.geometry],
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype="uint8",
).astype(bool)
print(f"Valid pixels inside Kabupaten Luwu: {luwu_mask.sum():,} ({luwu_mask.sum()*RES*RES/1e6:.2f} km^2)")


def warp_to_grid(src_path, resampling=Resampling.bilinear, dst_dtype="float32", nodata=np.nan):
    dst = np.full((height, width), nodata, dtype=dst_dtype)
    with rasterio.open(src_path) as src:
        reproject(
            source=rasterio.band(src, 1),
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=transform,
            dst_crs=TARGET_CRS,
            resampling=resampling,
            dst_nodata=nodata,
        )
    return dst


def fill_nodata_nearest(arr, invalid_mask):
    if not invalid_mask.any():
        return arr
    _, indices = distance_transform_edt(invalid_mask, return_indices=True)
    return arr[tuple(indices)]


# 2. DEM & Terrain Derivatives
print("Warping DEM and computing terrain derivatives...")
dem = warp_to_grid("data/raw/copernicus_dem_luwu.tif", Resampling.bilinear, "float32", np.nan)
dem = fill_nodata_nearest(dem, np.isnan(dem))

# Gradient (Horn / central difference)
dy, dx = np.gradient(dem, RES, RES)
slope_rad = np.arctan(np.hypot(dx, dy))
slope_deg = np.degrees(slope_rad).astype("float32")

# Aspect (0=North, clockwise) -> sin (eastness) & cos (northness)
aspect_rad = np.arctan2(dx, -dy)  # geographic azimuth
aspect_sin = np.sin(aspect_rad).astype("float32")
aspect_cos = np.cos(aspect_rad).astype("float32")

# Curvature (Laplacian: d2z/dx2 + d2z/dy2, scaled by 100 for readability)
d2y = np.gradient(dy, RES, axis=0)
d2x = np.gradient(dx, RES, axis=1)
curvature = ((d2x + d2y) * 100.0).astype("float32")

# TWI via D8 steepest-descent flow accumulation on lightly smoothed DEM
print("Computing D8 flow accumulation & TWI...")
dem_smooth = gaussian_filter(dem.astype("float64"), sigma=0.8)
nrows, ncols = dem_smooth.shape
# Neighbor offsets (8 directions) and distances
offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
dists = [np.sqrt(2) * RES if (dr != 0 and dc != 0) else RES for dr, dc in offsets]

# Compute steepest downslope neighbor for each cell
max_drop = np.zeros((nrows, ncols), dtype="float64")
flow_dir = np.full((nrows, ncols), -1, dtype="int8")

for idx, ((dr, dc), dist) in enumerate(zip(offsets, dists)):
    r_src = slice(max(0, -dr), min(nrows, nrows - dr))
    c_src = slice(max(0, -dc), min(ncols, ncols - dc))
    r_dst = slice(max(0, dr), min(nrows, nrows + dr))
    c_dst = slice(max(0, dc), min(ncols, ncols + dc))
    drop = (dem_smooth[r_src, c_src] - dem_smooth[r_dst, c_dst]) / dist
    better = drop > max_drop[r_src, c_src]
    max_drop[r_src, c_src] = np.where(better, drop, max_drop[r_src, c_src])
    flow_dir[r_src, c_src] = np.where(better, idx, flow_dir[r_src, c_src])

# Accumulate flow from highest elevation to lowest (topological order!)
order = np.argsort(dem_smooth.ravel())[::-1]
acc = np.ones(nrows * ncols, dtype="float32")
fdir_flat = flow_dir.ravel()
d_r = np.array([o[0] for o in offsets], dtype="int32")
d_c = np.array([o[1] for o in offsets], dtype="int32")

for flat_idx in order:
    d = fdir_flat[flat_idx]
    if d >= 0:
        r = flat_idx // ncols
        c = flat_idx % ncols
        nr = r + d_r[d]
        nc = c + d_c[d]
        acc[nr * ncols + nc] += acc[flat_idx]

acc_grid = acc.reshape((nrows, ncols))
specific_area = acc_grid * RES  # A_s = (n_cells * RES^2) / RES = n_cells * RES
tan_beta = np.maximum(np.tan(slope_rad), 0.005)
twi = np.log(specific_area / tan_beta).astype("float32")
print(f"  Elevation: {dem[luwu_mask].min():.1f} - {dem[luwu_mask].max():.1f} m")
print(f"  Slope: {slope_deg[luwu_mask].min():.1f} - {slope_deg[luwu_mask].max():.1f} deg")
print(f"  TWI: {twi[luwu_mask].min():.2f} - {twi[luwu_mask].max():.2f}")

# 3. Rainfall (CHIRPS)
print("Warping CHIRPS rainfall...")
rainfall = warp_to_grid("data/raw/chirps_mean_2020_2024_luwu.tif", Resampling.bilinear, "float32", np.nan)
rainfall = fill_nodata_nearest(rainfall, np.isnan(rainfall) | (rainfall <= 0))
print(f"  Rainfall: {rainfall[luwu_mask].min():.1f} - {rainfall[luwu_mask].max():.1f} mm/yr")

# 4. Land Cover (ESA WorldCover 2021)
print("Warping ESA WorldCover...")
landcover = warp_to_grid("data/raw/worldcover_2021_luwu.tif", Resampling.mode, "uint8", 0)
lc_vals, lc_cnts = np.unique(landcover[luwu_mask], return_counts=True)
print("  LandCover classes in Luwu:", dict(zip(lc_vals.tolist(), lc_cnts.tolist())))

# 5. Soil Clay Content (SoilGrids v2.0)
print("Warping SoilGrids clay content...")
soil_clay = warp_to_grid("data/raw/soilgrids_clay_luwu.tif", Resampling.bilinear, "float32", np.nan)
soil_clay = fill_nodata_nearest(soil_clay, np.isnan(soil_clay) | (soil_clay <= 0))
print(f"  Soil Clay: {soil_clay[luwu_mask].min():.1f} - {soil_clay[luwu_mask].max():.1f} g/kg")

# 6. Euclidean Distances (Rivers, Roads, Faults)
def compute_distance_raster(geojson_path, label):
    gdf = gpd.read_file(geojson_path).to_crs(TARGET_CRS)
    burned = rasterize(
        [(geom, 1) for geom in gdf.geometry if geom is not None and not geom.is_empty],
        out_shape=(height, width),
        transform=transform,
        fill=0,
        dtype="uint8",
    )
    dist = (distance_transform_edt(burned == 0) * RES).astype("float32")
    print(f"  Distance to {label}: 0 - {dist[luwu_mask].max():.1f} m (median {np.median(dist[luwu_mask]):.1f} m)")
    return dist

print("Computing Euclidean distance rasters...")
dist_river = compute_distance_raster("data/raw/osm_rivers_luwu.geojson", "rivers")
dist_road = compute_distance_raster("data/raw/osm_roads_luwu.geojson", "roads")
dist_fault = compute_distance_raster("data/raw/geology_faults_luwu.geojson", "faults")

# 7. Save aligned multi-band factor raster stack
band_names = [
    "elevation",
    "slope",
    "aspect_sin",
    "aspect_cos",
    "curvature",
    "twi",
    "rainfall",
    "landcover",
    "soil_clay",
    "dist_river",
    "dist_road",
    "dist_fault",
]
stack = np.stack([
    dem,
    slope_deg,
    aspect_sin,
    aspect_cos,
    curvature,
    twi,
    rainfall,
    landcover.astype("float32"),
    soil_clay,
    dist_river,
    dist_road,
    dist_fault,
], axis=0)

stack_path = "data/processed/factors_utm51s_60m.tif"
profile = {
    "driver": "GTiff",
    "height": height,
    "width": width,
    "count": len(band_names),
    "dtype": "float32",
    "crs": TARGET_CRS,
    "transform": transform,
    "nodata": -9999.0,
    "compress": "deflate",
}
with rasterio.open(stack_path, "w", **profile) as dst:
    for i, (arr, bname) in enumerate(zip(stack, band_names), start=1):
        out = np.where(luwu_mask, arr, -9999.0).astype("float32")
        dst.write(out, i)
        dst.set_band_description(i, bname)
print(f"Saved {stack_path} ({len(band_names)} bands)")

# Save mask raster
with rasterio.open(
    "data/processed/luwu_mask_60m.tif", "w",
    driver="GTiff", height=height, width=width, count=1,
    dtype="uint8", crs=TARGET_CRS, transform=transform, compress="deflate"
) as dst:
    dst.write(luwu_mask.astype("uint8"), 1)

# 8. Build Landslide & Non-Landslide Sample Dataset
print("\nBuilding Landslide & Non-Landslide inventory...")
g0 = gpd.read_file("data/raw/bnpb_luwu_l0.geojson").to_crs(TARGET_CRS)
g1 = gpd.read_file("data/raw/bnpb_luwu_l1.geojson").to_crs(TARGET_CRS)
all_polys = pd.concat([
    g0[["source_layer", "geometry"]],
    g1[["source_layer", "geometry"]],
], ignore_index=True)
all_polys = gpd.GeoDataFrame(all_polys, crs=TARGET_CRS)

# Centroids inside Kabupaten Luwu
all_polys["centroid"] = all_polys.geometry.centroid
all_polys = all_polys[all_polys["centroid"].within(luwu_union)].copy()
print(f"Total BNPB landslide polygons inside Luwu: {len(all_polys)}")

# Deduplicate centroids within 120 m (greedy spacing filter)
MIN_LS_SPACING = 120.0
kept_rows = []
kept_coords = []
for idx, row in all_polys.iterrows():
    pt = row["centroid"]
    x, y = pt.x, pt.y
    if all(np.hypot(x - kx, y - ky) >= MIN_LS_SPACING for kx, ky in kept_coords):
        kept_coords.append((x, y))
        kept_rows.append({
            "label": 1,
            "source": row["source_layer"],
            "geometry": pt,
        })

ls_gdf = gpd.GeoDataFrame(kept_rows, crs=TARGET_CRS)
print(f"Deduplicated landslide points (>= {MIN_LS_SPACING}m spacing): {len(ls_gdf)}")

# Generate balanced non-landslide points:
# - Inside Kabupaten Luwu land area (landcover != 80 water)
# - Outside 300 m buffer of ALL BNPB landslide polygons
# - Within 3 km buffer of the landslide inventory convex hull (same surveyed Latimojong-Suli Barat-Bajo Barat domain)
# - Minimum 200 m spacing between non-landslide points
rng = np.random.default_rng(42)
ls_exclusion = unary_union(all_polys.geometry).buffer(300.0)
survey_domain = unary_union(all_polys.geometry).convex_hull.buffer(3000.0).intersection(luwu_union)
non_ls_zone = survey_domain.difference(ls_exclusion)

# Sample candidate pixels inside non_ls_zone & landcover != 80
non_ls_mask = rasterize(
    [(non_ls_zone, 1)],
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype="uint8",
).astype(bool) & luwu_mask & (landcover != 80)

cand_rows, cand_cols = np.where(non_ls_mask)
perm = rng.permutation(len(cand_rows))
non_ls_rows = []
non_ls_coords = []
MIN_NON_LS_SPACING = 200.0
target_n = len(ls_gdf)

for p in perm:
    r, c = cand_rows[p], cand_cols[p]
    x, y = rasterio.transform.xy(transform, r, c)
    if all(np.hypot(x - kx, y - ky) >= MIN_NON_LS_SPACING for kx, ky in non_ls_coords):
        non_ls_coords.append((x, y))
        non_ls_rows.append({
            "label": 0,
            "source": "non_landslide_buffer_sample",
            "geometry": Point(x, y),
        })
        if len(non_ls_rows) >= target_n:
            break

non_ls_gdf = gpd.GeoDataFrame(non_ls_rows, crs=TARGET_CRS)
print(f"Generated non-landslide points (min 300m buffer, <=15km domain): {len(non_ls_gdf)}")

# Combine & extract raster values
samples = pd.concat([ls_gdf, non_ls_gdf], ignore_index=True)
samples = gpd.GeoDataFrame(samples, crs=TARGET_CRS)
samples["utm_x"] = samples.geometry.x
samples["utm_y"] = samples.geometry.y

# Add kecamatan name
samples = gpd.sjoin(samples, luwu[["NAME_3", "geometry"]], how="left", predicate="within").drop(columns=["index_right"])
samples = samples.rename(columns={"NAME_3": "kecamatan"})

with rasterio.open(stack_path) as src:
    coords = [(pt.x, pt.y) for pt in samples.geometry]
    vals = np.array(list(src.sample(coords)))
    for i, bname in enumerate(band_names):
        samples[bname] = vals[:, i]

# Drop any nodata rows
before = len(samples)
samples = samples[(samples[band_names] != -9999.0).all(axis=1)].copy()
print(f"Final clean sample dataset: {len(samples)} rows (dropped {before - len(samples)} nodata)")
print("Class balance:\n", samples["label"].value_counts().to_dict())
print("Samples by Kecamatan (landslide=1):\n", samples[samples["label"] == 1]["kecamatan"].value_counts().to_dict())

# Save samples (CSV + GeoJSON in WGS84)
samples.drop(columns=["geometry"]).to_csv("data/processed/samples.csv", index=False)
samples_wgs84 = samples.to_crs("EPSG:4326")
samples_wgs84.to_file("data/processed/samples.geojson", driver="GeoJSON")

# Save preprocessing summary
prep_summary = {
    "study_area": "Kabupaten Luwu, Sulawesi Selatan, Indonesia",
    "crs": TARGET_CRS,
    "resolution_m": RES,
    "grid_shape": [height, width],
    "valid_pixels": int(luwu_mask.sum()),
    "area_km2": round(float(luwu_mask.sum() * RES * RES / 1e6), 2),
    "raw_bnpb_polygons": int(len(all_polys)),
    "deduplicated_landslide_points": int((samples["label"] == 1).sum()),
    "non_landslide_points": int((samples["label"] == 0).sum()),
    "min_landslide_spacing_m": MIN_LS_SPACING,
    "non_landslide_exclusion_buffer_m": 300.0,
    "non_landslide_domain_radius_m": 3000.0,
    "bands": band_names,
}
with open("data/processed/preprocessing_summary.json", "w", encoding="utf-8") as f:
    json.dump(prep_summary, f, indent=2)
print("\nPhase 1 preprocessing complete!")
