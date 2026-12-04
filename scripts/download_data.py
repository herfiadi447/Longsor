"""
Download all open-source geospatial datasets for Kabupaten Luwu, Sulawesi Selatan.
All sources are 100% real, open-access, and logged with access timestamp, URL,
native resolution, and CRS into data/processed/data_sources_log.json.
"""
import datetime
import json
import os
import zipfile
import requests
import urllib3
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.merge import merge
from rasterio.windows import from_bounds
from shapely.geometry import LineString, Polygon, MultiPolygon

urllib3.disable_warnings()
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

ACCESS_DATE = datetime.date.today().isoformat()
s = requests.Session()
s.headers.update({"User-Agent": "Luwu-Landslide-GIS-Portfolio/1.0"})

# Study area bbox (Kabupaten Luwu + 0.05 deg buffer)
luwu = gpd.read_file("data/raw/gadm_luwu_kecamatan.geojson")
minx, miny, maxx, maxy = luwu.total_bounds
BBOX = (minx - 0.05, miny - 0.05, maxx + 0.05, maxy + 0.05)
print(f"Study Area: Kabupaten Luwu, Sulawesi Selatan | Buffered BBOX: {BBOX}")

metadata_log = []


def log_source(name, source, url, resolution, crs, notes=""):
    metadata_log.append({
        "dataset": name,
        "source": source,
        "url": url,
        "access_date": ACCESS_DATE,
        "native_resolution": resolution,
        "native_crs": crs,
        "notes": notes,
    })


# ---------------------------------------------------------------------------
# 1. Admin Boundaries (already downloaded via GADM 4.1)
# ---------------------------------------------------------------------------
log_source(
    "Administrative Boundaries (Kabupaten & Kecamatan)",
    "GADM v4.1 (Indonesia Level 3)",
    "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IDN_3.json.zip",
    "Vector (~1:100,000)",
    "EPSG:4326",
    f"Filtered to Sulawesi Selatan -> Kabupaten Luwu ({len(luwu)} kecamatan).",
)

# ---------------------------------------------------------------------------
# 2. Landslide Inventory (already downloaded from BNPB MapServer)
# ---------------------------------------------------------------------------
log_source(
    "Landslide Inventory (Kabupaten Luwu)",
    "BNPB Geoportal - thematic/Area_Longsor_Luwu (Layers 0 & 1)",
    "https://gis.bnpb.go.id/server/rest/services/thematic/Area_Longsor_Luwu/MapServer",
    "Vector polygons (satellite/field interpretation)",
    "EPSG:4326",
    "Layer 0: area_longsor_interpretasi (210 polygons); Layer 1: Longsor_Luwu_1 (86 polygons).",
)

# ---------------------------------------------------------------------------
# 3. Copernicus DEM GLO-30 (30m) via AWS S3 /vsicurl/ windowed clip
# ---------------------------------------------------------------------------
dem_out = "data/raw/copernicus_dem_luwu.tif"
dem_tiles = [
    "Copernicus_DSM_COG_10_S04_00_E119_00_DEM",
    "Copernicus_DSM_COG_10_S04_00_E120_00_DEM",
    "Copernicus_DSM_COG_10_S03_00_E119_00_DEM",
    "Copernicus_DSM_COG_10_S03_00_E120_00_DEM",
]
if not os.path.exists(dem_out):
    print("Downloading Copernicus DEM GLO-30 tiles (clipped to Luwu bbox)...")
    srcs = []
    for t in dem_tiles:
        url = f"/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{t}/{t}.tif"
        srcs.append(rasterio.open(url))
    mosaic, out_trans = merge(srcs, bounds=BBOX)
    meta = srcs[0].meta.copy()
    meta.update({
        "driver": "GTiff",
        "height": mosaic.shape[1],
        "width": mosaic.shape[2],
        "transform": out_trans,
        "compress": "deflate",
    })
    with rasterio.open(dem_out, "w", **meta) as dst:
        dst.write(mosaic)
    for src in srcs:
        src.close()
    print(f"Saved {dem_out} shape={mosaic.shape}")
else:
    print(f"Cached: {dem_out}")

log_source(
    "Digital Elevation Model (DEM)",
    "Copernicus DEM GLO-30 (ESA / AWS Open Data)",
    "https://copernicus-dem-30m.s3.amazonaws.com/",
    "1 arc-second (~30 m)",
    "EPSG:4326",
    "4 tiles (S03E119, S03E120, S04E119, S04E120) mosaicked and clipped to Luwu.",
)

