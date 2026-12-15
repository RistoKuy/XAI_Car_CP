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
| [Fase 1: Analisis Kebutuhan](#fase-1-analisis-kebutuhan) | Prinsip estimasi + SHAP, dua aktor, use-case UC1-UC7 + sub UC8-UC10, batas scope |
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
- [BAB III: Metode Pengembangan](capstone.md#bab-iii-metode-pengembangan)
- [BAB IV: Gambaran Pengembangan Produk](capstone.md#bab-iv-gambaran-pengembangan-produk)
- [BAB V: Kesimpulan dan Saran](capstone.md#bab-v-kesimpulan-dan-saran)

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
| 3. API & WEB GATEWAY LAYER                                                       |
|    - Pengaturan siklus hidup aplikasi saat startup                               |
|    - Rute untuk pemeriksaan kesehatan, inferensi, katalog model,                 |
|      unggah berkas, riwayat ETL, dan diagnosa sistem                             |
|    - Validasi skema input sebelum diproses lapisan service                       |
+-----------------------------------------------------------------------------------+
                                         |  Panggilan
                                         v
+-----------------------------------------------------------------------------------+
| 4. DOMAIN & SERVICE LAYER                                                        |
|    - Manajemen model dan preprocessor (dimuat sekali saat startup)               |
|    - Alur inferensi: validasi, transformasi, prediksi, dan penjelasan SHAP       |
|    - Ingestion berkas CSV dengan validasi dan penulisan basis data               |
|    - Analisis statistik ringkasan untuk dashboard                                |
+-----------------------------------------------------------------------------------+
                         |                                   |
                         v                                   v
+--------------------------------------+  +-----------------------------------------+
| 5. MACHINE LEARNING & XAI            |  | 6. REPOSITORY & PERSISTENCE           |
|    - Pemrosesan kategorikal native   |  |    - Query basis data terisolasi        |
|    - Penjelasan fitur (Tree SHAP)    |  |    - Log prediksi untuk audit           |
|    - Artefak model terversi          |  |    - Basis data relasional PostgreSQL   |
+--------------------------------------+  +-----------------------------------------+
```

#### 1. Lapisan Frontend
Antarmuka dibangun dengan dua halaman terisolasi: User Portal untuk publik dan Developer Portal untuk pengelolaan teknis. Kode developer dikelola dalam bundle terpisah agar tidak bocor ke publik. Tampilan menyesuaikan diri dengan ukuran layar (desktop dan mobile). Komponen utama mencakup formulir kendaraan, kartu hasil estimasi, grafik air terjun SHAP, dan grafik batang. Dashboard data menampilkan distribusi metrik mobil bekas dengan visualisasi murni tanpa library grafik eksternal. Layanan klien mengelola panggilan API dengan timeout, siklus inferensi (siap, memuat, selesai, error), dan pemformatan nilai mata uang Rupiah.

#### 2. Lapisan Ingress & Reverse Proxy (`infra/nginx/`)
- **Port 80 (Public Gateway)**: Menyajikan User Portal (`index.html`) dan API publik yang dibutuhkan portal (`/health`, `POST /predictions`, `/models/active`, `/stats/dataset`, `/brand-types/compatibility`). Nginx membalas 404 untuk `developer.html`, aset developer, serta API administratif dan detail prediction.
- **Port 8081 (Loopback Developer Gateway)**: Dibatasi pada interface loopback `127.0.0.1`. Menyajikan Developer Portal (`developer.html`), Swagger UI (`/docs`, `/openapi.json`), dan seluruh API developer. Request ke `index.html` publik dibalas 404.

#### 3. Lapisan API & Web Gateway
Kontroler siklus hidup mengelola inisialisasi saat aplikasi mulai: memastikan tabel basis data terbentuk, memuat model aktif ke memori, dan menjalankan seed otomatis untuk metadata serta listing awal. Rute modular menyediakan pemeriksaan kesehatan, inferensi dan log audit, katalog model, unggah berkas, riwayat ETL, diagnosa sistem, statistik listing, dan validasi kecocokan merek/tipe. Validasi skema memeriksa parameter input (tahun, kilometer, harga) sebelum payload mencapai lapisan service, sehingga data di luar batas ditolak lebih awal.

#### 4. Lapisan Domain & Service
Lapisan ini mengatur logika bisnis: model dan preprocessor dimuat sekali saat startup tanpa pembacaan ulang disk per request. Alur inferensi dieksekusi melalui validasi input, transformasi data kategorikal, prediksi harga dengan XGBoost, ekstraksi penjelasan pohon native, agregasi kontribusi ke enam fitur, dan pencatatan log prediksi ke database tanpa menghambat respons pengguna. Ingestion berkas CSV diproses secara streaming dengan validasi header, pemfilteran listing, dan penulisan basis data dalam mode penambahan atau penggantian. Layanan statistik menghitung analitik ringkasan langsung dari database untuk dashboard. Job training diproses di luar request unggah, melatih dari snapshot, memeriksa artefak dan quality gate, lalu mencatat aktivasi model.

#### 5. Lapisan Machine Learning & XAI
Model menggunakan pemrosesan kategorikal native untuk fitur berkardinalitas tinggi seperti jenis kendaraan, menghindari ledakan dimensi One-Hot Encoding dan distorsi pengkodean ordinal. Kategori baru yang belum pernah dilihat saat pelatihan ditangani sebagai kategori hilang yang didukung langsung oleh algoritma pohon XGBoost. Penjelasan fitur dihitung di backend menggunakan fitur native pohon XGBoost, menghasilkan nilai dasar dan kontribusi per fitur secara aditif dalam hitungan milidetik tanpa perlu library eksternal saat runtime inferensi. Artefak model disimpan per versi dengan enam file lengkap: bobot model, state preprocessor, definisi fitur, skor evaluasi per split, parameter training, dan konfigurasi explainability.

#### 6. Lapisan Repository & Persistensi Data
Lapisan ini mengisolasi kueri basis data dari logika bisnis aplikasi. Pengambilan data listing, metadata versi model, dan log prediksi dielola secara terpisah. Log prediksi disimpan dengan format terstruktur untuk kemudahan penelusuran audit. Basis data relasional PostgreSQL 16 mengelola koneksi dan transaksi secara efisien. Terdiri dari 8 tabel: data, job ETL, listing, versi model, metrik model, prediksi, job training, dan aktivasi model.

#### 7. Pipeline ML Offline & Reproducibility
Skrip untuk pembersihan dan profiling dataset mentah, menganalisis korelasi redundansi jarak tempuh, memfilter baris listing bekas, dan mengekspor dataset bersih. Skrip pelatihan mandiri yang reproducible dengan pembagian data latih dan uji, pelatihan model, evaluasi metrik performa, dan pembuatan paket artefak terversi. Skrip populasi database untuk menginisialisasi metadata model, metrik evaluasi, dan listing data awal ke basis data.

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

Penjelasan lokal memakai kontribusi pohon native XGBoost, diagregasi kembali ke 6 fitur asli.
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
    layouts/               # DeveloperShell (portal developer)
    developer/             # devNav.js + main.jsx (entry developer)
    components/            # DesktopView, MobileView, VehicleForm, PredictionCard, ShapWaterfall, ShapBarChart, LoadingState
    pages/                 # Home, Prediction, DataDashboard + developer/ (6 modul)
    services/hooks/utils/  # api.js, usePrediction.js, useWindowSize.js, formatCurrency.js
  nginx.conf               # dua server: :80 user, :8081 developer (+ blokir silang)
  .dockerignore            # kecualikan node_modules dan dist dari build context
backend/                   # Layanan backend FastAPI berlayered
  app/                     # api/, core/, db/, ml/, repositories/, schemas/, services/, main.py, training_worker.py
  tests/                   # Suite unit test Pytest (SQLite)
testing/                   # Skrip pengujian flat (tanpa subdirektori)
  run_all.py               # master orchestrator (Suite 0-5)
  1_data_validation.py     # Suite 1: Data Validation & ETL Rules
  2_unit_testing.py        # Suite 2: Unit Testing & Static Analysis
  3_integration_testing.py # Suite 3: Integration Testing & Security Boundary
  4_functional_testing.py  # Suite 4: Functional Testing & Playwright E2E
  5_model_xai_validation.py # Suite 5: Model & XAI Validation
  test_prepare_deployment.py # Unit test preflight prepare_deployment.py
ml/                        # Pipeline ML offline (scripts/, notebooks/, experiments/)
data/                      # raw/, processed/ (regenerable, gitignored), snapshots/ (ETL)
artifacts/models/          # artifact versioned xgb-v1
infra/nginx/               # reverse proxy dua port (80 publik + 8081 loopback)
docs/
  figures/bab4/            # 24 diagram laporan (gambar-4-1..24-*.png) + 2 arsip-*.png
  views/                   # tangkapan layar User Portal + admin/ (Developer Portal)
prepare_deployment.py      # preflight deployment (env, data, artifact, docker)
docker-compose.yml
.env.example
requirements-test.txt      # dependensi Python untuk pengujian & Playwright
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

Pre-task: `git log -n 10 --oneline`, `git status --short`, `git diff --check`; baca `AGENTS.md`, `README.md`, `.env.example`, dan header `dataset.csv`. Pahami struktur stack: backend, skrip ML, frontend, artefak model, dan pengujian. Jangan `git commit` tanpa approval; jangan timpa artefak model baseline (retrain uji pakai direktori sementara); kunci env: tahun minimal/maksimal, batas kilometer, timeout inferensi, dan random seed.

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

### Footprint memori container

Warmup model membaca `model.json` (21 MB) dan menghasilkan alokasi sementara besar.
glibc menahan halaman yang sudah di-free sehingga RSS `backend` bertahan di sekitar
335 MiB. `release_freed_memory()` di `backend/app/core/memory.py` memanggil
`malloc_trim(0)` setelah lifespan startup selesai, sehingga halaman tersebut
dikembalikan ke OS.

Optimasi tambahan di `docker-compose.yml`, `backend/app/db/session.py`, dan
`backend/app/training_worker.py` (15 Des 2026):

- `training_worker`: menghapus import top-level `ModelManager` agar stack ML tidak
  dimuat saat idle, memindahkan validasi artifact ke subprocess singkat
  (`python -m app.training_worker --validate`), menghapus validasi duplikat, dan
  mengaktifkan `DB_USE_NULL_POOL=true` (`NullPool`) serta `MALLOC_ARENA_MAX=2`.
- `backend`: menyetel `MALLOC_ARENA_MAX=2` dan `OMP_NUM_THREADS=2`.
- `postgres`: menyetel `shared_buffers=32MB`, `work_mem=2MB`, dan `max_connections=30`.

Hasil `docker stats --no-stream` (idle stack, 15 Des 2026):

| Container | Sebelum | Sesudah | Perubahan |
|---|---:|---:|---:|
| `training_worker` | 157,3 MiB | 47,85 MiB | -109,45 MiB (-69,6%) |
| `backend` | 209,0 MiB | 146,9 MiB | -62,1 MiB (-29,7%) |
| `postgres` | 40,03 MiB | 15,29 MiB | -24,74 MiB (-61,8%) |
| `frontend` | 15,5 MiB | 12,89 MiB | -2,61 MiB |
| `nginx` | 13,02 MiB | 13,02 MiB | 0 MiB |
| **Total** | **434,85 MiB** | **235,95 MiB** | **-198,9 MiB (-45,7%)** |

Trim bergantung pada glibc (image `python:3.11-slim`); pada libc lain helper menjadi
no-op. Peak startup `backend` tetap memerlukan `mem_limit` minimal 512 MB.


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

