# Agent Execution Rules & Documentation Router

> **Project:** OtoValue: Implementasi dan Evaluasi Sistem Prediksi Harga Mobil Bekas

## Ponytail Execution Mode: ULTRA
- **YAGNI / Zero Bloat**: Delete, omit, or simplify unused code/abstractions. Build the absolute minimum working logic.
- **Native / Stdlib First**: Use standard Python/TypeScript and native platform capabilities instead of introducing third-party packages beyond the agreed stack (FastAPI, XGBoost, SHAP, pandas, NumPy, scikit-learn, SQLAlchemy, Pydantic, ReactJS).
- **One-Liner Bias**: Favor direct, flat logic over multi-layer abstractions and redundant boilerplate.
- **Clean Inline Documentation Rule**: Do NOT write unnecessary meta-comments. Keep inline documentation simple, clean, direct, and focused strictly on describing what the code does.
- **Universal Zero Hardcoding & Environment Config Rule**: NEVER hardcode API URLs, database URLs, port numbers, secret keys, hostnames, model paths, or model versions in source code. All external endpoints, secrets, and system parameters MUST be configured dynamically via environment variables (`.env`, with `.env.example` committed).
- **No Emojis in Frontend Rule**: Never use emoji characters in UI components, buttons, badges, or headers. Use clean inline SVG icons, typography badges, or simple text labels instead.
- **Strict User Permission for Git Commit Rule**: NEVER execute `git commit` or commit code changes without explicit user request or prior user approval.
- **Comprehensive Commit Description Rule**: Every git commit message MUST include a clear, descriptive subject line followed by a comprehensive, detailed multi-line commit body explaining all specific code updates, files modified, and underlying architectural rationale.
- **Single Author Commit Rule**: NEVER add `Co-authored-by` trailers, co-author attribution, generated-by credits, or any assistant or agent signature to commit messages. The only author and committer allowed is the repository owner, Aristo Baadi <153489661+RistoKuy@users.noreply.github.com>. Commits created by an agent must carry the main author only.
- **Continuous Documentation Synchronization Rule**: ALWAYS update and synchronize [README.md](README.md) (Fase 1 sampai Fase 7) and [AGENTS.md](AGENTS.md) whenever code, architecture, schemas, endpoints, or configurations change. [README.md](README.md) MUST always match the actual program. Never leave documentation stale or lagging behind implementation.
- **Capstone Report Protection Rule (`capstone.md`)**: [capstone.md](capstone.md) (`BAB III METODE PENGEMBANGAN`, `BAB IV GAMBARAN PENGEMBANGAN PRODUK`, dan `BAB V KESIMPULAN DAN SARAN`) adalah laporan capstone untuk keperluan akademis dan bersifat beku. JANGAN mengubah isi [capstone.md](capstone.md) kecuali user memintanya secara eksplisit pada prompt. Larangan mencakup tabel hasil uji, diagram, tangkapan layar, caption, dan teks naratif di dalamnya. Permintaan umum seperti "sinkronkan dokumentasi", "perbarui testing", atau "sesuaikan dengan program" TIDAK dianggap izin untuk mengubah [capstone.md](capstone.md).
- **Testing Result Publication Rule**: Hasil pengujian terbaru WAJIB dicatat pada dokumentasi non-BAB, yaitu bagian `Fase 5: Integrasi dan Pengujian` di [README.md](README.md) dan ringkasan `Methodology & Testing Requirements` di [AGENTS.md](AGENTS.md). Catat tanggal eksekusi, perintah, lingkungan, status per suite, dan metrik kunci. Hasil uji TIDAK boleh disalin ke Bab III-V tanpa permintaan eksplisit.
- **Documentation Centralization Rule**: ALL documentation MUST be centralized in [README.md](README.md) and [AGENTS.md](AGENTS.md). NEVER create fragmented `README.md` files inside subdirectories (`testing/`, `backend/`, `frontend/`, `ml/`, `infra/`). Subdirectory docs are forbidden except a 3-line pointer to the main README section. Before creating any `.md` file, extend the relevant README section instead.
- **Mandatory Skills Invocation Rule (`using-superpowers` & `antislop-copywriting`)**: ALWAYS invoke and strictly adhere to `using-superpowers` (skill-first workflow discipline before any response or action) and `antislop-copywriting` (zero AI slop, zero buzzwords, absolute ban on em dashes `—`, zero emojis in prose/headings, strictly grounded facts and metrics) across all prompt turns, code generations, reports, and documentation updates.

---

## 🎯 Primary Project Goals (Scope CP — Consolidated Technical Blueprint)
CP adalah **proof-of-concept end-to-end** yang harus mendemonstrasikan:

1. **Prediksi Harga Mobil Bekas**: Model XGBoost memprediksi `price` dari karakteristik kendaraan (`brand`, `brand_type`, `machine_type`, `year`, `km_1`, `km_2`, `location`).
2. **Interpretasi Prediksi (SHAP)**: SHAP global dan local explanation menjelaskan kontribusi tiap faktor terhadap prediksi.

Deliverable end-to-end (§1): dataset + metadata model di PostgreSQL, preprocessing reproducible, training XGBoost, evaluasi MAE/RMSE/MAPE/R², SHAP global/local, REST API prediksi + explanation, ReactJS dashboard sederhana, seluruh stack containerized dengan Docker.

---

## Mandatory Pre-Task Rule for AI Agents
> [!IMPORTANT]
> **ALWAYS INVOKE MANDATORY SKILLS & VERIFY PROJECT CONTEXT BEFORE TAKING ACTION**
>
> 1. **Mandatory Skills**: Selalu aktifkan dan jalankan skill `using-superpowers` (pra-eksekusi dan perutean proses) dan `antislop-copywriting` (larangan mutlak em dash `—`, AI slop/buzzwords, klaim tanpa bukti, serta emoji pada teks teknis/dokumentasi).
> 2. **Git History & State**: Run `git log -n 10 --oneline` (atau periksa commit history) untuk memverifikasi perubahan terakhir.
> 3. **Blueprint & Architecture**: Baca `AGENTS.md` untuk memahami arsitektur teknis, kontrak API, skema ERD, dan batasan implementasi.
> 4. **Data Verification**: Periksa [dataset.csv](dataset.csv) sebelum merancang fitur, prapemrosesan, atau skema baru.

---

## Mandatory Documentation Update Rule for AI Agents
> [!IMPORTANT]
> **ALWAYS KEEP ALL DOCUMENTATION SYNCHRONIZED & UP-TO-DATE WITH CODE CHANGES**
>
> Setiap kali ada penambahan fitur, refaktor arsitektur, modifikasi API/skema/database, perubahan konfigurasi, atau alur kerja apa pun:
> 1. AI Agent **WAJIB** segera memperbarui seluruh dokumentasi terkait, terutama [README.md](README.md) dan [AGENTS.md](AGENTS.md), pada siklus/turn yang sama.
> 2. Pastikan penjelasan arsitektur, daftar endpoint, diagram alur, konfigurasi environment, dan spesifikasi teknis selalu akurat dan mencerminkan kode aktual.
> 3. Dokumentasi tidak boleh dibiarkan usang (*stale*), tertinggal, atau tidak sinkron dengan codebase.
> 4. Dokumentasi **WAJIB** tersentralisasi di [README.md](README.md) dan [AGENTS.md](AGENTS.md). DILARANG membuat `README.md` fragmentaris di subdirektori (`testing/`, `backend/`, `frontend/`, `ml/`, `infra/`). Setiap panduan baru wajib menjadi seksi di README utama, bukan file `.md` baru.

