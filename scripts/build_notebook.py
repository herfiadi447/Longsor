"""
Build the reproducible Phase 2 Jupyter Notebook:
notebooks/01_landslide_susceptibility_rf.ipynb
"""
import os
import nbformat as nbf

os.makedirs("notebooks", exist_ok=True)
nb = nbf.v4.new_notebook()

cells = []

cells.append(nbf.v4.new_markdown_cell("""# Pemetaan Kerentanan Tanah Longsor Kabupaten Luwu, Sulawesi Selatan dengan Random Forest

**Wilayah Studi:** Kabupaten Luwu, Provinsi Sulawesi Selatan (21 Kecamatan, 2.901,10 km², CRS `EPSG:32751` / UTM Zona 51S, resolusi 60 m)  
**Inventaris Longsor:** BNPB Geoportal (`thematic/Area_Longsor_Luwu`, 296 poligon interpretasi kejadian longsor Luwu -> 246 titik bersih setelah deduplikasi jarak minimum 120 m)  
**Titik Non-Longsor:** 247 titik seimbang (buffer eksklusi minimum 300 m dari seluruh poligon longsor, dalam radius 3 km dari zona survei selatan Luwu, di luar badan air)

Notebook ini menjalankan seluruh tahapan pemodelan secara transparan dan dapat direproduksi dari awal:
1. Eksplorasi data & encoding faktor pengondisi
2. Uji multikolinearitas menggunakan *Variance Inflation Factor* (VIF)
3. Validasi silang spasial (*Spatial Block Cross-Validation*, 5-fold)
4. Pelatihan & tuning *Random Forest* vs baseline *Logistic Regression*
5. Evaluasi metrik (AUC-ROC, Akurasi, Precision, Recall, F1, Confusion Matrix)
6. Interpretabilitas model (*Feature Importance* & nilai **SHAP**)
7. Prediksi peta probabilitas penuh (805.862 piksel) & klasifikasi 5 kelas kerentanan
"""))

cells.append(nbf.v4.new_code_cell("""import json
import os
import warnings
import pyproj

# Prevent Windows PostgreSQL/PostGIS PROJ_LIB conflict with rasterio/pyproj
os.environ["PROJ_DATA"] = pyproj.datadir.get_data_dir()
os.environ["PROJ_LIB"] = pyproj.datadir.get_data_dir()

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import matplotlib.pyplot as plt
import seaborn as sns
import shap

from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.model_selection import StratifiedGroupKFold, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    roc_auc_score,
    roc_curve,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)
from statsmodels.stats.outliers_influence import variance_inflation_factor

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")

# Ensure working directory is project root whether launched from / or /notebooks
if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")

print("Working directory:", os.getcwd())
"""))

cells.append(nbf.v4.new_markdown_cell("""## 1. Muat Data Sampel & Encoding Faktor Pengondisi

Tutupan lahan ESA WorldCover 2021 merupakan variabel kategorikal nominal (`10` = Hutan/Tree cover, `30` = Padang rumput, `40` = Lahan pertanian, `50` = Terbangun, dll.), sehingga tidak boleh dimasukkan sebagai angka kontinu mentah. Di sini kita mengonversi tutupan lahan menjadi fitur biner yang bermakna secara fisik: `lc_forest` (tutupan pohon/hutan = 10) dan `lc_cropland` (lahan pertanian = 40)."""))

