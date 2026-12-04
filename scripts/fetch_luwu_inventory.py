import json
import os
import zipfile
import requests
import urllib3
import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon

urllib3.disable_warnings()
os.makedirs("data/raw", exist_ok=True)
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0"})

# 1. Download GADM 4.1 Level 2 & 3 for Indonesia
for lvl in [2, 3]:
    zpath = f"data/raw/gadm41_IDN_{lvl}.json.zip"
    jpath = f"data/raw/gadm41_IDN_{lvl}.json"
    if not os.path.exists(jpath):
        print(f"Downloading GADM L{lvl}...")
        r = s.get(f"https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IDN_{lvl}.json.zip", timeout=60)
        r.raise_for_status()
        with open(zpath, "wb") as f:
            f.write(r.content)
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall("data/raw")
        print(f"Extracted {jpath}")

# Extract Sulawesi Selatan & Kabupaten Luwu from GADM L3
gdf_l3 = gpd.read_file("data/raw/gadm41_IDN_3.json")
sulsel = gdf_l3[gdf_l3["NAME_1"].str.contains("SulawesiSelatan|Sulawesi Selatan", case=False, na=False)]
print("Sulsel NAME_2 unique:", sorted(sulsel["NAME_2"].unique()))
luwu = sulsel[sulsel["NAME_2"] == "Luwu"].copy()
print(f"Kab. Luwu kecamatan count: {len(luwu)}, bounds: {luwu.total_bounds}")
print("Kecamatan:", sorted(luwu["NAME_3"].unique()))

# 2. Download BNPB Area_Longsor_Luwu L0 (chunked by FID) and L1
def fetch_esri_polygons(layer_id, chunk_size=50):
    base = f"https://gis.bnpb.go.id/server/rest/services/thematic/Area_Longsor_Luwu/MapServer/{layer_id}/query"
    # Get all object IDs / FIDs
    r = s.get(base, params={"where": "1=1", "returnIdsOnly": "true", "f": "json"}, timeout=20, verify=False).json()
    oids = sorted(r.get("objectIds", []))
    id_field = r.get("objectIdFieldName", "FID")
    print(f"Layer {layer_id}: {len(oids)} features (id_field={id_field})")
    records = []
    for i in range(0, len(oids), chunk_size):
        batch = oids[i:i+chunk_size]
        where = f"{id_field} IN ({','.join(map(str, batch))})"
        resp = s.get(base, params={"where": where, "outFields": "*", "f": "json"}, timeout=30, verify=False).json()
        for feat in resp.get("features", []):
            rings = feat.get("geometry", {}).get("rings", [])
            if not rings:
                continue
            polys = [Polygon(ring) for ring in rings if len(ring) >= 4]
            if not polys:
                continue
            geom = polys[0] if len(polys) == 1 else MultiPolygon(polys)
            if not geom.is_valid:
                geom = geom.buffer(0)
            attrs = feat.get("attributes", {})
            attrs["source_layer"] = f"Area_Longsor_Luwu_L{layer_id}"
            attrs["geometry"] = geom
            records.append(attrs)
    return gpd.GeoDataFrame(records, crs="EPSG:4326")

g0 = fetch_esri_polygons(0, chunk_size=40)
g1 = fetch_esri_polygons(1, chunk_size=50)
print("L0 bounds:", g0.total_bounds, "count:", len(g0))
print("L1 bounds:", g1.total_bounds, "count:", len(g1))

g0.to_file("data/raw/bnpb_luwu_l0.geojson", driver="GeoJSON")
g1.to_file("data/raw/bnpb_luwu_l1.geojson", driver="GeoJSON")
luwu.to_file("data/raw/gadm_luwu_kecamatan.geojson", driver="GeoJSON")

# Check which kecamatan contain landslides
luwu_utm = luwu.to_crs("EPSG:32751")
g0_pts = g0.to_crs("EPSG:32751").copy()
g0_pts["geometry"] = g0_pts.geometry.centroid
joined = gpd.sjoin(g0_pts, luwu_utm[["NAME_3", "geometry"]], how="left", predicate="within")
print("\nL0 centroids per Kecamatan:\n", joined["NAME_3"].value_counts(dropna=False))

g1_pts = g1.to_crs("EPSG:32751").copy()
g1_pts["geometry"] = g1_pts.geometry.centroid
joined1 = gpd.sjoin(g1_pts, luwu_utm[["NAME_3", "geometry"]], how="left", predicate="within")
print("\nL1 centroids per Kecamatan:\n", joined1["NAME_3"].value_counts(dropna=False))