# ---------------------------------------------------------------------------
# 4. CHIRPS v2.0 Mean Annual Precipitation (2020-2024)
# ---------------------------------------------------------------------------
chirps_out = "data/raw/chirps_mean_2020_2024_luwu.tif"
if not os.path.exists(chirps_out):
    print("Downloading CHIRPS v2.0 annual rainfall (2020-2024, windowed)...")
    arrays = []
    ref_meta = None
    for yr in range(2020, 2025):
        url = f"/vsicurl/https://data.chc.ucsb.edu/products/CHIRPS/v2.0/global_annual/tifs/chirps-v2.0.{yr}.tif"
        with rasterio.open(url) as src:
            win = from_bounds(*BBOX, transform=src.transform)
            data = src.read(1, window=win).astype("float32")
            data[data < 0] = np.nan
            arrays.append(data)
            if ref_meta is None:
                ref_meta = src.meta.copy()
                ref_meta.update({
                    "driver": "GTiff",
                    "height": data.shape[0],
                    "width": data.shape[1],
                    "transform": src.window_transform(win),
                    "dtype": "float32",
                    "nodata": -9999.0,
                    "compress": "deflate",
                })
    mean_rain = np.nanmean(np.stack(arrays, axis=0), axis=0)
    mean_rain = np.where(np.isnan(mean_rain), -9999.0, mean_rain).astype("float32")
    with rasterio.open(chirps_out, "w", **ref_meta) as dst:
        dst.write(mean_rain, 1)
    print(f"Saved {chirps_out} shape={mean_rain.shape}, min={np.nanmin(arrays):.1f}, max={np.nanmax(arrays):.1f} mm/yr")
else:
    print(f"Cached: {chirps_out}")

log_source(
    "Mean Annual Precipitation (2020-2024)",
    "CHIRPS v2.0 (Climate Hazards Group, UCSB)",
    "https://data.chc.ucsb.edu/products/CHIRPS/v2.0/global_annual/tifs/",
    "0.05 deg (~5.5 km)",
    "EPSG:4326",
    "5-year mean of annual precipitation rasters (2020-2024) in mm/year.",
)

# ---------------------------------------------------------------------------
# 5. ESA WorldCover 2021 v200 (10m) via AWS S3 /vsicurl/ windowed clip
# ---------------------------------------------------------------------------
wc_out = "data/raw/worldcover_2021_luwu.tif"
wc_tiles = ["S06E117", "S06E120", "S03E117", "S03E120"]
if not os.path.exists(wc_out):
    print("Downloading ESA WorldCover 2021 v200 (windowed clip to Luwu)...")
    srcs = []
    for t in wc_tiles:
        url = f"/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif"
        srcs.append(rasterio.open(url))
    mosaic, out_trans = merge(srcs, bounds=BBOX)
    meta = srcs[0].meta.copy()
    meta.update({
        "driver": "GTiff",
        "height": mosaic.shape[1],
        "width": mosaic.shape[2],
        "transform": out_trans,
        "compress": "deflate",
    })
    with rasterio.open(wc_out, "w", **meta) as dst:
        dst.write(mosaic)
    for src in srcs:
        src.close()
    print(f"Saved {wc_out} shape={mosaic.shape}")
else:
    print(f"Cached: {wc_out}")

log_source(
    "Land Cover (2021)",
    "ESA WorldCover 10m 2021 v200",
    "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/",
    "10 m",
    "EPSG:4326",
    "4 tiles (S06E117, S06E120, S03E117, S03E120) mosaicked and clipped to Luwu.",
)

# ---------------------------------------------------------------------------
# 6. ISRIC SoilGrids v2.0 (250m) - Clay Content (0-5cm & 15-30cm) via WCS
# ---------------------------------------------------------------------------
soil_out = "data/raw/soilgrids_clay_luwu.tif"
if not os.path.exists(soil_out):
    print("Downloading ISRIC SoilGrids v2.0 clay (0-5cm mean) via WCS...")
    wcs_url = (
        "https://maps.isric.org/mapserv?map=/map/clay.map"
        "&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage"
        "&COVERAGEID=clay_0-5cm_mean"
        "&FORMAT=image/tiff"
        "&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/4326"
        "&OUTPUTCRS=http://www.opengis.net/def/crs/EPSG/0/4326"
        f"&SUBSET=long({BBOX[0]},{BBOX[2]})&SUBSET=lat({BBOX[1]},{BBOX[3]})"
    )
    r = s.get(wcs_url, timeout=60)
    if r.ok and r.headers.get("Content-Type", "").startswith("image/tiff"):
        with open(soil_out, "wb") as f:
            f.write(r.content)
        print(f"Saved {soil_out} ({len(r.content)/1024:.1f} KB)")
    else:
        print("SoilGrids WCS warning:", r.status_code, r.headers.get("Content-Type"), r.text[:300])
else:
    print(f"Cached: {soil_out}")

log_source(
    "Soil Clay Content (0-5 cm)",
    "ISRIC SoilGrids v2.0 (WCS)",
    "https://maps.isric.org/mapserv?map=/map/clay.map",
    "250 m",
    "EPSG:4326",
    "clay_0-5cm_mean (g/kg) via OGC WCS 2.0.1.",
)