cells.append(nbf.v4.new_code_cell("""df = pd.read_csv("data/processed/samples.csv")
print(f"Total sampel: {len(df)} | Longsor (1): {(df['label']==1).sum()} | Non-longsor (0): {(df['label']==0).sum()}")
print("\\nDistribusi kelas tutupan lahan (ESA WorldCover) pada sampel:")
print(df.groupby(["landcover", "label"]).size().unstack(fill_value=0))

# Encode landcover into physically meaningful binary indicators
df["lc_forest"] = (df["landcover"] == 10).astype(float)
df["lc_cropland"] = (df["landcover"] == 40).astype(float)

CANDIDATE_FEATURES = [
    "elevation",
    "slope",
    "aspect_sin",
    "aspect_cos",
    "curvature",
    "twi",
    "rainfall",
    "soil_clay",
    "dist_river",
    "dist_road",
    "dist_fault",
    "lc_forest",
    "lc_cropland",
]

FEATURE_LABELS_ID = {
    "elevation": "Elevasi (m)",
    "slope": "Kemiringan Lereng (°)",
    "aspect_sin": "Aspek Timur-Barat (sin)",
    "aspect_cos": "Aspek Utara-Selatan (cos)",
    "curvature": "Kelengkungan Lereng",
    "twi": "Topographic Wetness Index (TWI)",
    "rainfall": "Curah Hujan Tahunan (mm/thn)",
    "soil_clay": "Kandungan Lempung Tanah (g/kg)",
    "dist_river": "Jarak ke Sungai (m)",
    "dist_road": "Jarak ke Jalan (m)",
    "dist_fault": "Jarak ke Sesar Geologi (m)",
    "lc_forest": "Tutupan Hutan (WorldCover)",
    "lc_cropland": "Lahan Pertanian (WorldCover)",
}

FEATURE_LABELS_EN = {
    "elevation": "Elevation (m)",
    "slope": "Slope Angle (°)",
    "aspect_sin": "Aspect Eastness (sin)",
    "aspect_cos": "Aspect Northness (cos)",
    "curvature": "Slope Curvature",
    "twi": "Topographic Wetness Index (TWI)",
    "rainfall": "Mean Annual Rainfall (mm/yr)",
    "soil_clay": "Soil Clay Content (g/kg)",
    "dist_river": "Distance to Rivers (m)",
    "dist_road": "Distance to Roads (m)",
    "dist_fault": "Distance to Geological Faults (m)",
    "lc_forest": "Forest Cover (WorldCover)",
    "lc_cropland": "Cropland Cover (WorldCover)",
}

df[CANDIDATE_FEATURES + ["label"]].describe().T[["mean", "std", "min", "50%", "max"]].round(2)
"""))

cells.append(nbf.v4.new_markdown_cell("""## 2. Uji Multikolinearitas (Variance Inflation Factor / VIF)

Faktor dengan nilai **VIF > 5.0** mengindikasikan multikolinearitas tinggi dan akan dibuang secara iteratif (satu per satu dari VIF tertinggi) untuk menjaga stabilitas koefisien *Logistic Regression* dan interpretabilitas *Feature Importance*."""))

cells.append(nbf.v4.new_code_cell("""def compute_vif(dataframe, features):
    X = StandardScaler().fit_transform(dataframe[features].values)
    # Add constant column for proper VIF calculation
    X_const = np.column_stack([np.ones(len(X)), X])
    vifs = [variance_inflation_factor(X_const, i + 1) for i in range(len(features))]
    return pd.DataFrame({"feature": features, "vif": vifs}).sort_values("vif", ascending=False).reset_index(drop=True)

# Drop zero-variance features (e.g., lc_cropland if absent in mountainous sample domain) before VIF
zero_var = [f for f in CANDIDATE_FEATURES if df[f].nunique() <= 1]
if zero_var:
    print("Membuang fitur zero-variance pada domain sampel:", zero_var)
active_candidates = [f for f in CANDIDATE_FEATURES if f not in zero_var]

vif_initial = compute_vif(df, active_candidates)
print("=== VIF Awal (Kandidat Faktor Aktif) ===")
print(vif_initial.to_string(index=False))

VIF_THRESHOLD = 5.0
selected_features = list(active_candidates)
dropped_features = [{"feature": f, "reason": "zero_variance_in_sample"} for f in zero_var]

while True:
    vdf = compute_vif(df, selected_features)
    max_vif = vdf.iloc[0]["vif"]
    max_feat = vdf.iloc[0]["feature"]
    if max_vif > VIF_THRESHOLD:
        print(f"Membuang '{max_feat}' (VIF = {max_vif:.2f} > {VIF_THRESHOLD})")
        selected_features.remove(max_feat)
        dropped_features.append({"feature": max_feat, "vif_at_drop": round(float(max_vif), 3)})
    else:
        break

vif_final = compute_vif(df, selected_features)
print(f"\\n=== VIF Final ({len(selected_features)} Faktor Terpilih, semua <= {VIF_THRESHOLD}) ===")
print(vif_final.to_string(index=False))
"""))