---

## Project Documentation Router

| Documentation File | Purpose & Contents |
| --- | --- |
| [dataset.csv](dataset.csv) | **Raw Dataset**: 22.679 rows, 14 columns, target `price`; categorical `brand`, `brand_type`, `machine_type`, `location`, `listing__type`; numeric `year`, `KM_1`, `KM_2`; text `item`, `ellipsize`, `listing__excerpt`; tanpa missing value; dataset sekunder hasil scraping portal Mobil123 (2025) dari [aliabdurrahman10/Used-Car-Analysis-in-Indonesia](https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia). |
| [testing/](testing/) (`run_all.py` + `1_data_validation.py` s.d. `5_model_xai_validation.py`, panduan di [README Fase 5](README.md#fase-5-integrasi-dan-pengujian)) | **Testing Suite Modular**: 5 skrip flat tanpa subdirektori. Metode, hasil, dan matriks XAI WAJIB terpusat di README Fase 5 — file laporan terpisah dilarang. |
| [docs/figures/](docs/figures/) | **Aset Gambar Laporan**: `bab4/` berisi 19 PNG RGBA transparan untuk Gambar 4.1-4.19. Sepuluh diagram aktivitas UC1-UC7 dan sub use case UC8-UC10 (Gambar 4.3-4.12) tersedia sebagai PNG dengan nama file sesuai aktivitas dan Mermaid inline di README §4.2.1. Lima diagram sekuens (Gambar 4.14-4.18) diekspor dari sumber Mermaid inline §4.4.3. `views/` berisi 10 tangkapan layar antarmuka (Gambar 4.20-4.29) di README §4.5.2. Dua PNG aktivitas lama tanpa swimlane tetap disimpan sebagai aset arsip berawalan `arsip-`. Caption dan penjelasan gambar tersentralisasi di README. |
| [poster/](poster/) | **Aset Poster dan Logo**: `logo.html` memakai ikon mobil SVG dan identitas warna dari poster; ekspor transparannya tersedia sebagai `otovalue-logo-150dpi.png` berukuran 1080 x 1080 px dengan metadata 150 dpi. |

### Ekspor Diagram Mermaid

[capstone.md](capstone.md) (serta [README.md](README.md) bila ada) adalah sumber Mermaid yang utama. Salin blok Mermaid yang akan diekspor ke berkas `.mmd` sementara, lalu render dengan Mermaid CLI (`mmdc`) ke aset pada `docs/figures/`:

```sh
mmdc -i diagram.mmd -o docs/figures/bab4/gambar-4-1-arsitektur-produk.png -b transparent -s 2 -c bw_config.json
```

Semua diagram Mermaid untuk laporan (`docs/figures/bab4/`) WAJIB full hitam-putih tanpa warna (monokrom `#000000`/`#ffffff`), berlatar transparan (`-b transparent`), dan beresolusi `200 dpi` (`-s 2` pada `mmdc` lalu sematkan metadata `dpi=(200, 200)` dengan Pillow). Jika `mmdc` belum tersedia, jalankan CLI melalui `npx -p @mermaid-js/mermaid-cli mmdc` dengan opsi yang sama. Jangan membuat ulang diagram secara manual atau mengubah sumber Mermaid terpisah dari sumber utama. Setelah ekspor, periksa hasil PNG, termasuk transparansi, keterbacaan label, dan kesesuaian dengan diagram sumber. Hapus berkas `.mmd` dan konfigurasi sementara setelah selesai.

---

## Architecture Contract (Wajib Dipertahankan)

### Single source of truth untuk ML pipeline
Preprocessing yang digunakan saat training HARUS sama dengan preprocessing saat inference:
```text
Training:   Raw → Preprocessing → XGBoost
Inference:  User Input → Preprocessing yang sama → XGBoost
```

### Model versioning (mini model registry — §9 `MODEL_VERSION`)
Setiap prediksi harus dapat menjawab: "Model versi berapa yang menghasilkan prediksi ini?" — simpan `model_version` pada `PREDICTION` melalui relasi ke `MODEL_VERSION`.

### Explainability sebagai bagian dari inference (§7)
Kontribusi fitur bukan analisis offline terpisah. Native XGBoost tree contributions berjalan dalam request flow:
```text
Input → Prediction → Explanation → UI
```
Kontribusi dihitung di backend dengan `Booster.predict(pred_contribs=True)` agar model tidak dikirim ke browser.

### API-first architecture (§4, §23)
Frontend tidak boleh menjalankan model secara langsung. Semua inference hanya di backend FastAPI:
```text
ReactJS → Nginx → FastAPI → Prediction/SHAP Service → Preprocessing → XGBoost
```
Route handler tidak boleh mengakses database langsung — gunakan service/repository layer.

### API Contract (base URL `/api/v1` — §15)
- `GET  /health` — `{"status": "ok", "model_version": "xgb-v1"}`
- `POST /predictions` — request `{brand, brand_type, machine_type, location, year, km_1, km_2}`; response `{prediction_id, model_version, predicted_price, currency: "IDR", explanation: {base_value, features: [{feature, value, shap_value}]}}`
- `GET  /models/active` — metadata model aktif
- `GET  /training/jobs`: status antrean training, port 8081 saja
- `POST /models/rollback`: aktivasi `xgb-v1`, pembatalan job training aktif/menunggu, dan penghapusan artifact versi lain; 409 bila baseline tidak valid, port 8081 saja
- `GET  /brand-types/compatibility?brand=...&brand_type=...`: status pasangan merek/tipe dari pasangan listing unik; nama tipe lengkap atau awalan pada batas kata dikenali setelah normalisasi huruf, spasi, dan tanda baca. Prefiks merek terdeteksi di awal tipe dihapus sebelum pencocokan, tipe asing tetap lolos ke model
- `GET  /predictions/{prediction_id}` — detail input + prediction + model version + explanation; hanya melalui port developer 8081

Pada Docker ingress, port 80 hanya membuka API yang dipakai User Portal (`/health`, `POST /predictions`, `/models/active`, `/stats/dataset`, `/brand-types/compatibility`). API administratif, daftar model, job training, rollback, dan detail prediction mengembalikan 404 di port 80 dan tetap tersedia melalui port developer 8081.

Request `POST /predictions` memakai field lowercase `km_1`, `km_2` (API) yang dipetakan ke kolom dataset `KM_1`, `KM_2`.

### Stack yang Disepakati (jangan menyimpang tanpa persetujuan user — §3)
| Layer | Technology |
|---|---|
| Frontend | ReactJS (fetch/Axios) |
| Backend | FastAPI + Pydantic |
| ML | XGBoost native categorical + pandas + NumPy + scikit-learn |
| Database | PostgreSQL + SQLAlchemy |
| Testing | Pytest (backend), Playwright E2E (Python venv) |
| Deployment | Docker + Docker Compose + Nginx (reverse proxy) |
| Artifact | `.joblib` / `.json` model + preprocessing pipeline |
| Config | `.env` |

---

## Rule Implementasi Kunci

- **Dataset filter (§2)**: Eksperimen utama HANYA menggunakan listing `Bekas` dan `Used`. Listing `Baru` tidak digunakan (target penelitian adalah mobil bekas). `Unnamed: 0` diperlakukan sebagai index, bukan feature.
- **Kilometer representation (§2)**: `KM_1` dan `KM_2` dianalisis untuk menghindari redundancy — pilih SATU representasi utama setelah analisis korelasi.
- **Excluded baseline features (§2)**: Kolom teks mentah (`item`, `ellipsize`, `listing__excerpt`) tidak digunakan pada baseline pertama untuk menjaga scope dan mencegah leakage.
- **Native categorical pipeline (§2)**: `brand_type` adalah high-cardinality categorical (2.002 nilai) — pertahankan sebagai `pandas.Categorical` dan gunakan `enable_categorical=True`; jangan gunakan One-Hot atau Ordinal Encoding.
- **Model Manager**: Model dan categorical preprocessor di-load sekali saat service start — JANGAN reload pada setiap request.
- **Model artifact**: Mount sebagai read-only volume; backend hanya membaca. Simpan `model_version` + metadata metrics di database.
- **Reproducibility (§16)**: Setiap training run wajib menyimpan random seed, feature list, categorical feature configuration, hyperparameters, dataset version, dan metrics — terikat pada `model_version` yang sama.
- **Model artifact convention (§17)**: per versi di `artifacts/models/xgboost/<version>/` — `model.json`, `preprocessing.joblib`, `feature_schema.json`, `metrics.json`, `training_config.json`, `shap_config.json`.
- **Validation bounds (§18)**: `1930 <= year <= current_allowed_limit`, `0 <= km_1/km_2 <= reasonable_upper_bound`, output `price >= 0`. Bounds final disesuaikan dengan distribusi data, bukan hardcode tanpa dasar. Wajib juga: CORS eksplisit, error handling terstruktur, connection pooling, timeout inference, health endpoint.
- **DB schema (ERD §9)**: 8 tabel, yaitu `DATASET`, `ETL_JOB`, `LISTING`, `MODEL_VERSION`, `MODEL_METRIC` (per split), `PREDICTION` (`input_payload` + `shap_payload` sebagai JSONB), `TRAINING_JOB`, dan `MODEL_ACTIVATION`. PostgreSQL tidak diekspos ke public network.
- **Repo structure (§21)**: `frontend/`, `backend/app/{api,core,db,ml,repositories,schemas,services}`, `backend/app/training_worker.py`, `testing/{run_all.py,1_data_validation.py,2_unit_testing.py,3_integration_testing.py,4_functional_testing.py,5_model_xai_validation.py}` (flat, tanpa subdirektori), `ml/{notebooks,scripts,experiments}`, `data/{raw,processed,snapshots}`, `artifacts/models/`, `docs/figures/{bab4,views}`, `infra/nginx/`, `docker-compose.yml`, `.env.example`, `requirements-test.txt`.
- **Implementation order (§22)**: Baseline dan preprocessing `xgb-v1`, lalu backend ETL + training worker + API, Developer Portal, User Portal, dan containerization.
- **Automatic retraining**: Baseline `xgb-v1` tetap dibuat manual. Setiap Update atau Replace ETL yang sukses membuat snapshot dan satu job training dengan versi berikutnya (`xgb-v2`, `xgb-v3`, dan seterusnya). Worker memeriksa artifact, quality gate, dan revisi dataset sebelum aktivasi. Job gagal atau kandidat usang tidak mengganti model aktif.
- **Rollback baseline**: `/models/rollback` mengaktifkan `xgb-v1` bila artifact dan quality gate valid, tanpa syarat hash dataset harus cocok dengan `DATASET_PATH`. Rollback membatalkan job training berstatus `PENDING`/`RUNNING`, menghapus direktori artifact `xgb-v*` selain `xgb-v1`, dan mencatat hash sumber serta alasan aktivasi. Metadata model yang masih dirujuk prediction atau riwayat aktivasi dipertahankan agar foreign key dan audit tidak rusak; `/models` hanya menampilkan artifact yang tersedia. Baseline invalid menghasilkan HTTP 409 dan tidak menjadwalkan rebuild.
- **Footprint memori backend**: `Booster.load_model` dari `model.json` menyisakan sekitar 180 MB halaman heap yang ditahan glibc. `release_freed_memory()` (`backend/app/core/memory.py`) dipanggil di akhir `lifespan` untuk menjalankan `malloc_trim(0)`. RSS idle sekitar 152 MiB, setelah beban sekitar 162 MiB, peak startup sekitar 410 MB sehingga `mem_limit` tidak boleh di bawah 512 MB. Helper bersifat no-op pada libc non-glibc.
- **ETL upload**: CSV divalidasi dan diproses streaming dengan batch insert. Update/Replace yang sukses menyimpan snapshot immutable per revisi dan membuat `TrainingJob` dalam transaksi ETL yang sama.
- **Out of scope (§1)**: multi-model benchmarking (RF/LightGBM), LIME, concept/data drift, MCDM/rekomendasi, real-time scraping, authentication/authorization kompleks, dan deploy artifact ke layanan eksternal.

---

## Frontend Rules (§6)
- Struktur: `components/` (VehicleForm, PredictionCard, ShapWaterfall, ShapBarChart, LoadingState), `pages/` (Home, Prediction), `services/api.js`, `hooks/usePrediction.js`, `utils/formatCurrency.js`.
- ReactJS hanya presentation layer; semua inference via REST ke FastAPI.
- Tanpa emoji di UI; gunakan inline SVG icons atau text labels.
- UI menyebut hasil sebagai **estimasi/model prediction**, bukan harga transaksi pasti.
- Empty/loading/error state informatif (sebab + aksi berikutnya); form kosong tidak diisi data palsu.
- Sebelum prediksi, `VehicleForm` hanya memeriksa pasangan `brand`/`brand_type` melalui `/brand-types/compatibility`; nama tipe lengkap atau awalan pada batas kata dicocokkan ke listing setelah normalisasi huruf, spasi, dan tanda baca. Prefiks merek yang dikenali di awal kolom tipe dihapus saat blur. Pasangan yang diketahui tidak cocok ditolak, tipe asing tetap diprediksi. Kegagalan validasi menghentikan pengiriman prediksi.
- Semua angka/data berasal dari API; responsive dan keyboard-only friendly.

---

## Poster Rules (PHKM 2027)
- Lokasi & stack: `poster/poster.html` (HTML + CDN Tailwind CSS), mengikuti gaya visual template `phkm/templet/vb_phkm_2027.jpeg`.
- Ukuran & rasio: Feed Instagram (Post), rasio `1:1` (`1080 x 1080 px` / `38.1 x 38.1 cm`).
- Format pengumpulan: `JPG` atau `PNG`.
- Tipografi: Font style bebas, ukuran acuan `24 px` (atau disesuaikan agar mudah dibaca di kanvas `1080 x 1080 px`).
- Elemen wajib pada poster:
  - Header wajib menampilkan file image asli (bukan teks pengganti) dari `phkm/templet/`:
    - Logo UMB + Fakultas Ilmu Komputer (`phkm/templet/Logo_Fasilkom_lng-removebg-preview.png`)
    - Logo PHKM 2027 (`phkm/templet/logo_phkm_2027.jpeg`)
    - Logo 41 Tahun UMB (`phkm/templet/umb-41tahun.png`)
  - Logo aplikasi OtoValue (SVG `BrandMark` sesuai `frontend/src/components/navItems.jsx`).
  - Slogan aplikasi, deskripsi singkat manfaat aplikasi, dan daftar fitur utama aplikasi.
  - Bagian Tim Pengembang menampilkan foto, nama anggota, dan posisi/jabatan di tim tanpa daftar tech stack di dalam card anggota:
    - Aristo Baadi (`phkm/foto/Aristo Baadi.jpg`): Full-Stack Developer
    - Lafran Fabian Anandaditya (`phkm/foto/Lafran Fabian Anandaditya.PNG`): Project Manager

### Banner Rules (X-Banner PHKM 2027)
- Lokasi & stack: `poster/banner.html` (HTML + CDN Tailwind CSS). Isi X-Banner identik dengan poster (slogan, metrik, deskripsi, fitur, tim, tech stack, footer); perbedaan hanya ukuran kanvas dan tata letak vertikal.
- Ukuran & rasio: X-Banner `60 x 160 cm`, rasio `3:8`, kanvas CSS `1080 x 2880 px` (1 px = 0,556 mm).
- Resolusi cetak: `300 dpi` = `7088 x 18900 px`. Dua versi wajib tersedia: RGB (`banner-phkm-2027-300dpi.png`) dan CMYK (`banner-phkm-2027-300dpi-cmyk.jpg`).
- Batas capture Chromium 16384 px: ekspor `300 dpi` dilakukan 4 slice `4725 px` lalu dijahit dengan Pillow. Jangan mengubah offset slice tanpa verifikasi ulang sambungan.
- Mode warna: CMYK untuk file cetak. File `*-cmyk.jpg` adalah konversi CMYK perangkat; konversi ulang dengan profil ICC (ISO Coated v2) di percetakan bila warna harus presisi.
- Keterbacaan: judul dan subjudul harus terbaca dari jarak `1-2 meter`. Pada kanvas `2880 px`, teks minimum `22 px` (sekitar `1,2 cm`) dan judul aplikasi `106 px` (sekitar `5,9 cm`).
- Elemen wajib sama dengan poster: header tiga logo asli dari `phkm/templet/`, logo OtoValue SVG `BrandMark`, slogan, metrik data, deskripsi, daftar fitur, Tim Pengembang berisi foto, nama, dan jabatan tanpa tech stack di dalam card anggota, serta tech stack dan footer yang sama.
- Format file: `PNG` atau `JPG`. Verifikasi wajib: kanvas `1080 x 2880 px`, tanpa elemen terpotong, tanpa emoji, tanpa em dash, dan seluruh gambar termuat.

### OtoValue Logo
- Sumber: `poster/logo.html` dengan HTML, CDN Tailwind CSS, ikon mobil SVG dari `BrandMark`, font Inter, dan gradien biru dari poster.
- Komposisi: ikon di atas judul `OtoValue`, pada latar transparan.
- Ekspor: `poster/otovalue-logo-150dpi.png`, 1080 x 1080 px, PNG transparan dengan metadata 150 dpi.

---

## Methodology & Testing Requirements (§19)

Metode baku (detail perintah di [README Fase 5](README.md#fase-5-integrasi-dan-pengujian), skrip di `testing/run_all.py` + `1_data_validation.py` s.d. `5_model_xai_validation.py`). Semua suite Python dijalankan dari `.venv` Python 3.11; Suite 4 menjalankan Chromium Playwright terhadap `E2E_BASE_URL` (User Portal) dan `E2E_DEV_BASE_URL` (Developer Portal; default diturunkan ke `DEVELOPER_PORT`).

- **Pre-task wajib**: `git log -n 10 --oneline`, `git status --short`, `git diff --check`; baca `AGENTS.md` + `README.md` + `.env.example` + header `dataset.csv`. Jangan timpa `artifacts/.../xgb-v1/` (retrain uji ke `ARTIFACT_ROOT` temp).
- **Data Validation** (`testing/1_data_validation.py`): `profile_dataset.py` -> `rows=22679`, 14 kolom, `missing=0`, `Bekas+Used=21553`, korelasi `KM_1-KM_2 ~0.999`; quality check duplikat/batas/teks-baseline; aturan tolak ETL (`etl_service.py:11-55`) untuk header hilang, `Baru`, year/km/price/kategori/mode invalid. `testing/run_all.py` memuat helper laporan dan menjalankan Suite 0-5 berurutan. Setiap suite menulis laporan JSON di `testing/reports/`; runner juga menulis laporan gabungan. Gunakan `TEST_REPORT_DIR` untuk mengganti direktori. Status dan detail kegagalan tetap tersimpan meskipun pemeriksaan sebelumnya gagal.
- **Backend unit test (Pytest, SQLite)**: `cd backend && python -m pytest tests -q` -> 33 passed pada verifikasi rollback 8 Des 2026; preprocessing, prediction + SHAP, schema validation, ETL snapshots, header wajib, job/version allocation, worker recovery/cancellation, quality gate, stale candidate rejection, promotion, rollback lintas hash, penghapusan artifact, repository roundtrip, dan kecocokan merek/tipe. Suite 0 di `testing/run_all.py` menguji helper laporan JSON sebelum Suite 1-5 berjalan.
- **API test**: `GET /health` (200/`xgb-v1`, 503 bila model down), `/brand-types/compatibility`, prediction valid/invalid, ETL upload Update/Replace, `GET /training/jobs`, rollback yang mengaktifkan `xgb-v1` meskipun hash dataset berubah, membatalkan job training, menghapus artifact lain, dan mengembalikan 409 untuk baseline invalid, `GET /predictions/{id}`, pembatasan API admin di port 80, serta `models/active` dan `stats/dataset` yang tetap publik. Suite integration menerima `INTEGRATION_USER_URL` dan `INTEGRATION_DEV_URL`; arahkan ke stack disposable karena upload valid mengubah dataset dan membuat job training.
- **Frontend test**: `npm run build` dua entry terisolasi + meta `noindex` developer, 0 emoji, tanpa hardcode, dan routing UC1-UC7. Playwright Chromium memeriksa User Portal (beranda/model card, tema, validasi enam field, batas tahun/km, fallback `km_2`, prediksi + 6 SHAP, reset, Geely + Avanza dan Datsun + Honda City tanpa POST, prefiks merek, tipe asing, error jaringan), Dashboard Data (8 metrik, histogram 12 bucket, transmisi, pie tahun, lokasi, merek), serta Developer Portal (overview, model, ETL, upload tanpa file/CSV `Baru` -> 400, playground + SHAP, Swagger UI). Shell responsif 390px/768px tanpa overflow, target sentuh >=44px, pengiriman form via keyboard, struktur aksesibilitas, dan rasio kontras WCAG AA terang serta gelap (token `--on-accent`). Tidak ada error JavaScript.
- **Integration test**: React → Nginx → FastAPI → XGBoost → SHAP → PostgreSQL; Docker E2E (`compose config/up/ps` + curl health/predict/overview); port 80 menolak API admin/detail prediction, port `127.0.0.1:8081` tetap menyediakan API developer; `model_version` tertelusur ke baris `predictions` (JSONB).
- **Verifikasi rollback, 8 Des 2026**: Windows, Python 3.11.15 di `.venv`. `cd backend && python -m pytest tests -q` PASS, 33 passed, 1 peringatan deprecation, 11,46 detik. Kasus rollback memakai direktori artifact sementara; rollback tidak dijalankan terhadap database Docker lokal. `python -m compileall -q app tests` dan `git diff --check` PASS.
- **Model & XAI gate**: 6 file artifact; baseline `MAE=25446042, RMSE=52997228.34, MAPE=8.397%, R2=0.9371, n_test=4311`; retrain seed 42 -> `R2>=0.93, MAPE<=9%`; additivitas `|base+sum(shap)-price|<=Rp1.000`; latensi < `INFERENCE_TIMEOUT_S`; 5 skenario (tipikal/km-ekstrem/tahun-tua/asing/fallback).
- **Hasil resmi 13 Okt 2026 (commit `e96a380`)**: 6/6 PASS, 0 FAIL, 0 SKIPPED — Data (0 null/duplikat, 8 kasus ETL), Unit (`17 passed` 1.29s), Integration (isolasi port terkonfirmasi), Functional (build 1.37s, 0 emoji, UC1-UC7), XAI (retrain `R2=0.9364, MAPE=8.19%`, residu maks Rp116, latensi maks 14.5 ms). Verdict: **GO**.
- **Hasil Suite 4 frontend 5 Des 2026 (Docker live)**: `4.1` sampai `4.9` PASS, 0 FAIL, 0 SKIPPED. Stack Compose aktif dengan model `xgb-v1` dan 21.557 listing. Cakupan: build dua entry, 0 emoji, tanpa hardcode, UC1-UC7, User Portal (validasi enam field, batas tahun/km, fallback `km_2`, prediksi + 6 SHAP, reset, mismatch tanpa POST, prefiks merek, tipe asing, error jaringan), Dashboard Data (8 metrik, histogram 12 bucket), Developer Portal (overview, model, ETL, upload CSV invalid 400, playground + SHAP, Swagger UI), shell 390px/768px, keyboard, target sentuh >=44px, struktur aksesibilitas, dan kontras WCAG AA terang serta gelap. Data tetap 21.557 listing dan 2 ETL job setelah eksekusi. Detail di [README Fase 5](README.md#fase-5-integrasi-dan-pengujian).
- **Hasil persiapan deploy 7 Des 2026**: Windows, `.venv` Python 3.11, Docker Desktop 29.10.1. `python prepare_deployment.py` PASS: dependensi tersedia, Suite 1 3/3, profiling 22.679 baris dan 21.553 Bekas/Used, enam artifact xgb-v1 valid dan load model/preprocessor PASS, training dilewati, Compose config PASS, tiga image berhasil dibangun, output `SIAP DEPLOY`. Jalur training juga diuji dengan versi sementara `prep-verification-20261207`: enam artifact dibuat dan model/preprocessor berhasil dimuat; direktori uji dihapus. Kedua jalur menghasilkan `SIAP DEPLOY`. Test program 7/7 PASS; `git diff --check` PASS. Backend `python -m pytest tests -q` dari `backend/`: 31 passed, 1 failed (11,45 detik). Test rollback mendapat 202, bukan 200, karena SHA-256 artifact xgb-v1 berbeda dari `dataset.csv` saat ini. Rincian ada di [README Fase 5](README.md#fase-5-integrasi-dan-pengujian).
- **Hasil retraining 7 Des 2026**: Windows, Python 3.11.15, npm 11.21.3. Suite 1 `python testing\1_data_validation.py` BLOCKED oleh path repo yang salah; pemeriksaan langsung dataset lulus. Suite 2 `python -m pytest tests -q` dari `backend/` PASS, 31 passed, 1 deprecation warning, 10,61 detik. Suite 3 Docker E2E NOT RUN. Suite 4 `npm run build` dan Playwright sementara dengan API mock PARTIAL PASS, lima lebar 320-1440 px tanpa overflow, 0 console warning/error. Suite 5 `python testing\5_model_xai_validation.py` PARTIAL, artifact check 5.1 lulus, lalu container lama gagal menemukan `/app/ml_scripts/train_baseline.py`; training lokal sementara PASS, 6 artifact, `R2=0,9371`, `MAPE=8,40%`, Tree SHAP `(200, 6)`, `model.json` xgb-v1 tidak berubah. `docker compose config -q` PASS. Docker E2E untuk worktree ini belum dijalankan. Rincian di [README Fase 5](README.md#fase-5-integrasi-dan-pengujian).
- **Acceptance criteria (§20)**: dataset tervalidasi, preprocessing jalan tanpa manual intervention, XGBoost terlatih & tersimpan sebagai artifact, prediction pada test set, MAE/RMSE/MAPE/R² terhitung, SHAP global + local dibuat, endpoint prediction berjalan, ReactJS mengirim input & menampilkan predicted price + SHAP explanation, PostgreSQL menyimpan dataset metadata + prediction log, semua service jalan dengan `docker compose up`, `model_version` dapat ditelusuri dari prediction response.

---

# Consolidated Technical Blueprint

Bagian ini adalah sumber kebenaran teknis CP; blueprint sebelumnya sudah
digabungkan ke file ini dan tidak lagi dipelihara sebagai dokumen terpisah.

## Scope and Actors

OtoValue adalah proof-of-concept end-to-end untuk prediksi harga mobil bekas
dengan XGBoost dan explainability native. Dua aktor yang didukung:

- **User Umum**: input kendaraan, menerima estimasi harga, membaca kontribusi fitur, dan melihat statistik dataset.
- **Developer**: melihat overview, upload dataset, menjalankan ETL, memantau retraining, mengelola versi model, rollback ke baseline, menguji playground, dan membuka Swagger.

Di luar scope: benchmarking multi-model, LIME, drift detection,
rekomendasi MCDM, scraping real-time, authentication kompleks, deploy model ke
layanan eksternal, dan eksekusi arbitrary code dari portal.

## Dataset Decisions

Dataset awal berisi 22.679 baris dan 14 kolom dengan target `price` (dataset sekunder hasil scraping portal Mobil123 tahun 2025 dari repositori [aliabdurrahman10/Used-Car-Analysis-in-Indonesia](https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia)). Eksperimen
utama hanya memakai listing `Bekas` dan `Used` sebanyak 21.553 baris. Upload
Update atau Replace yang berhasil membuat snapshot immutable dan antrean
training untuk revisi dataset tersebut. `Unnamed: 0`
adalah index, `KM_1` dipakai sebagai representasi kilometer utama karena `KM_1`
dan `KM_2` redundan, dan kolom teks mentah tidak dipakai untuk baseline.

Fitur model adalah `year`, `km_1`, `brand`, `brand_type`, `machine_type`, dan
`location`. Empat fitur kategorikal diproses sebagai `pandas.Categorical` oleh
`CategoricalPreprocessor`; model memakai `XGBRegressor(enable_categorical=True)`.
Kategori yang tidak dikenal saat inference dipetakan ke missing category.

## Architecture

```text
User Portal :80 (index.html)        Developer Portal :8081 (developer.html, loopback-only)
        |                                       |
        +-------------------+-------------------+
                            | (HTTP /api/*)
                            v
                      Nginx Reverse Proxy
        +-------------------+-------------------+
        | Port 80 (Publik)  | Port 8081 (127.0.0.1)
        | Blokir dev.html   | Blokir index.html + Swagger UI /docs
        +-------------------+-------------------+
                            | :8000
                            v
                   FastAPI Lifespan Manager
        (ModelManager warmup + DB table sync + seed auto-check)
                            |
           +----------------+----------------+
           | Pydantic Schema Validation      |
           +----------------+----------------+
                            |
           +----------------+----------------+
           | Domain & Application Services   |
           | - ModelManager (Singleton cache)|
           | - PredictionService             |
           | - ETLService (Streaming batch)  |
           | - StatsService (Aggregations)   |
           +----------------+----------------+
                   |                 |
                   v                 v
+-------------------------+   +------------------------------------+
| ML & Inference Engine   |   | Data Persistence & Repositories    |
| - CategoricalPreprocessor|  | - ListingRepository                |
| - XGBoost Booster       |   | - ModelRepository                  |
| - Tree SHAP Contribs    |   | - PredictionRepository (JSONB logs)|
|   (pred_contribs=True)  |   | - SQLAlchemy ORM 2.0               |
+-------------------------+   | - PostgreSQL 16 Private Container  |
                              +------------------------------------+
```

### Modular Codebase Layers & Component Boundaries

1. **Frontend Presentation Layer (`frontend/src/`)**:
   - **Dual-SPA Multi-Page Build**: Dikonfigurasi pada `vite.config.js` dengan dua entry point terisolasi: `index.html` (`src/main.jsx`) untuk User Portal dan `developer.html` (`src/developer/main.jsx`) untuk Developer Portal. Bundle developer di-*chunk* terpisah (`developer-*.js`) agar tidak bocor ke user publik.
   - **Adaptive UI Shells**: Hook `useWindowSize` mengelola pergantian adaptif antara `DesktopView` (sidebar statis) dan `MobileView` (header hamburger + bottom bar) pada breakpoint 768px. Developer Portal menggunakan `DeveloperShell` dengan navigasi samping dan badge DEV.
   - **Reusable Component Tree**: Komponen formulir dan visualisasi XAI (`VehicleForm`, `PredictionCard`, `ShapWaterfall`, `ShapBarChart`, `LoadingState`) digunakan bersama di User Portal dan Developer Playground.
   - **Analytics & Visualizations**: `DataDashboard.jsx` menyajikan distribusi metrik database (ringkasan, histogram harga, transmisi, ranking merek/lokasi, histogram tahun) via SVG murni tanpa library grafik pihak ketiga.
   - **Client Services & Hooks**: `services/api.js` (Axios/fetch wrapper dengan error/timeout handling), `hooks/usePrediction.js` (state machine inferensi), dan `utils/formatCurrency.js`.

2. **Ingress & Security Layer (`infra/nginx/`)**:
   - **Dual-Port Isolation**: Port 80 melayani User Portal, mem-proxy API publik, dan membalas 404 untuk halaman/aset developer serta API administratif, daftar model, dan detail prediction.
   - **Loopback Developer Port**: Port 8081 di-bind ke `127.0.0.1` melayani Developer Portal, mem-proxy `/api/`, serta membuka Swagger UI (`/docs`, `/openapi.json`); memblokir `index.html`.

3. **API & Web Gateway Layer (`backend/app/api/`, `backend/app/schemas/`)**:
   - **Lifespan Initialization (`backend/app/main.py`)**: Startup memuat tabel via SQLAlchemy, memanaskan model aktif di `ModelManager`, dan mengeksekusi seed otomatis (metadata/listings) bila aktif.
   - **Modular Route Handlers**:
     - `routes_health.py`: Probe liveness/readiness (`GET /health`).
     - `routes_prediction.py`: Prediksi + XAI (`POST /predictions`) dan detail audit (`GET /predictions/{id}`, port 8081 saja).
     - `routes_model.py`: Model aktif (`GET /models/active`, publik), katalog versi (`GET /models`), dan rollback (`POST /models/rollback`), endpoint admin pada port 8081.
     - `routes_dataset.py`: Upload CSV dan metadata dataset, hanya melalui port 8081.
     - `routes_etl.py`: Riwayat ETL (`GET /etl/jobs`) dan status training (`GET /training/jobs`), port 8081 saja.
     - `routes_developer.py`: Overview sistem (`GET /developer/overview`), port 8081 saja.
     - `routes_stats.py`: Statistik listing (`GET /stats/dataset`) dan kecocokan merek/tipe (`GET /brand-types/compatibility`).
   - **Schema Boundary**: Validasi request dan serialisasi response via Pydantic model (`prediction.py`, `model.py`, `stats.py`) dengan batas rentang nilai data yang ketat.

4. **Domain & Service Layer (`backend/app/services/`)**:
   - **`ModelManager` (`model_manager.py`)**: Singleton in-memory model cache yang memuat artefak XGBoost dan preprocessor sekali saat startup, menghilangkan overhead disk I/O per request.
   - **`PredictionService` (`prediction_service.py`)**: Mengorkestrasi normalisasi input (fallback `km_1`/`km_2`), transformasi kategorikal, eksekusi Booster XGBoost, ekstraksi SHAP aditif native, agregasi kembali ke 6 fitur semantik, dan pencatatan audit log ke database secara best-effort.
   - **`ETLService` (`etl_service.py`)**: Parser streaming CSV multipart berbasis chunk tanpa menimbun seluruh file di RAM; validasi skema, pembersihan nilai, filter listing `Bekas`/`Used`, serta eksekusi mode `update` (append) dan `replace` (truncate + insert).
   - **`training_worker.py`**: Memproses job berurutan dari snapshot ETL atau dataset default di luar request upload, memulihkan job `RUNNING` saat startup, memvalidasi enam artifact dan quality gate, menolak revisi usang, lalu mencatat promosi model.
   - **`StatsService` (`stats_service.py`)**: Menghitung analitik teragregasi database listing untuk keperluan visualisasi dashboard.

5. **Machine Learning & XAI Engine (`backend/app/ml/`, `artifacts/models/`)**:
   - **`CategoricalPreprocessor` (`categorical_preprocessor.py`)**: Mempertahankan tipe `pandas.Categorical` asli untuk high-cardinality `brand_type` (> 2.000 kategori). Menghindari One-Hot Encoding berlebih dan distorsi ordinal encoding. Memetakan kategori asing saat inference ke *missing category* yang didukung langsung oleh XGBoost.
   - **In-Engine Tree SHAP**: Dihitung langsung melalui `Booster.predict(..., pred_contribs=True)` dalam request flow backend. Memenuhi jaminan aditivitas ($\text{Base Value} + \sum \phi_i = \text{Prediksi}$) dalam orde milidetik tanpa membutuhkan paket runtime `shap`.
   - **Artifact Contract**: Tersimpan per versi di `artifacts/models/xgboost/<version>/` (`model.json`, `preprocessing.joblib`, `feature_schema.json`, `metrics.json`, `training_config.json`, `shap_config.json`).

6. **Persistence & Repository Layer (`backend/app/repositories/`, `backend/app/db/`)**:
   - **Repository Pattern**: Memisahkan query database dari route/service (`ListingRepository`, `ModelRepository`, `PredictionRepository`).
   - **SQLAlchemy ORM 2.0**: Mengelola koneksi pooling, transaksi, dan 8 model relasional: `Dataset`, `ETLJob`, `Listing`, `ModelVersion`, `ModelMetric`, `Prediction`, `TrainingJob`, dan `ModelActivation`.
   - **Database Network**: PostgreSQL 16 Alpine berjalan dalam internal Docker bridge network dan tidak diekspos ke host publik.

7. **Offline ML Pipeline & Tooling (`ml/scripts/`)**:
   - `profile_dataset.py`: Profiling dataset mentah `dataset.csv`, verifikasi korelasi `KM_1`/`KM_2`, ekstraksi subset `Bekas`/`Used` (21.553 baris).
   - `train_baseline.py`: Pipeline pelatihan mandiri (seed 42, 80/20 train/test, evaluasi MAE/RMSE/MAPE/R², export 6 file artefak terversi).
   - `seed_db.py`: Skrip mandiri untuk mempopulasikan metadata dan database listing.

## ML and Artifact Contract

```text
Raw CSV -> filter Bekas/Used -> quality check -> train/test split
	-> categorical dtype normalization -> XGBoost native categorical
	-> evaluation -> versioned artifacts
```

Artefak `xgb-v1` terakhir memiliki metrik test:

| MAE | RMSE | MAPE | R² |
|---:|---:|---:|---:|
| 25.446.042 | 52.997.228 | 8,40% | 0,9371 |

Explanation lokal dihitung di backend melalui
`Booster.predict(pred_contribs=True)`, lalu diagregasi kembali ke enam fitur
asli. Library `shap` tidak dibutuhkan pada inference runtime.

Training baseline `xgb-v1` tetap offline dan manual. ETL Update/Replace yang
berhasil membuat snapshot immutable per revisi dan job training. Worker
memproses kandidat `xgb-v2` dan versi berikutnya di luar request upload. Kandidat
harus memiliki enam artifact valid, memenuhi `MIN_MODEL_R2` dan `MAX_MODEL_MAPE`,
serta berasal dari revisi terbaru sebelum diaktifkan. Kegagalan tidak mengganti
model aktif.

```text
python ml/scripts/profile_dataset.py
python ml/scripts/train_baseline.py
```

Persiapan deployment untuk developer baru atau developer yang sudah memiliki
artifact dilakukan dengan `python prepare_deployment.py` dari root repository.
Program memastikan Python 3.11 dan `.venv`, memasang `backend/requirements.txt`,
menjalankan validasi data serta profiling, melatih versi yang belum memiliki
artifact lengkap, memverifikasi enam artifact dan load model/preprocessor, lalu
memeriksa Docker daemon, konfigurasi Compose, dan membangun image. Artifact lengkap tidak
dilatih ulang. Direktori artifact parsial tidak ditimpa. Program mencetak
`SIAP DEPLOY` hanya jika seluruh pemeriksaan lulus; setelah itu jalankan
`docker compose up -d --build`. Program tidak memasang Python atau Docker.

Setiap training run menyimpan seed, feature list, categorical feature list,
hyperparameters, dataset reference, metrics, dan model version.

## API Contract

Base URL: `/api/v1`

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/health` | status backend dan model |
| POST | `/predictions` | estimasi + explanation + model version |
| GET | `/predictions/{id}` | detail prediction log, port 8081 saja |
| GET | `/models/active` | model aktif dan metrik, publik |
| GET | `/models` | model dengan artifact yang tersedia, port 8081 saja |
| GET | `/training/jobs` | status antrean training, port 8081 saja |
| POST | `/models/rollback` | aktifkan `xgb-v1`, batalkan training aktif/menunggu, hapus artifact versi lain; 409 bila baseline tidak valid, port 8081 saja |
| POST | `/datasets/upload` | validasi dan ETL CSV multipart, port 8081 saja |
| GET | `/datasets` | daftar dataset dan ETL job terbaru, port 8081 saja |
| GET | `/datasets/{id}` | detail dataset dan job, port 8081 saja |
| GET | `/etl/jobs` | riwayat ETL, port 8081 saja |
| GET | `/developer/overview` | overview sistem Developer Portal, port 8081 saja |
| GET | `/stats/dataset` | statistik listing dan histogram, publik |
| GET | `/brand-types/compatibility?brand=...&brand_type=...` | kecocokan merek/tipe dari pasangan listing unik, publik; prefiks merek di awal tipe dihapus sebelum pencocokan, tipe asing tetap diizinkan |

Port 80 membalas 404 untuk API administratif, daftar model, job training,
rollback, dan detail prediction. API Developer tetap tersedia melalui port 8081
loopback.

Request prediction memakai `brand`, `brand_type`, `machine_type`, `location`,
`year`, `km_1`, dan `km_2`. Minimal satu kilometer harus diisi. Output price
tidak boleh negatif. Inference memakai timeout `INFERENCE_TIMEOUT_S` dan
database connection pooling.

## Dataset and ETL Contract

Upload CSV memvalidasi extension, ukuran, UTF-8, header wajib, tipe listing,
batas tahun/kilometer, harga positif, dan field kategorikal tidak kosong.
Data diproses streaming tanpa menyimpan seluruh file sebagai `rows` dan `valid`;
listing ditulis ke database dalam batch. Mode `update` melakukan append, mode
`replace` menghapus listing dataset lalu mengisi data baru. Untuk kedua mode,
ETL menyimpan snapshot immutable, menaikkan revisi dataset, dan membuat satu
`TrainingJob` serta reservasi `xgb-vN` dalam transaksi yang sama. Upload invalid
tidak membuat job. Worker menjalankan training di luar request dan tidak
mempromosikan kandidat dari revisi yang sudah usang.

Rollback mengaktifkan `xgb-v1` bila artifact dan quality gate valid tanpa
mensyaratkan SHA-256 sama dengan `DATASET_PATH`. Endpoint membatalkan job
training `PENDING`/`RUNNING` dan menghapus artifact versi lain. Model metadata
yang dirujuk prediction atau riwayat aktivasi tetap disimpan untuk menjaga
foreign key dan audit, sementara `/models` hanya menampilkan artifact yang
tersedia. Baseline invalid mengembalikan 409 tanpa membuat job rebuild.

## Database and Deployment

PostgreSQL menyimpan `datasets`, `etl_jobs`, `listings`, `model_versions`,
`model_metrics`, `predictions`, `training_jobs`, dan `model_activations`.
Backend membaca artifact secara read-only. `training_worker` menulis kandidat
versi baru, dengan mount read-only khusus untuk `xgb-v1`. Konfigurasi worker
menggunakan `DATASET_SNAPSHOT_DIR`, `DATASET_SNAPSHOT_HOST_DIR`,
`TRAINING_SCRIPT_PATH`, `MIN_MODEL_R2`, `MAX_MODEL_MAPE`,
`TRAINING_TIMEOUT_S`, dan `TRAINING_POLL_INTERVAL_S`. PostgreSQL
tidak dipublish ke public network. Nginx mempublikasikan User Portal pada port
80 dan Developer Portal hanya melalui `127.0.0.1:${DEVELOPER_PORT:-8081}`. Port
80 membatasi API administratif; endpoint tersebut hanya tersedia pada port 8081.

```text
python prepare_deployment.py
docker compose up -d --build
User Portal:      http://localhost/
Developer Portal: http://localhost:8081/
Swagger:          http://localhost:8081/docs
```

`prepare_deployment.py` harus mencetak `SIAP DEPLOY` sebelum Compose dijalankan.

Pastikan service `training_worker` hidup dan periksa antrean melalui
`GET /api/v1/training/jobs`. Rollback tersedia di Developer Portal dan API
loopback `/api/v1/models/rollback`.

## Testing and Acceptance

Backend test suite mencakup health, prediction, validation, model
metadata, ETL upload dan snapshot Update/Replace, worker training, quality gate,
stale revision, version allocation, rollback, dataset detail, ETL history,
overview, dan kecocokan merek/tipe (`32 passed` pada 7 Des 2026). Playwright
tersedia di `requirements-test.txt`; seluruh suite dijalankan
dengan `.venv` Python 3.11. Metode lengkap
di [README Fase 5](README.md#fase-5-integrasi-dan-pengujian); skrip di
`testing/` (`run_all.py` + `1_data_validation.py` s.d. `5_model_xai_validation.py`). Jalankan `run_all.py` untuk Suite 0-5 berurutan. Setiap suite menghasilkan JSON per pemeriksaan di `testing/reports/suite-<id>.json`; runner menulis ringkasan gabungan `suite-all.json`. Laporan berisi status, durasi, stdout/stderr, dan error/traceback. `TEST_REPORT_DIR` mengatur direktori laporan; hasil runtime tidak dilacak Git.

Hasil resmi 13 Okt 2026 (commit `e96a380`): 6/6 kategori PASS, 0 FAIL —
Data (22679 baris, 21553 Bekas/Used, korelasi 0.998979), Unit (17 passed 1.29s),
Integration (isolasi `:80`/`:8081` terkonfirmasi), Functional (build 1.37s,
UC1-UC7), XAI (6 artifact utuh, retrain `R2=0.9364/MAPE=8.19%`, 5 kasus residu
<= Rp116, latensi <= 14.5 ms). Verdict: **GO**.

Hasil Suite 4 frontend 5 Des 2026 (Docker live): 4.1 sampai 4.9 PASS, 0 FAIL,
0 SKIPPED. Stack Compose aktif, model `xgb-v1`, 21.557 listing. Cakupan mencakup
User Portal, Dashboard Data, Developer Portal, shell 390px/768px, keyboard,
target sentuh, struktur aksesibilitas, dan kontras WCAG AA terang serta gelap.
Data tetap 21.557 listing dan 2 ETL job setelah eksekusi. Rincian per tahap ada
di [README Fase 5](README.md#fase-5-integrasi-dan-pengujian).

Verifikasi retraining 7 Des 2026: backend 31 passed (12,50 detik), build
frontend lulus, training sementara menghasilkan `R2=0,9371`, `MAPE=8,40%`,
enam artifact dan SHAP `(200, 6)`, `model.json` xgb-v1 tidak berubah. Browser
smoke Playwright dengan API mock lulus pada lima lebar layar dan tanpa console
warning/error. `docker compose config -q` lulus. Docker E2E belum dijalankan;
Suite 1 runner memiliki path repo satu level terlalu tinggi dan Suite 5 runner
menggunakan path script lama dalam container. Pemeriksaan dataset dan training
langsung lulus. Rincian di README Fase 5.

Pemeriksaan worktree 7 Des 2026: Windows, Python sistem 3.13.14 (`.venv`
Python 3.11 tidak tersedia). Backend `python -m pytest tests -q` dari
`backend/`: 31 passed, 1 deprecation warning, 10,73 detik. `npm run build`
dari `frontend/`: PASS, Vite 6.4.3, 528 ms. `docker compose config -q` dan
`git diff --check`: PASS. Suite 1, Docker E2E, Playwright, dan Suite 5 tidak
dijalankan. Rincian di README Fase 5.

Percobaan awal laporan JSON 7 Des 2026: helper report PASS, tetapi Suite 1 gagal
saat memuat seluruh `Settings` tanpa `.env`, dan runner tanpa `.venv` BLOCKED.
Akar masalah dan perubahan berikutnya dicatat di README Fase 5.

Verifikasi aktual seluruh testing, 8 Des 2026: Windows 10, Python 3.11.15 di
`.venv`, Docker Compose lokal aktif. Perintah `testing/run_all.py` dengan URL
`E2E_BASE_URL=http://localhost`, `E2E_DEV_BASE_URL=http://localhost:8081`,
`INTEGRATION_USER_URL=http://localhost`, dan `INTEGRATION_DEV_URL=http://localhost:8081`
PASS: 6/6 suite, 23/23 pemeriksaan, 0 gagal, 0 blocked, 67,52 detik. Suite 1
3/3 (22.679 baris, 21.553 Bekas/Used, 0 duplikat, 8 aturan ETL), Suite 2
3/3 (32 tes backend lulus, 1 peringatan deprecation), Suite 3 3/3, Suite 4
10/10 (build + Playwright kedua portal, responsif, keyboard, WCAG AA), Suite 5
3/3 (`R2=0,9364`, `MAPE=8,19%`, lima skenario SHAP). Hash artifact xgb-v1
berformat SHA-256 valid, tetapi berbeda dari dataset saat ini; tes memverifikasi
bahwa kondisi tersebut memerlukan rebuild. Tes aktivasi langsung memakai salinan
artifact sementara, tanpa mengubah xgb-v1. Laporan: `testing/reports/suite-all.json`.
Suite 3 berjalan terhadap stack lokal dan mengubah database; setelahnya API
melaporkan 21.557 listing dan model aktif `xgb-v3`. Gunakan stack disposable
untuk pengulangan agar ETL tidak mengubah database lokal. Rincian di README Fase 5.

Verifikasi aktual seluruh testing, 7 Des 2026: Windows, Python 3.11.15 di
`.venv`, Docker Compose aktif. `testing/run_all.py` menghasilkan 5/5 suite PASS,
0 FAIL, 0 BLOCKED; seluruh 22 pemeriksaan PASS. Suite 1: profil dan quality
check dataset lulus, 0 duplikat, 8 aturan ETL lulus. Suite 2: 32 passed dan 1
peringatan deprecation. Suite 2 setelah integrasi helper laporan sebagai Suite 0: 3/3 pemeriksaan lulus. Suite 3 lulus pada stack Docker terisolasi dengan
PostgreSQL, artifact, dan snapshot sementara. Suite 4: build dan Playwright
User/Developer Portal lulus. Suite 5: artifact valid, `R2=0,9364`,
`MAPE=8,19%`, lima skenario SHAP lulus, latensi maksimum 9,89 ms. JSON per-suite
dan gabungan tersimpan di `testing/reports/`. Suite 3 memakai URL lingkungan
`INTEGRATION_USER_URL` dan `INTEGRATION_DEV_URL` agar upload ETL tidak menyentuh
database stack lokal. Laporan dan rincian ada di README Fase 5.

Setelah helper laporan digabung ke `testing/run_all.py` pada 7 Des 2026,
self-test runner Suite 0 lulus, Suite 1 lulus 3/3, dan Suite 2 lulus 3/3 dengan
32 backend test. Runner penuh belum dijalankan ulang setelah konsolidasi; Suite 3
harus memakai stack disposable karena upload ETL mengubah dataset dan membuat
job retraining. Detail di README Fase 5.

CP dianggap selesai ketika dataset tervalidasi, pipeline native categorical dapat
melatih model versioned, metrik dan explanation tersedia, endpoint prediction /
dataset / ETL / model berjalan, kedua portal terisolasi, PostgreSQL menyimpan
metadata dan prediction log, serta `docker compose up` menjalankan stack.

## Development Sequence and Extension Point

urutan kerja: ML baseline dan artifact freeze, dataset/ETL + training worker,
backend/model management, Developer Portal, User Portal, lalu containerization
dan E2E. Retraining otomatis lokal dipicu oleh Update/Replace ETL yang sukses.