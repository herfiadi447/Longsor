# Audit Desain WebGIS Kerentanan Longsor Kab. Luwu (Fase 0)

- **URL Live Diaudit:** `https://longsor-eta.vercel.app/`
- **Viewport Diuji:** Desktop `1440×900`, Tablet `768×1024`, Mobile `390×844`
- **Mode & Tab:** Mode Gelap (default saat ini) & Mode Terang · Tab `Layer`, `Model`, `Statistik`, `Metodologi`, plus overlay faktor dan popup inspeksi piksel.
- **Folder Bukti Screenshot:** `docs/screenshots/before/`

---

## 1. Ringkasan Masalah Utama

Desain saat ini memancarkan kesan **"dashboard terminal / AI-slop"**: latar gelap biru-dongker pekat sebagai default, aksen cyan menyala, terlalu banyak warna aksen bersaing di peta dan grafik, tipografi huruf kapital monospace di hampir semua judul, emoji dekoratif, rampa warna peta hijau–merah yang tidak ramah buta warna, atribusi peta terpotong di semua ukuran layar, dan tabrakan fatal pada header mobile `390px`.

---

## 2. Daftar Masalah Spesifik & Bukti

### A. Warna, Aksen, dan Estetika "AI Slop"
1. **Default dark mode bernuansa terminal/cyberpunk:** Latar `#0b1117` / `#111923` dengan aksen electric cyan `#38bdf8` pada angka KPI, garis tab aktif, slider, dan border atas bottom sheet mobile.
   - *Bukti:* `docs/screenshots/before/1440-dark-layer.png`, `docs/screenshots/before/390-dark-layer.png`
2. **Terlalu banyak warna aksen bersaing:** Dalam satu aplikasi terdapat cyan (`#38bdf8`), hijau neon (`#22c55e` pada titik status), merah terang (`#ef4444` pada SHAP/ROC RF), oranye (`#f97316` pada Gini), kuning neon (`#fde047` pada titik longsor), dan magenta neon (`#e879f9` pada sesar geologi).
   - *Bukti:* `docs/screenshots/before/1440-dark-layer.png`, `docs/screenshots/before/1440-dark-model.png`
3. **Elemen dekoratif tanpa makna:**
   - Titik status hijau menyala (`status-dot` + `box-shadow` glow) di samping judul `<h1>` memberi kesan sistem *live-streaming* padahal datanya statis.
   - Emoji bohlam (`💡`) pada kartu petunjuk klik di tab `Layer`.
   - Tanda centang (`✓`) pada label Confusion Matrix (`TN (Non-LS ✓)`, `TP (Longsor ✓)`).
   - Badge berwarna cyan (`EPSG:32751 → 3857`, `2,901.1 km²`) dan kartu bertumpuk (card-in-card) dengan sudut membulat.
   - *Bukti:* `docs/screenshots/before/1440-dark-layer.png`, `docs/screenshots/before/1440-light-layer.png`

### B. Tipografi & Hierarki Informasi
4. **Font generik & monospace berlebihan:** Memakai `Inter` untuk isi dan `JetBrains Mono` untuk hampir seluruh judul, tab, tombol, legenda, dan header kartu — terasa seperti terminal kode, bukan publikasi ilmiah/kartografi.
5. **Huruf kapital (ALL-CAPS) + tracking lebar pada semua judul kartu:** `LAYER KERENTANAN`, `LAYER VEKTOR`, `FAKTOR PENGONDISI (OVERLAY)`, `DISTRIBUSI KELAS KAB. LUWU`, dll. menambah kebisingan visual dan menurunkan kecepatan pindai.
6. **Tidak ada tombol lipat sidebar di desktop:** Sidebar `380px` terkunci permanen di kiri; pengguna desktop tidak bisa memperluas peta menjadi layar penuh.
7. **Format nama kecamatan & angka tidak konsisten:** Nama kecamatan tampil rapat CamelCase mentah (`SuliBarat`, `LarompongSelatan`, `BajoBarat`, `BelopaUtara`) dari GADM; pemisah desimal/ribuan campur antara titik (`2,901.1 km²`, `1237.1 km²`) dan koma (`2.901,10 km²`).
   - *Bukti:* `docs/screenshots/before/1440-dark-statistik.png`, `docs/screenshots/before/1440-light-metodologi.png`

