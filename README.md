# OTOVALUE: PERANCANGAN APLIKASI PREDIKSI HARGA MOBIL BEKAS MENGGUNAKAN XGBOOST

OtoValue adalah aplikasi prediksi harga mobil bekas berbasis XGBoost dengan penjelasan kontribusi fitur menggunakan SHAP. Sistem terdiri dari pipeline ML offline, REST API FastAPI, basis data PostgreSQL, serta User Portal dan Developer Portal berbasis ReactJS yang dijalankan melalui Docker Compose.

Versi User Portal saja untuk demo di Vercel ada di [RistoKuy/OtoValue_Vercel](https://github.com/RistoKuy/OtoValue_Vercel).

## Navigasi Dokumentasi

Dokumentasi ini disusun dalam tujuh fase pengembangan. Laporan akademis terpisah berada di [capstone.md](capstone.md).

| Fase | Ringkasan |
|---|---|
| [Fase 1: Analisis Kebutuhan](#fase-1-analisis-kebutuhan) | Prinsip arsitektur, aktor, use case UC1-UC10, batas scope |
| [Fase 2: Perancangan Sistem](#fase-2-perancangan-sistem) | Topologi sistem, alur eksekusi, layanan Docker dan isolasi port |
| [Fase 3: Persiapan Data dan Machine Learning](#fase-3-persiapan-data-dan-machine-learning) | Dataset, keputusan fitur, pipeline XGBoost + SHAP, artifact `xgb-v1`, retraining dan rollback |
| [Fase 4: Implementasi Sistem](#fase-4-implementasi-sistem) | Kontrak API `/api/v1`, Developer Portal, User Portal, skema DB, struktur repo |
| [Fase 5: Integrasi dan Pengujian](#fase-5-integrasi-dan-pengujian) | Suite pengujian `testing/` (Suite 0-5), cara menjalankan, hasil verifikasi terbaru |
| [Fase 6: Deployment](#fase-6-deployment) | Konfigurasi `.env`, uji cepat, footprint memori container, troubleshooting, dev lokal |
| [Fase 7: Pemeliharaan dan Evaluasi](#fase-7-pemeliharaan-dan-evaluasi) | Status evaluasi dan keterbatasan CP |

## Menjalankan OtoValue

Prasyarat: Git, Docker Desktop (Docker Compose v2) yang sedang berjalan, dan Python 3.11.

1. Clone repository dan masuk ke direktori proyek:

   ```bash
   git clone https://github.com/RistoKuy/XAI_Car_CP.git
   cd XAI_Car_CP
   ```

2. Pastikan `dataset.csv` ada di root repository. Menyalin `.env` opsional karena konfigurasi bawaan berjalan passwordless untuk lokal:

   ```bash
   cp .env.example .env   # PowerShell: Copy-Item .env.example .env
   ```

   Jangan ubah `DATASET_PATH` keluar dari `dataset.csv` di root repository.

3. Jalankan preflight persiapan dari root repository:

   ```bash
   python prepare_deployment.py
   ```

   Skrip ini membuat `.venv` Python 3.11 bila belum ada, memasang dependensi backend, memvalidasi `dataset.csv`, memeriksa atau melatih artifact model `MODEL_VERSION`, lalu memvalidasi konfigurasi dan membangun image Docker. Lanjutkan hanya jika output berakhir dengan `SIAP DEPLOY`.

4. Jalankan seluruh layanan dan pastikan status `Up`/`healthy` (termasuk `training_worker`):

   ```bash
   docker compose up -d --build
   docker compose ps
   ```

5. Akses aplikasi:
   - User Portal: <http://localhost/>
   - Halaman prediksi: <http://localhost/#/prediksi>
   - Developer Portal (loopback): <http://localhost:8081/>
   - Swagger UI (loopback): <http://localhost:8081/docs>

Hentikan layanan dengan `docker compose down` (tambah `-v` untuk menghapus volume database).

## Fase 1: Analisis Kebutuhan

Setiap prediksi menjawab dua hal: estimasi harga dan alasan kontribusi fiturnya.

- Satu pipeline preprocessing dipakai saat training dan inference.
- Setiap prediksi menyimpan `model_version` agar tertelusur ke artifact dan metriknya.
- Kontribusi fitur SHAP dihitung di backend dalam alur request (`Input -> Prediction -> Explanation -> UI`); model tidak dikirim ke browser.
- Arsitektur API-first: ReactJS hanya presentation layer, seluruh inference melalui FastAPI, akses database lewat service/repository layer.
- Dua portal terpisah: User Portal di port publik (`80`), Developer Portal di port loopback (`127.0.0.1:8081`).

```mermaid
flowchart LR
    U([User Umum])
    D([Developer])

    subgraph SYS[CP Prediction System]
        UC1((Hitung Estimasi Harga dan Penjelasan SHAP))
        UC2((Lihat Dashboard Data))
        UC3((Lihat System Overview))
        UC4((Data Management))
        UC5((Lihat Riwayat ETL))
        UC6((Lihat Model dan Metrik))
        UC7((Jelajahi API via Swagger))
        UC8((Validasi Data))
        UC9((Retraining Model))
        UC10((Rollback ke Baseline))
    end

    U --> UC1
    U --> UC2
    D --> UC1
    D --> UC3
    D --> UC4
    D --> UC5
    D --> UC6
    D --> UC7
    UC4 -.->|«include»| UC8
    UC4 -.->|«include»| UC9
    UC4 -.->|«include»| UC5
    UC10 -.->|«extend»| UC6
```

Di luar scope CP: benchmarking multi-model (RF/LightGBM), LIME, deteksi drift, rekomendasi MCDM, scraping real-time, autentikasi kompleks, dan auto-deploy artifact eksternal. Retraining otomatis lokal berjalan hanya setelah Update atau Replace ETL berhasil.

## Fase 2: Perancangan Sistem

### 2.1 Topologi Sistem

```mermaid
flowchart LR
    subgraph Client["Client"]
        direction TB
        U(["User Umum"]) --> FE["User Portal\n(terang)"]
        D(["Developer"]) --> DEV["Developer Portal\n(gelap + DEV)"]
    end

    subgraph App["Application Layer"]
        direction TB
        NGX["Nginx Proxy\n(:80 / :8081)"]
        API["FastAPI Backend\n(Gateway & Services)"]
        NGX -->|"/api/*"| API
    end

    subgraph ML["ML & XAI Engine"]
        direction TB
        PRE["Preprocessing &\nXGBoost Model"]
        XAI["Tree SHAP Engine\n(pred_contribs=True)"]
        PRE --> XAI
    end

    subgraph Data["Data Layer"]
        direction TB
        DB[("PostgreSQL 16\nDatabase")]
        ART[/"Model Artifacts\n(Volume Read-Only)"/]
    end

    FE --> NGX
    DEV --> NGX

    API --> PRE
    API --> DB

    ART -.->|Load| PRE
```

### 2.2 Alur Eksekusi

Alur prediksi dan penjelasan SHAP:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as ReactJS
    participant API as FastAPI
    participant VAL as Pydantic
    participant SVC as Prediction Service
    participant PIPE as Preprocessing Pipeline
    participant MODEL as XGBoost Model
    participant XAI as SHAP Service
    participant DB as PostgreSQL
    User->>UI: Isi atribut kendaraan, klik Hitung
    UI->>API: POST /api/v1/predictions
    API->>VAL: Validasi request
    VAL-->>API: Payload tervalidasi
    API->>SVC: predict(payload)
    SVC->>PIPE: transform(payload)
    PIPE-->>SVC: Fitur siap model
    SVC->>MODEL: predict(features)
    MODEL-->>SVC: Estimasi harga
    SVC->>XAI: explain(features)
    XAI-->>SVC: Nilai SHAP per fitur
    SVC->>DB: Simpan prediksi + versi model
    DB-->>SVC: Tersimpan
    SVC-->>API: Prediksi + explanation
    API-->>UI: JSON response
    UI-->>User: Harga + visual SHAP
```

Alur upload dataset dan ETL (Developer Portal):

```mermaid
sequenceDiagram
    autonumber
    actor Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI
    participant ETL as ETL Engine
    participant DB as PostgreSQL
    Developer->>PORTAL: Pilih CSV + mode Update/Replace
    PORTAL->>API: POST /api/v1/datasets/upload (multipart)
    API->>ETL: Validasi skema + quality check
    ETL->>ETL: Filter Bekas/Used, transformasi
    ETL->>DB: Append (update) atau hapus-isi (replace)
    DB-->>ETL: ETL job SUCCEEDED + ringkasan
    ETL-->>API: total/valid/ditolak/total di DB
    API-->>PORTAL: Hasil ETL
```

### 2.3 Layanan Docker dan Isolasi Jaringan

| Service | Image / Build | Akses host | Peran |
|---|---|---|---|
| `nginx` | `nginx:alpine` | `:80` publik, `127.0.0.1:8081` loopback | Reverse proxy dua port dan isolasi akses |
| `frontend` | build `./frontend` | internal via `nginx` | Dua entry terpisah: `index.html` (user) dan `developer.html` |
| `backend` | build `./backend` | internal via `nginx` | FastAPI, XGBoost, native Tree SHAP, ETL |
| `training_worker` | build `./backend` | jaringan internal | Retraining kandidat dari snapshot ETL |
| `postgres` | `postgres:16-alpine` | jaringan internal | Database PostgreSQL 16 (tidak diekspos ke host) |

Isolasi port pada Nginx:
- Port `80` (publik) hanya melayani User Portal (`index.html`) dan API publik (`/health`, `POST /predictions`, `/models/active`, `/stats/dataset`, `/brand-types/compatibility`). Akses ke `developer.html`, chunk `/assets/developer*`, API administratif, dan `GET /predictions/{id}` dibalas `404`.
- Port `8081` (`127.0.0.1`) melayani Developer Portal (`developer.html`), Swagger UI (`/docs`, `/openapi.json`), dan seluruh API developer. Akses ke `index.html` publik dibalas `404`.

## Fase 3: Persiapan Data dan Machine Learning

### Dataset dan Keputusan Data

`dataset.csv` berisi 22.679 baris, 14 kolom, target `price`, tanpa missing value. Data sekunder ini berasal dari hasil scraping portal Mobil123 (2025) pada [aliabdurrahman10/Used-Car-Analysis-in-Indonesia](https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia).

| Jenis kolom | Kolom |
|---|---|
| Kategorikal | `brand` (51), `brand_type` (2.002), `machine_type`, `location` (22), `listing__type` |
| Numerik | `year` (1975-2025), `KM_1`, `KM_2` |
| Teks mentah | `item`, `ellipsize`, `listing__excerpt` |

Aturan preprocessing (digunakan di `ml/scripts/` dan ETL backend):
- Hanya listing `Bekas` dan `Used` yang dipakai (21.553 baris); 1.126 listing `Baru` dibuang.
- `Unnamed: 0` diperlakukan sebagai index, bukan fitur.
- `KM_1` dan `KM_2` berkorelasi 0,999 (redundan); dipakai satu fitur utama `km_1`.
- Kolom teks mentah tidak digunakan di baseline untuk menjaga scope dan mencegah leakage.
- Fitur kategorikal (`brand`, `machine_type`, `location`, `brand_type`) dipertahankan sebagai `pandas.Categorical` dan diproses native oleh XGBoost (`enable_categorical=true`), tanpa One-Hot atau Ordinal Encoding. Kategori baru saat inference dipetakan sebagai missing category dan tetap dapat diprediksi.

Dataset baru masuk melalui upload CSV di Developer Portal dalam mode `Update` (append) atau `Replace` (ganti seluruh listing), dengan batas ukuran `MAX_UPLOAD_MB` (default 50 MB).

### Pipeline ML, Artifact, dan Retraining

```text
Raw CSV -> Filter Used/Bekas -> Quality Check -> Split 80/20 (seed 42)
  -> CategoricalPreprocessor -> XGBoost (enable_categorical=true) -> Evaluasi -> Artifact
```

Metrik test baseline `xgb-v1` (`artifacts/models/xgboost/xgb-v1/`, `n_test = 4.311`):

| MAE | RMSE | MAPE | R2 |
|---:|---:|---:|---:|
| 25.446.042 | 52.997.228 | 8,40% | 0,9371 |

Setiap versi model menyimpan enam file di `artifacts/models/xgboost/<version>/`: `model.json`, `preprocessing.joblib`, `feature_schema.json`, `metrics.json`, `training_config.json`, dan `shap_config.json`. Penjelasan lokal dihitung menggunakan `Booster.predict(pred_contribs=True)` dan diagregasi ke 6 fitur asli (terverifikasi aditif `base_value + sum(shap) = prediksi`, residu di bawah Rp1.000 akibat float32) tanpa membutuhkan library `shap` saat inference.

Perintah manual untuk profiling dan training baseline:

```bash
python ml/scripts/profile_dataset.py   # profiling + filter -> data/processed/
python ml/scripts/train_baseline.py    # latih + evaluasi + simpan artifact
```

Retraining otomatis dan rollback:
- Setiap Update atau Replace ETL yang sukses menyimpan snapshot revisi dataset dan mengantrekan satu job training (`xgb-v2`, `xgb-v3`, dst.) untuk `training_worker`.
- Worker mempromosikan kandidat hanya jika enam file artifact valid, metrik lolos `MIN_MODEL_R2` dan `MAX_MODEL_MAPE`, serta revisi dataset masih terbaru. Kegagalan menjaga model aktif sebelumnya.
- `POST /api/v1/models/rollback` memvalidasi artifact dan quality gate `xgb-v1`, mengaktifkannya tanpa mensyaratkan kesamaan hash dataset saat ini, membatalkan job `PENDING`/`RUNNING`, dan menghapus direktori artifact versi selain `xgb-v1`. Metadata versi lama yang masih dirujuk riwayat tetap dipertahankan di DB; `/models` hanya menampilkan artifact yang tersedia. Baseline tidak valid mengembalikan `409`.

## Fase 4: Implementasi Sistem

### Backend (FastAPI)

Base URL `/api/v1`. Model dan preprocessor dimuat sekali saat startup (`lifespan`), dengan batas waktu inference `INFERENCE_TIMEOUT_S` (`504` bila terlewati). Kode berada di `backend/app/{api,core,db,ml,repositories,schemas,services}`.

| Method | Endpoint | Akses | Keterangan |
|---|---|---|---|
| GET | `/health` | Publik | `{"status": "ok", "model_version": "..."}` (`503` bila model belum termuat) |
| POST | `/predictions` | Publik | Prediksi harga + penjelasan SHAP, log ke PostgreSQL (best-effort) |
| GET | `/models/active` | Publik | Metadata model aktif dan metrik per split |
| GET | `/stats/dataset` | Publik | Statistik listing (filter opsional: `brand`, `location`, `machine_type`, `year_min`, `year_max`) |
| GET | `/brand-types/compatibility` | Publik | Query `brand` & `brand_type` -> `{is_known, matches_brand}` dari pasangan listing unik |
| GET | `/predictions/{id}` | `:8081` | Detail input, prediksi, versi model, dan penjelasan SHAP |
| GET | `/models` | `:8081` | Daftar versi model dengan artifact tersedia dan metrik |
| POST | `/models/rollback` | `:8081` | Aktifkan `xgb-v1`, batalkan training aktif/menunggu, hapus artifact versi lain (`409` bila invalid) |
| POST | `/datasets/upload` | `:8081` | Upload CSV multipart (`file` + `mode` `update`/`replace`) |
| GET | `/datasets` | `:8081` | Daftar dataset dan 5 ETL job terakhir per dataset |
| GET | `/datasets/{id}` | `:8081` | Detail dataset dan 20 riwayat ETL |
| GET | `/etl/jobs` | `:8081` | Riwayat ETL job (`?limit`, default 20) beserta status training |
| GET | `/training/jobs` | `:8081` | Status antrean training worker |
| GET | `/developer/overview` | `:8081` | Agregat status backend, database, dataset/model aktif, dan kesiapan ETL |

Contoh request dan response `POST /api/v1/predictions`:

```json
// Request
{"brand": "Honda", "brand_type": "City 1.5 E Sedan", "machine_type": "Automatic",
 "location": "DKI Jakarta", "year": 2021, "km_1": 45000, "km_2": 45000}

// Response
{"prediction_id": "uuid", "model_version": "xgb-v1", "predicted_price": 258148416,
 "currency": "IDR",
 "explanation": {"base_value": 313370208,
   "features": [{"feature": "year", "value": 2021, "shap_value": 25150464}]}}
```

Validasi input: Pydantic memeriksa `1930 <= year <= 2026` dan `0 <= km <= 1.000.000` (dapat diubah via `MIN_YEAR`, `MAX_YEAR`, `MAX_KM`) serta minimal satu dari `km_1`/`km_2`. Sebelum mengirim prediksi, form memeriksa pasangan `brand` dan `brand_type` melalui `/brand-types/compatibility` (pencocokan nama tipe penuh atau awalan pada batas kata setelah normalisasi, prefiks merek dihapus saat blur). Pasangan yang diketahui tidak cocok ditolak di UI; tipe asing tetap diteruskan ke model.

### Developer Portal

Entry `developer.html` pada `http://localhost:8081` (shell gelap + badge `DEV`, meta `noindex, nofollow`):

| Modul | Rute | Fungsi |
|---|---|---|
| System Overview | `#/developer` | Status backend, database, dataset/model aktif, kesiapan ETL |
| Dataset Management | `#/developer/datasets` | Upload CSV (`Update`/`Replace`), daftar dataset, status training |
| ETL Management | `#/developer/etl` | Riwayat job ETL (file, mode, status, total/valid/ditolak) |
| Model Management | `#/developer/models` | Versi model, status training, metrik per split, rollback ke baseline |
| Prediction Playground | `#/developer/playground` | Uji prediksi dan SHAP memakai komponen yang sama dengan User Portal |
| API Explorer | `#/developer/api` | Katalog endpoint dan tautan ke Swagger UI (`/docs`) |

### User Portal (ReactJS)

Entry `index.html` dengan tiga halaman: `Beranda` (ringkasan dan metrik model aktif), `Data` (dashboard statistik listing tanpa library grafik eksternal), dan `Hitung estimasi` (formulir, kartu hasil estimasi, waterfall dan bar chart SHAP). Styling memakai Tailwind CSS dengan dua shell adaptif via `useWindowSize` (batas `768px`), tanpa emoji (ikon SVG inline), label hasil sebagai estimasi model, kontras WCAG AA terang/gelap, dan dukungan navigasi keyboard. API base dikonfigurasi lewat `VITE_API_URL` (default `/api/v1`).

### Database (PostgreSQL)

Delapan tabel: `datasets`, `etl_jobs`, `listings`, `model_versions`, `model_metrics`, `predictions` (`input_payload` + `shap_payload` JSONB), `training_jobs`, dan `model_activations`.

Startup backend membuat tabel dan men-seed metadata secara otomatis. Tabel `listings` ikut di-seed bila kosong menggunakan `SEED_CSV_PATH` (`./data/processed`) dengan fallback ke `SEED_FALLBACK_CSV_PATH` (`/app/dataset.csv`); nonaktifkan dengan `SEED_ON_STARTUP=false`. Seed manual: `python ml/scripts/seed_db.py` (dengan `DATABASE_URL` terkonfigurasi). Inspeksi CLI: `docker compose exec postgres psql -U app -d carprice`.

### Struktur Repo

```text
frontend/                  # ReactJS dua entry: index.html (user) + developer.html
  src/
    layouts/               # DeveloperShell
    developer/             # devNav.js, main.jsx
    components/            # DesktopView, MobileView, VehicleForm, PredictionCard, ShapWaterfall, ShapBarChart, LoadingState
    pages/                 # Home, Prediction, DataDashboard, developer/ (6 modul)
    services/hooks/utils/  # api.js, usePrediction.js, useWindowSize.js, formatCurrency.js
  nginx.conf               # server :80 (user) dan :8081 (developer) + blokir silang
backend/
  app/                     # api/, core/, db/, ml/, repositories/, schemas/, services/, main.py, training_worker.py
  tests/                   # Unit test Pytest (SQLite)
testing/                   # Suite pengujian flat (tanpa subdirektori)
  run_all.py               # Orchestrator Suite 0-5 + helper laporan JSON
  1_data_validation.py     # Suite 1: Data Validation & ETL Rules
  2_unit_testing.py        # Suite 2: Unit Testing & Static Analysis
  3_integration_testing.py # Suite 3: Integration Testing & Security Boundary
  4_functional_testing.py  # Suite 4: Functional Testing & Playwright E2E
  5_model_xai_validation.py # Suite 5: Model & XAI Validation
  test_prepare_deployment.py # Unit test prepare_deployment.py
ml/                        # Pipeline ML offline (scripts/, notebooks/, experiments/)
data/                      # raw/, processed/ (gitignored), snapshots/
artifacts/models/          # Artifact model terversi (xgb-v1)
infra/nginx/               # Reverse proxy dua port
docs/                      # figures/bab4/ (diagram laporan), views/ (tangkapan layar)
prepare_deployment.py      # Preflight deployment (env, data, artifact, docker)
docker-compose.yml
.env.example
requirements-test.txt
```

## Fase 5: Integrasi dan Pengujian

Seluruh dokumentasi pengujian terpusat di bagian ini (tidak ada `README.md` di dalam `testing/`). Semua suite dijalankan berurutan melalui `testing/run_all.py` memakai `.venv` Python 3.11.

| Suite | Skrip | Cakupan utama |
|---|---|---|
| Suite 0 | `testing/run_all.py` | Self-test writer laporan JSON (`testing/reports/suite-*.json`) dan penyaringan env |
| Suite 1 | `testing/1_data_validation.py` | Validasi `dataset.csv` (22.679 baris, 0 missing, 21.553 Bekas/Used, korelasi KM ~0,999, 0 duplikat) dan aturan tolak ETL |
| Suite 2 | `testing/2_unit_testing.py` | Pytest `backend/tests` (SQLite: preprocessing, prediksi+SHAP, ETL, snapshot, worker, quality gate, rollback, kompatibilitas merek/tipe, guard RAM worker), `compileall`, `git diff --check`, dan `formatCurrency.js` |
| Suite 3 | `testing/3_integration_testing.py` | Integrasi REST API dua port, isolasi 404 pada port 80 vs 8081, upload ETL Update/Replace dan penolakan 400, serta kecocokan merek/tipe |
| Suite 4 | `testing/4_functional_testing.py` | Build Vite dua entry (`noindex`, tanpa kebocoran chunk developer), audit 0 emoji & 0 hardcode, pemetaan UC1-UC7, Playwright Chromium E2E (User Portal, Dashboard Data, Developer Portal), responsif 390px/768px, keyboard, target sentuh >=44px, dan kontras WCAG AA terang/gelap |
| Suite 5 | `testing/5_model_xai_validation.py` | Kontrak 6 file artifact `xgb-v1`, retrain reproduksibilitas seed 42 ke direktori sementara (`R2 >= 0,93`, `MAPE <= 9%`), dan 5 skenario native Tree SHAP (additivitas residu <= Rp1.000, latensi < `INFERENCE_TIMEOUT_S`) |

### Cara Menjalankan

Prasyarat: Docker Compose, Node.js, `uv`, dan Python 3.11.

```powershell
uv python install 3.11
uv venv --python 3.11 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements-test.txt
.venv\Scripts\python.exe -m playwright install chromium

# Opsional: reset stack bersih (menghapus volume PostgreSQL lokal)
docker compose down --volumes --remove-orphans
docker compose up -d --build --wait

$env:E2E_BASE_URL = "http://localhost"
$env:E2E_DEV_BASE_URL = "http://localhost:8081"       # opsional, default dari DEVELOPER_PORT
$env:TEST_REPORT_DIR = "testing/reports"               # opsional
.venv\Scripts\python.exe testing\run_all.py
```

Catatan: Suite 3 mengunggah data ETL valid dan memicu retraining. Arahkan `INTEGRATION_USER_URL` dan `INTEGRATION_DEV_URL` ke stack uji disposable bila database lokal tidak boleh berubah. Runner mencatat status `BLOCKED` bila dijalankan di luar `.venv`.

### Hasil Verifikasi Terbaru

Verifikasi gabungan penuh (8 Des 2026) pada Windows 10, `.venv` Python 3.11.15, Docker Compose aktif, Node/Vite, dan Chromium Playwright (`.venv\Scripts\python.exe testing\run_all.py`):

| Suite | Status | Ringkasan hasil |
|---|:---:|---|
| 0 Report Helper | PASS | 1/1 pemeriksaan |
| 1 Data Validation | PASS | 3/3; 22.679 baris, 0 missing, 21.553 Bekas/Used, 0 duplikat, 8 aturan ETL |
| 2 Unit Testing | PASS | 3/3; 32 tes backend lulus, `compileall`, `git diff --check`, `formatCurrency.js` |
| 3 Integration Testing | PASS | 3/3; endpoint, upload ETL, dan isolasi port 80/8081 |
| 4 Functional Testing | PASS | 10/10; build dua entry, User/Developer Portal E2E, responsif, keyboard, WCAG AA |
| 5 Model & XAI | PASS | 3/3; 6 artifact, retrain `R2 = 0,9364`, `MAPE = 8,19%`, 5 skenario SHAP |
| **Total** | **PASS** | **6/6 suite, 23/23 pemeriksaan, 0 gagal, 0 blocked (67,52 detik)** |

Verifikasi lanjutan:
- Rollback baseline (8 Des 2026): `cd backend && python -m pytest tests -q` PASS (33 passed, 11,46 detik), `compileall` dan `git diff --check` PASS. Mencakup aktivasi `xgb-v1` lintas hash dataset, pembatalan job training, penghapusan artifact lain, dan penolakan `409` untuk baseline tidak valid.
- Optimasi memori Docker (15 Des 2026): `cd backend && python -m pytest tests -q` PASS (34 passed), mencakup guard import ringan dan `NullPool` pada `training_worker`. Pengukuran live `docker stats` tercatat di [Fase 6](#footprint-memori-container).
- Evaluasi baseline resmi (13 Okt 2026, commit `e96a380`): 6/6 PASS, verdict GO. Matriks 5 skenario XAI (`base = 313.736.320`) mencatat residu maksimum Rp116,00 (di bawah toleransi Rp1.000) dan latensi inferensi maksimum 14,52 ms.

## Fase 6: Deployment

### Konfigurasi Environment

Semua parameter dikonfigurasi melalui `.env` (template di `.env.example`, tanpa hardcode di source code). Mode bawaan adalah passwordless lokal (`POSTGRES_HOST_AUTH_METHOD=trust`). Untuk server bersama atau produksi, set `POSTGRES_PASSWORD`, ubah `POSTGRES_HOST_AUTH_METHOD=scram-sha-256`, dan sesuaikan `DATABASE_URL`.

Variabel utama:
- Database: `DATABASE_URL`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST_AUTH_METHOD`, `DB_USE_NULL_POOL`
- Model & Inference: `MODEL_DIR`, `MODEL_VERSION`, `ARTIFACT_ROOT`, `INFERENCE_TIMEOUT_S`, `RANDOM_SEED`
- Validasi & ETL: `CORS_ORIGINS`, `MAX_UPLOAD_MB`, `DEVELOPER_PORT`, `MIN_YEAR`, `MAX_YEAR`, `MAX_KM`, `DATASET_PATH`, `DATASET_NAME`, `DATASET_SOURCE`, `SEED_ON_STARTUP`, `SEED_CSV_PATH`, `SEED_FALLBACK_CSV_PATH`
- Retraining Worker: `DATASET_SNAPSHOT_DIR`, `DATASET_SNAPSHOT_HOST_DIR`, `TRAINING_SCRIPT_PATH`, `MIN_MODEL_R2`, `MAX_MODEL_MAPE`, `TRAINING_TIMEOUT_S`, `TRAINING_POLL_INTERVAL_S`
- Frontend (`frontend/.env.example`): `VITE_API_URL`, `VITE_API_TIMEOUT_MS`, `VITE_USER_PORTAL_URL`

### Uji Cepat dan Operasional

```bash
curl http://localhost/api/v1/health
curl -X POST http://localhost/api/v1/predictions -H "Content-Type: application/json" -d "{\"brand\":\"Honda\",\"brand_type\":\"City 1.5 E Sedan\",\"machine_type\":\"Automatic\",\"location\":\"DKI Jakarta\",\"year\":2021,\"km_1\":45000,\"km_2\":45000}"
curl http://localhost:8081/api/v1/developer/overview
curl -X POST http://localhost:8081/api/v1/datasets/upload -F "mode=replace" -F "file=@dataset_baru.csv"
```

Pantau log dengan `docker compose logs -f backend` atau `docker compose logs -f training_worker`.

### Footprint Memori Container

Warmup `Booster.load_model` dari `model.json` (21 MB) menyisakan halaman heap di glibc. `release_freed_memory()` (`backend/app/core/memory.py`) memanggil `malloc_trim(0)` di akhir startup `lifespan`. Pengaturan tambahan di `docker-compose.yml` dan `training_worker.py` (15 Des 2026):
- `training_worker`: tidak mengimpor stack ML saat idle, memvalidasi artifact lewat subprocess singkat (`python -m app.training_worker --validate`), memakai `DB_USE_NULL_POOL=true` dan `MALLOC_ARENA_MAX=2`.
- `backend`: `MALLOC_ARENA_MAX=2` dan `OMP_NUM_THREADS=2`.
- `postgres`: `shared_buffers=32MB`, `work_mem=2MB`, `max_connections=30`.

Hasil `docker stats --no-stream` saat idle (15 Des 2026):

| Container | Sebelum | Sesudah | Perubahan |
|---|---:|---:|---:|
| `training_worker` | 157,3 MiB | 47,85 MiB | -109,45 MiB (-69,6%) |
| `backend` | 209,0 MiB | 146,9 MiB | -62,1 MiB (-29,7%) |
| `postgres` | 40,03 MiB | 15,29 MiB | -24,74 MiB (-61,8%) |
| `frontend` | 15,5 MiB | 12,89 MiB | -2,61 MiB |
| `nginx` | 13,02 MiB | 13,02 MiB | 0 MiB |
| **Total** | **434,85 MiB** | **235,95 MiB** | **-198,9 MiB (-45,7%)** |

Peak startup `backend` tetap memerlukan `mem_limit` minimal 512 MB. `malloc_trim(0)` bersifat no-op pada libc non-glibc.

### Troubleshooting

- `backend` restart terus: cek `docker compose logs backend` dan pastikan folder `artifacts/models/xgboost/xgb-v1/` tersedia.
- `training_worker` gagal memproses antrean: cek `docker compose logs training_worker`, status `/api/v1/training/jobs`, hash snapshot, dan ambang quality gate.
- `postgres` menolak koneksi: tunggu healthcheck `pg_isready` dan periksa `POSTGRES_HOST_AUTH_METHOD`.
- Developer Portal tidak dapat diakses dari mesin lain: disengaja karena bind `127.0.0.1`; gunakan SSH tunnel.
- Build backend lama (>10 menit): wajar karena instalasi `xgboost` dan `shap` pada image `python:3.11-slim`.

### Pengembangan Lokal Tanpa Docker

- Backend: `pip install -r backend/requirements.txt`, lalu jalankan `uvicorn app.main:app` dari `backend/` dengan `DATABASE_URL` (SQLite/PostgreSQL) dan `MODEL_DIR` absolut.
- Frontend: `npm install && npm run dev` dari `frontend/` (Vite mem-proxy `/api` ke `localhost:8000` dan menyajikan kedua entry).

## Fase 7: Pemeliharaan dan Evaluasi

Evaluasi resmi 13 Okt 2026 (commit `e96a380`) memberikan verdict GO (6/6 kategori PASS), diikuti verifikasi penuh 8 Des 2026 (23/23 pemeriksaan PASS) dan optimasi memori 15 Des 2026 (34 unit test PASS, total idle RAM turun 45,7%).