# ---------------------------------------------------------------------------
# 7. Geological Faults / Structures (BNPB PETA_GEOLOGI L0 + GEM Active Faults)
# ---------------------------------------------------------------------------
faults_out = "data/raw/geology_faults_luwu.geojson"
if not os.path.exists(faults_out):
    print("Downloading geological faults from BNPB PETA_GEOLOGI L0...")
    # Buffered bbox slightly larger (+0.2 deg) so edge distances are accurate
    fbbox = f"{BBOX[0]-0.2},{BBOX[1]-0.2},{BBOX[2]+0.2},{BBOX[3]+0.2}"
    url = "https://gis.bnpb.go.id/server/rest/services/thematic/PETA_GEOLOGI/MapServer/0/query"
    r = s.get(url, params={
        "where": "1=1",
        "geometry": fbbox,
        "geometryType": "esriGeometryEnvelope",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "NAMOBJ,KLSSTR,REMARK",
        "outSR": "4326",
        "f": "json",
    }, timeout=45, verify=False).json()
    records = []
    for feat in r.get("features", []):
        paths = feat.get("geometry", {}).get("paths", [])
        for p in paths:
            if len(p) >= 2:
                attrs = dict(feat.get("attributes", {}))
                attrs["geometry"] = LineString(p)
                records.append(attrs)
    gdf_faults = gpd.GeoDataFrame(records, crs="EPSG:4326")
    gdf_faults.to_file(faults_out, driver="GeoJSON")
    print(f"Saved {faults_out} ({len(gdf_faults)} fault/structure segments)")
else:
    print(f"Cached: {faults_out}")

log_source(
    "Geological Structures & Faults",
    "BNPB Geoportal - thematic/PETA_GEOLOGI (Layer 0: Peta_Geologi_Geostruktur)",
    "https://gis.bnpb.go.id/server/rest/services/thematic/PETA_GEOLOGI/MapServer/0",
    "Vector (1:250,000 national geological map)",
    "EPSG:4326",
    "Queried with 0.2 deg buffer around Kabupaten Luwu for accurate Euclidean distance.",
)

# ---------------------------------------------------------------------------
# 8. OpenStreetMap Rivers & Roads via Overpass API
# ---------------------------------------------------------------------------
osm_rivers_out = "data/raw/osm_rivers_luwu.geojson"
osm_roads_out = "data/raw/osm_roads_luwu.geojson"


def fetch_overpass_lines(query_body, out_path, label):
    if os.path.exists(out_path):
        print(f"Cached: {out_path}")
        return
    print(f"Querying Overpass API for {label}...")
    s_lat, w_lon, n_lat, e_lon = BBOX[1], BBOX[0], BBOX[3], BBOX[2]
    q = f"""
    [out:json][timeout:90];
    (
      {query_body.format(bbox=f'{s_lat},{w_lon},{n_lat},{e_lon}')}
    );
    out body;
    >;
    out skel qt;
    """
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    data = None
    for ep in endpoints:
        try:
            r = s.post(ep, data={"data": q}, timeout=100)
            if r.ok:
                data = r.json()
                break
            else:
                print(f"  Overpass {ep} returned {r.status_code}")
        except Exception as e:
            print(f"  Overpass {ep} err: {e}")
    if data is None:
        raise RuntimeError(f"Failed to fetch {label} from Overpass API")
    nodes = {el["id"]: (el["lon"], el["lat"]) for el in data["elements"] if el["type"] == "node"}
    recs = []
    for el in data["elements"]:
        if el["type"] == "way":
            coords = [nodes[nid] for nid in el.get("nodes", []) if nid in nodes]
            if len(coords) >= 2:
                tags = el.get("tags", {})
                recs.append({
                    "osm_id": el["id"],
                    "kind": tags.get("waterway") or tags.get("highway") or "",
                    "name": tags.get("name", ""),
                    "geometry": LineString(coords),
                })
    gdf = gpd.GeoDataFrame(recs, crs="EPSG:4326")
    gdf.to_file(out_path, driver="GeoJSON")
    print(f"Saved {out_path} ({len(gdf)} features)")


fetch_overpass_lines('way["waterway"~"^(river|stream)$"]({bbox});', osm_rivers_out, "OSM rivers & streams")
fetch_overpass_lines('way["highway"~"^(trunk|primary|secondary|tertiary|unclassified|residential)$"]({bbox});', osm_roads_out, "OSM roads")

log_source(
    "Rivers & Streams Network",
    "OpenStreetMap (via Overpass API)",
    "https://overpass-api.de/api/interpreter",
    "Vector (crowd-sourced)",
    "EPSG:4326",
    "waterway=river|stream inside Kabupaten Luwu buffered bbox.",
)
log_source(
    "Road Network",
    "OpenStreetMap (via Overpass API)",
    "https://overpass-api.de/api/interpreter",
    "Vector (crowd-sourced)",
    "EPSG:4326",
    "highway=trunk|primary|secondary|tertiary|unclassified|residential inside Kabupaten Luwu buffered bbox.",
)

with open("data/processed/data_sources_log.json", "w", encoding="utf-8") as f:
    json.dump(metadata_log, f, indent=2, ensure_ascii=False)
print("\nAll downloads complete! Logged to data/processed/data_sources_log.json")