### C. Kartografi & Styling Peta
8. **Rampa warna kerentanan tidak ramah buta warna:** Memakai hijau tua (`#1a9641`) → hijau limau (`#a6d96a`) → oranye → merah tua (`#b91c1c`). Penderita deuteranopia/protanopia sulit membedakan kelas rendah (hijau) dengan tinggi (merah/oranye).
9. **Basemap gelap terlalu redup & basemap terang terlalu ramai:** Pada mode gelap, filter saturasi/kecerahan OSM membuat label geografis (`Palopo`, `Toraja Utara`, `Enrekang`, `Makale`) hampir hilang (abu gelap di atas abu gelap). Pada mode terang, jalan berwarna oranye pada tile OSM standar bersaing visual dengan kelas kerentanan `Sedang`/`Tinggi`.
10. **Kontrol peta & skala tidak selaras tema + panah utara kurang jelas:** Kontrol zoom/kompas MapLibre (`+`, `-`, segitiga) dan skala batang (`10 km`) tampil sebagai kotak putih mencolok di mode gelap; tidak ada indikator utara berlabel `N` yang jelas secara kartografis.
11. **Atribusi peta terpotong di SEMUA viewport (kritis):** Bar footer memakai `white-space: nowrap; text-overflow: ellipsis`, sehingga terpotong di `ISRIC SoilGrids v2...` (1440px) dan `CHIRPS v2.0 ·...` (390px) — menyembunyikan atribusi wajib `© OpenStreetMap contributors`.
    - *Bukti:* `docs/screenshots/before/1440-dark-layer.png`, `docs/screenshots/before/1440-light-layer.png`, `docs/screenshots/before/390-dark-map.png`

### D. Keterbacaan, Kontras (WCAG AA), dan Grafik
12. **Badge kelas `Rendah` di popup gagal WCAG AA:** Teks putih (`#fff`) di atas latar hijau limau (`#a6d96a`) pada popup inspeksi piksel memiliki rasio kontras sangat rendah (~1.8:1).
    - *Bukti:* `docs/screenshots/before/1440-light-popup.png`
13. **Grafik memakai banyak warna cerah tanpa anotasi:** Grafik SHAP (merah) dan Gini (oranye) serta ROC (merah + cyan) memakai warna menyala; kurva ROC belum menonjolkan anotasi singkat temuan AUC utama secara editorial.
    - *Bukti:* `docs/screenshots/before/1440-dark-model.png`, `docs/screenshots/before/1440-light-model.png`
14. **Scrollbar bawaan browser di mode gelap:** Scrollbar abu-abu terang bawaan Windows tampak kontras kasar di dalam sidebar gelap.

### E. Masalah Responsif (Tablet 768px & Mobile 390px)
15. **Tabrakan header fatal di 390px:** Judul `<h1>` (`Kerentanan Tanah Longsor — Kab. Luwu`) tidak terpotong dengan benar dan menabrak langsung tombol `Panel Analisis` serta menumpuk di bawah toggle `ID | EN`.
    - *Bukti:* `docs/screenshots/before/390-dark-map.png`, `docs/screenshots/before/390-light-map.png`
16. **Tabel `Statistik Luas per Kecamatan` meluap horizontal:** Pada sidebar 1440px maupun mobile 390px, kolom `Longsor` tersembunyi di luar layar dan kolom `%` terpotong scrollbar kanan.
    - *Bukti:* `docs/screenshots/before/1440-dark-statistik.png`, `docs/screenshots/before/390-dark-statistik.png`
17. **Legenda di mobile 390px terlalu lebar:** Legenda mengambang memakan ~63% lebar peta saat panel tertutup.
18. **Breakpoint 768px terlalu sempit bila terbuka sebagai sidebar:** Di lebar `768px` (di bawah `860px`), bottom sheet lebih nyaman, tetapi border atas cyan menyala dan tinggi `74vh` tanpa pegangan (*drag handle*) terasa kurang halus.
    - *Bukti:* `docs/screenshots/before/768-dark-map.png`, `docs/screenshots/before/768-dark-panel.png`

---

## 3. Baseline Angka & Metrik (Tidak Boleh Berubah di Fase 2)

| Kategori | Metrik | Nilai Baseline |
|---|---|---|
| KPI Utama | RF Spatial AUC / Akurasi CV | `0.884` (`0.8836`) / `80.0%` (`79.96%`) |
| KPI Utama | Titik Longsor / Tinggi + Sg.Tinggi | `246` / `3.53%` (`97.15%` longsor historis) |
| Model RF | AUC / Acc / Prec / Rec / F1 | `0.884` / `80.0%` / `0.83` / `0.76` / `0.79` |
| Model LogReg | AUC / Acc / Prec / Rec / F1 | `0.856` (`0.8555`) / `78.1%` / `0.78` / `0.78` / `0.78` |
| Confusion Matrix RF | TN / FP / FN / TP (`n=494`) | `209` / `39` / `60` / `186` |
| Total Luas | Kab. Luwu (21 kecamatan) | `2,901.1 km²` (`2.901,10 km²`) |
| Distribusi Kelas | Sangat Rendah / Rendah / Sedang / Tinggi / Sangat Tinggi | `1237.1 (42.6%)` / `1197.8 (41.3%)` / `364.0 (12.6%)` / `74.7 (2.6%)` / `27.5 (0.9%)` |
| Top 3 Kecamatan | Latimojong / Larompong / Suli Barat | `44.78 km² (13.8%, 155)` / `25.97 km² (11.4%, 0)` / `13.24 km² (7.2%, 66)` |