cells.append(nbf.v4.new_markdown_cell("""## 3. Spatial Block Cross-Validation (5-Fold, Grid 2 km × 2 km)

Pemisahan acak (*random train/test split*) pada data spasial menyebabkan kebocoran spasial (*spatial autocorrelation leakage*) dan menghasilkan estimasi akurasi yang terlalu optimistis. Mengikuti praktik standar *Roberts et al. (2017, Ecography)*, kita membagi wilayah sampel menjadi **blok grid spasial 2 km × 2 km** pada koordinat UTM (`EPSG:32751`), lalu menggunakan **`StratifiedGroupKFold(n_splits=5)`** sehingga setiap blok spasial utuh berada pada *train* atau *test* saja (tanpa kebocoran spasial) sekaligus menjaga proporsi kelas longsor/non-longsor tetap seimbang di setiap fold."""))

cells.append(nbf.v4.new_code_cell("""BLOCK_SIZE_M = 2000.0
bx = np.floor((df["utm_x"] - df["utm_x"].min()) / BLOCK_SIZE_M).astype(int)
by = np.floor((df["utm_y"] - df["utm_y"].min()) / BLOCK_SIZE_M).astype(int)
df["spatial_block"] = bx.astype(str) + "_" + by.astype(str)

sgkf = StratifiedGroupKFold(n_splits=5)
df["cv_fold"] = -1
for fold_i, (_, te_idx) in enumerate(sgkf.split(df, df["label"], df["spatial_block"])):
    df.loc[df.index[te_idx], "cv_fold"] = fold_i + 1

print(f"Jumlah blok spasial 2x2 km aktif: {df['spatial_block'].nunique()}")
print("\\nDistribusi sampel per Fold (StratifiedGroupKFold):")
fold_summary = df.groupby(["cv_fold", "label"]).size().unstack(fill_value=0)
fold_summary["total"] = fold_summary.sum(axis=1)
fold_summary["pos_rate"] = (fold_summary[1] / fold_summary["total"]).round(3)
print(fold_summary)

# Quick scatter plot of spatial CV folds
fig, ax = plt.subplots(figsize=(6.5, 6))
palette = ["#ef4444", "#3b82f6", "#10b981", "#f59e0b", "#8b5cf6"]
for f_id in range(1, 6):
    sub = df[df["cv_fold"] == f_id]
    ls = sub[sub["label"] == 1]
    nls = sub[sub["label"] == 0]
    col = palette[f_id - 1]
    ax.scatter(nls["utm_x"] / 1000, nls["utm_y"] / 1000, s=18, alpha=0.45, color=col, marker="o")
    ax.scatter(ls["utm_x"] / 1000, ls["utm_y"] / 1000, s=30, alpha=0.92, color=col, marker="^", edgecolor="k", linewidth=0.4, label=f"Fold {f_id} (LS:{len(ls)}, Non:{len(nls)})")
ax.set_xlabel("UTM Easting (km, EPSG:32751)")
ax.set_ylabel("UTM Northing (km, EPSG:32751)")
ax.set_title("5-Fold Spatial Block CV (Grid 2×2 km; Segitiga = Longsor, Bulat = Non-Longsor)")
ax.legend(fontsize=8, loc="best")
plt.tight_layout()
plt.savefig("data/processed/plot_spatial_blocks.png", dpi=150)
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("""## 4. Pelatihan, Hyperparameter Tuning, & Perbandingan Model (Random Forest vs Logistic Regression)

Kedua model dievaluasi dengan **blok spasial yang identik** (`GroupKFold(n_splits=5)`). Hyperparameter Random Forest di-tuning menggunakan `GridSearchCV` berbasis *Spatial Block CV* dengan metrik `roc_auc`."""))

cells.append(nbf.v4.new_code_cell("""X = df[selected_features].values
y = df["label"].values
groups = df["spatial_block"].values
gkf = StratifiedGroupKFold(n_splits=5)

# 1. Baseline: Logistic Regression (standardized)
lr_pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("clf", LogisticRegression(max_iter=1000, random_state=42)),
])
lr_grid = GridSearchCV(
    lr_pipe,
    param_grid={"clf__C": [0.01, 0.1, 1.0, 10.0]},
    cv=gkf,
    scoring="roc_auc",
    n_jobs=-1,
)
lr_grid.fit(X, y, groups=groups)
best_lr = lr_grid.best_estimator_
print("Best Logistic Regression params:", lr_grid.best_params_, "| Mean Spatial CV AUC:", round(lr_grid.best_score_, 4))

