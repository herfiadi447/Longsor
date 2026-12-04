# Peta Kerentanan Tanah Longsor Kabupaten Luwu, Sulawesi Selatan (Random Forest & WebGIS)

Pemetaan kerentanan tanah longsor berbasis *machine learning* (**Random Forest** dengan **5-Fold Spatial Block Cross-Validation** dan interpretabilitas **SHAP**) untuk **Kabupaten Luwu, Provinsi Sulawesi Selatan** (21 kecamatan, luas 2.901,10 km²), disajikan sebagai **WebGIS interaktif statis** berbasis MapLibre GL JS tanpa backend dan tanpa API key berbayar.

> **Demo Live:** [https://longsor-eta.vercel.app/](https://longsor-eta.vercel.app/) *(di-deploy via Vercel; folder output = `web/`)*

---

## 1. Tujuan Proyek

Kabupaten Luwu memiliki gradien topografi ekstrem dari dataran pesisir hingga Pegunungan Latimojong (elevasi −0,5 m hingga 3.429 m) dengan curah hujan tahunan tinggi (2.596–4.288 mm/tahun) dan struktur geologi aktif, menjadikannya salah satu wilayah paling rawan tanah longsor di Sulawesi Selatan (termasuk kejadian longsor besar Mei 2024 di Latimojong, Suli Barat, dan Bajo Barat).

Proyek ini membangun alur kerja GIS, penginderaan jauh, dan *machine learning* yang dapat direproduksi sepenuhnya dari data terbuka mentah hingga aplikasi WebGIS siap produksi:
1. Akuisisi & penyelarasan 8 dataset geospasial terbuka ke satu CRS (**WGS 84 / UTM Zona 51S, `EPSG:32751`**) resolusi **60 m**.
2. Seleksi multikolinearitas (*Variance Inflation Factor*, VIF ≤ 5,0) dan validasi silang berbasis blok spasial (*Spatial Block CV*) untuk mencegah kebocoran autokorelasi spasial.
3. Pelatihan & tuning Random Forest dibandingkan baseline Logistic Regression, dilengkapi analisis **SHAP** (*TreeExplainer*).
4. Ekspor aset statis ringan (**4,10 MB total**) dan visualisasi WebGIS dwibahasa (ID/EN) responsif untuk desktop dan perangkat seluler.

---

## 2. Sumber Data Terbuka

Seluruh data berasal dari sumber terbuka resmi (tanpa data sintetis). Tanggal akses: **4 Desember 2026** (tercatat otomatis di `web/data/data_sources_log.json`).

| Dataset | Sumber | Resolusi Asli | CRS Asli | Keterangan |
|---|---|---|---|---|
| **Inventaris Longsor** | [BNPB Geoportal — `thematic/Area_Longsor_Luwu`](https://gis.bnpb.go.id/server/rest/services/thematic/Area_Longsor_Luwu/MapServer) | Vektor poligon | `EPSG:4326` | Layer 0 (`area_longsor_interpretasi`, 210 poligon) + Layer 1 (`Longsor_Luwu_1`, 86 poligon) → 246 titik unik (jarak min. 120 m). |
| **Batas Administrasi** | [GADM v4.1 (Indonesia Level 3)](https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IDN_3.json.zip) | Vektor (~1:100.000) | `EPSG:4326` | 21 kecamatan di Kabupaten Luwu, Sulawesi Selatan. |
| **DEM & Turunan Topografi** | [Copernicus DEM GLO-30 (ESA / AWS)](https://copernicus-dem-30m.s3.amazonaws.com/) | 1 arc-sec (~30 m) | `EPSG:4326` | 4 tile (`S03E119`, `S03E120`, `S04E119`, `S04E120`); diturunkan menjadi elevasi, kemiringan, aspek (`sin`/`cos`), kelengkungan, dan TWI (D8). |
| **Curah Hujan Tahunan** | [CHIRPS v2.0 (UCSB)](https://data.chc.ucsb.edu/products/CHIRPS/v2.0/global_annual/tifs/) | 0,05° (~5,5 km) | `EPSG:4326` | Rata-rata curah hujan tahunan 5 tahun (2020–2024, mm/tahun). |
| **Tutupan Lahan** | [ESA WorldCover 10m 2021 v200](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/) | 10 m | `EPSG:4326` | 4 tile (`S03E117`, `S03E120`, `S06E117`, `S06E120`), di-resample secara *mode* ke 60 m. |
| **Kandungan Lempung Tanah** | [ISRIC SoilGrids v2.0 (WCS)](https://maps.isric.org/mapserv?map=/map/clay.map) | 250 m | `EPSG:4326` | `clay_0-5cm_mean` (g/kg) melalui OGC WCS 2.0.1. |
| **Sesar & Struktur Geologi** | [BNPB Geoportal — `thematic/PETA_GEOLOGI`](https://gis.bnpb.go.id/server/rest/services/thematic/PETA_GEOLOGI/MapServer/0) | Vektor (1:250.000) | `EPSG:4326` | 1.066 segmen struktur geologi (pengganti transparan karena `geoportal.esdm.go.id` berstatus *ESDM-MAINTENANCE* saat akses). |
| **Sungai & Jalan** | [OpenStreetMap (Overpass API)](https://overpass-api.de/api/interpreter) | Vektor | `EPSG:4326` | 809 fitur sungai/anak sungai & 15.442 fitur jalan untuk jarak Euclidean. |

---

## 3. Metodologi

1. **Penyelarasan Spasial:** Seluruh raster diproyeksikan ulang ke `EPSG:32751` (UTM Zona 51S) dengan grid seragam **60 m** (`1023 × 1849` piksel; `805.862` piksel valid di dalam Kabupaten Luwu).
2. **Sampling Longsor & Non-Longsor:**
   - 296 poligon longsor BNPB diekstrak sentroidnya dan dideduplikasi dengan jarak minimum **120 m** (2 piksel) → **246 titik longsor** (Latimojong: 155, Suli Barat: 66, Bajo Barat: 25).
   - **248 titik non-longsor** (total **494 sampel** seimbang) dibangkitkan di luar **buffer eksklusi minimum 300 m** dari seluruh poligon longsor, berada di dalam domain survei radius **3 km** dari *convex hull* inventaris, jarak antar titik ≥ 200 m, dan mengeluarkan badan air (`WorldCover = 80`).
3. **Seleksi Multikolinearitas (VIF ≤ 5,0):**
   - `lc_cropland` dibuang sebelum VIF (*zero-variance* di domain sampel pegunungan).
   - `elevation` dibuang karena `VIF = 10,161 > 5,0` (berkorelasi kuat dengan gradien orografis curah hujan & lempung tanah).
   - **11 faktor independen** dipertahankan dengan seluruh `VIF ≤ 2,62`.
4. **Spatial Block Cross-Validation (5-Fold):**
   - Wilayah sampel dibagi menjadi blok grid spasial **2 km × 2 km** (`StratifiedGroupKFold(n_splits=5)`, Roberts et al., 2017 *Ecography*) agar tidak ada kebocoran spasial antara *train* dan *test* sekaligus menjaga keseimbangan kelas di setiap fold.
5. **Klasifikasi 5 Kelas Kerentanan:**
   - Probabilitas $P \in [0, 1]$ diklasifikasikan dengan metode **Equal Interval** (`0,0–0,2` Sangat Rendah; `0,2–0,4` Rendah; `0,4–0,6` Sedang; `0,6–0,8` Tinggi; `0,8–1,0` Sangat Tinggi) agar ambang kelas memiliki makna probabilistik langsung lintas kecamatan.

---

## 4. Hasil & Metrik Asli

Seluruh angka di bawah ini berasal langsung dari eksekusi [`notebooks/01_landslide_susceptibility_rf.ipynb`](notebooks/01_landslide_susceptibility_rf.ipynb) dan identik dengan [`web/data/model_metrics.json`](web/data/model_metrics.json).

### Perbandingan Model (5-Fold Spatial Block CV, n = 494)

| Model | Hyperparameter Terbaik | OOF AUC-ROC | Mean Fold AUC | Akurasi | Precision | Recall | F1-Score | Confusion Matrix (TN/FP/FN/TP) |
|---|---|---|---|---|---|---|---|---|
| **Random Forest** | `n_estimators=400`, `max_depth=None`, `min_samples_leaf=2`, `max_features='sqrt'` | **0,8836** | **0,8923 ± 0,0533** | **79,96%** | **0,8267** | 0,7561 | **0,7898** | 209 / 39 / 60 / 186 |
| **Logistic Regression** *(baseline)* | `C=0.1` (terstandardisasi) | 0,8555 | 0,8652 ± 0,0572 | 78,14% | 0,7805 | **0,7805** | 0,7805 | 194 / 54 / 54 / 192 |

### 5 Faktor Pengondisi Paling Berpengaruh (SHAP & Gini)

| Peringkat | Faktor | Mean \|SHAP\| | Gini (MDI) |
|---|---|---|---|
| 1 | Jarak ke Jalan (`dist_road`) | **0,1104** | 0,1674 |
| 2 | Curah Hujan Tahunan (`rainfall`) | **0,0880** | 0,1632 |
| 3 | Jarak ke Sesar Geologi (`dist_fault`) | **0,0750** | 0,1590 |
| 4 | Kemiringan Lereng (`slope`) | **0,0679** | 0,1136 |
| 5 | Kandungan Lempung Tanah (`soil_clay`) | **0,0491** | 0,0942 |

### Distribusi Luas Kelas Kerentanan Kabupaten Luwu (2.901,10 km²)

| Kelas | Rentang Probabilitas | Luas (km²) | Persentase (%) |
|---|---|---|---|
| 1 — Sangat Rendah | `0,0 – 0,2` | 1.237,11 | 42,64% |
| 2 — Rendah | `0,2 – 0,4` | 1.197,75 | 41,29% |
| 3 — Sedang | `0,4 – 0,6` | 363,97 | 12,55% |
| 4 — Tinggi | `0,6 – 0,8` | 74,73 | 2,58% |
| 5 — Sangat Tinggi | `0,8 – 1,0` | 27,54 | 0,95% |

- **97,15%** titik longsor historis berada di kelas **Tinggi + Sangat Tinggi** (`P ≥ 0,6`), yang hanya mencakup **3,53%** (`102,27 km²`) total luas Kabupaten Luwu.
- Kecamatan dengan proporsi kelas Tinggi + Sangat Tinggi tertinggi: **Latimojong** (44,78 km² / 13,83%), **Larompong** (25,97 km² / 11,36%), **Suli Barat** (13,24 km² / 7,16%), **Larompong Selatan** (6,11 km² / 5,44%), dan **Ponrang** (5,51 km² / 4,91%).

---

## 5. Keterbatasan Model (Transparansi Ilmiah)

1. **Bias Spasial Inventaris:** Poligon BNPB (`Area_Longsor_Luwu`) terpusat pada kejadian longsor besar Mei 2024 di wilayah selatan (Latimojong, Suli Barat, Bajo Barat). Prediksi pada kecamatan di Luwu bagian utara (Walenrang–Lamasi) merupakan ekstrapolasi spasial dan perlu diverifikasi dengan inventaris lokal.
2. **Potensi Bias Akses Jalan:** `dist_road` muncul sebagai fitur dengan nilai SHAP tertinggi (`0,1104`). Secara fisik, pemotongan lereng untuk jalan memang menurunkan faktor keamanan lereng (*road-cut destabilization*), namun faktor ini juga dapat membawa bias pelaporan/deteksi di dekat koridor jalan.
3. **Validasi Hanya Internal:** Model divalidasi secara internal melalui *5-Fold Spatial Block CV* pada kejadian 2024; belum dilakukan validasi temporal terhadap kejadian independen pasca-2024 maupun pengujian geoteknik lapangan.
4. **Resolusi & Parameter Geoteknik:** CHIRPS (~5,5 km) dan SoilGrids (250 m) memiliki resolusi asli lebih kasar dari grid pemodelan 60 m. Parameter fisik lokal seperti ketebalan tanah pelapukan, muka air tanah, kohesi ($c$), dan sudut geser dalam ($\phi$) tidak dimodelkan secara eksplisit.

---

## 6. Struktur Repositori & Cara Menjalankan Ulang

```text
├── notebooks/
│   └── 01_landslide_susceptibility_rf.ipynb   # Notebook pemodelan lengkap & reproducible
├── scripts/
│   ├── fetch_luwu_inventory.py                # Unduh batas GADM & inventaris BNPB Luwu
│   ├── download_data.py                       # Unduh DEM, CHIRPS, WorldCover, SoilGrids, OSM, Sesar
│   ├── preprocess_data.py                     # Penyelarasan UTM 51S 60 m, turunan DEM, TWI, sampling
│   ├── build_notebook.py                      # Generator struktur notebook
│   └── export_web_assets.py                   # Ekspor aset statis WebGIS (< 5 MB)
├── data/
│   └── processed/                             # Data turunan kecil (CSV, GeoJSON, JSON); raster besar di .gitignore
├── web/                                       # Output statis untuk Vercel (4,10 MB data + HTML/CSS/JS)
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── data/
├── requirements.txt
├── vercel.json
└── README.md
```

### Reproduksi End-to-End

```bash
# 1. Buat virtual environment & instal dependensi
python -m venv .venv
.venv\Scripts\activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 2. Unduh data terbuka mentah & pra-pemrosesan (Fase 1)
python scripts/fetch_luwu_inventory.py
python scripts/download_data.py
python scripts/preprocess_data.py

# 3. Jalankan ulang notebook pemodelan (Fase 2)
jupyter nbconvert --to notebook --execute --inplace notebooks/01_landslide_susceptibility_rf.ipynb

# 4. Ekspor aset WebGIS statis (Fase 3)
python scripts/export_web_assets.py

# 5. Jalankan WebGIS secara lokal (Fase 4)
python -m http.server 8765 --directory web
```

---

## 7. Lisensi

Kode sumber proyek ini dirilis di bawah lisensi **MIT** ([`LICENSE`](LICENSE)). Hak cipta dan lisensi masing-masing dataset terbuka (BNPB, Copernicus/ESA, CHIRPS/UCSB, ISRIC SoilGrids, OpenStreetMap, GADM) tetap mengikuti ketentuan penyedia data asli.
