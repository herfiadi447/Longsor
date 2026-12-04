# Editorial-Scientific WebGIS Design System (`DESIGN.md`)

**Arah Desain:** Publikasi ilmiah dan jurnalisme data (rujukan: *Our World in Data*, *USGS*, *Carbon Brief*). Tenang, padat informasi, peta sebagai pusat perhatian, dengan token mandiri di [`web/design-tokens.css`](web/design-tokens.css) agar dapat langsung dipakai ulang pada proyek geospasial berikutnya (termasuk AlphaEarth).

---

## 1. Palet Warna (Terang = Default, Gelap = Setara Bukan Inversi)

### Permukaan & Teks
| Peran Token | Mode Terang (`[data-theme="light"]`) | Mode Gelap (`[data-theme="dark"]`) | Catatan Kontras |
|---|---|---|---|
| `--bg-canvas` (latar utama) | `#f6f5f2` (putih tulang hangat) | `#161a1d` (abu arang redup) | Tidak pakai `#fff`/`#000` murni |
| `--bg-surface` (sidebar, header, legenda) | `#fcfbf9` | `#1d2226` | Elevasi lewat nada, bukan glow |
| `--bg-surface-subtle` (input, thead, callout) | `#efede8` | `#252b30` | Kontras lembut untuk pemisah |
| `--border-subtle` / `--border-strong` | `#e2dfd7` / `#c8c4b8` | `#313940` / `#455059` | Garis 1px tipis dan rapi |
| `--text-primary` | `#1f2428` (arang) | `#e8e6e1` (putih hangat) | Kontras > 13:1 (WCAG AAA) |
| `--text-secondary` | `#4d555d` | `#b6bcc2` | Kontras > 7:1 (WCAG AA+) |
| `--text-muted` | `#636c75` | `#8f98a0` | Kontras > 5:1 (WCAG AA) |

### Satu Aksen Tunggal (Ink Teal)
| Token | Terang | Gelap | Penggunaan |
|---|---|---|---|
| `--accent` | `#1d5c63` | `#5fa8b0` | Hanya elemen interaktif aktif (tab, slider, fokus, kontrol aktif) & 1 sorotan data utama |
| `--accent-hover` | `#16464c` | `#75bcc4` | Status hover elemen interaktif utama |
| `--accent-soft` | `rgba(29, 92, 99, 0.10)` | `rgba(95, 168, 176, 0.14)` | Hover baris tabel, highlight halus |
| `--accent-on` | `#fcfbf9` | `#111618` | Teks di atas tombol/segmen aktif |

### Warna Data Sekuensial (ColorBrewer YlOrRd — Ramah Buta Warna)
| Kelas | Token | Hex | Teks Badge (`--data-seq-*-ink`) |
|---|---|---|---|
| 1 (Terendah) | `--data-seq-1` | `#ffffb2` | `#1f2428` |
| 2 | `--data-seq-2` | `#fecc5c` | `#1f2428` |
| 3 | `--data-seq-3` | `#fd8d3c` | `#1f2428` |
| 4 | `--data-seq-4` | `#f03b20` | `#fcfbf9` |
| 5 (Tertinggi) | `--data-seq-5` | `#bd0026` | `#fcfbf9` |

---

## 2. Tipografi & Skala Ukuran

- **Judul Editorial (Serif):** `Source Serif 4`, Georgia, serif — hanya untuk judul aplikasi/peta utama.
- **Antarmuka & Isi (Sans Humanis):** `IBM Plex Sans`, system-ui, sans-serif — seluruh label, tab, tabel, narasi metodologi.
- **Kode & Koordinat (Mono):** `IBM Plex Mono`, ui-monospace, monospace — hanya untuk EPSG, koordinat, dan nama variabel teknis.
- **Angka Tabular:** `font-variant-numeric: tabular-nums` wajib pada semua KPI, tabel, legenda, dan sumbu grafik.
- **Skala 5 Ukuran:** `--text-xs` (`12px`), `--text-sm` (`13px`), `--text-base` (`14px`), `--text-md` (`16px`), `--text-lg` (`20px`).
- **Kapitalisasi:** Sentence case sebagai standar; huruf kapital kecil (`11px`, tracking `0.04em`) dibatasi hanya untuk label kategori meta (mis. header kolom tabel atau label KPI).

---

## 3. Skala Spasi, Sudut, dan Motion

- **Spasi (grid 4px):** `4 / 8 / 12 / 16 / 20 / 24 / 32px` (`--space-1` s.d. `--space-8`).
- **Radius & Bayangan:** Sudut tajam-rapi (`2px` / `4px` / `6px`); bayangan tipis hanya untuk elemen melayang di atas peta (legenda, popup, kontrol). Sidebar dan tabel dipisahkan garis `1px`, bukan kartu berlapis-lapis.
- **Layout Responsif:**
  - Desktop (`≥ 900px`): Peta penuh + sidebar kiri `380px` yang **dapat dilipat** (tombol toggle selalu terjangkau). Target nyaman di `1366px` & `1440px`.
  - Mobile/Tablet (`< 900px`): Peta penuh + **bottom sheet** yang dapat dibuka/tutup dengan handle jelas, header 1 baris bersih tanpa tabrakan di `390px`.
- **Motion:** Hanya transisi `120–150ms` untuk buka/tutup panel dan hover; mematuhi `@media (prefers-reduced-motion: reduce)`.

---

## 4. Gaya Peta & Grafik

- **Basemap:** Tile OpenStreetMap yang didesaturasi (mode terang: saturasi `-0.82`, kontras lembut; mode gelap: saturasi `-0.90`, kecerahan maks `0.48` agar toponimi tetap terbaca tanpa silau) — bebas API key, andal, dengan atribusi penuh `© OpenStreetMap contributors`. Opasitas default raster `75%` agar jaringan jalan & toponimi tetap terbaca.
- **Vektor Peta:** Batas administrasi abu-abu tipis (`1px`); struktur/sesar ungu-batu redup (`#5b4b6b` terang / `#c4b5d6` gelap, putus-putus); titik inventaris arang dengan halo putih (`#1f2428` / `#fcfbf9`) agar jelas di atas YlOrRd tanpa silau.
- **Elemen Kartografi Wajib:** Judul peta + satu kalimat deskripsi, legenda berjudul & berunit, skala batang metrik selaras tema, panah utara berlabel `N`, dan atribusi lengkap yang **tidak terpotong** (wrap rapi atau pop-over info di layar kecil).
- **Grafik & Tabel:** Grafik memakai abu netral + **satu** warna sorotan (`--accent`); model pembanding dibedakan gaya garis (solid vs dashed), sumbu berlabel dan berunit, tanpa 3D/bayangan, plus anotasi singkat (mis. nilai AUC). Tabel bergaris tipis tanpa zebra mencolok, angka rata kanan (`tabular-nums`).

---

## 5. Daftar Larangan (Anti-AI-Slop)

- ❌ Warna neon/fluoresen, glow, `text-shadow` bercahaya, gradien ungu-biru/cyan-magenta, glassmorphism blur berlebihan.
- ❌ Latar hitam pekat / cyberpunk sebagai default.
- ❌ Emoji di antarmuka (ganti dengan teks polos atau ikon SVG garis `1.5px` konsisten).
- ❌ Kartu terlalu bulat + bayangan tebal, ikon dalam lingkaran berwarna, badge warna-warni tanpa makna.
- ❌ Font `Inter` di semua tempat atau ALL-CAPS + letter-spacing lebar di semua judul.
- ❌ Animasi dekoratif (pulse, shimmer, fade-in berlebihan) atau lebih dari satu warna aksen.