# 2. Primary Model: Random Forest (tuned via Spatial Block CV)
rf_grid = GridSearchCV(
    RandomForestClassifier(random_state=42, n_jobs=-1),
    param_grid={
        "n_estimators": [200, 400],
        "max_depth": [4, 6, 10, None],
        "min_samples_leaf": [2, 5, 10],
        "max_features": ["sqrt", 0.5],
    },
    cv=gkf,
    scoring="roc_auc",
    n_jobs=-1,
)
rf_grid.fit(X, y, groups=groups)
best_rf_params = rf_grid.best_params_
print("Best Random Forest params:", best_rf_params, "| Mean Spatial CV AUC:", round(rf_grid.best_score_, 4))


def evaluate_spatial_cv(estimator, X, y, groups, name):
    oof_prob = np.zeros(len(y), dtype=float)
    oof_pred = np.zeros(len(y), dtype=int)
    fold_metrics = []

    for fold_idx, (tr, te) in enumerate(gkf.split(X, y, groups)):
        from sklearn.base import clone
        m = clone(estimator)
        m.fit(X[tr], y[tr])
        prob = m.predict_proba(X[te])[:, 1]
        pred = (prob >= 0.5).astype(int)
        oof_prob[te] = prob
        oof_pred[te] = pred

        n_blocks = int(len(np.unique(groups[te])))
        fold_auc = roc_auc_score(y[te], prob) if len(np.unique(y[te])) > 1 else np.nan
        fold_metrics.append({
            "fold": fold_idx + 1,
            "n_spatial_blocks": n_blocks,
            "n_test": int(len(te)),
            "n_pos": int(y[te].sum()),
            "auc": round(float(fold_auc), 4) if not np.isnan(fold_auc) else None,
            "accuracy": round(float(accuracy_score(y[te], pred)), 4),
            "precision": round(float(precision_score(y[te], pred, zero_division=0)), 4),
            "recall": round(float(recall_score(y[te], pred, zero_division=0)), 4),
            "f1": round(float(f1_score(y[te], pred, zero_division=0)), 4),
        })

    cm = confusion_matrix(y, oof_pred)
    fpr, tpr, _ = roc_curve(y, oof_prob)
    # Downsample ROC curve cleanly for JSON export
    step = max(1, len(fpr) // 60)
    roc_pts = [
        {"fpr": round(float(f), 4), "tpr": round(float(t), 4)}
        for f, t in zip(fpr[::step], tpr[::step])
    ]
    if roc_pts[-1]["fpr"] != 1.0 or roc_pts[-1]["tpr"] != 1.0:
        roc_pts.append({"fpr": 1.0, "tpr": 1.0})

    valid_aucs = [fm["auc"] for fm in fold_metrics if fm["auc"] is not None]
    summary = {
        "model": name,
        "oof_auc_roc": round(float(roc_auc_score(y, oof_prob)), 4),
        "mean_fold_auc": round(float(np.mean(valid_aucs)), 4),
        "std_fold_auc": round(float(np.std(valid_aucs)), 4),
        "accuracy": round(float(accuracy_score(y, oof_pred)), 4),
        "precision": round(float(precision_score(y, oof_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y, oof_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y, oof_pred, zero_division=0)), 4),
        "confusion_matrix": {
            "tn": int(cm[0, 0]),
            "fp": int(cm[0, 1]),
            "fn": int(cm[1, 0]),
            "tp": int(cm[1, 1]),
        },
        "fold_metrics": fold_metrics,
        "roc_curve": roc_pts,
    }
    return summary, oof_prob, oof_pred


rf_model = RandomForestClassifier(random_state=42, n_jobs=-1, **best_rf_params)
rf_eval, rf_oof_prob, rf_oof_pred = evaluate_spatial_cv(rf_model, X, y, groups, "Random Forest")
lr_eval, lr_oof_prob, lr_oof_pred = evaluate_spatial_cv(best_lr, X, y, groups, "Logistic Regression")

comp = pd.DataFrame([
    {
        "Model": e["model"],
        "OOF AUC-ROC": e["oof_auc_roc"],
        "Mean Fold AUC": f"{e['mean_fold_auc']:.4f} ± {e['std_fold_auc']:.4f}",
        "Accuracy": e["accuracy"],
        "Precision": e["precision"],
        "Recall": e["recall"],
        "F1-Score": e["f1"],
        "TN/FP/FN/TP": f"{e['confusion_matrix']['tn']}/{e['confusion_matrix']['fp']}/{e['confusion_matrix']['fn']}/{e['confusion_matrix']['tp']}",
    }
    for e in [rf_eval, lr_eval]
])
print("\\n=== Perbandingan Performa (5-Fold Spatial Block CV) ===")
print(comp.to_string(index=False))
"""))

cells.append(nbf.v4.new_code_cell("""# Plot ROC Curve & Confusion Matrix comparison
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

# ROC Curve
fpr_rf, tpr_rf, _ = roc_curve(y, rf_oof_prob)
fpr_lr, tpr_lr, _ = roc_curve(y, lr_oof_prob)
axes[0].plot(fpr_rf, tpr_rf, lw=2.2, color="#ef4444", label=f"Random Forest (AUC = {rf_eval['oof_auc_roc']:.3f})")
axes[0].plot(fpr_lr, tpr_lr, lw=2.0, color="#3b82f6", ls="--", label=f"Logistic Regression (AUC = {lr_eval['oof_auc_roc']:.3f})")
axes[0].plot([0, 1], [0, 1], "k:", lw=1, alpha=0.6, label="Random (AUC = 0.500)")
axes[0].set_xlabel("False Positive Rate")
axes[0].set_ylabel("True Positive Rate")
axes[0].set_title("Kurva ROC (Spatial Block Cross-Validation)")
axes[0].legend(loc="lower right")

# Confusion Matrix (RF)
cm_rf = confusion_matrix(y, rf_oof_pred)
sns.heatmap(
    cm_rf, annot=True, fmt="d", cmap="YlOrRd", ax=axes[1],
    xticklabels=["Non-Longsor", "Longsor"],
    yticklabels=["Non-Longsor", "Longsor"],
)
axes[1].set_xlabel("Prediksi")
axes[1].set_ylabel("Aktual")
axes[1].set_title("Confusion Matrix — Random Forest (Spatial OOF)")
plt.tight_layout()
plt.savefig("data/processed/plot_roc_cm.png", dpi=150)
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("""## 5. Feature Importance & Interpretabilitas SHAP

Kita melatih model Random Forest final pada seluruh 493 sampel menggunakan hyperparameter optimal hasil *Spatial Block CV*, lalu menghitung:
- **Gini / Mean Decrease in Impurity (MDI)**
- **Mean |SHAP value|** menggunakan `shap.TreeExplainer` (kontribusi rata-rata absolut tiap faktor terhadap probabilitas longsor)"""))

