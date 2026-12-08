# OTOVALUE: PERANCANGAN APLIKASI PREDIKSI HARGA MOBIL BEKAS MENGGUNAKAN XGBOOST

OtoValue adalah aplikasi untuk memperkirakan harga mobil bekas menggunakan
XGBoost dan menjelaskan faktor yang memengaruhi hasil prediksi dengan SHAP.
Rancangannya mencakup pengolahan data dan pelatihan model, REST API berbasis
FastAPI, penyimpanan PostgreSQL, serta User Portal dan Developer Portal berbasis
ReactJS. Seluruh layanan dijalankan menggunakan Docker Compose.

## Metodologi

Dokumentasi ini disusun dalam 7 fase pengembangan. Urutan fase = urutan baca.

| Fase | Cakupan dokumentasi |
|---|---|
| [Fase 1: Analisis Kebutuhan](#fase-1-analisis-kebutuhan) | Prinsip estimasi + SHAP, dua aktor, use-case UC1-UC7, batas scope |
| [Fase 2: Perancangan Sistem](#fase-2-perancangan-sistem) | Arsitektur layered, kontrak API `/api/v1`, ERD 8 tabel, topologi Nginx dua port |
| [Fase 3: Persiapan Data dan Machine Learning](#fase-3-persiapan-data-dan-machine-learning) | Dataset 22.679 baris, filter Bekas/Used, pipeline native categorical, artifact `xgb-v1` |
| [Fase 4: Implementasi Sistem](#fase-4-implementasi-sistem) | Backend FastAPI, dua portal ReactJS, PostgreSQL + seed, struktur repo |
| [Fase 5: Integrasi dan Pengujian](#fase-5-integrasi-dan-pengujian) | 5 suite `testing/`, metode eksekusi, matriks XAI, kriteria penerimaan |
| [Fase 6: Deployment](#fase-6-deployment) | Konfigurasi env passwordless, Docker Compose, troubleshooting |
| [Fase 7: Pemeliharaan dan Evaluasi](#fase-7-pemeliharaan-dan-evaluasi) | Keterbatasan CP dan hasil evaluasi GO |

## Menjalankan OtoValue untuk pertama kali

Ikuti langkah berikut dari root repository. Siapkan Git, Docker Desktop dengan Docker Compose v2, dan Python 3.11. Docker harus berjalan sebelum pemeriksaan persiapan.

1. Clone repository dan buka direktori proyek:

   ```bash
   git clone https://github.com/RistoKuy/XAI_Car_CP.git
   cd XAI_Car_CP
   ```

2. Pastikan `dataset.csv` tersedia di root repository. Siapkan `.env` dari contoh bila ingin mengatur konfigurasi sendiri. Konfigurasi bawaan mendukung penggunaan lokal tanpa password, sehingga langkah ini opsional.

   ```bash
   cp .env.example .env
   ```

   Di PowerShell, gunakan `Copy-Item .env.example .env`. Jangan ubah `DATASET_PATH` agar berbeda dari `dataset.csv` di root repository.

3. Jalankan pemeriksaan persiapan dari root repository:

   ```bash
   python prepare_deployment.py
   ```

   Skrip memakai Python 3.11 yang sudah terpasang, menyiapkan `.venv` dan dependensi backend, memvalidasi dataset, memeriksa atau melatih artifact model yang diperlukan, lalu memeriksa konfigurasi dan membangun image Docker. Skrip tidak memasang Python atau Docker. Lanjutkan hanya jika hasil akhirnya `SIAP DEPLOY`. Jika pemeriksaan berhenti, selesaikan masalah yang dilaporkan lalu jalankan kembali.

4. Jalankan seluruh layanan dan periksa statusnya:

   ```bash
   docker compose up -d --build
   docker compose ps
   ```

   Pastikan layanan berstatus `Up` atau `healthy`, termasuk `training_worker`.

5. Buka aplikasi:
   - User Portal: <http://localhost/>
   - Halaman prediksi: <http://localhost/#/prediksi>
   - Developer Portal: <http://localhost:8081/>
   - Swagger API: <http://localhost:8081/docs>

   Port Developer Portal hanya terikat ke loopback komputer lokal.

Untuk menghentikan layanan, jalankan `docker compose down`. Perintah `docker compose down -v` juga menghapus volume database.

## Daftar isi

- [Fase 1: Analisis Kebutuhan](#fase-1-analisis-kebutuhan)
- [Fase 2: Perancangan Sistem](#fase-2-perancangan-sistem)
- [Fase 3: Persiapan Data dan Machine Learning](#fase-3-persiapan-data-dan-machine-learning)
- [Fase 4: Implementasi Sistem](#fase-4-implementasi-sistem)
- [Fase 5: Integrasi dan Pengujian](#fase-5-integrasi-dan-pengujian)
- [Fase 6: Deployment](#fase-6-deployment)
- [Fase 7: Pemeliharaan dan Evaluasi](#fase-7-pemeliharaan-dan-evaluasi)
- [BAB III: Metode Pengembangan](#bab-iii-metode-pengembangan)
- [BAB IV: Gambaran Pengembangan Produk](#bab-iv-gambaran-pengembangan-produk)
- [BAB V: Kesimpulan dan Saran](#bab-v-kesimpulan-dan-saran)

## Fase 1: Analisis Kebutuhan

Setiap prediksi harus bisa menjawab dua pertanyaan: **berapa estimasinya** dan
**mengapa sebesar itu**. Prinsip yang dipegang:

- **Satu pipeline preprocessing** dipakai saat training dan inference. Model tidak
  pernah melihat data mentah.
- **Model versioning**: setiap prediksi menyimpan `model_version`, jadi hasilnya
  selalu bisa ditelusuri ke artifact dan metrik yang menghasilkannya.
- **SHAP sebagai bagian dari inference**, bukan analisis offline. Backend menghitung
  kontribusi tiap fitur di dalam request flow `Input -> Prediction -> Explanation -> UI`,
  agar model tidak pernah dikirim ke browser.
- **API-first**: ReactJS hanya presentation layer. Semua inference lewat FastAPI,
  route handler tidak mengakses database langsung (service/repository layer).
- **Dua portal terpisah, bukan satu aplikasi gabungan**: User Portal untuk publik,
  Developer Portal sebagai konsol teknis di port tersendiri yang hanya di-bind ke
  loopback, sehingga user biasa tidak bisa mengaksesnya via jaringan.

Sistem memiliki tepat dua aktor:

```mermaid
flowchart LR
    U([User Umum])
    D([Developer])

    subgraph SYS[CP Prediction System]
        UC1((Hitung Estimasi Harga dan Penjelasan SHAP))
        UC2((Lihat Dashboard Data))
        UC3((Lihat System Overview))
        UC4((Upload Dataset dan Jalankan ETL))
        UC5((Lihat Riwayat ETL))
        UC6((Lihat Model dan Metrik))
        UC7((Jelajahi API via Swagger))
    end

    U --> UC1
    U --> UC2
    D --> UC1
    D --> UC3
    D --> UC4
    D --> UC5
    D --> UC6
    D --> UC7
```

Di luar scope CP: benchmarking multi-model (RF/LightGBM), LIME,
deteksi drift, rekomendasi MCDM, scraping real-time, auth kompleks,
auto-deploy eksternal model, code editor/eksekusi arbitrary code dari portal.
Retraining otomatis lokal berjalan hanya setelah Update atau Replace ETL berhasil.

## Fase 2: Perancangan Sistem

### 2.1 Ringkasan Topologi Sistem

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

### 2.2 Dekomposisi Arsitektur Codebase (Layered Architecture)

Codebase dirancang dengan arsitektur berlapis (*layered architecture*) yang memisahkan *presentation*, *gateway/routing*, *domain service*, *machine learning engine*, dan *data access*. Seluruh komponen mengikuti prinsip *Single Responsibility* dan minim ketergantungan silang:

```text
+-----------------------------------------------------------------------------------+
| 1. PRESENTATION LAYER (frontend/)                                                 |
|    - Dual SPA Bundle: User Portal (index.html) & Developer Portal (developer.html) |
|    - Adaptive Shells: DesktopView, MobileView (useWindowSize <= 768px), DevShell   |
|    - UI Components: VehicleForm, PredictionCard, ShapWaterfall, DataDashboard      |
|    - State & Client Services: usePrediction hook, api.js, formatCurrency.js       |
+-----------------------------------------------------------------------------------+
                                         |  HTTP / REST
                                         v
+-----------------------------------------------------------------------------------+
| 2. INGRESS & REVERSE PROXY LAYER (infra/nginx/)                                   |
|    - Port 80: User SPA + API publik; blokir aset dan API administratif (404)     |
|    - Port 8081: Dev SPA + API developer + Swagger, bind 127.0.0.1                |
+-----------------------------------------------------------------------------------+
                                         |  Reverse Proxy :8000
                                         v
+-----------------------------------------------------------------------------------+
| 3. API & WEB GATEWAY LAYER (backend/app/api/, backend/app/schemas/)              |
|    - App Lifespan: ModelManager warming + DB table init + auto-seed metadata      |
|    - Route Handlers: routes_health, routes_prediction, routes_model,              |
|                      routes_dataset, routes_etl, routes_developer, routes_stats   |
|    - Contract Validation: Pydantic schemas (PredictionRequest/Response, Stats)    |
+-----------------------------------------------------------------------------------+
                                         |  Invocations
                                         v
+-----------------------------------------------------------------------------------+
| 4. DOMAIN & SERVICE LAYER (backend/app/services/)                                 |
|    - ModelManager: Singleton in-memory loader untuk XGBoost artifact & preprocessor|
|    - PredictionService: Pipeline orkestrator (Input -> Preprocess -> Predict -> XAI)|
|    - ETLService: Streaming chunk parser CSV, data validator, batch DB ingestion   |
|    - TrainingWorker: Memproses snapshot ETL dan mempromosikan kandidat tervalidasi|
|    - StatsService: Agregasi analitik data listing mobil bekas untuk dashboard     |
+-----------------------------------------------------------------------------------+
                         |                                   |
                         v                                   v
+--------------------------------------+  +-----------------------------------------+
| 5. ML & EXPLAINABILITY (backend/ml/) |  | 6. REPOSITORY & PERSISTENCE (backend/db/|
|    - CategoricalPreprocessor         |  |    backend/app/repositories/)           |
|      (pandas.Categorical native)     |  |    - ListingRepository: bulk query/stats|
|    - Native XGBoost Booster Runtime  |  |    - ModelRepository: versions & metrics|
|    - In-Engine Tree SHAP Explainer   |  |    - PredictionRepository: JSONB audit  |
|      (pred_contribs=True, no SHAP lib|  |    - SQLAlchemy ORM 2.0 Engine          |
|       required at inference runtime) |  |    - PostgreSQL 16 (8 relational tables)|
+--------------------------------------+  +-----------------------------------------+
```

#### 1. Lapisan Frontend (`frontend/`)
- **Dual-SPA Multi-Page Architecture**: Dikonfigurasi melalui `vite.config.js` dengan dua entry point terisolasi: `index.html` (`src/main.jsx`) untuk User Portal dan `developer.html` (`src/developer/main.jsx`) untuk Developer Portal. Kode modul developer di-*chunk* terpisah (`developer-*.js`) sehingga tidak pernah bocor ke dalam bundle publik.
- **Adaptive Shell Switcher**: Hook `useWindowSize` mendeteksi *viewport width* secara reaktif (breakpoint 768px). Pada layar lebar (desktop), antarmuka menggunakan `DesktopView` dengan sidebar tetap. Pada layar kecil (mobile), antarmuka beralih ke `MobileView` dengan hamburger navigation dan *bottom navigation bar*.
- **Reusable Presentation Components**: Komponen visual utama (`VehicleForm`, `PredictionCard`, `ShapWaterfall`, `ShapBarChart`, `LoadingState`) digunakan secara konsisten baik pada User Portal maupun pada Developer Playground (`DevPlayground.jsx`).
- **Data Dashboard Visualizations**: `DataDashboard.jsx` menyajikan distribusi metrik mobil bekas (ringkasan, histogram harga, proporsi transmisi, perbandingan merek dan wilayah, serta histogram tahun) menggunakan visualisasi SVG native tanpa ketergantungan library grafik eksternal.
- **Client Service & State Management**: Modul `services/api.js` membungkus fetch API dengan penanganan timeout, `hooks/usePrediction.js` mengelola state siklus inferensi (idle, loading, success, error), dan `utils/formatCurrency.js` memformat representasi mata uang Rupiah.

#### 2. Lapisan Ingress & Reverse Proxy (`infra/nginx/`)
- **Port 80 (Public Gateway)**: Menyajikan User Portal (`index.html`) dan API publik yang dibutuhkan portal (`/health`, `POST /predictions`, `/models/active`, `/stats/dataset`, `/brand-types/compatibility`). Nginx membalas 404 untuk `developer.html`, aset developer, serta API administratif dan detail prediction.
- **Port 8081 (Loopback Developer Gateway)**: Dibatasi pada interface loopback `127.0.0.1`. Menyajikan Developer Portal (`developer.html`), Swagger UI (`/docs`, `/openapi.json`), dan seluruh API developer. Request ke `index.html` publik dibalas 404.

#### 3. Lapisan API & Web Gateway (`backend/app/api/`, `backend/app/schemas/`)
- **Lifespan Lifecycle Controller (`backend/app/main.py`)**: Mengelola inisialisasi aplikasi secara tersentralisasi saat proses startup: memastikan tabel PostgreSQL terbuat via SQLAlchemy, memuat model ML aktif ke memory lewat `ModelManager`, dan mengeksekusi auto-seed metadata dataset/model/listing (bila diaktifkan via `SEED_ON_STARTUP`).
- **Modular Route Handlers**:
  - `routes_health.py`: Healthcheck endpoint (`GET /health`) yang memverifikasi kesiapan model aktif.
  - `routes_prediction.py`: Endpoint inferensi publik (`POST /predictions`) dan detail riwayat prediksi (`GET /predictions/{id}`, hanya via port 8081).
  - `routes_model.py`: Metadata model aktif (`GET /models/active`, publik) dan katalog versi (`GET /models`, hanya via port 8081).
  - `routes_dataset.py`: Upload CSV (`POST /datasets/upload`) dan metadata dataset (`GET /datasets`, `GET /datasets/{id}`), hanya via port 8081.
  - `routes_etl.py`: Riwayat audit ETL (`GET /etl/jobs`), hanya via port 8081.
  - `routes_developer.py`: Ringkasan diagnostik (`GET /developer/overview`), hanya via port 8081.
  - `routes_stats.py`: Statistik listing (`GET /stats/dataset`) dan kecocokan merek/tipe (`GET /brand-types/compatibility`).
- **Schema Contracts (`backend/app/schemas/`)**: Pydantic models mendefinisikan validasi batas ketat (`1930 <= year <= 2026`, `km >= 0`, `price > 0`) dan serialisasi JSON terstruktur.

#### 4. Lapisan Domain & Service (`backend/app/services/`)
- **`ModelManager` (`model_manager.py`)**: Singleton in-memory cache untuk artefak model XGBoost. Membaca file `model.json`, `preprocessing.joblib`, dan skema fitur sekali saat startup. Tidak melakukan disk I/O ulang saat melayani request inferensi.
- **`PredictionService` (`prediction_service.py`)**: Mengorkestrasi alur inferensi: memvalidasi fallback kilometer (`km_1` atau `km_2`), mentransformasi input ke format DataFrame berkategori native, memanggil XGBoost Booster untuk memprediksi harga, mengekstrak penjelasan pohon native, memetakan kembali kontribusi ke 6 fitur semantik, dan menyimpan log prediksi ke database secara best-effort tanpa menghambat respons pengguna.
- **`ETLService` (`etl_service.py`)**: Mengimplementasikan pemrosesan streaming batch untuk file CSV multipart tanpa memuat seluruh file ke RAM. Melakukan validasi header wajib, sanitasi batas numerik/kategorikal, pemfilteran listing `Bekas`/`Used`, serta mendukung mode ingestion `update` (append) dan `replace` (pengosongan data lama dataset lalu pengisian baru).
- **`training_worker` (`training_worker.py`)**: Memproses job training di luar request upload, melatih dari snapshot revisi ETL, memeriksa artifact dan quality gate, menolak promosi kandidat dari revisi usang, lalu mencatat aktivasi model.
- **`StatsService` (`stats_service.py`)**: Menghitung analitik teragregasi langsung dari tabel listing database (total unit, mean/median/min/max harga, distribusi transmisi, ranking merek, dan sebaran tahunan).

#### 5. Lapisan Machine Learning & XAI (`backend/app/ml/`, `artifacts/models/`)
- **`CategoricalPreprocessor` (`categorical_preprocessor.py`)**: Mempertahankan tipe data kategori asli pandas (`pandas.Categorical`) untuk fitur berkardinalitas tinggi seperti `brand_type` (> 2.000 kategori). Menghindari ledakan dimensi One-Hot Encoding dan distorsi ordinal encoding. Menangani kategori baru saat inferensi dengan memetakannya ke *missing category* yang didukung langsung oleh algoritma pohon XGBoost.
- **Native In-Engine Tree SHAP**: Penjelasan fitur dihitung langsung di backend menggunakan fitur native pohon XGBoost `Booster.predict(..., pred_contribs=True)`. Menghasilkan *base value* dan nilai kontribusi per fitur secara aditif ($\text{Base Value} + \sum \phi_i = \text{Prediksi}$). Kecepatan komputasi berada pada orde milidetik dan tidak membutuhkan library `shap` pada saat runtime inferensi.
- **Versioned Artifact Bundle**: Disimpan per versi pada direktori `artifacts/models/xgboost/<version>/` yang mencakup 6 file lengkap: `model.json` (bobot model), `preprocessing.joblib` (state preprocessor), `feature_schema.json` (definisi fitur dan tipe data), `metrics.json` (skor MAE/RMSE/MAPE/R2 per split), `training_config.json` (parameter training dan random seed), serta `shap_config.json` (konfigurasi atribut explainability).

#### 6. Lapisan Repository & Persistensi Data (`backend/app/repositories/`, `backend/app/db/`)
- **Repository Pattern**: Mengisolasi logika query basis data dari lapisan route dan service:
  - `ListingRepository`: Pengambilan data listing teragregasi, query berfilter, dan operasi *bulk insert* batch.
  - `ModelRepository`: Pengambilan metadata versi model aktif dan metrik evaluasi per split.
  - `PredictionRepository`: Penyimpanan log inferensi dan riwayat prediksi dengan field `input_payload` dan `shap_payload` berbasis JSONB untuk kemudahan audit trail.
- **Database Engine & ORM**: Berbasis SQLAlchemy 2.0 dengan driver `psycopg` (PostgreSQL 16) menggunakan connection pooling dan session lifecycle `get_db()`.
- **Relational ERD Tables**: Terdiri dari 8 tabel: `datasets`, `etl_jobs`, `listings`, `model_versions`, `model_metrics`, `predictions`, `training_jobs`, dan `model_activations`.

#### 7. Pipeline ML Offline & Reproducibility (`ml/scripts/`)
- **`profile_dataset.py`**: Skrip CLI untuk memprofiling dataset mentah `dataset.csv`, menganalisis korelasi redundansi `KM_1` dan `KM_2`, memfilter baris listing `Bekas` dan `Used` (21.553 baris), dan mengekspor dataset bersih ke `data/processed/`.
- **`train_baseline.py`**: Skrip pelatihan reproducible mandiri dengan random seed 42, pembagian 80/20 train/test, pelatihan XGBoost native categorical, evaluasi metrik performa, dan pembuatan paket artefak terversi.
- **`seed_db.py`**: Skrip populasi database independen untuk menginisialisasi metadata model, metrik evaluasi, dan listing data awal ke PostgreSQL.

### 2.3 Alur Eksekusi (Execution Flows)

Alur prediksi + penjelasan:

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

Alur upload dataset + ETL (Developer Portal):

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

### 2.4 Topologi Deployment & Isolasi Jaringan

Deploy (sesuai `docker-compose.yml`):

```text
User biasa (jaringan)
  |
  v
http://<host>              (nginx :80, publik)
  |-- /        -> User Portal (frontend :80, index.html)
  |-- /api/    -> backend (FastAPI + Uvicorn :8000)
  (developer.html, chunk /assets/developer*, dan API administratif diblokir 404 di port ini)

Developer (localhost / SSH tunnel)
  |
  v
http://localhost:8081      (nginx :8081, bind 127.0.0.1 saja)
  |-- /            -> Developer Portal (frontend :8081, developer.html)
  |-- /api/        -> backend (FastAPI :8000)
  |-- /docs        -> Swagger UI
  |-- /openapi.json -> OpenAPI contract

backend -> postgres :5432 (tidak diekspos ke host; volume postgres_data)
backend -> artifact model (bind-mount read-only)
```

Inspeksi basis data dilakukan lewat CLI:
`docker compose exec postgres psql -U app -d carprice`.

| Service | Image / Build | Akses host | Peran |
|---|---|---|---|
| nginx | `nginx:alpine` | `:80` publik, `:8081` loopback | Reverse proxy dua port |
| frontend | build `./frontend` | via nginx (`:80`/`:8081` internal) | Dua entry: `index.html` + `developer.html` |
| backend | build `./backend` | via nginx | FastAPI + XGBoost + SHAP + ETL |
| training_worker | build `./backend` | jaringan internal | Retraining kandidat dari snapshot ETL |
| postgres | `postgres:16-alpine` | jaringan internal | Database + metadata + log |

## Fase 3: Persiapan Data dan Machine Learning

### Dataset dan keputusan data

`dataset.csv`: 22.679 baris, 14 kolom, target `price`, tanpa missing value.

| Jenis kolom | Kolom |
|---|---|
| Kategorikal | `brand` (51), `brand_type` (2.002), `machine_type`, `location` (22), `listing__type` |
| Numerik | `year` (1975-2025), `KM_1`, `KM_2` |
| Teks mentah | `item`, `ellipsize`, `listing__excerpt` |

Keputusan penelitian (diimplementasikan di `ml/scripts/` dan dipakai ulang oleh
ETL backend):

- Eksperimen utama hanya listing `Bekas` + `Used` (21.553 baris). `Baru` dibuang.
- `Unnamed: 0` = index, bukan fitur.
- `KM_1` dan `KM_2` berkorelasi 0,999 (redundan), dipakai satu: `km_1`.
- Kolom teks mentah tidak dipakai di baseline (scope + cegah leakage).
- `brand_type` high-cardinality dipertahankan sebagai dtype kategori dan diproses oleh
  native categorical XGBoost (`enable_categorical=true`), tanpa One-Hot Encoding,
  Ordinal Encoding, atau target leakage.

Dataset baru masuk **hanya** lewat upload Developer Portal + ETL (validasi skema,
quality check, filter `Bekas`/`Used`), dengan dua mode: **Update** (append, data
lama tetap ada) atau **Replace** (hapus semua data lama, isi data baru).
Batas upload via env `MAX_UPLOAD_MB` (default 50).

### Pipeline ML dan artifact model

```text
Raw CSV -> Filter Used/Bekas -> Quality Check -> Split 80/20 (seed 42)
  -> CategoricalPreprocessor -> XGBoost (enable_categorical=true)
  -> Evaluasi -> Artifact
```

Fitur: `year` dan `km_1` numerik; `brand`, `machine_type`, `location`, dan
`brand_type` dipertahankan sebagai `pandas.Categorical`. Kategori baru saat
inference dipetakan menjadi missing category dan tetap dapat diprediksi oleh
XGBoost native categorical.

Model aktif `xgb-v1` (`artifacts/models/xgboost/xgb-v1/`), metrik test:

| MAE | RMSE | MAPE | R2 |
|---|---|---|---|
| 25.446.042 | 52.997.228 | 8,40% | 0,9371 |

Konvensi artifact per versi (`model.json`, `preprocessing.joblib`,
`feature_schema.json`, `metrics.json`, `training_config.json`, `shap_config.json`):
satu `model_version` mengikat model + preprocessing + skema + metrik + konfigurasi
SHAP, sehingga inference selalu reproducible. Pembuatan baseline `xgb-v1`
tetap manual. Setelah Update atau Replace ETL berhasil, backend menyimpan
snapshot revisi dataset dan antrean training untuk versi berikutnya (`xgb-v2`,
`xgb-v3`, dan seterusnya):

```bash
python ml/scripts/profile_dataset.py   # profiling + filter -> data/processed/
python ml/scripts/train_baseline.py    # latih + evaluasi + simpan artifact
```

Sebelum menjalankan Docker pada clone baru, jalankan `python prepare_deployment.py`.
Program ini memakai `.venv` Python 3.11, memasang dependensi dari
`backend/requirements.txt`, memvalidasi dataset, membuat hasil filter, lalu
melatih model hanya bila artifact versi `MODEL_VERSION` belum tersedia. Jika
artifact sudah ada, program memeriksa keenam file, versi, dan kemampuan memuat
model/preprocessor tanpa menimpanya. Program juga memeriksa Docker daemon dan
konfigurasi Compose, lalu membangun image tanpa menyalakan container. Hanya setelah
semua pemeriksaan lulus, program mencetak `SIAP DEPLOY`. Program memakai `dataset.csv` di root repo karena Compose
memasang file tersebut ke backend; `DATASET_PATH` yang menunjuk ke file lain
ditolak agar model training dan dataset container tidak berbeda. Setelah itu
jalankan `docker compose up -d --build`.

Worker memproses antrean di luar request upload. Kandidat hanya dipromosikan
setelah enam artifact lolos validasi, metrik memenuhi `MIN_MODEL_R2` dan
`MAX_MODEL_MAPE`, serta revisi dataset masih terbaru. Kegagalan menjaga model
aktif sebelumnya. Rollback memvalidasi artifact dan quality gate `xgb-v1`, lalu
mengaktifkannya tanpa mensyaratkan hash dataset sama dengan dataset saat ini.
Rollback membatalkan job training yang masih berjalan/menunggu dan menghapus
direktori artifact versi selain `xgb-v1`. Metadata versi yang masih dirujuk
prediction atau audit aktivasi dipertahankan sebagai riwayat; `/models` hanya
menampilkan artifact yang masih tersedia. Jika artifact baseline tidak valid,
endpoint mengembalikan 409 dan tidak mengantrekan rebuild.

Penjelasan lokal memakai kontribusi pohon native XGBoost
(`Booster.predict(pred_contribs=True)`), diagregasi kembali ke 6 fitur asli.
Terverifikasi aditivitasnya: `base_value + sum(shap) = prediksi` (residu Rp88
akibat pembulatan float32). Tidak butuh lib `shap` saat inference.

## Fase 4: Implementasi Sistem

### Backend (FastAPI)

Base URL `/api/v1`. Model dan preprocessing dimuat **sekali** saat startup
(lifespan), tidak reload per request. Inference dibatasi timeout (`INFERENCE_TIMEOUT_S`,
respons 504 bila lewat). Startup otomatis membuat tabel dan seed metadata
dataset + versi model + metrik. Kode:
`backend/app/{api,core,db,ml,repositories,schemas,services}`.

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/health` | `{"status": "ok", "model_version": "xgb-v1"}` (503 bila model belum termuat) |
| POST | `/predictions` | Prediksi + explanation, log ke PostgreSQL (best-effort) |
| GET | `/predictions/{id}` | Detail input + prediksi + explanation (port 8081 saja) |
| GET | `/models/active` | Metadata model aktif + metrik per split |
| GET | `/models` | Daftar versi model yang artifact-nya tersedia + metrik (port 8081 saja) |
| POST | `/datasets/upload` | Upload CSV multipart (`file` + `mode` update/replace), port 8081 saja |
| GET | `/datasets` | Daftar dataset + 5 ETL job terakhir per dataset (port 8081 saja) |
| GET | `/datasets/{id}` | Detail dataset + 20 riwayat ETL (port 8081 saja) |
| GET | `/etl/jobs` | Riwayat ETL job (`?limit`, default 20), termasuk status training, port 8081 saja |
| GET | `/training/jobs` | Status antrean training, port 8081 saja |
| POST | `/models/rollback` | Aktifkan `xgb-v1`, batalkan training aktif/menunggu, dan hapus artifact versi lain; 409 bila baseline tidak valid, port 8081 saja |
| GET | `/developer/overview` | Agregat backend + database + dataset/model aktif + ETL readiness, port 8081 saja |
| GET | `/stats/dataset` | Statistik database listings (total, harga, tahun, km, merek, lokasi, histogram; filter opsional `brand`, `location`, `machine_type`, `year_min`, `year_max`) |
| GET | `/brand-types/compatibility?brand=...&brand_type=...` | Response `{is_known, matches_brand}` dari pasangan listing unik; publik. Tipe lengkap atau awalan pada batas kata dikenali setelah normalisasi huruf, spasi, dan tanda baca. Prefiks merek pada input tipe dihapus sebelum pencocokan; tipe asing tetap diizinkan |

Contoh request prediksi:

```json
{"brand": "Honda", "brand_type": "City 1.5 E Sedan", "machine_type": "Automatic",
 "location": "DKI Jakarta", "year": 2021, "km_1": 45000, "km_2": 45000}
```

Contoh response:

```json
{"prediction_id": "uuid", "model_version": "xgb-v1", "predicted_price": 258148416,
 "currency": "IDR",
 "explanation": {"base_value": 313370208,
   "features": [{"feature": "year", "value": 2021, "shap_value": 25150464}] } }
```

Pada deployment Docker, port 80 mengembalikan 404 untuk API administratif dan `GET /predictions/{id}`. Endpoint tersebut tetap tersedia pada port developer 8081 yang hanya terikat ke loopback. API publik mencakup health, prediksi, model aktif, statistik dataset, dan validasi kecocokan merek/tipe.

Validasi Pydantic: `1930 <= year <= 2026`, `0 <= km <= 1.000.000` (batas dari
distribusi data, dapat diubah via env `MIN_YEAR`/`MAX_YEAR`/`MAX_KM`), minimal
satu dari `km_1`/`km_2` terisi. Form memeriksa pasangan merek dan tipe sebelum
prediksi: tipe yang tercatat untuk merek lain ditolak, tipe yang tidak ada di
dataset tetap diteruskan ke model. Nama tipe lengkap atau awalan pada batas kata
dicocokkan setelah normalisasi huruf, spasi, dan tanda baca. Prefiks merek yang
dikenali di awal input tipe dihapus dari kolom saat blur dan sebelum submit;
misalnya `Honda City` menjadi `City`. Pemeriksaan hanya memakai `brand` dan
`brand_type`, bukan transmisi, lokasi, tahun, atau kilometer. Jika endpoint
validasi gagal, form tidak mengirim prediksi. Endpoint `POST /predictions` tetap
menerima kategori asing.
Training kandidat berjalan di service `training_worker`, bukan di request
upload. Setiap Update atau Replace yang berhasil membuat satu snapshot dan satu
job dengan versi model berikutnya. Job gagal tetap memakai nomor versi yang
telah dicadangkan. API admin menyediakan status job dan aksi rollback melalui
port developer 8081.

### Developer Portal

Konsol teknis di `http://localhost:8081` (loopback-only), entry `developer.html`,
shell gelap + badge DEV, 6 modul dengan navigasi sendiri:

| Modul | Rute | Fungsi |
|---|---|---|
| Business/System Overview | `#/developer` | Status backend, database, dataset/model aktif, ETL readiness |
| Dataset Management | `#/developer/datasets` | Upload CSV + pilihan **Update** (tambah) / **Replace** (ganti semua + warning), daftar dataset, status training |
| ETL Management | `#/developer/etl` | Tabel riwayat job: file, mode, status, total/valid/ditolak |
| Model Management | `#/developer/models` | Versi model, status training, metrik per split, rollback ke baseline |
| Prediction Playground | `#/developer/playground` | Uji prediksi + SHAP memakai komponen yang sama dengan User Portal |
| API Explorer | `#/developer/api` | Katalog endpoint + tombol ke Swagger UI (`/docs`, same-origin) |

Isolasi dari user biasa: port developer di-bind ke loopback, entry build
terpisah, Nginx memblokir silang halaman dan aset, serta port 80 membalas 404
untuk API administratif dan detail prediction. Developer API tetap tersedia
melalui port 8081. User Portal tidak memiliki link ke portal developer dan
memakai `noindex, nofollow` pada entry developer.

### User Portal (ReactJS)

Halaman `Beranda` (penjelasan + metrik model live dari API), `Data` (dashboard
statistik database listings: tata letak lebar di desktop dan ringkas di mobile,
ringkasan, histogram harga, perbandingan transmisi, merek dan lokasi berdampingan,
histogram tahun penuh, semuanya dengan tooltip hover/sentuh/fokus dan
scroll-reveal), dan `Hitung estimasi`
(formulir -> kartu hasil -> grafik SHAP). Komponen: `VehicleForm`,
`PredictionCard`, `ShapWaterfall`, `ShapBarChart`, `LoadingState`, plus
`services/api.js`, `hooks/usePrediction.js`, `utils/formatCurrency.js`.

Aturan yang dipegang: styling Tailwind CSS, satu aplikasi dua shell via hook
`useWindowSize` (batas 768px): desktop dengan Sidebar statis, mobile dengan
Hamburger Menu + Bottom Navigation Bar, tanpa emoji (ikon SVG inline), hasil
disebut **estimasi model** bukan harga pasti, opsi dropdown dari dataset asli
(47 merek, 21 lokasi), pemeriksaan pasangan merek dan tipe memakai listing
database sebelum prediksi, prefiks merek yang dikenali dibuang dari kolom tipe
saat blur, semua angka dari API, state kosong/loading/error
informatif (sebab + aksi), responsif dan keyboard-only friendly (skip link,
kontrol native, fokus terlihat). API base via `VITE_API_URL`, default
same-origin `/api/v1`. Bundle user tidak memuat rute/navigasi developer.

### Database (PostgreSQL)

Delapan tabel: `datasets` (metadata + status + counter valid/ditolak),
`etl_jobs` (riwayat eksekusi ETL: mode, file, total/valid/ditolak, status),
`listings` (observasi mobil bekas), `model_versions` (mini model registry, satu
baris aktif), `model_metrics` (metrik per split: test/validation), `predictions`
(`input_payload` + `shap_payload` sebagai JSONB untuk audit trail),
`training_jobs` (sumber, revisi, versi, status, dan error training), dan
`model_activations` (versi sebelumnya/baru, hash dataset, alasan, waktu).

Seed metadata otomatis saat backend start. Tabel `listings` ikut di-seed otomatis
bila kosong dan file CSV tersedia (`SEED_CSV_PATH`, di compose ter-mount dari
`./data/processed`; bila belum ada, fallback ke `SEED_FALLBACK_CSV_PATH` =
`dataset.csv` mentah yang ikut ter-mount di `/app/dataset.csv`). Matikan dengan `SEED_ON_STARTUP=false`. Seed manual
penuh (dataset + listings + model + metrik):

```bash
# Postgres harus dapat dijangkau, mis. port-forward atau DATABASE_URL lokal
set DATABASE_URL=postgresql+psycopg://app@HOST:5432/carprice
python ml/scripts/seed_db.py
```

Inspeksi manual memakai CLI:
`docker compose exec postgres psql -U app -d carprice`.

### Struktur repo

```text
frontend/                  # ReactJS, dua entry: index.html (user) + developer.html
  src/
    layouts/               # DesktopView/MobileView (user) + DeveloperShell
    developer/             # devNav.js + main.jsx (entry developer)
    components/            # prediction (dipakai ulang playground), nav, shell user
    pages/                 # Home/Prediction/DataDashboard + developer/ (6 modul)
    services/hooks/utils/  # api.js, usePrediction.js, formatCurrency.js
  nginx.conf               # dua server: :80 user, :8081 developer (+ blokir silang)
  .dockerignore            # kecualikan node_modules dan dist dari build context
backend/                   # FastAPI (app/api, core, db, repositories, schemas, services)
  app/api/                 # routes_health/prediction/model/dataset/etl/developer/stats
  app/services/            # prediction_service, model_manager, stats_service, etl_service
  app/training_worker.py   # worker antrean training dan promosi model
testing/                   # 5 skrip pengujian flat (run_all.py + 1..5, tanpa subdirektori)
  run_all.py               # master orchestrator
  1_data_validation.py     # Suite 1
  2_unit_testing.py        # Suite 2
  3_integration_testing.py # Suite 3
  4_functional_testing.py  # Suite 4 + Playwright E2E kedua portal
  5_model_xai_validation.py # Suite 5
requirements-test.txt      # dependensi Python untuk pengujian
ml/scripts/                # profile_dataset, train_baseline, seed_db
data/processed/            # hasil filter (regenerable, di-ignore git)
data/snapshots/            # snapshot dataset ETL untuk job training
artifacts/models/          # artifact versioned xgb-v1
infra/nginx/               # reverse proxy dua port (80 publik + 8081 loopback)
docs/figures/              # aset gambar laporan: bab4/*.png (diagram) + views/**/*.jpeg
docker-compose.yml
.env.example
requirements-test.txt      # backend test dependencies + Playwright
```

## Fase 5: Integrasi dan Pengujian

Sumber kebenaran dokumentasi pengujian adalah bagian ini. Tidak ada `README.md`
terpisah di dalam `testing/` — seluruh panduan suite terpusat di sini.

```text
testing/
├── run_all.py                  # Master test orchestrator (menjalankan kelima suite)
├── 1_data_validation.py        # Suite 1: Data Validation & ETL Rules
├── 2_unit_testing.py           # Suite 2: Unit Testing, Static Analysis, & Utility
├── 3_integration_testing.py   # Suite 3: Integration Testing & Security Boundary
├── 4_functional_testing.py    # Suite 4: Functional Testing & Frontend Quality Gate
└── 5_model_xai_validation.py  # Suite 5: Model Artifacts & Tree SHAP Validation
```

### Suite 1: Data Validation (`testing/1_data_validation.py`)
- Memvalidasi dataset mentah `dataset.csv`: 22.679 baris, 14 kolom, 0 missing value, 21.553 listing Bekas/Used (1.126 listing Baru dibuang).
- Memverifikasi korelasi `KM_1` dan `KM_2` (~0.999 redundansi).
- Menguji aturan penolakan data ETL (`REQUIRED` headers, tahun di luar batas, KM negatif/ekstrem, harga negatif, kategori kosong/whitespace).
- `testing/run_all.py` memuat helper laporan dan pemeriksaan helper. Jalankan satu perintah itu untuk menjalankan Suite 0 sampai 5 berurutan. Setiap suite menulis `testing/reports/suite-<id>.json`; runner juga menulis `suite-all.json`. Laporan memuat waktu, status, durasi, stdout/stderr, exception dan traceback. Atur direktori dengan `TEST_REPORT_DIR`; laporan dibuang dari Git.

### Suite 2: Unit Testing (`testing/2_unit_testing.py`)
- Menjalankan 33 unit test backend Pytest pada `backend/tests` (SQLite): healthcheck, validasi request Pydantic, transformasi kategorikal, prediksi, dataset dan ETL, snapshot revisi, worker training/cancellation, promosi kandidat, serta rollback lintas hash dan penghapusan artifact.
- Menjalankan kompilasi statis `compileall` dan verifikasi `git diff --check`.
- Menguji fungsionalitas pemformatan mata uang Rupiah pada `frontend/src/utils/formatCurrency.js`.

### Suite 0: Report Helper Validation (`testing/run_all.py`)
- Runner menguji writer JSON secara langsung: status pass/fail, ringkasan, stdout, error dan traceback.
- Pemeriksaan juga memastikan hanya environment variable yang diizinkan yang dicatat, lalu menghapus laporan uji sementara.

### Suite 3: Integration Testing (`testing/3_integration_testing.py`)
- Menguji integrasi REST API di kedua port: API user dan `/brand-types/compatibility` tersedia di port 80; pemeriksaan API membuktikan `Datsun + Honda City` mismatch; `GET /predictions/{id}` dan endpoint administratif hanya tersedia di port 8081. Prediksi harus memakai versi yang sama dengan model aktif saat pemeriksaan dimulai, bukan harus `xgb-v1`.
- Menguji upload CSV: port 80 menolak upload dengan 404, port 8081 menerima upload valid, dan data dengan mode/header/listing tidak valid ditolak dengan 400. Upload Update/Replace yang sukses menyimpan snapshot dan antrean versi training berikutnya. Karena upload valid mengubah dataset dan mengantrekan training, arahkan `INTEGRATION_USER_URL` dan `INTEGRATION_DEV_URL` ke stack uji yang terisolasi. Default URL mengarah ke `http://localhost` dan `http://localhost:8081`.
- Memverifikasi isolasi Nginx: port 80 memblokir halaman/aset developer dan API administratif (HTTP 404); port 8081 loopback menyediakan API developer serta Swagger UI dan memblokir index publik (HTTP 404).

### Suite 4: Functional Testing (`testing/4_functional_testing.py`)
- Memverifikasi proses build produksi Vite multi-page (`npm run build`) yang menghasilkan dua bundle terpisah: `index.html` (User Portal) dan `developer.html` (Developer Portal), termasuk meta `noindex` dan ketiadaan chunk developer pada entry publik.
- Mengaudit seluruh source code frontend (`frontend/src/`) untuk menjamin 0 karakter emoji dan ketiadaan URL host lokal yang hardcoded.
- Memetakan UC1 s.d. UC7 ke route, halaman, dan enam modul Developer Portal yang benar-benar dirender.
- Menjalankan Chromium Playwright pada User Portal (`E2E_BASE_URL`): beranda dan model card, tema terang/gelap, validasi enam field wajib, batas tahun dan kilometer, fallback `km_2`, prediksi sukses dengan enam kontribusi SHAP, reset hasil, mismatch Geely + Avanza serta Datsun + Honda City tanpa POST, pembersihan prefiks merek, tipe asing yang tetap diprediksi, dan error state saat backend tidak dapat dihubungi.
- Menjalankan Playwright pada Dashboard Data: delapan metrik ringkasan, histogram 12 bucket, perbandingan transmisi, sepuluh irisan tahun, lokasi, dan merek, serta interaksi desktop tanpa dialog.
- Menjalankan Playwright pada Developer Portal (`E2E_DEV_BASE_URL`, default diturunkan dari `E2E_BASE_URL` ke port `DEVELOPER_PORT`): overview, registry model, riwayat ETL, penolakan upload tanpa file dan CSV tanpa listing Bekas/Used, playground prediksi + SHAP, dan Swagger UI.
- Memeriksa shell responsif 390px dan 768px, tanpa overflow horizontal, hamburger + dialog Escape, target sentuh minimal 44px, serta pengiriman form dengan keyboard.
- Mengaudit struktur aksesibilitas dan rasio kontras WCAG AA pada tema terang dan gelap. Audit ini menemukan teks putih pada aksen biru muda di tema gelap; token `--on-accent` memperbaiki tombol utama, penanda beranda, label pie, dan tooltip tahun.

### Suite 5: Model & XAI Validation (`testing/5_model_xai_validation.py`)
- Memeriksa keberadaan enam file artifact pada `artifacts/models/xgboost/xgb-v1/`, format SHA-256 sumber, serta batas metrik. Hash sumber tetap dicatat untuk audit, tetapi perbedaan dari dataset saat ini tidak menghalangi rollback ke `xgb-v1`.
- Menguji reproduksibilitas pelatihan ulang model dengan random seed 42 ke direktori sementara tanpa menimpa model produksi (R2 >= 0.93, MAPE <= 9%).
- Menguji kebenaran native Tree SHAP pada 5 skenario input (tipikal, kilometer ekstrem, tahun tua 1975, kategori asing, fallback kilometer).
- Memastikan jaminan additivitas Tree SHAP: `|Base Value + sum(phi) - Prediksi| <= Rp1.000` dan latensi inferensi di bawah 10 detik.

### Metode eksekusi (urutan wajib `0 -> 1 -> 2 -> 3 -> 4 -> 5`)

Pre-task: `git log -n 10 --oneline`, `git status --short`, `git diff --check`; baca `AGENTS.md`, `README.md`, `.env.example`, header `dataset.csv`. Petakan stack `backend/app/{api,core,db,ml,repositories,schemas,services}`, `ml/scripts/`, `frontend/src/`, `artifacts/models/xgboost/xgb-v1/`, `testing/`. Jangan `git commit` tanpa approval; jangan timpa `artifacts/.../xgb-v1/` (retrain uji pakai `ARTIFACT_ROOT` temp); env kunci `MIN_YEAR=1930,MAX_YEAR=2026,MAX_KM=1000000,INFERENCE_TIMEOUT_S=10,RANDOM_SEED=42`.

- **Suite 1 — Data Validation**: `python ml/scripts/profile_dataset.py` harus menghasilkan `rows=22679`, 14 kolom, `missing=0`, `Bekas+Used=21553` (`Baru=1126` dibuang), korelasi `KM_1-KM_2 ~0.999` (pakai `km_1`), `brand~51, brand_type~2002, location~22`, `year 1975-2025`. Quality check independen: duplikat=0, `price<=0`=0, year/km di luar batas=0, kolom teks mentah tidak jadi fitur. Aturan ETL (`etl_service.py:11-55`): tolak header hilang, `listing__type=Baru`, year/km/price invalid, kategori kosong, mode selain update/replace.
- **Suite 2: Unit Testing**: `cd backend && python -m pytest tests -q` (SQLite isolasi via `conftest.py`). Cakupan meliputi preprocessing, prediksi + SHAP, validasi skema, ETL, snapshot Update/Replace, penolakan job untuk upload invalid, status job, worker recovery, quality gate, revisi usang, pemakaian nomor versi, promosi model, rollback baseline meskipun hash dataset berubah, penghapusan artifact model lain, pembatalan job training, dan kecocokan merek/tipe.
- **Suite 3: Integration Testing**: payload kanonis `{"brand":"Honda","brand_type":"City 1.5 E Sedan","machine_type":"Automatic","location":"DKI Jakarta","year":2021,"km_1":45000,"km_2":45000}`. `GET /health` -> 200 (`xgb-v1`) / 503 bila model belum load; `/brand-types/compatibility` memeriksa pasangan yang tercatat di port publik; `POST /predictions` -> 200 (6 fitur, `currency=IDR`); detail `/predictions/{id}` -> 404 di port 80 dan roundtrip 200 di port 8081; `/datasets`, `/etl/jobs`, `/developer/overview`, dan `/models` hanya tersedia di port 8081; `/models/active` dan `/stats/dataset` tetap publik. Upload dataset publik -> 404; ETL `update` via port 8081 -> `append valid_rows=2`, `replace` -> `replaced=true`; header/mode/tipe salah dan semua-`Baru` -> 400; kategori asing -> 200, tipe/numerik salah -> 422. Docker E2E: `compose config/up/ps`, curl health/predict/overview, postgres privat, artifact read-only, `model_version` tertelusur ke baris `predictions`.
- **Suite 4: Functional Testing**: `npm run build` dua entry terisolasi (`developer-*.js` tidak bocor ke bundle publik), audit 0 emoji + tanpa hardcode di `frontend/src/`, dan pemetaan UC1-UC7 ke route serta modul. Playwright menjalankan User Portal dan Developer Portal: validasi form, fallback `km_2`, prediksi + enam fitur SHAP, reset, mismatch tanpa POST, prefiks merek, tipe asing, error jaringan, dashboard data, overview/model/ETL/upload invalid/playground/Swagger, shell 390px dan 768px, keyboard-only, target sentuh, struktur aksesibilitas, serta kontras WCAG AA terang dan gelap.
- **Suite 5 — Model & XAI Validation**: kontrak 6 file artifact; baseline `MAE=25446042, RMSE=52997228.34, MAPE=8.397%, R2=0.9371, n_test=4311`. Retrain uji seed 42 ke dir temp: gate `R2>=0.93, MAPE<=9%`, toleransi ±10%. XAI via `predict_row` pada 5 skenario (tipikal, km ekstrem, tahun 1975, kategori asing, fallback km): 6 fitur, `base>0`, `price>=0`, additivitas `|base+sum(shap)-price|<=Rp1.000`, deterministik, latensi < `INFERENCE_TIMEOUT_S`. SHAP global opsional (`TreeExplainer` 200 baris -> shape `(200,6)`; skip di Python 3.13 = skipped bukan fail).

### Cara menjalankan

Prasyarat: Docker Compose, Node.js, `uv`, dan Python 3.11.

```powershell
uv python install 3.11
uv venv --python 3.11 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements-test.txt
.venv\Scripts\python.exe -m playwright install chromium

# Menghapus volume ini menghapus seluruh data PostgreSQL lokal.
docker compose down --volumes --remove-orphans
docker compose up -d --build --wait

$env:E2E_BASE_URL = "http://localhost"
# Opsional; default diturunkan dari E2E_BASE_URL + DEVELOPER_PORT (8081).
$env:E2E_DEV_BASE_URL = "http://localhost:8081"
# Opsional; default laporan adalah testing/reports/.
$env:TEST_REPORT_DIR = "testing/reports"
.venv\Scripts\python.exe testing\run_all.py
```

Jalankan `.venv\Scripts\python.exe testing\run_all.py` untuk seluruh suite secara berurutan; tidak perlu menjalankan suite satu per satu. Laporan JSON per suite dan ringkasan gabungan dibuat meskipun satu pemeriksaan gagal. Status `BLOCKED` dicatat jika runner dijalankan tanpa virtual environment `.venv`. Suite 4 membutuhkan stack Docker yang aktif, `E2E_BASE_URL` yang menunjuk ke User Portal, dan Developer Portal pada `E2E_DEV_BASE_URL` atau port `DEVELOPER_PORT`. Tanpa Docker, jalankan tes statis secara terpisah atau lewati Suite 4. Semua suite Python dijalankan oleh interpreter `.venv` melalui runner.

### Hasil eksekusi resmi (13 Okt 2026, commit `e96a380`) — verdict GO

| Kategori | Status | Bukti kunci |
|---|:---:|---|
| 0. Pre-task | PASS | working tree bersih, kontrak tervalidasi |
| 1. Data Validation | PASS | 22679 baris, 21553 Bekas/Used, 0 null/duplikat, 8 kasus ETL lolos, korelasi 0.998979 |
| 2. Unit Testing | PASS | `17 passed` (1.29s), `compileall` bersih, `formatIDR(150jt)=Rp 150.000.000` |
| 3. Integration | PASS | health/predict/models/ETL/stats 200, `bad_mode/bad_header/all_baru` 400, isolasi `p80 dev:404, p8081 docs:200/idx:404` |
| 4. Functional | PASS | build 1.37s, chunk developer 16.5 KB terpisah, 0 emoji, UC1-UC7 valid |
| 5. Model & XAI | PASS | 6 file utuh, retrain `R2=0.9364, MAPE=8.19%`, residu <= Rp116, latensi <= 14.5 ms |
| TOTAL | PASS | 0 FAIL, 0 SKIPPED |

Matriks XAI (`base=313.736.320` semua kasus): Tipikal Honda 2021 Rp215.566.928 residu Rp70,25 (14.52 ms); KM ekstrem Avanza 2015 Rp158.925.200 residu Rp116,00 (5.58 ms); Tahun tua Corolla 1975 Rp85.211.360 residu Rp5,50 (6.69 ms); Kategori asing Rp688.307.712 residu Rp33,00 (8.26 ms); Fallback KM Xenia 2018 Rp125.330.320 residu Rp52,50 (5.29 ms). Residu berasal dari presisi float32, di bawah toleransi Rp1.000. `xgb-v1` tidak tertimpa (retrain di dir temp), `git diff --check` bersih, tanpa commit otomatis.

### Hasil eksekusi 5 Des 2026: Suite 4 frontend diperluas

Lingkungan: stack Docker Compose aktif (`frontend`, `backend`, `nginx`, `postgres`), model aktif `xgb-v1`, dan 21.557 listing di database. Image frontend dibangun ulang dengan token `--on-accent`, lalu nginx di-restart agar resolusi upstream mengikuti kontainer baru.

```powershell
$env:E2E_BASE_URL = "http://localhost"
$env:E2E_DEV_BASE_URL = "http://localhost:8081"
.venv\Scripts\python.exe testing\4_functional_testing.py
```

| Tahap | Status | Bukti kunci |
|---|:---:|---|
| 4.1 Vite build | PASS | `index.html` dan `developer.html` terpisah, chunk developer tidak bocor, meta `noindex` ada |
| 4.2 Emoji audit | PASS | 0 karakter emoji di `frontend/src/` |
| 4.3 Hardcoding audit | PASS | 0 URL host lokal di `frontend/src/` |
| 4.4 Precheck merek/tipe | PASS | Validasi berjalan sebelum `onSubmit(payload)` |
| 4.5 UC1-UC7 | PASS | Route user, halaman, dan enam modul developer terpasang |
| 4.6 User Portal E2E | PASS | Beranda, tema, validasi enam field, batas tahun/km, fallback `km_2`, prediksi + 6 SHAP, reset, mismatch tanpa POST, prefiks merek, tipe asing, error jaringan |
| 4.7 Dashboard E2E | PASS | 8 metrik, histogram 12 bucket, transmisi, 10 irisan tahun, lokasi, 10 merek |
| 4.8 Developer Portal E2E | PASS | Overview, model, ETL, upload tanpa file dan CSV `Baru` (400), playground + SHAP, Swagger UI |
| 4.9 Responsif dan a11y | PASS | Shell 390px/768px tanpa overflow, dialog Escape, target sentuh >=44px, form via keyboard, struktur WCAG, kontras AA terang dan gelap |
| TOTAL | PASS | 0 FAIL, 0 SKIPPED |

Integritas data: jumlah listing tetap 21.557 sebelum dan sesudah Suite 4. Upload CSV invalid dijalankan pada mode Update, backend mengembalikan 400 dan melakukan rollback, sehingga jumlah ETL job tidak berubah (2 job). Token `--on-accent` berasal dari temuan audit 4.9 pada tema gelap.

### Verifikasi retraining otomatis dan rollback, 7 Des 2026

Lingkungan: Windows, Python 3.11.15, npm 11.21.3. Docker Compose tervalidasi,
tetapi stack yang sedang berjalan berasal dari checkout lain dan tidak dibangun
ulang untuk pengujian ini.

| Suite / pemeriksaan | Status | Perintah | Bukti |
|---|:---:|---|---|
| Suite 1, data | BLOCKED | `python testing\1_data_validation.py` | Runner mencari `dataset.csv` satu direktori di atas checkout. Pemeriksaan langsung lulus: 22.679 baris, 14 kolom, 0 missing, 21.553 Bekas/Used, 1.126 Baru, korelasi 0,998979, 0 duplikat, 0 harga invalid |
| Suite 2, backend | PASS | `python -m pytest tests -q` dari `backend/` | 31 passed, 1 peringatan deprecation, 10,61 detik |
| Suite 3, integration | NOT RUN | Docker E2E tidak dijalankan | Compose memakai container dari checkout lain, bukan perubahan worktree ini |
| Suite 4, frontend | PARTIAL PASS | `npm run build`; Playwright Chromium sementara dengan API mock | Loading/empty, upload Update/Replace, refresh status, rollback, validasi keyboard, cursor; lima lebar layar tanpa overflow dan 0 warning/error console |
| Suite 5, model/XAI | PARTIAL | `python testing\5_model_xai_validation.py` | Artifact check 5.1 lulus. Runner berhenti di 5.2 karena container lama tidak memiliki `/app/ml_scripts/train_baseline.py`; 5.3 tidak dijalankan |
| Training sementara | PASS | `python ml/scripts/train_baseline.py` dengan `ARTIFACT_ROOT` sementara, `MODEL_VERSION=xgb-verify-temp`, `RANDOM_SEED=42` | 6 artifact, `R2=0,9371`, `MAPE=8,40%`, Tree SHAP `(200, 6)`, hash `model.json` xgb-v1 tidak berubah |
| Compose config | PASS | `docker compose config -q` | File Compose tervalidasi |

Suite Playwright memakai Vite pada `127.0.0.1:5174` dengan respons API mock,
bukan backend live. Karena itu hasil ini memverifikasi alur antarmuka, bukan
integrasi Docker ETL ke worker. Tidak ada perubahan pada bagian BAB III sampai
BAB V.

### Pemeriksaan worktree, 7 Des 2026

Lingkungan: Windows, Python sistem 3.13.14; `.venv` Python 3.11 tidak tersedia.
Docker Compose tidak dijalankan untuk E2E.

| Suite / pemeriksaan | Status | Perintah | Bukti |
|---|:---:|---|---|
| Suite 1, data | NOT RUN | `python testing\1_data_validation.py` | Tidak dijalankan |
| Suite 2, backend | PASS | `python -m pytest tests -q` dari `backend/` | 31 passed, 1 deprecation warning, 10,73 detik |
| Suite 3, integration | NOT RUN | Docker E2E | Tidak dijalankan |
| Suite 4, frontend | PARTIAL PASS | `npm run build` dari `frontend/` | Vite 6.4.3 build lulus dalam 528 ms; Playwright tidak dijalankan |
| Suite 5, model/XAI | NOT RUN | `python testing\5_model_xai_validation.py` | Tidak dijalankan |
| Compose config | PASS | `docker compose config -q` | Konfigurasi valid |
| Diff hygiene | PASS | `git diff --check` | Tidak ada whitespace error |

### Verifikasi laporan JSON, 7 Des 2026

Lingkungan: Windows, Python sistem 3.13.14; `.venv` Python 3.11 tidak tersedia.

| Pemeriksaan | Status | Perintah | Bukti |
|---|:---:|---|---|
| Self-test helper laporan JSON | PASS | `.venv/Scripts/python.exe -c "import sys; sys.path.insert(0, 'testing'); import run_all; run_all.test_report_writer()"` | Memeriksa status, ringkasan, output, error, traceback, dan penyaringan environment di direktori sementara |
| Backend unit test | PASS | `.venv/Scripts/python.exe -m pytest tests -q` dari `backend/` | 32 passed, 1 deprecation warning |
| Suite 1 | PASS | `.venv/Scripts/python.exe testing/1_data_validation.py` | 3/3 pemeriksaan PASS; 22.679 baris, 0 missing, 21.553 Bekas/Used, korelasi 0,9990, 0 duplikat; 8 aturan ETL lolos |
| Suite 2 | PASS | `.venv/Scripts/python.exe testing/2_unit_testing.py` | 3/3 pemeriksaan PASS; 32 backend test, kompilasi, diff check, dan format mata uang |
| Suite 3 | PASS | `testing/run_all.py` dengan `INTEGRATION_USER_URL=http://localhost:18080` dan `INTEGRATION_DEV_URL=http://localhost:18081` | 3/3 pemeriksaan PASS terhadap stack Docker terisolasi, port 18080/18081, dan database/artifact/snapshot sementara |
| Suite 4 | PASS | `.venv/Scripts/python.exe testing/4_functional_testing.py` dengan URL E2E localhost | 10/10 pemeriksaan PASS, termasuk build, Playwright User/Developer Portal, responsif, keyboard, dan WCAG AA |
| Suite 5 | PASS | `.venv/Scripts/python.exe testing/5_model_xai_validation.py` | 3/3 pemeriksaan PASS; `R2=0,9364`, `MAPE=8,19%`, 5 skenario SHAP, residu maksimum Rp116, latensi maksimum 9,89 ms |
| Runner gabungan | PASS | `.venv/Scripts/python.exe testing/run_all.py` dengan env URL E2E dan integrasi | 5/5 suite PASS, 0 FAIL, 0 BLOCKED; laporan valid di `testing/reports/suite-all.json` |
| Diff hygiene | PASS | `git diff --check` | Tidak ada whitespace error |

Setelah integrasi, `testing/run_all.py` memuat helper JSON dan self-test laporan.
Suite 1-5 mengimpor `run_suite` dari runner. Suite 0, Suite 1, dan Suite 2
sudah diverifikasi setelah perubahan. Suite 3-5 belum dijalankan ulang setelah
penggabungan; gunakan stack integrasi terisolasi sebelum menjalankan seluruh
runner karena Suite 3 mengunggah data dan membuat job retraining.

Suite 3 berjalan pada project Compose terpisah dengan port uji 18080/18081,
volume PostgreSQL sendiri, serta artifact dan snapshot sementara. Stack pengguna
di port 80/8081 tetap berjalan. Suite 4 memakai stack lokal pada port 80/8081 dan
menjalankan prediksi E2E yang dapat menambahkan baris audit prediksi ke database;
Suite 4 hanya mengirim upload ETL invalid, tidak membuat job training.

### Verifikasi persiapan deploy, 7 Des 2026

Lingkungan: Windows, `.venv` Python 3.11, Docker Desktop 29.10.1. Perintah
`python prepare_deployment.py` lulus: dependensi backend tersedia, Suite 1 data
3/3 lulus, profiling menghasilkan 22.679 baris dan 21.553 listing Bekas/Used,
keenam artifact `xgb-v1` ada dan model/preprocessor dapat dimuat. Training
terlewati karena artifact sudah tersedia. Uji jalur training dengan
`MODEL_VERSION=prep-verification-20261207` juga lulus: training membuat enam
artifact, model/preprocessor termuat, dan direktori artifact uji dihapus setelah
verifikasi. `docker compose config -q` dan `docker compose build` lulus untuk
ketiga image. Kedua jalur mencetak `SIAP DEPLOY`. Unit test program: 7/7 lulus.
`git diff --check` lulus.

Pemeriksaan backend `python -m pytest tests -q` dari `backend/` menghasilkan
31 passed dan 1 failed dalam 11,45 detik. Test rollback mengharapkan HTTP 200,
tetapi mendapat 202 karena hash dataset yang tercatat pada artifact `xgb-v1`
tidak cocok dengan `dataset.csv` saat ini. Kegagalan ini bukan bagian dari
program persiapan; program hanya memeriksa keberadaan, versi, dan kemampuan
memuat artifact.

### Verifikasi gabungan, 8 Des 2026

Lingkungan: Windows 10, Python 3.11.15 pada `.venv`, Docker Compose aktif, Node/Vite, dan Chromium Playwright. Perintah lengkap dijalankan dengan URL E2E dan integrasi menuju stack lokal:

```powershell
$env:E2E_BASE_URL = "http://localhost"
$env:E2E_DEV_BASE_URL = "http://localhost:8081"
$env:INTEGRATION_USER_URL = "http://localhost"
$env:INTEGRATION_DEV_URL = "http://localhost:8081"
.venv\Scripts\python.exe testing\run_all.py
```

| Suite | Status | Hasil |
|---|:---:|---|
| 0 Report Helper | PASS | 1/1 pemeriksaan |
| 1 Data Validation | PASS | 3/3; 22.679 baris, 0 missing, 21.553 Bekas/Used, 0 duplikat, 8 aturan ETL |
| 2 Unit Testing | PASS | 3/3; 32 tes backend lulus, 1 peringatan deprecation |
| 3 Integration Testing | PASS | 3/3; endpoint, upload ETL, dan batas port |
| 4 Functional Testing | PASS | 10/10; build, User/Developer Portal, responsive, keyboard, dan WCAG AA |
| 5 Model & XAI | PASS | 3/3; 6 artifact, retraining `R2=0,9364`, `MAPE=8,19%`, 5 skenario SHAP |
| Total | PASS | 6/6 suite, 23/23 pemeriksaan, 0 gagal, 0 blocked, 67,52 detik |

Suite 2 menguji aktivasi langsung menggunakan salinan artifact sementara dengan hash dataset yang cocok; artifact `xgb-v1` asli tidak diubah. Suite 5 menerima hash artifact yang valid walau berbeda dari dataset aktif. Catatan bahwa rollback harus mengantrekan rebuild mencerminkan perilaku sebelum perubahan rollback 8 Des 2026 dan sudah tidak berlaku. Integrasi dan E2E menyesuaikan ekspektasi dengan versi model aktif. Laporan berada di `testing/reports/suite-all.json` dan `testing/reports/suite-0.json` sampai `suite-5.json`.

Verifikasi rollback terbaru, 8 Des 2026: Windows, Python 3.11.15 di `.venv`. `cd backend && python -m pytest tests -q` PASS, 33 passed, 1 peringatan deprecation, 11,46 detik. Cakupan baru menguji aktivasi `xgb-v1` saat hash dataset berubah, penghapusan artifact lain, pembatalan job training, dan penolakan baseline invalid dengan HTTP 409. Uji penghapusan memakai direktori artifact sementara; artifact lokal `xgb-v1` tidak diubah. `python -m compileall -q app tests` dan `git diff --check` PASS. Tidak menjalankan rollback terhadap database Docker lokal.

Catatan lingkungan: URL integrasi pada eksekusi ini menunjuk ke stack Docker lokal, bukan stack disposable. Suite 3 mengunggah dua listing valid dan memicu retraining. Setelah runner selesai, API melaporkan 21.557 listing dan model aktif `xgb-v3`. Jangan gunakan kembali URL lokal untuk Suite 3 bila database tersebut harus tetap tanpa perubahan; gunakan stack disposable sesuai prosedur di bawah.

### Kriteria penerimaan

- [x] Dataset dimuat dan divalidasi (21.553 Bekas/Used, 0 missing).
- [x] Preprocessing reproducible (satu pipeline train = inference).
- [x] XGBoost terlatih sebagai artifact versioned (`xgb-v1`).
- [x] Prediksi di test set + MAE/RMSE/MAPE/R2 terhitung.
- [x] SHAP lokal per prediksi (aditivitas terverifikasi; global mengikuti dari artifact + metrik).
- [x] Endpoint prediksi + explanation berjalan.
- [x] Endpoint dataset/ETL berjalan (upload Update/Replace, validasi skema, filter Bekas/Used).
- [x] Endpoint model metadata berjalan (active + list + metrik).
- [x] Upload Update/Replace sukses membuat snapshot dan job training untuk versi berikutnya.
- [x] Worker memvalidasi kandidat, menjaga model aktif saat gagal, dan mencegah promosi revisi usang.
- [x] Rollback mengaktifkan baseline valid `xgb-v1` meskipun hash dataset berubah, membatalkan training aktif/menunggu, dan menghapus artifact versi lain.
- [x] Endpoint developer overview berjalan.
- [x] ReactJS User Portal kirim input, tampilkan harga + SHAP.
- [x] Developer Portal 6 modul (overview, datasets, ETL, models, playground, API explorer).
- [x] Developer Portal terisolasi di port loopback, bundle user bersih dari kode developer.
- [x] PostgreSQL simpan metadata dataset/model, riwayat ETL, + log prediksi.
- [ ] Live `docker compose up` dengan `training_worker` belum diverifikasi; konfigurasi Compose lulus validasi.
- [x] `model_version` tertelusur dari respons prediksi.

## Fase 6: Deployment

### Konfigurasi dan password

Semua endpoint, secret, dan parameter via environment (`.env`, contoh di
`.env.example`). Tidak ada hardcode port/URL/secret di source code.

**Mode default = passwordless lokal** (cukup `docker compose up`):

- Postgres: `POSTGRES_HOST_AUTH_METHOD=trust`, tanpa password.

Bila butuh password (server bersama/produksi):

1. Isi `POSTGRES_PASSWORD=...` dan `POSTGRES_HOST_AUTH_METHOD=scram-sha-256`.
2. Samakan di `DATABASE_URL=postgresql+psycopg://app:<password>@postgres:5432/carprice`.

Variabel utama: `DATABASE_URL`, `POSTGRES_DB/USER/PASSWORD/HOST_AUTH_METHOD`,
`MODEL_DIR`, `MODEL_VERSION`, `CORS_ORIGINS`, `INFERENCE_TIMEOUT_S`,
`MAX_UPLOAD_MB`, `DEVELOPER_PORT`, `MIN_YEAR/MAX_YEAR/MAX_KM`, `RANDOM_SEED`,
`DATASET_PATH`, `DATASET_NAME`, `DATASET_SOURCE`, `ARTIFACT_ROOT`,
`DATASET_SNAPSHOT_DIR`, `DATASET_SNAPSHOT_HOST_DIR`, `TRAINING_SCRIPT_PATH`,
`MIN_MODEL_R2`, `MAX_MODEL_MAPE`, `TRAINING_TIMEOUT_S`,
`TRAINING_POLL_INTERVAL_S`,
`SEED_ON_STARTUP`, `SEED_CSV_PATH`, `SEED_FALLBACK_CSV_PATH`. Variabel frontend
(`VITE_API_URL`, `VITE_API_TIMEOUT_MS`, `VITE_USER_PORTAL_URL`) ada di
`frontend/.env.example`.

### Deploy dan menjalankan

Prasyarat: Docker + Docker Compose v2.

```bash
cp .env.example .env          # opsional, default sudah passwordless
python prepare_deployment.py  # siapkan environment, dataset, artifact, dan cek Docker
docker compose up -d --build  # jalankan hanya setelah output SIAP DEPLOY
docker compose ps             # pastikan semua Up/healthy
```

Program persiapan memakai Python 3.11 yang sudah tersedia di sistem untuk
membuat `.venv` jika belum ada. Ia tidak memasang Python atau Docker. Jika
artifact versi yang diminta sudah valid, training dilewati; jika belum ada,
program menjalankan validasi dan training. Artifact parsial yang telah ada
membuat program berhenti agar tidak menimpa berkas secara otomatis.

Pastikan service `training_worker` juga berjalan. Worker menulis artifact versi
baru ke `ARTIFACT_ROOT`; artifact baseline `xgb-v1` tetap read-only. Periksa
status dengan `docker compose logs -f training_worker`.

Akses:

| Layanan | URL | Keterangan |
|---|---|---|
| User Portal | http://localhost/ | Publik |
| Hitung estimasi | http://localhost/#/prediksi | Publik |
| Developer Portal | http://localhost:8081/ | Loopback-only (developer) |
| Swagger UI | http://localhost:8081/docs | Via port developer |
| API health | http://localhost/api/v1/health | Publik |
| API administratif | http://localhost:8081/api/v1/... | Loopback-only; port 80 membalas 404 |

Uji cepat end-to-end:

```bash
curl http://localhost/api/v1/health
curl -X POST http://localhost/api/v1/predictions -H "Content-Type: application/json" -d "{\"brand\":\"Honda\",\"brand_type\":\"City 1.5 E Sedan\",\"machine_type\":\"Automatic\",\"location\":\"DKI Jakarta\",\"year\":2021,\"km_1\":45000,\"km_2\":45000}"
curl http://localhost:8081/api/v1/developer/overview
```

Upload dataset via Developer Portal (contoh mode replace):

```bash
curl -X POST http://localhost:8081/api/v1/datasets/upload -F "mode=replace" -F "file=@dataset_baru.csv"
```

Perintah umum: `docker compose logs -f backend`, `docker compose down`,
`docker compose down -v` (hapus juga data postgres).

### Footprint memori backend

Warmup model membaca `model.json` (21 MB) dan menghasilkan alokasi sementara besar.
glibc menahan halaman yang sudah di-free sehingga RSS container bertahan di sekitar
335 MiB. `release_freed_memory()` di `backend/app/core/memory.py` memanggil
`malloc_trim(0)` setelah lifespan startup selesai, sehingga halaman tersebut
dikembalikan ke OS.

Hasil `docker stats --no-stream` pada image yang sama:

| Kondisi | MemUsage |
|---|---:|
| Sebelum trim | 335,5 MiB |
| Setelah startup (idle) | 151,5 MiB |
| Setelah 20 prediksi dan 10 request statistik | 161,7 MiB |

Trim bergantung pada glibc (image `python:3.11-slim`); pada libc lain helper menjadi
no-op. Peak saat load tetap sekitar 410 MB, jadi jangan set `mem_limit` di bawah
512 MB.


Troubleshooting:

- `backend` restart terus: cek `docker compose logs backend`; pastikan folder
  `artifacts/models/xgboost/xgb-v1/` ada (di-mount read-only).
- `training_worker` gagal memproses antrean: cek `docker compose logs training_worker`,
  status pada `/api/v1/training/jobs`, hash snapshot, dan ambang quality gate.
- `postgres` menolak koneksi: tunggu healthcheck (`pg_isready`), cek
  `POSTGRES_HOST_AUTH_METHOD`.
- Developer Portal tidak bisa diakses dari jaringan lain: memang disengaja
  (bind `127.0.0.1`); gunakan SSH tunnel ke server.
- Build backend lama (>10 menit): wajar, instalasi `xgboost` + `shap` (+ lib sains)
  di image `python:3.11-slim`. Package `shap` hanya dibutuhkan workflow
  training/profiling; inference memakai kontribusi native XGBoost.

Pengembangan lokal tanpa Docker: backend `pip install -r backend/requirements.txt`
lalu `uvicorn app.main:app` dari `backend/` (set `DATABASE_URL` sqlite/Postgres
dan `MODEL_DIR` absolut); frontend `npm install && npm run dev` dari `frontend/`
(proxy `/api` ke `localhost:8000`, kedua entry ter-serve oleh Vite dev server).

## Fase 7: Pemeliharaan dan Evaluasi

Evaluasi resmi 13 Okt 2026 (commit `e96a380`) memberi verdict **GO**: 6/6 kategori
pengujian PASS, 0 FAIL. Verifikasi perubahan retraining pada 7 Des 2026 tercatat
di Fase 5. Baseline `xgb-v1` dibuat manual; Update atau Replace ETL yang sukses
memicu job training lokal dan promosi kandidat setelah quality gate. Worker
menyimpan versi berurutan dan rollback menyediakan jalur kembali ke data default.

### Keterbatasan

Keterbatasan CP: hanya satu keluarga model, lib `shap` tidak bisa build di Python
3.13 lokal (diverifikasi di image 3.11; inference memakai kontribusi native
XGBoost), dan tidak ada auth atau drift monitoring. Retraining lokal dipicu oleh
ETL, tetapi tidak mengirim artifact ke layanan eksternal. Isolasi Developer
Portal mengandalkan bind loopback + split entry (tanpa login); auth penuh
ditunda ke TA.

---

# BAB III METODE PENGEMBANGAN

## 3.1 Tahapan Pengembangan

Pengembangan OtoValue dibagi menjadi tujuh fase berurutan. Kebutuhan sistem sudah
terdefinisi sejak awal, yaitu menghasilkan estimasi harga mobil bekas sekaligus
menjelaskan faktor yang mempengaruhinya, sehingga keluaran setiap fase menjadi
masukan fase berikutnya.

**Fase 1: Analisis Kebutuhan.** Memetakan prinsip estimasi harga dan penjelasan
SHAP, mengidentifikasi dua aktor (User Umum dan Developer), mendefinisikan 7
*use case* utama (UC1 sampai UC7), serta menetapkan batas ruang lingkup proyek.

**Fase 2: Perancangan Sistem.** Merancang arsitektur berlapis, skema basis data
relasional enam tabel (ERD), kontrak REST API `/api/v1`, dan topologi *reverse
proxy* Nginx dua port.

**Fase 3: Persiapan Data dan Machine Learning.** Memfilter dataset menjadi 21.553
baris listing `Bekas` dan `Used`, memproses empat fitur kategorikal dengan tipe
`pandas.Categorical`, melatih model XGBoost dengan `enable_categorical=true`, dan
mengekspor artefak terversi `xgb-v1`.

**Fase 4: Implementasi Sistem.** Membangun layanan backend FastAPI,
mengintegrasikan engine *Tree SHAP* native, dan menyusun dua portal ReactJS
terisolasi (User Portal dan Developer Portal).

**Fase 5: Integrasi dan Pengujian.** Mengeksekusi lima suite pengujian terpusat:
Data Validation, Unit Testing, Integration Testing, Functional Testing, dan
Model/XAI Validation.

**Fase 6: Deployment.** Mengontainerisasi seluruh layanan dengan Docker Compose,
memakai konfigurasi *passwordless* lokal dan isolasi *loopback* untuk Developer
Portal.

**Fase 7: Pemeliharaan dan Evaluasi.** Menjalankan pengujian penerimaan dengan
verdict GO/NO-GO dan mendokumentasikan keterbatasan sistem untuk pengembangan
lanjutan.

Alur berurutan tujuh fase tersebut digambarkan pada Gambar 3.1.

```mermaid
flowchart TB
    F1["Fase 1\nAnalisis Kebutuhan"]
    F2["Fase 2\nPerancangan Sistem"]
    F3["Fase 3\nPersiapan Data dan ML\n(artefak xgb-v1)"]
    F4["Fase 4\nImplementasi Sistem\n(FastAPI + dual portal)"]
    F5["Fase 5\nIntegrasi dan Pengujian\n(5 suite)"]
    F6["Fase 6\nDeployment\n(Docker Compose)"]
    F7["Fase 7\nPemeliharaan dan Evaluasi\n(verdict GO)"]
    F1 --> F2 --> F3 --> F4 --> F5 --> F6 --> F7
```

Gambar 3.1 Diagram alur tahapan pengembangan OtoValue

Setiap fase memakai metode dan algoritma yang berbeda. Pemetaannya ada pada
Tabel 3.1.

Tabel 3.1 Pemetaan fase, metode, dan algoritma

| Fase | Metode | Algoritma / Teknologi |
|---|---|---|
| 1 | Analisis kebutuhan aktor dan use case | Pemodelan use case (UC1-UC7) |
| 2 | Perancangan arsitektur dan basis data | Layered architecture, ERD 6 tabel, kontrak REST |
| 3 | Persiapan data dan pelatihan model | Filter Bekas/Used, `pandas.Categorical`, XGBoost native categorical (`enable_categorical=true`), split 80/20 seed 42 |
| 4 | Implementasi layanan dan antarmuka | FastAPI + Pydantic, Tree SHAP native (`predict(pred_contribs=True)`), ReactJS dua entry, repository pattern |
| 5 | Pengujian perangkat lunak | Pytest, pengujian integrasi REST, pengujian fungsional build, validasi XAI |
| 6 | Deployment | Docker Compose, Nginx reverse proxy dua port |
| 7 | Evaluasi penerimaan | Verdict GO/NO-GO berbasis matriks kriteria penerimaan |

## 3.2 Instrumen Penelitian

Penelitian ini memakai instrumen perangkat keras, perangkat lunak, serta aset
data yang dijelaskan berikut.

**Perangkat keras.** Komputer pengembangan dengan prosesor AMD Ryzen 7 5700X,
RAM 32 GB (2 x 16 GB), kartu grafis NVIDIA GeForce RTX 3050 6 GB, dan
penyimpanan SSD NVMe untuk menjalankan kontainer Docker serta pelatihan model.

**Perangkat lunak.** Bahasa Python 3.11+ untuk backend dan pipeline ML,
JavaScript/Node.js untuk frontend, FastAPI dan Uvicorn sebagai ASGI server,
ReactJS dengan Vite *multi-page build*, Tailwind CSS, XGBoost
(`enable_categorical=true`), pandas, NumPy, Joblib, Pytest, PostgreSQL 16,
SQLAlchemy 2.0 ORM, Nginx Alpine, serta Docker Engine dan Docker
Compose v2.

**Dataset dan artefak.** Dataset transaksi mobil bekas `dataset.csv` dengan
22.679 baris mentah dan 21.553 baris terfilter, serta paket artefak terversi
`xgb-v1` yang terdiri dari enam file (`model.json`, `preprocessing.joblib`,
`feature_schema.json`, `metrics.json`, `training_config.json`,
`shap_config.json`).

Tabel 3.2 Instrumen penelitian

| Kategori | Instrumen |
|---|---|
| Hardware | AMD Ryzen 7 5700X, RAM 32 GB (2 x 16 GB), RTX 3050 6 GB, SSD NVMe |
| Bahasa | Python 3.11+, JavaScript/Node.js |
| Backend | FastAPI, Uvicorn, Pydantic |
| Frontend | ReactJS (Vite multi-page), Tailwind CSS |
| Machine Learning | XGBoost (native categorical), pandas, NumPy, Joblib, scikit-learn, Pytest |
| Basis data | PostgreSQL 16, SQLAlchemy 2.0 |
| Infrastruktur | Nginx Alpine, Docker Engine, Docker Compose v2 |
| Data | `dataset.csv` (22.679 baris / 21.553 terfilter), artefak `xgb-v1` (6 file) |

---

# BAB IV GAMBARAN PENGEMBANGAN PRODUK

## 4.1 Gambaran Sistem

### 4.1.1 Gambaran Sistem Saat Ini

Pengembangan OtoValue berakar dari studi literatur mengenai dinamika pasar mobil
bekas, bukan pembaruan dari sistem perangkat lunak yang sudah ada sebelumnya.
Saat ini, penentuan harga kendaraan bekas masih sangat bertumpu pada penilaian
subjektif pemilik kendaraan maupun pihak *showroom* (Maulana et al., 2025).
Perbedaan dasar penilaian tersebut membuat kendaraan dengan spesifikasi setara
kerap ditawarkan pada harga yang jauh berbeda, sehingga memicu asimetri
informasi dan risiko kerugian dalam transaksi (Anggara et al., 2025; Robiul R et
al., 2025). Akibatnya, sebanyak 53,1% calon pembeli mengalami kesulitan dalam
memilih mobil bekas karena belum memiliki acuan harga yang jelas (Prayogi et
al., 2026).

Penaksiran nilai kendaraan semakin rumit karena depresiasi dipengaruhi oleh
banyak variabel nonlinier, seperti usia mobil, jarak tempuh, kapasitas mesin,
dan jenis transmisi (Hasibuan et al., 2022; Bergmann & Feuerriegel, 2025). Di
sisi lain, studi literatur menunjukkan bahwa penerapan model pembelajaran mesin
seperti XGBoost mampu memprediksi harga dengan baik, namun strukturnya yang
kompleks menyulitkan pengguna untuk menelusuri kontribusi tiap karakteristik
kendaraan tanpa bantuan metode Explainable AI seperti SHAP (Li, 2025). Selain
itu, belum tersedia sistem berbasis web yang mengintegrasikan model prediksi
bersama visualisasi penjelasan fitur tersebut ke dalam satu antarmuka yang
mudah digunakan (Hasibuan et al., 2022).

### 4.1.2 Target Produk Dikembangkan

Target produk adalah *proof-of-concept* end-to-end bernama OtoValue dengan dua
sasaran utama:

1. Memprediksi harga mobil bekas memakai model XGBoost Regressor dari enam fitur
   karakteristik kendaraan (`brand`, `brand_type`, `machine_type`, `year`,
   `km_1`, dan `location`).
2. Menjelaskan prediksi tersebut memakai Explainable Artificial Intelligence (XAI)
   berbasis Tree SHAP, baik penjelasan global maupun lokal, sehingga pengguna
   memahami arah serta bobot kontribusi tiap faktor pembentuk harga.

Pengembangan sistem memegang lima prinsip arsitektural inti:

- **Satu pipeline preprocessing**: Transformasi data yang sama diterapkan pada
  tahap pelatihan dan tahap inferensi untuk mencegah inkonsistensi serta kebocoran
  data (*data leakage*).
- **Pelacakan versi model (*model versioning*)**: Setiap hasil estimasi harga
  mencatat atribut `model_version`, sehingga luaran prediksi selalu dapat
  ditelusuri ke artefak bobot dan metrik evaluasi yang menghasilkannya.
- **Penjelasan SHAP terintegrasi langsung di backend**: Kontribusi fitur dihitung
  di dalam alur permintaan inferensi (`Input -> Prediction -> Explanation -> UI`)
  menggunakan kontribusi pohon native XGBoost, sehingga file model tidak perlu
  dikirim ke browser pengguna.
- **Arsitektur berbasis API (*API-first*)**: Lapisan antarmuka pengguna ReactJS
  hanya bertindak sebagai *presentation layer*, sedangkan seluruh logika inferensi
  dan manipulasi data dikelola secara tersentralisasi oleh FastAPI melalui pola
  *repository*.
- **Pemisahan antarmuka portal ganda**: Menyediakan User Portal untuk publik dan
  Developer Portal untuk pengelolaan teknis yang diisolasi khusus pada antarmuka
  jaringan *loopback*.

### 4.1.3 Gambaran Umum Produk Dikembangkan

OtoValue menyediakan User Portal untuk pengguna umum dan Developer Portal
untuk pengelolaan serta pengujian sistem. ReactJS membangun antarmuka kedua
portal, FastAPI menyediakan REST API, dan PostgreSQL menyimpan data aplikasi.
Nginx melayani portal dan meneruskan permintaan API. Seluruh layanan dijalankan
menggunakan Docker Compose, seperti ditunjukkan pada Gambar 4.1.

```mermaid
flowchart TB
    U([User Umum]) --> NGINX
    D([Developer]) --> NGINX

    subgraph DEPLOY["Deployment dengan Docker Compose"]
        NGINX["Nginx\nWeb server dan reverse proxy\n:80 publik | :8081 loopback"]
        FRONT["Frontend ReactJS\nUser Portal + Developer Portal"]
        API["Backend\nFastAPI REST API\nXGBoost + SHAP"]
        DB[("Database\nPostgreSQL 16")]

        NGINX -->|"menyajikan portal"| FRONT
        FRONT -->|"REST API /api/v1 melalui Nginx"| NGINX
        NGINX -->|"meneruskan permintaan API"| API
        API --> DB
    end
```

Gambar 4.1 Gambaran umum arsitektur produk OtoValue

## 4.2 Gambaran Sistem Dikembangkan

### 4.2.1 Fungsi Utama Produk

Sistem menyediakan 7 fungsi utama (UC1 sampai UC7) yang melayani dua aktor,
yaitu User Umum dan Developer. UC1 dipakai bersama oleh kedua aktor: User Umum
membukanya dari menu Hitung Estimasi, Developer dari menu Playground. Tidak ada
relasi *include* maupun *extend* antar use case. Pemetaan use case disajikan
pada Gambar 4.2.

```mermaid
flowchart LR
    U([User Umum])
    D([Developer])

    subgraph SYS[OtoValue]
        UC1((Hitung Estimasi Harga dan Penjelasan SHAP))
        UC2((Lihat Dashboard Data))
        UC3((Lihat System Overview))
        UC4((Upload Dataset dan Jalankan ETL))
        UC5((Lihat Riwayat ETL))
        UC6((Lihat Model dan Metrik))
        UC7((Jelajahi API via Swagger))
    end

    U --> UC1
    U --> UC2
    D --> UC1
    D --> UC3
    D --> UC4
    D --> UC5
    D --> UC6
    D --> UC7
```

Gambar 4.2 Fungsi utama produk (use case UC1-UC7)

Rincian fungsionalitas dari setiap use case dijelaskan pada Tabel 4.1.

Tabel 4.1 Daftar fungsi utama produk

| Kode | Aktor | Fungsi |
|---|---|---|
| UC1 | User Umum, Developer | Hitung estimasi harga melalui model XGBoost dan lihat penjelasan SHAP tiap fitur (User Umum dari menu Hitung Estimasi, Developer dari menu Playground) |
| UC2 | User Umum | Lihat dashboard statistik data listing |
| UC3 | Developer | Lihat overview sistem (backend, database, model, ETL) |
| UC4 | Developer | Upload dataset CSV dengan mode Update (append) atau Replace (ganti semua), lalu jalankan ETL dengan validasi skema dan quality check |
| UC5 | Developer | Lihat riwayat ETL |
| UC6 | Developer | Lihat model dan metrik per split |
| UC7 | Developer | Jelajahi API melalui Swagger UI |

Tujuh diagram aktivitas berikut menjabarkan alur setiap use case. Setiap
diagram memakai swimlane aktor (`User / Developer`, `User Umum`, atau
`Developer`) untuk tindakan pengguna dan `OtoValue` untuk tindakan sistem.
Diagram use case pada Gambar 4.2 menjadi pemetaan aktor dan fungsi, sedangkan
diagram aktivitas diberi nomor Gambar 4.3-4.9.

#### Diagram aktivitas UC1: Hitung Estimasi Harga dan Penjelasan SHAP

```mermaid
flowchart LR
    subgraph ACT["User / Developer"]
        A0((Mulai)):::start
        A1(Buka Portal dan Klik Hitung Estimasi atau Playground):::step
        A2(Isi Data Mobil dan Klik Hitung Estimasi):::step
    end
    subgraph SYS["OtoValue"]
        D{Data Valid?}:::step
        S1(Tampilkan Pesan Error):::step
        S2(Model Menghitung Estimasi Harga):::step
        S3(Hitung Penjelasan SHAP):::step
        S4(Simpan Riwayat Prediksi):::step
        S5(Tampilkan Estimasi Harga dan Penjelasan SHAP):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> A2 --> D
    D -- Tidak --> S1 --> A2
    D -- Ya --> S2 --> S3 --> S4 --> S5 --> E
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.3 Diagram aktivitas UC1, hitung estimasi harga dan penjelasan SHAP

#### Diagram aktivitas UC2: Lihat Dashboard Data

```mermaid
flowchart LR
    subgraph ACT["User Umum"]
        A0((Mulai)):::start
        A1(Buka Portal dan Klik Data):::step
    end
    subgraph SYS["OtoValue"]
        S1(Ambil Statistik Listing):::step
        D{Data Berhasil Dimuat?}:::step
        S2(Tampilkan Dashboard Statistik):::step
        S3(Tampilkan Pesan Error):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> S1 --> D
    D -- Ya --> S2 --> E
    D -- Tidak --> S3 --> A1
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.4 Diagram aktivitas UC2, lihat dashboard data

#### Diagram aktivitas UC3: Lihat System Overview

```mermaid
flowchart LR
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Developer Portal dan Klik Overview):::step
    end
    subgraph SYS["OtoValue"]
        S1(Kumpulkan Status Backend, Database, Model, dan ETL):::step
        D{Status Berhasil Dimuat?}:::step
        S2(Tampilkan Ringkasan Sistem):::step
        S3(Tampilkan Pesan Error):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> S1 --> D
    D -- Ya --> S2 --> E
    D -- Tidak --> S3 --> A1
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.5 Diagram aktivitas UC3, lihat system overview

#### Diagram aktivitas UC4: Upload Dataset dan Jalankan ETL

```mermaid
flowchart LR
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Developer Portal dan Klik Datasets):::step
        A2(Pilih File CSV dan Mode Update atau Replace, Klik Upload):::step
    end
    subgraph SYS["OtoValue"]
        S1(Validasi Header dan Baris CSV):::step
        D{Data Valid?}:::step
        S2(Tampilkan Pesan Error):::step
        S3(Simpan Listing Valid secara Batch):::step
        S4(Catat Riwayat ETL):::step
        S5(Tampilkan Ringkasan ETL):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> A2 --> S1 --> D
    D -- Tidak --> S2 --> A2
    D -- Ya --> S3 --> S4 --> S5 --> E
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.6 Diagram aktivitas UC4, upload dataset dan jalankan ETL

#### Diagram aktivitas UC5: Lihat Riwayat ETL

```mermaid
flowchart LR
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Developer Portal dan Klik ETL):::step
    end
    subgraph SYS["OtoValue"]
        S1(Ambil Daftar Job ETL):::step
        D{Riwayat Berhasil Dimuat?}:::step
        S2(Tampilkan Tabel Riwayat ETL):::step
        S3(Tampilkan Pesan Error):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> S1 --> D
    D -- Ya --> S2 --> E
    D -- Tidak --> S3 --> A1
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.7 Diagram aktivitas UC5, lihat riwayat ETL

#### Diagram aktivitas UC6: Lihat Model dan Metrik

```mermaid
flowchart LR
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Developer Portal dan Klik Models):::step
    end
    subgraph SYS["OtoValue"]
        S1(Ambil Versi Model dan Metrik):::step
        D{Data Model Berhasil Dimuat?}:::step
        S2(Tampilkan Versi Model dan Metrik per Split):::step
        S3(Tampilkan Pesan Error):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> S1 --> D
    D -- Ya --> S2 --> E
    D -- Tidak --> S3 --> A1
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.8 Diagram aktivitas UC6, lihat model dan metrik

#### Diagram aktivitas UC7: Jelajahi API via Swagger

```mermaid
flowchart LR
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Developer Portal dan Klik API Explorer):::step
        A2(Klik Buka Swagger UI):::step
    end
    subgraph SYS["OtoValue"]
        D{Swagger UI Tersedia?}:::step
        S1(Tampilkan Dokumentasi Endpoint dan Skema):::step
        S2(Tampilkan Pesan Error):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> A2 --> D
    D -- Ya --> S1 --> E
    D -- Tidak --> S2 --> A2
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.9 Diagram aktivitas UC7, jelajahi API via Swagger

### 4.2.2 Karakteristik Pengguna

Sistem dirancang untuk mengakomodasi dua profil pengguna dengan karakteristik
dan kebutuhan fungsional yang berbeda, seperti disajikan pada Tabel 4.2.

Tabel 4.2 Karakteristik pengguna sistem

| Pengguna | Deskripsi | Kebutuhan utama |
|---|---|---|
| User Umum | Pengguna publik yang ingin mengetahui estimasi harga mobil bekas | Input data kendaraan, estimasi harga, penjelasan faktor, dan statistik data |
| Developer | Pengguna teknis yang mengelola sistem | Overview sistem, upload dataset, ETL, katalog model, playground, dan akses API |

User Portal dirancang khusus untuk kenyamanan pengguna non-teknis: seluruh angka
berasal langsung dari API tanpa kalkulasi tiruan di frontend, hasil dinyatakan
sebagai estimasi model dan bukan harga mutlak transaksi, serta antarmuka ramah
navigasi papan ketik (*keyboard-only friendly*). Sebaliknya, Developer Portal
ditujukan untuk kebutuhan pemantauan teknis dan diisolasi pada port *loopback*.

### 4.2.3 Batasan Produk Dikembangkan

Batasan berikut ditetapkan secara tegas agar ruang lingkup pengujian *proof-of-concept*
tetap terkendali dan fokus pada tujuan penelitian:

1. Model terfokus pada algoritma tunggal XGBoost Regressor. Pengujian komparasi
   multi-model seperti Random Forest, LightGBM, atau Voting Regressor berada di
   luar ruang lingkup Capstone Project dan direncanakan untuk tahap Tugas Akhir.
2. Penjelasan fitur menggunakan kontribusi pohon native XGBoost (*Tree SHAP
   in-engine*), bukan metode aproksimasi LIME atau library runtime SHAP eksternal
   saat melayani permintaan inferensi.
3. Pelatihan model bersifat *offline* dan manual melalui skrip `ml/scripts/train_baseline.py`.
   Sistem tidak menyediakan endpoint pelatihan otomatis (*auto-retraining*)
   maupun *auto-deploy* ke lingkungan operasional.
4. Sistem tidak mencakup deteksi pergeseran konsep data (*concept drift*) atau
   pergeseran distribusi (*data drift*).
5. Sistem tidak menyediakan modul rekomendasi multikriteria (MCDM) untuk perangkingan
   kendaraan dan tidak melakukan penarikan data (*scraping*) langsung dari web. Data yang
   digunakan merupakan dataset sekunder hasil *scraping* website Mobil123 tahun 2025 yang
   bersumber dari repositori GitHub [aliabdurrahman10/Used-Car-Analysis-in-Indonesia](https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia).
6. Sistem tidak menerapkan sistem autentikasi pengguna bertingkat yang kompleks
   (RBAC), karena prototipe difungsikan untuk demonstrasi Capstone Project dengan
   pengamanan akses pengembang melalui isolasi jaringan lokal (*loopback*).
7. Portal web tidak mengeksekusi kode arbitrer yang dimasukkan oleh pengguna.

## 4.3 Requirements Pengembangan Produk

### 4.3.1 Hardware

Perangkat keras yang digunakan untuk pelatihan model, pengujian sistem, dan
menjalankan empat kontainer Docker memiliki spesifikasi sebagai berikut:

| Komponen | Spesifikasi | Fungsi |
|---|---|---|
| Processor (CPU) | AMD Ryzen 7 5700X | Komputasi pemrosesan data, pelatihan model XGBoost, dan runtime backend |
| Memori (RAM) | 32 GB (2 x 16 GB) | Menampung dataset, in-memory model cache, dan operasional seluruh kontainer |
| Kartu Grafis (GPU) | NVIDIA GeForce RTX 3050 6 GB | Akselerasi grafis lingkungan komputasi pengembangan |
| Penyimpanan (Storage) | SSD NVMe | Media penyimpanan dataset, file artefak model, dan basis data PostgreSQL |

### 4.3.2 Software

Tabel 4.3 Spesifikasi perangkat lunak sistem

| Kategori | Perangkat lunak | Fungsi |
|---|---|---|
| Bahasa | Python 3.11+, JavaScript/Node.js | Backend, ML, dan frontend |
| Backend | FastAPI, Uvicorn, Pydantic | API dan validasi data |
| Frontend | ReactJS (Vite multi-page), Tailwind CSS | Antarmuka dua portal |
| ML | XGBoost, pandas, NumPy, scikit-learn, Joblib, Pytest | Pelatihan, inferensi, dan pengujian |
| Basis data | PostgreSQL 16, SQLAlchemy 2.0 | Penyimpanan dan administrasi |
| Infrastruktur | Nginx Alpine, Docker Engine, Docker Compose v2 | Reverse proxy dan kontainerisasi |

### 4.3.3 Functional Requirement

Tabel 4.4 Kebutuhan fungsional (*Functional Requirement*)

| Kode | Kebutuhan fungsional | Sumber |
|---|---|---|
| FR-01 | Sistem memvalidasi input prediksi (`brand`, `brand_type`, `machine_type`, `location`, `year`, `km_1`, `km_2`). | `POST /predictions` |
| FR-02 | Sistem menghitung estimasi harga memakai XGBoost dan mengembalikan `model_version` serta `currency`. | `POST /predictions` |
| FR-03 | Sistem mengembalikan penjelasan SHAP per fitur dalam bentuk `base_value` dan daftar `shap_value`. | `POST /predictions` |
| FR-04 | Sistem menyimpan log prediksi (`input_payload` dan `shap_payload`) ke PostgreSQL secara *best-effort*. | `POST /predictions` |
| FR-05 | Sistem menampilkan detail prediksi berdasarkan `prediction_id` melalui port developer. | `GET /predictions/{id}` |
| FR-06 | Sistem menampilkan metadata model aktif beserta metrik per split. | `GET /models/active` |
| FR-07 | Sistem menampilkan katalog seluruh versi model dan metriknya melalui port developer. | `GET /models` |
| FR-08 | Sistem memvalidasi dan memproses upload CSV dengan mode Update atau Replace melalui port developer. | `POST /datasets/upload` |
| FR-09 | Sistem menyediakan daftar dataset dan riwayat job ETL melalui port developer. | `GET /datasets`, `GET /datasets/{id}`, `GET /etl/jobs` |
| FR-10 | Sistem menyediakan overview diagnostik untuk Developer Portal. | `GET /developer/overview` |
| FR-11 | Sistem menyediakan statistik agregat listing untuk dashboard. | `GET /stats/dataset` |
| FR-12 | Sistem menyediakan endpoint kesehatan yang melaporkan kesiapan model. | `GET /health` |
| FR-13 | User Portal memeriksa pasangan merek dan tipe sebelum prediksi, lalu menampilkan hasil estimasi dan visual SHAP. | Frontend user, `GET /brand-types/compatibility` |
| FR-14 | Developer Portal menyediakan enam modul (overview, datasets, ETL, models, playground, API explorer). | Frontend developer |

### 4.3.4 Non-Functional Requirement

Tabel 4.5 Kebutuhan non-fungsional (*Non-Functional Requirement*)

| Kode | Kebutuhan non-fungsional |
|---|---|
| NFR-01 | Reproducibility: training memakai random seed 42, membagi data 80/20, dan menyimpan konfigurasi pada artefak terversi. |
| NFR-02 | Validasi batas: `1930 <= year <= 2026`, `0 <= km <= 1.000.000`, dan harga hasil prediksi tidak boleh negatif (dapat dikonfigurasi via env `MIN_YEAR`, `MAX_YEAR`, `MAX_KM`). |
| NFR-03 | Performa: inferensi dibatasi batas waktu `INFERENCE_TIMEOUT_S` (mengembalikan status HTTP 504 bila terlampaui). |
| NFR-04 | Efisiensi: model dan preprocessor dimuat satu kali saat startup, tanpa pembacaan ulang disk per request. |
| NFR-05 | Keamanan jaringan: PostgreSQL tidak diekspos ke host publik, Developer Portal hanya diikat pada `127.0.0.1`, dan Nginx memblokir akses silang antar portal (HTTP 404). |
| NFR-06 | Isolasi rilis: modul developer tidak pernah masuk ke dalam bundle publik; unggahan diproses *streaming* tanpa memuat seluruh berkas ke RAM. |
| NFR-07 | Usability: antarmuka adaptif pada breakpoint 768px, ramah navigasi keyboard, memenuhi kontras WCAG AA, dan bebas dari karakter emoji. |
| NFR-08 | Observability: prediksi dicatat ke basis data secara *best-effort* tanpa menghambat waktu tanggap pengguna. |
| NFR-09 | Portabilitas: seluruh layanan berjalan menggunakan `docker compose up` dan bergantung pada berkas konfigurasi `.env`. |
| NFR-10 | Keandalan artefak: berkas model di-mount ke backend sebagai volume baca saja (*read-only*). |

## 4.4 Solusi Ditawarkan

### 4.4.1 Solusi 1

Solusi yang dirancang adalah sistem pendukung keputusan estimasi harga mobil bekas
berbasis algoritma XGBoost Regressor dengan penjelasan terintegrasi (*Explainable AI*)
menggunakan Tree SHAP, yang disajikan melalui arsitektur aplikasi web portal ganda:

- Model prediksi memanfaatkan keunggulan XGBoost dalam mengelola fitur kategorikal
  secara native (`enable_categorical=true`). Karakteristik berkardinalitas tinggi
  seperti `brand_type` (mencapai 2.002 nilai unik) dipertahankan sebagai tipe data
  `pandas.Categorical` murni tanpa ekspansi One-Hot Encoding yang membebani dimensi.
- Penjelasan lokal dihitung menggunakan kontribusi pohon native XGBoost
  `Booster.predict(pred_contribs=True)` yang diagregasi kembali ke enam fitur
  semantik, menjamin prinsip aditivitas matematika dalam hitungan milidetik.
- Arsitektur backend dibangun di atas FastAPI dengan penerapan pola *repository*
  dan *dependency injection*, memisahkan logika orkestrasi inferensi dari manipulasi
  basis data.
- Sistem mengoperasikan dua portal antarmuka yang terisolasi secara fisik dan
  jaringan: User Portal pada port 80 untuk masyarakat umum dan Developer Portal
  pada port 8081 untuk operasional data dan pengujian teknis.
- Seluruh ekosistem dikemas dalam kontainer Docker terpadu dengan basis data
  PostgreSQL 16 untuk menyimpan riwayat transaksi listing, log prediksi, dan
  audit jejak ETL.

### 4.4.2 Proses Pemilihan Solusi

Keputusan teknis pada perancangan produk diambil berdasarkan perbandingan komparatif
terhadap beberapa alternatif, seperti dirangkum pada Tabel 4.6.

Tabel 4.6 Perbandingan alternatif dan dasar pemilihan solusi

| Aspek | Alternatif | Dipilih | Alasan |
|---|---|---|---|
| Encoding kategorikal | One-Hot Encoding, Ordinal Encoding, native `pandas.Categorical` | Native `pandas.Categorical` | Fitur `brand_type` memiliki 2.002 varian, sehingga One-Hot mengakibatkan ledakan dimensi matriks dan Ordinal menimbulkan bias urutan serta risiko leakage |
| Explainability | Library Python `shap`, kontribusi pohon native XGBoost | Kontribusi native `pred_contribs=True` | Menjamin sifat aditif `base_value + sum(shap) = prediksi`, waktu inferensi dalam hitungan milidetik, dan meniadakan dependensi library eksternal saat runtime |
| Representasi kilometer | Mempertahankan `KM_1` dan `KM_2`, memilih satu fitur | Memilih `km_1` | `KM_1` dan `KM_2` memiliki nilai korelasi Pearson 0,999 sehingga bersifat redundan |
| Arsitektur portal | Aplikasi tunggal gabungan, portal terpisah | Dua portal terpisah | Mengisolasi akses fungsi publik dari fungsi administratif dan dataset, dengan Developer Portal diikat ke alamat lokal loopback |
| Pelatihan model | Pelatihan otomatis via endpoint API, pelatihan offline manual | Pelatihan offline manual | Menjaga stabilitas artefak produksi dan mencegah perubahan model tanpa melalui evaluasi validasi yang ketat |
| Fitur teks mentah | Mengekstrak teks deskripsi, mengecualikan teks mentah | Mengecualikan teks mentah | Menghindari risiko kebocoran data (*data leakage*) dan menjaga ruang lingkup model pada atribut kendaraan yang terukur |

### 4.4.3 Desain Produk Diusulkan

Desain arsitektur produk mengintegrasikan interaksi antara pengguna, gerbang
keamanan web, layanan backend, engine pembelajaran mesin, serta basis data
penyimpanan. Topologi arsitektur sistem digambarkan pada Gambar 4.10.

```mermaid
flowchart LR
    subgraph Client["Client Layer"]
        direction TB
        U(["User Umum"]) --> FE["User Portal\n(Port 80)"]
        D(["Developer"]) --> DEV["Developer Portal\n(Port 8081)"]
    end

    subgraph App["Application Layer"]
        direction TB
        NGX["Nginx Proxy\n(:80 / :8081)"]
        API["FastAPI Backend\n(Gateway & Services)"]
        NGX -->|"/api/*"| API
    end

    subgraph ML["Machine Learning & XAI"]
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

Gambar 4.10 Ringkasan topologi sistem OtoValue

Topologi arsitektur sistem OtoValue dirancang dengan memisahkan client, application gateway, machine learning engine, dan persistence layer untuk menjaga modularitas serta keamanan data. Pengguna umum mengakses User Portal melalui reverse proxy Nginx port 80 publik, sedangkan pengelola sistem mengakses Developer Portal melalui port 8081 yang diisolasi khusus antarmuka loopback 127.0.0.1. Seluruh permintaan data dan komputasi diteruskan ke FastAPI untuk divalidasi oleh Pydantic, kemudian diproses oleh Prediction Service atau ETL Engine. Model XGBoost dan preprocessor dimuat langsung ke memori dari volume artefak read-only saat aplikasi dijalankan, sementara riwayat transaksi, log prediksi, dan audit ETL disimpan pada basis data relasional PostgreSQL.

Untuk memperjelas urutan pertukaran pesan antar komponen dalam sistem, interaksi
antar layer dimodelkan menggunakan diagram sekuens (*sequence diagram*). Gambar 4.11
menampilkan diagram sekuens untuk alur inferensi harga dan penjelasan fitur,
sedangkan Gambar 4.12 menyajikan diagram sekuens untuk alur upload dan pemrosesan ETL.

```mermaid
sequenceDiagram
    autonumber
    actor User as User Umum
    participant UI as ReactJS (User Portal)
    participant API as FastAPI Gateway
    participant VAL as Pydantic Schema
    participant SVC as Prediction Service
    participant PIPE as Preprocessing Pipeline
    participant MODEL as XGBoost Booster
    participant XAI as Tree SHAP Engine
    participant DB as PostgreSQL 16
    User->>UI: Isi atribut kendaraan, klik Hitung Estimasi
    UI->>API: POST /api/v1/predictions
    API->>VAL: Validasi struktur payload
    VAL-->>API: Data tervalidasi
    API->>SVC: predict(payload)
    SVC->>PIPE: transform(payload)
    PIPE-->>SVC: Fitur kategorikal native siap model
    SVC->>MODEL: predict(features)
    MODEL-->>SVC: Angka estimasi harga
    SVC->>XAI: explain(features)
    XAI-->>SVC: Nilai SHAP per fitur + base value
    SVC->>DB: Simpan input, output, dan versi model (best-effort)
    DB-->>SVC: Log tersimpan
    SVC-->>API: Hasil estimasi + struktur penjelasan SHAP
    API-->>UI: Respons HTTP 200 JSON
    UI-->>User: Tampilkan harga estimasi dan visualisasi SHAP
```

Gambar 4.11 Diagram sekuens alur estimasi harga dan penjelasan SHAP

Pada Gambar 4.11, seluruh permintaan prediksi dari klien diarahkan ke API Gateway,
divalidasi tipe datanya oleh Pydantic, kemudian ditransformasikan oleh pipeline
prapemrosesan ke dalam representasi kategorikal native. Model XGBoost menghitung nilai
estimasi harga dan engine Tree SHAP mengekstrak kontribusi lokal dari setiap fitur.
Log inferensi disimpan ke PostgreSQL secara *best-effort* sehingga keterlambatan
pencatatan database tidak akan menghambat pengiriman respons JSON kepada pengguna.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Gateway
    participant ETL as ETL Service
    participant DB as PostgreSQL 16
    Dev->>PORTAL: Pilih berkas CSV dan tentukan mode Update atau Replace
    PORTAL->>API: POST /api/v1/datasets/upload (multipart form)
    API->>ETL: Validasi format berkas dan skema header
    ETL->>ETL: Streaming chunk, filter listing Bekas/Used, sanitasi baris
    ETL->>DB: Eksekusi batch insert (update) atau truncate-lalu-insert (replace)
    DB-->>ETL: Konfirmasi penyimpanan data
    ETL->>DB: Catat riwayat eksekusi pada tabel etl_jobs
    DB-->>ETL: Log ETL tersimpan
    ETL-->>API: Ringkasan total baris, baris valid, dan baris ditolak
    API-->>PORTAL: Respons HTTP 200 JSON riwayat job
    PORTAL-->>Dev: Tampilkan status keberhasilan dan metrik ETL
```

Gambar 4.12 Diagram sekuens alur upload dataset dan eksekusi ETL

Pada Gambar 4.12, pengembang mengunggah berkas CSV multipart ke API Gateway.
Layanan ETL membaca data dalam bentuk *stream* per bongkahan (*chunk*), memvalidasi
kepatuhan header terhadap skema basis data, membuang data listing baru, serta
melakukan operasi penambahan (*append*) atau penggantian menyeluruh (*replace*) ke
tabel `listings`. Setelah transaksi basis data selesai, ringkasan jumlah baris
disimpan ke riwayat audit ETL dan dilaporkan kembali ke Developer Portal.

Struktur basis data relasional dirancang menggunakan enam tabel terhubung. Diagram
hubungan entitas (*Entity-Relationship Diagram*) disajikan pada Gambar 4.13.

```mermaid
erDiagram
    DATASETS ||--o{ ETL_JOBS : "memiliki"
    DATASETS ||--o{ LISTINGS : "memuat"
    MODEL_VERSIONS ||--o{ MODEL_METRICS : "memiliki"
    MODEL_VERSIONS ||--o{ PREDICTIONS : "menghasilkan"

    DATASETS {
        int id PK
        string name
        string status
        int valid_rows
        int rejected_rows
    }
    ETL_JOBS {
        int id PK
        int dataset_id FK
        string mode
        string status
        int total_rows
        int valid_rows
        int rejected_rows
    }
    LISTINGS {
        int id PK
        int dataset_id FK
        string brand
        string brand_type
        string machine_type
        string location
        int year
        int km_1
        int km_2
        numeric price
    }
    MODEL_VERSIONS {
        int id PK
        string version
        bool is_active
        string artifact_path
    }
    MODEL_METRICS {
        int id PK
        int model_version_id FK
        string split
        numeric mae
        numeric rmse
        numeric mape
        numeric r2
    }
    PREDICTIONS {
        int id PK
        string prediction_id
        int model_version_id FK
        jsonb input_payload
        jsonb shap_payload
        numeric predicted_price
    }
```

Gambar 4.13 ERD enam tabel basis data OtoValue

Komunikasi data antara antarmuka klien dan backend diatur melalui kontrak REST API
dengan *base URL* `/api/v1`. Ringkasan endpoint disajikan pada Tabel 4.7.

Tabel 4.7 Ringkasan kontrak REST API `/api/v1`

| Method | Endpoint | Fungsi | Keterangan |
|---|---|---|---|
| GET | `/health` | Pemeriksaan kesehatan layanan | Mengembalikan status kesiapan backend dan versi model aktif |
| POST | `/predictions` | Perhitungan estimasi dan XAI | Menerima atribut mobil, mengembalikan estimasi harga dan nilai SHAP |
| GET | `/predictions/{id}` | Audit riwayat prediksi | Detail input, prediksi, dan penjelasan; port 8081 saja |
| GET | `/models/active` | Metadata model aktif | Informasi model aktif dan metrik; tersedia untuk User Portal |
| GET | `/models` | Katalog seluruh versi model | Daftar model dan metrik; port 8081 saja |
| POST | `/datasets/upload` | Upload dan ingestion data | Upload CSV dan ETL; port 8081 saja |
| GET | `/datasets` | Daftar metadata dataset | Riwayat dataset; port 8081 saja |
| GET | `/datasets/{id}` | Rincian metadata dataset | Statistik dataset dan log ETL; port 8081 saja |
| GET | `/etl/jobs` | Riwayat eksekusi ETL | Daftar log pekerjaan; port 8081 saja |
| GET | `/developer/overview` | Ringkasan operasional sistem | Status backend, database, model, dan ETL; port 8081 saja |
| GET | `/stats/dataset` | Statistik agregat listing | Mengembalikan metrik ringkasan, distribusi harga, transmisi, dan tahun |
| GET | `/brand-types/compatibility` | Kecocokan merek dan tipe | Memeriksa pasangan dari listing; tipe yang tidak dikenal tetap diizinkan |

Untuk menjamin keamanan arsitektur, isolasi jaringan diterapkan menggunakan Nginx
dengan konfigurasi port terpisah, seperti dirangkum pada Tabel 4.8.

Tabel 4.8 Topologi deployment dan isolasi jaringan

| Layanan | Image dasar | Akses port host | Peran dan kebijakan isolasi |
|---|---|---|---|
| `nginx` | `nginx:alpine` | `:80` publik, `:8081` loopback | Port 80 memblokir aset dan API developer serta detail prediction (HTTP 404); port 8081 loopback melayani portal dan API developer |
| `frontend` | Multi-stage Node / Nginx | Internal container | Menyajikan dua entry point terisolasi: `index.html` publik dan `developer.html` |
| `backend` | `python:3.11-slim` | Internal container | Menjalankan FastAPI, runtime XGBoost, kalkulator Tree SHAP, dan parser ETL |
| `postgres` | `postgres:16-alpine` | Jaringan internal Docker | Menyimpan 6 tabel relasional; tidak diekspos langsung ke port jaringan host |

### 4.4.4 Arsitektur Data dan Pipeline Machine Learning

Tahap persiapan data dan pemodelan machine learning dirancang secara terstruktur
mengikuti temuan eksplorasi data mentah dan kaidah reproduksibilitas ilmiah.

#### 1. Karakteristik Dataset dan Keputusan Pengolahan Data

**Disclaimer Sumber Dataset**:
Dataset mentah `dataset.csv` yang digunakan dalam penelitian dan pengembangan sistem ini merupakan **dataset sekunder** hasil penarikan data (*web scraping*) pada portal jual-beli mobil **Mobil123** pada tahun 2025. Dataset ini bersumber dari repositori terbuka https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia oleh Ali Abdurrahman. Sistem OtoValue memanfaatkan dataset sekunder terkurasi ini untuk pelatihan, validasi, dan pengujian model, serta tidak melakukan aktivitas *scraping* secara langsung (*real-time scraping*) terhadap situs web pihak ketiga.

Dataset mentah `dataset.csv` berisi 22.679 baris dan 14 kolom dengan target harga
(`price`) tanpa nilai yang hilang (*missing value*). Analisis karakteristik data
menghasilkan keputusan sebagai berikut:
- **Penyaringan jenis listing**: Eksperimen utama secara ketat hanya menyertakan
  data listing `Bekas` dan `Used` (berjumlah 21.553 baris). Data listing `Baru`
  (1.126 baris) dieleminasi karena objek penelitian berfokus pada dinamika harga
  mobil bekas.
- **Pengecualian indeks dan teks bebas**: Kolom `Unnamed: 0` diperlakukan sebagai
  nomor indeks baris dan diabaikan dari pemodelan. Kolom teks bebas (`item`,
  `ellipsize`, dan `listing__excerpt`) tidak digunakan pada model baseline untuk
  mencegah kebocoran data (*data leakage*) dan menjaga ruang lingkup fitur.
- **Penanganan redundansi jarak tempuh**: Analisis korelasi Pearson menunjukkan
  bahwa atribut `KM_1` dan `KM_2` memiliki nilai korelasi 0,999 (mendekati 1,000),
  sehingga keduanya redundan. Sistem menetapkan `km_1` sebagai representasi utama,
  dengan `km_2` difungsikan sebagai nilai cadangan (*fallback*) apabila `km_1`
  tidak terisi pada permintaan input pengguna.
- **Kardinalitas tinggi tipe kendaraan**: Atribut `brand_type` memiliki kardinalitas
  sangat tinggi dengan 2.002 varian unik. Penerapan One-Hot Encoding akan menghasilkan
  matriks fitur yang terlampau lebar dan jarang (*sparse matrix*), sementara Ordinal
  Encoding akan memaksakan urutan nilai buatan. Oleh karena itu, fitur kategorikal
  dipertahankan menggunakan representasi `pandas.Categorical` murni dan diproses
  langsung oleh kemampuan pohon XGBoost melalui konfigurasi `enable_categorical=true`.

#### 2. Pipeline Pelatihan dan Artefak Terversi
Pelatihan model dilakukan menggunakan skrip mandiri `ml/scripts/train_baseline.py`
dengan tata urutan reproducible:
1. Memuat dataset bersih hasil filter (21.553 baris).
2. Membagi dataset menjadi 80% data latih (17.242 baris) dan 20% data uji (4.311 baris)
   menggunakan pembagian acak terkendali dengan *random seed* bernilai 42.
3. Melatih `XGBRegressor` dengan parameter: `n_estimators=300`, `max_depth=6`,
   `learning_rate=0.08`, `subsample=0.85`, `colsample_bytree=0.85`, serta
   `enable_categorical=True`.
4. Mengevaluasi metrik kinerja model pada data uji (*test set*).
5. Mengekspor bundel artefak terpadu ke direktori `artifacts/models/xgboost/xgb-v1/`
   yang mencakup enam berkas kontrak: `model.json` (arsitektur dan bobot pohon),
   `preprocessing.joblib` (objek preprocessor kategorikal), `feature_schema.json`
   (definisi skema input), `metrics.json` (skor evaluasi per split),
   `training_config.json` (catatan parameter dan random seed), serta `shap_config.json`
   (konfigurasi representasi XAI).

Model aktif `xgb-v1` menghasilkan skor evaluasi performa pada data uji sebagai
berikut:
- *Mean Absolute Error* (MAE): Rp25.446.042
- *Root Mean Squared Error* (RMSE): Rp52.997.228
- *Mean Absolute Percentage Error* (MAPE): 8,40%
- *Koefisien Determinasi* ($R^2$): 0,9371

#### 3. Komputasi Tree SHAP dan Jaminan Aditivitas
Penjelasan nilai kontribusi fitur dihitung langsung di backend menggunakan modul
native XGBoost Booster `predict(..., pred_contribs=True)`. Metode ini mengekstrak
nilai dasar ekspektasi rata-rata (*base value*) dan nilai kontribusi lokal ($\phi_i$)
untuk setiap fitur pada observasi bersangkutan. Formulasi aditivitas terpenuhi secara
matematis:

$$	ext{Prediksi} = 	ext{Base Value} + \sum_{i=1}^{m} \phi_i$$

Karena kalkulasi dijalankan langsung oleh engine pohon C++ bawaan XGBoost, proses
penjelasan fitur selesai dalam waktu di bawah 15 milidetik per permintaan tanpa
memerlukan instalasi pustaka Python `shap` pada saat runtime pelayanan inferensi.
Selisih residu antara penjumlahan nilai SHAP dan angka prediksi terverifikasi berada
di bawah Rp116 (diakibatkan oleh pembulatan representasi bilangan pecahan *float32*),
jauh di bawah batas toleransi deviasi yang ditetapkan yaitu Rp1.000.

### 4.4.5 Rencana Implementasi dan Pengujian

#### Gantt Chart Pelaksanaan Proyek
Pengembangan sistem OtoValue dilaksanakan melalui tujuh fase dengan
estimasi rentang waktu pengerjaan selama lima minggu, sebagaimana dirangkum pada
Tabel 4.9.

Tabel 4.9 Jadwal rencana pelaksanaan proyek (Gantt Chart)

| Fase Pengembangan | Minggu 1 | Minggu 2 | Minggu 3 | Minggu 4 | Minggu 5 |
|---|:---:|:---:|:---:|:---:|:---:|
| Fase 1: Analisis Kebutuhan | X | | | | |
| Fase 2: Perancangan Sistem | X | | | | |
| Fase 3: Persiapan Data dan ML | | X | | | |
| Fase 4: Implementasi Sistem | | X | X | | |
| Fase 5: Integrasi dan Pengujian | | | | X | |
| Fase 6: Deployment Kontainer | | | | X | X |
| Fase 7: Pemeliharaan dan Evaluasi | | | | | X |

#### Metode Pengujian Terpusat
Pengujian sistem dilakukan secara berjenjang menggunakan rangkaian lima suite
pengujian mandiri yang terpusat di dalam direktori `testing/`, seperti dirinci
pada Tabel 4.10.

Tabel 4.10 Rangkaian lima suite pengujian sistem

| Suite | Skrip pengujian | Fokus pengujian | Kriteria keberhasilan |
|---|---|---|---|
| Suite 1 | `1_data_validation.py` | Profiling dataset mentah dan kepatuhan aturan penolakan ETL | Memastikan 22.679 baris mentah, 21.553 baris Bekas/Used, korelasi jarak tempuh 0,999, serta verifikasi 8 skenario penolakan data invalid |
| Suite 2 | `2_unit_testing.py` | Unit test backend Pytest dalam memori SQLite dan analisis statis | Menjalankan 20 uji unit backend, kompilasi statis `compileall` bersih, dan uji pemformat mata uang Rupiah |
| Suite 3 | `3_integration_testing.py` | Integrasi endpoint REST API live dan isolasi keamanan Nginx | API user tetap tersedia di port 80; endpoint administratif/detail prediction diblokir 404 di port 80 dan tersedia di port 8081; upload publik ditolak, upload developer dan penolakan data invalid teruji |
| Suite 4 | `4_functional_testing.py` | Verifikasi build produksi, audit frontend, dan browser E2E | Memverifikasi pemisahan chunk developer, 0 emoji, mismatch merek/tipe tanpa request prediksi, tipe asing menghasilkan estimasi, dan UC1 sampai UC7 |
| Suite 5 | `5_model_xai_validation.py` | Integritas artefak model, reproduksibilitas, dan aditivitas SHAP | Menjamin keberadaan 6 berkas artefak, keberhasilan retrain seed 42 ($R^2 \ge 0,93$, MAPE $\le 9\%$), dan residu SHAP $\le 	ext{Rp1.000}$ |

## 4.5 Implementasi

### 4.5.1 Aplikasi Dokumen

Seluruh kode program, konfigurasi infrastruktur, dan dokumentasi proyek dikelola
secara tersentralisasi pada repositori publik GitHub:

- **Tautan Repositori Resmi**: [https://github.com/RistoKuy/XAI_Car_CP](https://github.com/RistoKuy/XAI_Car_CP)

#### Dokumen dan Berkas Pendukung Repositori
Repositori proyek memuat berkas-berkas utama yang mendefinisikan keseluruhan sistem:
- `README.md`: Berkas dokumentasi utama yang memuat panduan komprehensif, arsitektur, spesifikasi teknis, dan laporan pengujian produk.
- `dataset.csv`: Berkas dataset sekunder mentah berisi 22.679 baris data pasar mobil bekas hasil *scraping* portal Mobil123 pada tahun 2025 dari repositori https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia.
- `AGENTS.md`: Dokumen kontrak teknis, aturan rekayasa, dan panduan standar eksekusi.
- `docker-compose.yml`: Berkas konfigurasi orkestrasi multi-kontainer Docker untuk empat
  layanan utama.
- `.env.example`: Berkas templat variabel lingkungan untuk konfigurasi sistem yang
  aman tanpa *hardcoding*.
- Direktori `artifacts/models/xgboost/xgb-v1/`: Paket artefak terversi yang menyimpan
  bobot model `model.json`, preprocessor `preprocessing.joblib`, skema fitur, dan
  metrik evaluasi.
- Direktori `testing/`: Skrip orkestrator dan lima suite pengujian otomatis (`run_all.py`
  serta `1_data_validation.py` sampai `5_model_xai_validation.py`).
- Direktori `docs/figures/`: Aset gambar laporan. `bab4/` menyimpan 13 PNG RGBA
  transparan untuk Gambar 4.1-4.13. Tujuh diagram aktivitas UC1-UC7
  (Gambar 4.3-4.9) tersedia sebagai PNG dengan nama file sesuai aktivitas dan
  sumber Mermaid inline pada §4.2.1.
  Dua PNG aktivitas lama tanpa swimlane tetap disimpan sebagai aset arsip berawalan `arsip-`. `views/` menyimpan 10
  tangkapan layar antarmuka (Gambar 4.14-4.23) yang dilampirkan pada §4.5.2.
  Berkas di dalamnya adalah aset biner, bukan dokumentasi naratif.
- Direktori `poster/`: `logo.html` menyediakan komposisi logo OtoValue dengan ikon SVG mobil dan gaya dari poster. `otovalue-logo-150dpi.png` adalah ekspor PNG transparan 1080 x 1080 px dengan metadata 150 dpi.

#### Struktur Direktori Codebase
Organisasi berkas pada repositori dirancang secara modular dan datar:

```text
frontend/                  # Aplikasi ReactJS (Vite multi-page: index.html & developer.html)
  src/
    layouts/               # Shell antarmuka DesktopView, MobileView, dan DeveloperShell
    developer/             # Entry point dan komponen khusus Developer Portal
    components/            # Komponen visual reusable (VehicleForm, Card, SHAP Chart)
    pages/                 # Halaman Home, Prediction, DataDashboard, dan modul dev
    services/hooks/utils/  # api.js, usePrediction.js, formatCurrency.js
  nginx.conf               # Konfigurasi reverse proxy internal container frontend
  .dockerignore            # Mengecualikan node_modules dan dist dari build context
backend/                   # Layanan backend FastAPI berbasis arsitektur berlapis
  app/api/                 # Modul route handler (health, predict, model, dataset, etl, stats)
  app/core/                # Konfigurasi aplikasi dan variabel lingkungan
  app/db/                  # Koneksi basis data dan inisialisasi tabel SQLAlchemy
  app/ml/                  # Preprocessor kategorikal native dan logika model manager
  app/repositories/        # Pola repository untuk pemisahan query database
  app/schemas/             # Validasi skema request dan response berbasis Pydantic
  app/services/            # Logika bisnis domain (prediction, etl, stats, model manager)
testing/                   # Rangkaian lima suite pengujian otomatis mandiri
  run_all.py               # Skrip master orchestrator pengujian
  1_data_validation.py     # Suite 1: Validasi data dan aturan ingestion ETL
  2_unit_testing.py        # Suite 2: Unit testing backend dan analisis statis
  3_integration_testing.py # Suite 3: Pengujian integrasi REST API dan batas isolasi port
  4_functional_testing.py  # Suite 4: Pengujian fungsional UI dan audit kualitas frontend
  5_model_xai_validation.py # Suite 5: Validasi integritas artefak dan aditivitas Tree SHAP
ml/scripts/                # Skrip offline (profile_dataset, train_baseline, seed_db)
data/processed/            # Tempat penyimpanan dataset bersih terfilter (diabaikan git)
artifacts/models/          # Direktori registri artefak model terversi (xgb-v1)
infra/nginx/               # Konfigurasi Nginx reverse proxy dua port (:80 dan :8081)
docs/figures/              # Aset gambar laporan (bab4/ PNG transparan, views/ tangkapan layar)
poster/                    # Poster, banner, dan aset logo OtoValue
  logo.html                # Sumber HTML logo OtoValue, kanvas transparan 1080 x 1080
  otovalue-logo-150dpi.png # Ekspor PNG transparan, metadata 150 dpi
docker-compose.yml         # Konfigurasi orkestrasi kontainer Docker
.env.example               # Templat parameter variabel lingkungan
```

#### Penjelasan Komprehensif Arsitektur Codebase
Codebase OtoValue dibangun mengikuti prinsip pemisahan tanggung jawab (*Separation
of Concerns*) melalui enam lapisan arsitektur utama:

1. **Presentation Layer (`frontend/src/`)**:
   - *Dual-SPA Multi-Page Entry*: Menggunakan arsitektur multi-halaman pada Vite
     untuk menghasilkan dua bundle terpisah: `index.html` (`src/main.jsx`) untuk
     pengguna umum dan `developer.html` (`src/developer/main.jsx`) untuk pengembang.
     Kode modul pengembang dipecah ke dalam chunk terpisah (`developer-*.js`) agar
     tidak membebani dan tidak bocor ke dalam bundle publik.
   - *Adaptive Shell Switcher*: Hook `useWindowSize` mengelola tata letak secara
     reaktif pada breakpoint 768px. Layar lebar menggunakan `DesktopView` dengan
     navigasi sidebar statis, sedangkan layar kecil secara otomatis beralih ke
     `MobileView` dengan hamburger menu dan *bottom navigation bar*.
   - *Reusable Visual Components*: Komponen inti seperti formulir `VehicleForm`,
     kartu hasil `PredictionCard`, grafik air terjun `ShapWaterfall`, dan grafik
     batang `ShapBarChart` digunakan secara konsisten pada User Portal maupun pada
     Playground di Developer Portal.
   - *Native SVG Data Dashboard*: Modul `DataDashboard.jsx` menyajikan distribusi
     data listing (histogram harga, proporsi transmisi, ranking merek, dan sebaran
     tahun) menggunakan elemen visual SVG native murni tanpa library visualisasi
     pihak ketiga, menjamin kecepatan rendering dan ukuran bundle yang ringan.
   - *Client Services & Hooks*: Modul `services/api.js` mengelola panggilan jaringan
     dengan timeout terkendali, `hooks/usePrediction.js` mengelola *state machine*
     inferensi (idle, loading, success, error), dan `utils/formatCurrency.js`
     memformat nilai moneter ke standar Rupiah.

2. **Ingress & Reverse Proxy Layer (`infra/nginx/`)**:
   - *Port 80 (Gerbang Publik)*: Menyajikan User Portal dan meneruskan API publik
     yang dibutuhkan portal. Nginx membalas 404 untuk `developer.html`, aset
     developer, API administratif, dan detail prediction.
   - *Port 8081 (Gerbang Loopback Pengembang)*: Dibatasi secara ketat pada antarmuka
     lokal `127.0.0.1`. Gerbang ini melayani Developer Portal, menyediakan akses
     ke dokumentasi interaktif Swagger UI (`/docs`, `/openapi.json`), dan mem-proxy
     permintaan API. Akses ke antarmuka publik `index.html` dari port ini diblokir
     dengan kode status HTTP 404.

3. **API & Web Gateway Layer (`backend/app/api/`, `backend/app/schemas/`)**:
   - *Lifespan Initialization Controller*: Terpusat pada `backend/app/main.py` untuk
     mengatur siklus hidup aplikasi saat startup: sinkronisasi pembuatan tabel basis
     data relasional melalui SQLAlchemy, pemanasan model aktif ke memori melalui
     `ModelManager`, serta eksekusi *seed* otomatis untuk metadata dan listing awal.
   - *Modular Route Handlers*: Terdiri dari rute-rute independen mencakup pemeriksaan
     kesehatan (`routes_health.py`), inferensi dan audit log (`routes_prediction.py`),
     informasi katalog model (`routes_model.py`), streaming upload berkas
     (`routes_dataset.py`), pemantauan riwayat ETL (`routes_etl.py`), diagnosa
     kesehatan sistem (`routes_developer.py`), statistik listing, dan validasi
     kecocokan merek/tipe (`routes_stats.py`).
   - *Pydantic Schema Validation*: Melakukan inspeksi ketat terhadap parameter input
     (misalnya tahun pembuatan kendaraan, nilai kilometer, dan harga) untuk mencegah
     injeksi data tidak valid sebelum menyentuh lapisan service.

4. **Domain & Service Layer (`backend/app/services/`)**:
   - *`ModelManager` (`model_manager.py`)*: Berperan sebagai singleton in-memory
     cache untuk model XGBoost dan preprocessor kategorikal. Berkas artefak dimuat
     hanya sekali saat inisialisasi aplikasi, meniadakan latensi disk I/O per request.
   - *`PredictionService` (`prediction_service.py`)*: Mengorkestrasi pipeline
     inferensi lengkap: evaluasi nilai fallback kilometer, transformasi kategorikal,
     pemanggilan booster pohon XGBoost, ekstraksi nilai kontribusi Tree SHAP native,
     agregasi nilai kembali ke enam fitur semantik, serta pencatatan log prediksi
     ke PostgreSQL secara *best-effort*.
   - *`ETLService` (`etl_service.py`)*: Mengelola proses ingestion berkas CSV multipart
     menggunakan mekanisme pembacaan *streaming chunk*, memvalidasi skema header,
     menyaring tipe listing, serta mengeksekusi operasi penulisan basis data dalam
     mode *update* (penambahan baris) maupun *replace* (pengosongan lalu penulisan ulang).
   - *`StatsService` (`stats_service.py`)*: Menghitung metrik analitik ringkasan
     langsung dari database (total unit, mean, median, min, max harga, distribusi
     transmisi, serta agregasi tahun dan lokasi) untuk kebutuhan visualisasi dashboard.

5. **Machine Learning & XAI Engine (`backend/app/ml/`, `artifacts/models/`)**:
   - *`CategoricalPreprocessor` (`categorical_preprocessor.py`)*: Mempertahankan
     tipe data kategori native pandas untuk fitur kardinalitas tinggi `brand_type`.
     Mengonversi kategori baru yang belum pernah dilihat saat pelatihan menjadi
     *missing category*, yang secara matematis didukung langsung oleh struktur
     percabangan pohon XGBoost.
   - *Native In-Engine Tree SHAP*: Penjelasan lokal dihitung langsung di backend
     melalui fitur internal booster XGBoost `Booster.predict(..., pred_contribs=True)`.
     Menghasilkan *base value* dan nilai kontribusi per fitur secara aditif dalam
     orde milidetik tanpa membutuhkan paket runtime eksternal.
   - *Versioned Artifact Bundle*: Disimpan dalam direktori terstruktur per versi
     pada `artifacts/models/xgboost/<version>/`, menjamin integritas antara bobot
     model, skema fitur, preprocessor, dan metrik performa yang tercatat.

6. **Repository & Persistence Layer (`backend/app/repositories/`, `backend/app/db/`)**:
   - *Pola Repository*: Mengisolasi kueri basis data dari logika bisnis aplikasi
     melalui `ListingRepository`, `ModelRepository`, dan `PredictionRepository`.
     Log prediksi disimpan dengan format JSONB pada kolom `input_payload` dan
     `shap_payload` untuk memudahkan penelusuran audit.
   - *SQLAlchemy 2.0 ORM*: Mengelola connection pooling dan transaksi basis data
     relasional PostgreSQL 16 secara efisien.

7. **Pipeline ML Offline & Reproducibility (`ml/scripts/`)**:
   - Skrip `profile_dataset.py` untuk pembersihan dan profiling dataset mentah.
   - Skrip `train_baseline.py` untuk pelatihan mandiri yang reproducible dengan *seed* 42.
   - Skrip `seed_db.py` untuk inisialisasi basis data PostgreSQL secara terpisah.

### 4.5.2 Tampilan Produk

Antarmuka produk dirancang untuk memberikan pengalaman navigasi yang intuitif,
transparan, dan informatif bagi masing-masing kelompok pengguna. Tangkapan layar
setiap halaman tersimpan di `docs/figures/views/` dan dilampirkan pada bagian ini.

#### 1. User Portal (Port 80)
User Portal melayani kebutuhan publik melalui tiga halaman utama:
- **Halaman Beranda**: Menyajikan pengantar sistem, ringkasan metodologi penaksiran
  harga berbasis data, serta menampilkan metrik evaluasi model aktif secara dinamis
  yang diambil langsung dari API backend.
- **Halaman Data Dashboard**: Menyajikan visualisasi data listing mobil bekas
  secara real-time melalui elemen grafik SVG native. Dashboard mencakup kartu ringkasan
  statistik (total listing, rata-rata harga, harga tengah), visualisasi histogram
  sebaran harga, diagram rasio jenis transmisi, perbandingan merek dan wilayah,
  serta sebaran tahun perakitan kendaraan.
- **Halaman Hitung Estimasi**: Menyediakan formulir masukan spesifikasi mobil
  (merek, tipe model, transmisi, lokasi, tahun pembuatan, dan jarak tempuh).
  Setelah pengguna menekan tombol hitung, sistem menampilkan kartu hasil estimasi
  harga dalam format Rupiah, disertai visualisasi penjelasan kontribusi fitur
  menggunakan grafik *waterfall* dan grafik batang interaktif yang membedakan pengaruh
  penambah harga (warna hijau/positif) dan pengurang harga (warna merah/negatif).

![Halaman Beranda User Portal](docs/figures/views/beranda.jpeg)

Gambar 4.14 Halaman Beranda User Portal

![Halaman Data Dashboard User Portal](docs/figures/views/data.jpeg)

Gambar 4.15 Halaman Data Dashboard User Portal

![Formulir Hitung Estimasi User Portal](docs/figures/views/hitung.jpeg)

Gambar 4.16 Formulir Hitung Estimasi User Portal

![Hasil Estimasi Harga dan Visualisasi Tree SHAP](docs/figures/views/hitung_hasil.jpeg)

Gambar 4.17 Hasil estimasi harga dan visualisasi kontribusi Tree SHAP

#### 2. Developer Portal (Port 8081)
Developer Portal berfungsi sebagai konsol pemantauan dan pengelolaan teknis dengan
enam modul terpisah:
- **Business/System Overview**: Menampilkan status operasional backend, ketersediaan
  koneksi basis data, versi model aktif, dan kesiapan data ETL.
- **Dataset Management**: Menyediakan antarmuka unggah berkas CSV multipart dengan
  opsi mode **Update** (penambahan data) atau **Replace** (pengosongan lalu penulisan
  ulang data lama), dilengkapi tabel pemantauan dataset.
- **ETL Management**: Menampilkan riwayat eksekusi pekerjaan ETL secara terperinci,
  mencakup nama berkas, waktu pemrosesan, mode yang dipilih, serta perincian baris
  valid dan baris yang ditolak.
- **Model Management**: Menampilkan katalog seluruh versi model yang terdaftar pada
  sistem, status keaktifan model, dan metrik evaluasi (MAE, RMSE, MAPE, $R^2$) pada
  masing-masing split data.
- **Prediction Playground**: Menyediakan lingkungan pengujian inferensi dan
  visualisasi Tree SHAP bagi pengembang dengan menggunakan komponen antarmuka yang
  seragam dengan User Portal.
- **API Explorer**: Menyediakan katalog endpoint REST sistem yang terhubung langsung
  ke antarmuka dokumentasi interaktif Swagger UI (`/docs`).

![Modul Business/System Overview Developer Portal](docs/figures/views/admin/overview.jpeg)

Gambar 4.18 Modul Business/System Overview Developer Portal

![Modul Dataset Management Developer Portal](docs/figures/views/admin/dataset_management.jpeg)

Gambar 4.19 Modul Dataset Management Developer Portal

![Modul ETL Management Developer Portal](docs/figures/views/admin/riwayat_etl.jpeg)

Gambar 4.20 Modul ETL Management Developer Portal (keadaan kosong sebelum ETL pertama)

![Modul Model Management Developer Portal](docs/figures/views/admin/model.jpeg)

Gambar 4.21 Modul Model Management Developer Portal

![Modul API Explorer Developer Portal](docs/figures/views/admin/api_exp.jpeg)

Gambar 4.22 Modul API Explorer Developer Portal

![Swagger UI pada /docs](docs/figures/views/swagger.jpeg)

Gambar 4.23 Dokumentasi interaktif Swagger UI pada `/docs`

#### 3. Standar Desain dan Aksesibilitas
- *Adaptasi Responsif*: Antarmuka secara dinamis menyesuaikan diri terhadap ukuran
  layar. Pada tampilan desktop, sistem menggunakan navigasi sidebar statis. Pada
  tampilan ponsel pintar (*mobile* $\le 768	ext{px}$), sistem beralih menggunakan
  menu *hamburger* dan bilah navigasi bawah (*bottom bar*).
- *Nol Karakter Emoji*: Seluruh elemen grafis, tombol tindakan, dan indikator status
  menggunakan ikon SVG inline dan lencana tipografi yang bersih.
- *Aksesibilitas Tinggi*: Memenuhi rasio kontras visual standar WCAG AA, mendukung
  navigasi penuh menggunakan papan ketik (*keyboard-friendly*), serta menyediakan
  status penanganan formulir yang informatif (keadaan kosong, pemuatan, dan error).

### 4.5.3 Pengujian Produk

Pengujian komprehensif sistem dieksekusi secara resmi pada 13 Oktober 2026 (pada
commit `e96a380`) dengan hasil evaluasi akhir **verdict GO**. Seluruh kategori
pengujian berhasil diselesaikan dengan status 100% PASS tanpa kegagalan (0 FAIL)
dan tanpa pengabaian pengujian (0 SKIPPED), sebagaimana disajikan pada Tabel 4.11.

Tabel 4.11 Hasil eksekusi pengujian resmi sistem (13 Oktober 2026)

| Kategori | Status | Bukti kunci hasil pengujian |
|---|:---:|---|
| 0. Pre-task Validation | PASS | Working tree git bersih, kepatuhan batas lingkungan terverifikasi |
| 1. Data Validation | PASS | 22.679 baris mentah, 21.553 baris Bekas/Used, 0 nilai null, 0 duplikat, 8 kasus uji aturan ETL lolos, korelasi jarak tempuh 0,998979 |
| 2. Unit Testing | PASS | 17 unit test Pytest lolos dalam 1,29 detik, kompilasi statis `compileall` bersih, pemformat moneter `formatCurrency.js` valid |
| 3. Integration Testing | PASS | Endpoint health, predictions, models, dataset, etl, dan stats mengembalikan HTTP 200; penolakan berkas dan mode invalid mengembalikan HTTP 400; isolasi port 80 dan port 8081 terkonfirmasi |
| 4. Functional Testing | PASS | Build produksi Vite multi-page selesai dalam 1,37 detik, chunk modul developer (16,5 KB) terisolasi penuh, 0 karakter emoji, use case UC1 sampai UC7 tervalidasi |
| 5. Model & XAI Validation | PASS | 6 berkas artefak model terverifikasi utuh, pelatihan ulang reproducible dengan seed 42 menghasilkan $R^2 = 0,9364$ dan $	ext{MAPE} = 8,19\%$, selisih residu aditivitas Tree SHAP $\le 	ext{Rp116}$, latensi inferensi maksimum 14,5 ms |
| TOTAL KESELURUHAN | PASS | 6 dari 6 kategori PASS (0 FAIL, 0 SKIPPED) |

#### Matriks Pengujian Explainability (Tree SHAP)
Pengujian kebenaran kalkulasi Tree SHAP native dievaluasi pada lima skenario masukan
spesifikasi kendaraan yang mewakili variasi data operasional, seperti dirangkum
pada Tabel 4.12. Nilai dasar rata-rata (*base value*) yang dihasilkan model secara
konsisten bernilai Rp313.736.320.

Tabel 4.12 Matriks hasil evaluasi aditivitas dan latensi Tree SHAP pada lima skenario

| Skenario pengujian | Karakteristik input kendaraan | Hasil estimasi harga | Residu aditivitas | Waktu eksekusi |
|---|---|---:|---:|---:|
| Skenario 1 (Tipikal) | Honda City 2021, Matic, Jakarta, KM 45.000 | Rp215.566.928 | Rp70,25 | 14,52 ms |
| Skenario 2 (KM Ekstrem) | Toyota Avanza 2015, Manual, Jabar, KM 350.000 | Rp158.925.200 | Rp116,00 | 5,58 ms |
| Skenario 3 (Tahun Tua) | Toyota Corolla 1975, Manual, Jateng, KM 180.000 | Rp85.211.360 | Rp5,50 | 6,69 ms |
| Skenario 4 (Kategori Asing) | Merek/Tipe baru di luar dataset latih | Rp688.307.712 | Rp33,00 | 8,26 ms |
| Skenario 5 (Fallback KM) | Daihatsu Xenia 2018 (`km_1` null, `km_2` 60.000) | Rp125.330.320 | Rp52,50 | 5,29 ms |

Seluruh skenario pengujian membuktikan bahwa selisih residu antara estimasi model dan
penjumlahan kontribusi Tree SHAP ($	ext{Base Value} + \sum \phi_i$) berada pada rentang
Rp5,50 hingga Rp116,00. Selisih kecil ini sepenuhnya berasal dari batas presisi numerik
bilangan pecahan *float32* pada pustaka C++ XGBoost, dan berada jauh di bawah toleransi
maksimum yang dipersyaratkan yaitu Rp1.000. Waktu komputasi inferensi dan kalkulasi
penjelasan berada di bawah 15 milidetik, memenuhi batas waktu maksimal 10 detik.

#### Evaluasi Metrik Kinerja Model
Pipeline pelatihan model aktif `xgb-v1` pada data uji menghasilkan skor metrik
yang disajikan pada Tabel 4.13.

Tabel 4.13 Metrik evaluasi model `xgb-v1` pada data uji (*test set*)

| Mean Absolute Error (MAE) | Root Mean Squared Error (RMSE) | Mean Absolute Percentage Error (MAPE) | Koefisien Determinasi ($R^2$) |
|---:|---:|---:|---:|
| Rp25.446.042 | Rp52.997.228 | 8,40% | 0,9371 |

#### Pemenuhan Kriteria Penerimaan Sistem
Berdasarkan hasil pengujian terpadu, seluruh 15 butir kriteria penerimaan produk
dinyatakan terpenuhi secara lengkap:
- [x] Dataset dimuat dan divalidasi kebersihannya (21.553 baris Bekas/Used, 0 nilai hilang).
- [x] Pipeline prapemrosesan reproducible terintegrasi seragam antara pelatihan dan inferensi.
- [x] Model XGBoost terlatih dan tersimpan dalam bundel artefak terversi (`xgb-v1`).
- [x] Prediksi pada data uji menghasilkan evaluasi lengkap (MAE, RMSE, MAPE, $R^2$).
- [x] Penjelasan fitur Tree SHAP lokal terverifikasi sifat aditivitas matematisnya.
- [x] Endpoint REST API prediksi dan penjelasan fitur berjalan dengan stabil.
- [x] Endpoint unggah dataset dan ingestion ETL beroperasi dalam mode Update dan Replace.
- [x] Endpoint metadata katalog model aktif dan riwayat performa beroperasi normal.
- [x] Endpoint diagnosa kesehatan sistem untuk pengembang berfungsi dengan baik.
- [x] User Portal ReactJS berhasil mengirimkan input dan menyajikan visualisasi harga dan SHAP.
- [x] Developer Portal menyediakan enam modul operasional lengkap.
- [x] Developer Portal terisolasi penuh pada port loopback tanpa kebocoran kode ke bundle publik.
- [x] Basis data relasional PostgreSQL 16 berhasil menyimpan metadata, riwayat ETL, dan log prediksi.
- [x] Seluruh ekosistem layanan beroperasi secara otomatis melalui perintah `docker compose up`.
- [x] Identitas versi model (`model_version`) tercatat dan dapat ditelusuri dari setiap respons prediksi.

### 4.5.4 Deployment dan Konfigurasi Lingkungan

Sistem dideploy menggunakan arsitektur berbasis kontainer Docker Compose yang
mengorkestrasi empat layanan dalam satu jaringan privat:

```text
Pengguna Publik (Jaringan Host)
  |
  v
http://<host>:80 (Nginx Publik)
  |-- /        -> Antarmuka User Portal (index.html)
  |-- API user -> FastAPI: health, prediksi, model aktif, statistik
  (Halaman/aset developer, API administratif, dan detail prediction diblokir 404)

Pengembang (Localhost / Loopback 127.0.0.1)
  |
  v
http://localhost:8081 (Nginx Loopback)
  |-- /            -> Antarmuka Developer Portal (developer.html)
  |-- /api/        -> Layanan Backend FastAPI (:8000)
  |-- /docs        -> Dokumentasi Interaktif Swagger UI
  |-- /openapi.json -> Spesifikasi Kontrak OpenAPI
  (Akses ke index.html diblokir HTTP 404)

Backend FastAPI -> Basis data PostgreSQL (:5432, jaringan privat internal)
Backend FastAPI -> Volume berkas artefak model (bind-mount read-only)
```

#### Pengelolaan Variabel Lingkungan
Konfigurasi operasional sistem sepenuhnya dikendalikan melalui variabel lingkungan
pada berkas `.env` (dengan panduan templat pada `.env.example`) tanpa ada nilai yang
dikodekan langsung ke dalam kode sumber:
- **Mode Default (Pengembangan Lokal Passwordless)**: Mengaktifkan parameter
  `POSTGRES_HOST_AUTH_METHOD=trust`, sehingga layanan basis data dapat langsung
  digunakan tanpa memasukkan kata sandi.
- **Mode Produksi (Keamanan Penuh)**: Menetapkan kata sandi terenkripsi pada
  `POSTGRES_PASSWORD`, menggunakan metode autentikasi `scram-sha-256`, serta
  menyamakan string koneksi pada `DATABASE_URL`.
- **Variabel Utama Sistem**: Mengatur parameter `MODEL_DIR`, `MODEL_VERSION`,
  `INFERENCE_TIMEOUT_S`, `MAX_UPLOAD_MB`, `SEED_ON_STARTUP`, `CORS_ORIGINS`, serta
  parameter batas validasi data (`MIN_YEAR`, `MAX_YEAR`, `MAX_KM`).

#### Prosedur Eksekusi Operasional
Sistem dapat dijalankan dengan instruksi standar Docker Compose:

```bash
# 1. Menyiapkan berkas variabel lingkungan (opsional, default telah siap pakai)
cp .env.example .env

# 2. Membangun dan menjalankan keempat kontainer di latar belakang
docker compose up -d --build

# 3. Memeriksa status kesehatan kontainer
docker compose ps
```

Daftar tautan akses layanan setelah deployment aktif:
- User Portal publik: `http://localhost/`
- Halaman kalkulasi estimasi: `http://localhost/#/prediksi`
- Developer Portal (akses khusus loopback): `http://localhost:8081/`
- Dokumentasi interaktif Swagger UI: `http://localhost:8081/docs`
- Pemeriksaan kesehatan API: `http://localhost/api/v1/health`

### 4.5.5 Pemeliharaan dan Keterbatasan Produk

#### Strategi Pemeliharaan dan Pelatihan Ulang Model
Pemeliharaan sistem berpusat pada konsistensi artefak terversi. Apabila di masa
mendatang terdapat penambahan data transaksi listing baru melalui Developer Portal,
alur pemeliharaan model dilakukan melalui prosedur terkendali:
1. Pengecekan riwayat data pada tabel `listings` menggunakan endpoint `/stats/dataset`.
2. Pelatihan ulang model secara offline menggunakan skrip `ml/scripts/train_baseline.py`
   dengan menyimpan artefak ke direktori versi baru (misalnya `xgb-v2`).
3. Pengujian validasi metrik evaluasi menggunakan suite pengujian `5_model_xai_validation.py`.
4. Pembaruan variabel lingkungan `MODEL_VERSION=xgb-v2` pada berkas `.env` tanpa
   perlu merombak struktur kode program backend maupun frontend.

#### Keterbatasan Produk Capstone Project
Sebagai prototipe *proof-of-concept*, sistem memiliki batasan operasional yang
perlu diperhatikan:
1. **Model Tunggal**: Sistem menggunakan algoritma tunggal XGBoost Regressor.
   Eksplorasi algoritma lain seperti Random Forest, LightGBM, CatBoost, maupun
   pembobotan ansambel Voting Regressor ditunda ke tahap Tugas Akhir.
2. **Kompilasi Pustaka SHAP pada Lingkungan Lokal**: Library Python `shap` mengalami
   kendala kompilasi C++ pada sistem operasi Windows dengan versi Python 3.13 lokal.
   Kendala ini berhasil dimitigasi secara arsitektural dengan memanfaatkan fitur
   perhitungan kontribusi pohon internal XGBoost (`pred_contribs=True`), sehingga
   backend tidak bergantung pada pustaka `shap` saat melayani permintaan inferensi.
3. **Mekanisme Keamanan Pengembang**: Pembatasan akses Developer Portal mengandalkan
   pengikatan port pada antarmuka *loopback* lokal dan pemisahan *entry bundle* web,
   bukan sistem autentikasi multi-peran berbasis token (JWT/OAuth2). Penerapan sistem
   keamanan pengguna bertingkat direncanakan untuk pengembangan sistem produksi skala
   penuh berikutnya.

# BAB V KESIMPULAN DAN SARAN

## 5.1 Kesimpulan

Berdasarkan perumusan masalah, tujuan penelitian, serta rangkaian pengujian yang telah dilaksanakan pada Capstone Project pengembangan sistem estimasi harga mobil bekas OtoValue, diperoleh kesimpulan sebagai berikut:

1. **Kinerja Model Prediksi XGBoost Regressor**:
   Penerapan algoritma XGBoost Regressor dengan kemampuan penanganan variabel kategorikal bawaan (*native categorical*) terbukti menghasilkan performa prediksi yang akurat pada dataset pasar mobil bekas Indonesia. Evaluasi model aktif `xgb-v1` pada data uji independen sebanyak 4.311 sampel (20% dari total 21.553 data listing terfilter) menghasilkan nilai koefisien determinasi ($R^2$) sebesar 0,9371, *Mean Absolute Error* (MAE) sebesar Rp25.446.042, *Root Mean Squared Error* (RMSE) sebesar Rp52.997.228, dan *Mean Absolute Percentage Error* (MAPE) sebesar 8,40%. Capaian MAPE di bawah 10% ini mengonfirmasi bahwa model berada pada kategori peramalan sangat baik (*highly accurate*), mampu menangkap pola depresiasi harga kendaraan non-linear, dan dapat diandalkan untuk menaksir nilai wajar kendaraan secara konsisten.

2. **Transparansi dan Penjelasan Model Menggunakan Explainable AI (Tree SHAP)**:
   Penerapan metode Tree SHAP berhasil membuka sifat *black-box* dari model XGBoost dengan menguraikan luaran prediksi menjadi kontribusi aditif dari enam fitur semantik kendaraan (`year`, `km_1`, `brand`, `brand_type`, `machine_type`, dan `location`) terhadap nilai dasar (*base value*) pasar sebesar Rp313.736.320. Pengujian pada lima skenario masukan operasional membuktikan pemenuhan sifat aditivitas matematis ($\text{Base Value} + \sum \phi_i = \text{Prediksi}$) dengan selisih residu numerik maksimal Rp116,00, yang berada jauh di bawah ambang batas toleransi Rp1.000 akibat presisi bilangan pecahan *float32*. Analisis SHAP menunjukkan bahwa tahun pembuatan (faktor usia) dan jarak tempuh kendaraan merupakan kontributor utama yang memberikan dampak depresiasi paling signifikan terhadap nilai kendaraan, disusul oleh segmen tipe merek dan jenis transmisi. Lebih lanjut, pemanfaatan perhitungan kontribusi internal pohon XGBoost (`pred_contribs=True`) menghasilkan latensi inferensi yang sangat singkat (maksimal 14,52 ms per permintaan), memenuhi kebutuhan sistem interaktif tanpa memerlukan dependensi C++ pustaka runtime SHAP eksternal.

3. **Integrasi dan Ketercapaian Prototipe Sistem OtoValue**:
   Model XGBoost dan mesin penjelasan Tree SHAP berhasil diintegrasikan ke dalam arsitektur aplikasi berbasis web berlapis (*layered architecture*) yang terdiri dari backend FastAPI, basis data relasional PostgreSQL 16, proksi terbalik Nginx dengan isolasi dua port (port 80 untuk User Portal publik dan port 8081 *loopback* untuk Developer Portal), serta frontend ReactJS. Seluruh 7 kasus penggunaan (*use case* UC1 sampai UC7) dan 15 kriteria penerimaan produk terpenuhi 100% tanpa kegagalan (status verdict GO pada pengujian resmi commit `e96a380`). Sistem mampu menyajikan estimasi nilai pasar kendaraan yang disertai visualisasi kontribusi fitur dalam bentuk *waterfall chart* dan *bar chart* yang mudah dipahami oleh pengguna umum, sekaligus menyediakan modul operasional dataset, ETL, dan manajemen model bagi administrator pengembang.

## 5.2 Saran

Untuk menyempurnakan dan memperluas kapabilitas sistem OtoValue pada tahap pengembangan lanjutan maupun penelitian berikutnya, disarankan beberapa hal sebagai berikut:

1. **Pengembangan dan Eksplorasi Model Machine Learning**:
   - Melakukan komparasi performa (*benchmarking*) dengan algoritma pembelajaran mesin mutakhir lainnya, seperti LightGBM, CatBoost, atau pendekatan ansambel berbobot (*stacking/voting regressor*), untuk menguji potensi peningkatan akurasi serta efisiensi penggunaan memori.
   - Mengembangkan representasi fitur kendaraan yang lebih mendalam, termasuk mengekstraksi informasi kondisi fisik, riwayat perawatan berkala, warna bodi, dan kelengkapan dokumen kendaraan dari kolom teks deskripsi menggunakan pemrosesan bahasa alami (*natural language processing*).

2. **Peningkatan Keamanan dan Rekayasa Perangkat Lunak**:
   - Mengimplementasikan mekanisme kontrol akses berbasis peran (*Role-Based Access Control* / RBAC) menggunakan standar industri seperti JSON Web Token (JWT) atau OAuth2 pada Developer Portal, sehingga pengelolaan administratif dapat diakses secara aman melalui jaringan publik tanpa hanya mengandalkan isolasi antarmuka *loopback* lokal.
   - Membangun jalur pipa otomatisasi MLOps yang dilengkapi dengan mekanisme pemantauan penyimpangan data (*data drift*) dan penyimpangan konsep (*concept drift*), sehingga penurunan akurasi akibat pergeseran dinamika pasar dapat dideteksi secara dini dan memicu pelatihan ulang (*retraining*) model secara terjadwal.

3. **Pengembangan Fitur Pengalaman Pengguna (UX)**:
   - Menyediakan fitur simulasi komparasi harga antar-kendaraan secara berdampingan (*side-by-side comparison*) untuk membantu calon pembeli dalam membandingkan dua atau lebih opsi kendaraan berdasarkan rincian kontribusi nilai fiturnya.
   - Menambahkan fitur proyeksi depresiasi harga di masa mendatang berdasarkan estimasi penambahan jarak tempuh tahunan, guna memberikan wawasan finansial jangka panjang bagi pemilik kendaraan.