cells.append(nbf.v4.new_code_cell("""rf_final = RandomForestClassifier(random_state=42, n_jobs=-1, **best_rf_params)
rf_final.fit(X, y)

# Gini importance
mdi = rf_final.feature_importances_

# SHAP TreeExplainer
explainer = shap.TreeExplainer(rf_final)
shap_vals = explainer.shap_values(X)
# Handle shap output shape across versions (list of 2 arrays vs 3D array [n, f, 2])
if isinstance(shap_vals, list):
    shap_pos = shap_vals[1]
elif shap_vals.ndim == 3:
    shap_pos = shap_vals[:, :, 1]
else:
    shap_pos = shap_vals

mean_abs_shap = np.abs(shap_pos).mean(axis=0)

imp_df = pd.DataFrame({
    "feature": selected_features,
    "label_id": [FEATURE_LABELS_ID[f] for f in selected_features],
    "label_en": [FEATURE_LABELS_EN[f] for f in selected_features],
    "gini_importance": np.round(mdi, 4),
    "mean_abs_shap": np.round(mean_abs_shap, 4),
}).sort_values("mean_abs_shap", ascending=False).reset_index(drop=True)

print("=== Feature Importance (diurutkan berdasarkan Mean |SHAP|) ===")
print(imp_df[["feature", "gini_importance", "mean_abs_shap"]].to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
imp_plot = imp_df.iloc[::-1]
axes[0].barh(imp_plot["label_id"], imp_plot["gini_importance"], color="#f97316")
axes[0].set_title("Random Forest Feature Importance (Gini / MDI)")
axes[0].set_xlabel("Importance")

axes[1].barh(imp_plot["label_id"], imp_plot["mean_abs_shap"], color="#dc2626")
axes[1].set_title("SHAP Feature Importance (Mean |SHAP value|)")
axes[1].set_xlabel("Mean |SHAP| (dampak pada probabilitas longsor)")
plt.tight_layout()
plt.savefig("data/processed/plot_feature_importance.png", dpi=150)
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("""## 6. Prediksi Peta Probabilitas Penuh & Klasifikasi 5 Kelas Kerentanan

Probabilitas kerentanan tanah longsor $P \\in [0, 1]$ diprediksi untuk seluruh **805.862 piksel** di Kabupaten Luwu (resolusi 60 m, `EPSG:32751`), kemudian diklasifikasikan ke dalam **5 kelas interval sama (*Equal Interval*)**:
- **Kelas 1 — Sangat Rendah:** $0.00 \\le P < 0.20$
- **Kelas 2 — Rendah:** $0.20 \\le P < 0.40$
- **Kelas 3 — Sedang:** $0.40 \\le P < 0.60$
- **Kelas 4 — Tinggi:** $0.60 \\le P < 0.80$
- **Kelas 5 — Sangat Tinggi:** $0.80 \\le P \\le 1.00$

Metode *Equal Interval* dipilih agar batas kelas memiliki makna probabilistik langsung dan konsisten lintas wilayah (berbeda dengan *Quantile* yang memaksa 20% wilayah datar tetap masuk kelas tinggi)."""))

cells.append(nbf.v4.new_code_cell("""stack_path = "data/processed/factors_utm51s_60m.tif"
mask_path = "data/processed/luwu_mask_60m.tif"

with rasterio.open(mask_path) as msrc:
    luwu_mask = msrc.read(1).astype(bool)
    meta_out = msrc.meta.copy()

with rasterio.open(stack_path) as src:
    band_names = list(src.descriptions)
    band_data = {name: src.read(i + 1) for i, name in enumerate(band_names)}

# Build derived binary landcover bands
band_data["lc_forest"] = (band_data["landcover"] == 10).astype("float32")
band_data["lc_cropland"] = (band_data["landcover"] == 40).astype("float32")

# Extract valid pixels in the exact order of selected_features
valid_idx = np.where(luwu_mask)
X_grid = np.column_stack([band_data[f][valid_idx] for f in selected_features]).astype("float32")
print(f"Memprediksi probabilitas untuk {len(X_grid):,} piksel...")

# Predict in chunks to keep memory low
probs = np.zeros(len(X_grid), dtype="float32")
chunk = 100_000
for start in range(0, len(X_grid), chunk):
    end = min(start + chunk, len(X_grid))
    probs[start:end] = rf_final.predict_proba(X_grid[start:end])[:, 1].astype("float32")

prob_raster = np.full(luwu_mask.shape, -9999.0, dtype="float32")
prob_raster[valid_idx] = probs

# Classify into 5 Equal Interval classes (1..5), 0 = nodata
class_raster = np.zeros(luwu_mask.shape, dtype="uint8")
cls_vals = np.digitize(probs, bins=[0.2, 0.4, 0.6, 0.8], right=False) + 1
cls_vals = np.clip(cls_vals, 1, 5).astype("uint8")
class_raster[valid_idx] = cls_vals

# Save probability GeoTIFF
prob_meta = meta_out.copy()
prob_meta.update({"dtype": "float32", "nodata": -9999.0, "compress": "deflate"})
with rasterio.open("data/processed/susceptibility_prob_utm51s_60m.tif", "w", **prob_meta) as dst:
    dst.write(prob_raster, 1)

# Save class GeoTIFF
cls_meta = meta_out.copy()
cls_meta.update({"dtype": "uint8", "nodata": 0, "compress": "deflate"})
with rasterio.open("data/processed/susceptibility_class_utm51s_60m.tif", "w", **cls_meta) as dst:
    dst.write(class_raster, 1)

# Summary of area per susceptibility class across Kabupaten Luwu
pixel_area_km2 = (60.0 * 60.0) / 1e6
class_names_id = {1: "Sangat Rendah", 2: "Rendah", 3: "Sedang", 4: "Tinggi", 5: "Sangat Tinggi"}
class_names_en = {1: "Very Low", 2: "Low", 3: "Moderate", 4: "High", 5: "Very High"}
class_summary = []
total_km2 = len(probs) * pixel_area_km2
for c in range(1, 6):
    cnt = int((cls_vals == c).sum())
    km2 = cnt * pixel_area_km2
    class_summary.append({
        "class_id": c,
        "label_id": class_names_id[c],
        "label_en": class_names_en[c],
        "range": f"{(c-1)*0.2:.1f}–{c*0.2:.1f}",
        "pixels": cnt,
        "area_km2": round(km2, 2),
        "percent": round(100.0 * km2 / total_km2, 2),
    })

print("\\n=== Distribusi Luas Kelas Kerentanan Kabupaten Luwu ===")
print(pd.DataFrame(class_summary).to_string(index=False))

# Check how many real landslide points fall in High / Very High classes
ls_df = df[df["label"] == 1]
ls_probs = rf_final.predict_proba(ls_df[selected_features].values)[:, 1]
ls_high_pct = 100.0 * (ls_probs >= 0.6).mean()
print(f"\\nPersentase titik longsor historis pada kelas Tinggi + Sangat Tinggi (P >= 0.6): {ls_high_pct:.1f}%")
"""))

cells.append(nbf.v4.new_code_cell("""# Save all real metrics & metadata to JSON (Single Source of Truth for WebGIS & README)
metrics_output = {
    "study_area": "Kabupaten Luwu, Sulawesi Selatan",
    "crs": "EPSG:32751",
    "resolution_m": 60,
    "samples": {
        "total": int(len(df)),
        "landslide": int((df["label"] == 1).sum()),
        "non_landslide": int((df["label"] == 0).sum()),
        "spatial_blocks": 5,
    },
    "vif_threshold": VIF_THRESHOLD,
    "vif_initial": [
        {"feature": r["feature"], "label_id": FEATURE_LABELS_ID[r["feature"]], "label_en": FEATURE_LABELS_EN[r["feature"]], "vif": round(float(r["vif"]), 3)}
        for _, r in vif_initial.iterrows()
    ],
    "vif_dropped": dropped_features,
    "vif_final": [
        {"feature": r["feature"], "label_id": FEATURE_LABELS_ID[r["feature"]], "label_en": FEATURE_LABELS_EN[r["feature"]], "vif": round(float(r["vif"]), 3)}
        for _, r in vif_final.iterrows()
    ],
    "selected_features": selected_features,
    "rf_best_params": best_rf_params,
    "lr_best_params": {k.replace("clf__", ""): v for k, v in lr_grid.best_params_.items()},
    "models": {
        "random_forest": rf_eval,
        "logistic_regression": lr_eval,
    },
    "feature_importance": imp_df.to_dict(orient="records"),
    "classification_method": "Equal Interval (0.0–0.2, 0.2–0.4, 0.4–0.6, 0.6–0.8, 0.8–1.0)",
    "class_distribution": class_summary,
    "total_area_km2": round(float(total_km2), 2),
    "landslides_in_high_very_high_pct": round(float(ls_high_pct), 2),
}

with open("data/processed/model_metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics_output, f, indent=2, ensure_ascii=False)

print("Saved data/processed/model_metrics.json successfully!")
"""))

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    },
    "language_info": {
        "name": "python",
        "version": "3.12",
    },
}

with open("notebooks/01_landslide_susceptibility_rf.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print("Notebook written to notebooks/01_landslide_susceptibility_rf.ipynb")
