# Alur Program OtoValue

Dokumen ini mencatat alur eksekusi dari `docker compose up` sampai tombol `Hitung estimasi` menghasilkan respons API dan visualisasi SHAP. Semua referensi memakai format `file:line` sesuai implementasi saat ini.

## 1. Peta container

```mermaid
flowchart LR
  U["Browser pengguna"] -->|"HTTP port 80"| N["Nginx publik<br/>infra/nginx/nginx.conf"]
  D["Browser developer"] -->|"HTTP 127.0.0.1:8081"| N
  N -->|"/"| F["Frontend Nginx<br/>frontend:80"]
  N -->|"/api/"| B["FastAPI<br/>backend:8000"]
  N -->|"/docs dan /api/ port 8081"| B
  F --> S["Static React build<br/>index.html dan developer.html"]
  B --> P["PostgreSQL 16<br/>postgres:5432"]
  B --> A["Artefak model read-only<br/>/app/artifacts"]
```

Port 80 hanya melayani User Portal dan API publik. Port 8081 di-bind ke loopback host dan melayani Developer Portal, Swagger, serta API administratif.

## 2. Flowchart startup `docker compose up`

```mermaid
flowchart TD
  A["docker compose up"] --> B["Pull image postgres:16-alpine dan nginx:alpine"]
  A --> C["Build backend dari backend/Dockerfile"]
  A --> D["Build frontend dari frontend/Dockerfile"]
  B --> E["PostgreSQL start"]
  E --> F{"Healthcheck pg_isready lolos?"}
  F -->|"Belum"| E
  F -->|"Ya"| G["Backend start"]
  C --> G
  G --> H["Lifespan: load preprocessing.joblib, model.json, metrics.json"]
  H --> I["Base.metadata.create_all"]
  I --> J["_ensure_etl_columns"]
  J --> K["ensure_active_version: Dataset, ModelVersion, ModelMetric"]
  K --> L{"Tabel listings kosong?"}
  L -->|"Ya"| M["Seed dari used_filtered.csv, fallback dataset.csv"]
  L -->|"Tidak"| N["Lewati seed"]
  M --> O["release_freed_memory"]
  N --> O
  O --> P["Backend siap menerima request"]
  D --> Q["Nginx frontend menyajikan hasil build"]
  Q --> R["Nginx publik start"]
  P --> R
```

Urutan detail:

| Urutan | Lokasi | Proses |
|---|---|---|
| 1 | `docker-compose.yml:4-18` | PostgreSQL start. Healthcheck `pg_isready` menentukan status sehat. |
| 2 | `docker-compose.yml:20-38` | Backend menunggu Postgres sehat, lalu start. Artefak model di-mount read-only pada `:33`. |
| 3 | `backend/Dockerfile:1-9` | Image Python 3.11 menjalankan `uvicorn app.main:app` pada port 8000. |
| 4 | `backend/app/main.py:38-51` | Lifespan startup: load model (`:40`), buat tabel (`:41`), kolom ETL (`:42`), model aktif (`:45`), seed (`:47`), trim memori (`:50`). |
| 5 | `backend/app/services/model_manager.py:16-24` | Muat `preprocessing.joblib`, `model.json`, dan `metrics.json` sekali saat startup. |
| 6 | `backend/app/repositories/model_repository.py:13-42` | Pastikan metadata dataset, versi model, dan metrik tersimpan. |
| 7 | `backend/app/services/stats_service.py:42-52` | Seed listing hanya bila tabel kosong. |
| 8 | `backend/app/repositories/listing_repository.py:33-50` | Filter `Bekas`/`Used`, insert batch 2000 baris. |
| 9 | `frontend/Dockerfile:1-11` | Build React dengan Node 22, salin `dist` ke Nginx Alpine. |
| 10 | `docker-compose.yml:46-57` | Nginx publik start pada port 80 dan loopback 8081. |

Compose tidak melatih model. Artefak 6 file di `artifacts/models/xgboost/xgb-v1/` dibuat offline oleh `ml/scripts/train_baseline.py`.

## 3. Flowchart request prediksi

```mermaid
flowchart TD
  A["User klik Hitung estimasi"] --> B["VehicleForm submit"]
  B --> C{"Validasi field lolos?"}
  C -->|"Tidak"| C1["Tampilkan error dan fokus field pertama"]
  C -->|"Ya"| D["Susun payload dan bersihkan prefiks merek"]
  D --> E["GET /api/v1/brand-types/compatibility"]
  E --> F["Nginx port 80 proxy /api/"]
  F --> G["FastAPI routes_stats"]
  G --> H["stats_service + listing_repository"]
  H --> I{"Pasangan dikenal dengan merek lain?"}
  I -->|"Ya"| I1["Tolak submit, tampilkan error brand_type"]
  I -->|"Tidak"| J["POST /api/v1/predictions"]
  J --> K["FastAPI routes_prediction"]
  K --> L["Validasi Pydantic"]
  L -->|"Invalid"| L1["HTTP 422"]
  L -->|"Valid"| M["Threadpool + timeout inference"]
  M --> N["prediction_service.predict"]
  N --> O["CategoricalPreprocessor"]
  O --> P["DMatrix enable_categorical"]
  P --> Q["XGBoost predict harga"]
  Q --> R["XGBoost pred_contribs SHAP"]
  R --> S["Agregasi SHAP ke 6 fitur"]
  S --> T["Clamp harga minimal 0"]
  T --> U["Simpan Prediction JSONB best-effort"]
  U --> V["Response JSON"]
  V --> W["UI render PredictionCard, ShapWaterfall, ShapBarChart"]
```

Port 80 memblokir `GET /api/v1/predictions/{id}` melalui `infra/nginx/nginx.conf:36-38`. Endpoint tersebut tetap tersedia di port developer 8081.

## 4. Urutan file dari browser ke API

| Urutan | Lokasi | Peran |
|---|---|---|
| 1 | `infra/nginx/nginx.conf:3-54` | Server port 80. |
| 2 | `infra/nginx/nginx.conf:48-53` | Proxy `/` ke `frontend:80`. |
| 3 | `frontend/nginx.conf:3-27` | Sajikan `index.html`, blokir aset developer. |
| 4 | `frontend/src/main.jsx:6-10` | Mount React ke `#root`. |
| 5 | `frontend/src/App.jsx:11-19` | Baca hash route, `#/prediksi` membuka halaman prediksi. |
| 6 | `frontend/src/components/DesktopView.jsx:38-40` | Render `PageContent`. |
| 7 | `frontend/src/components/PageContent.jsx:5-8` | Pilih halaman `Prediction`. |
| 8 | `frontend/src/pages/Prediction.jsx:8-35` | Render form dan slot hasil. |
| 9 | `frontend/src/components/VehicleForm.jsx:74-107` | Submit, validasi, cek kompatibilitas, kirim payload. |
| 10 | `frontend/src/services/api.js:41-43` | Panggil endpoint kompatibilitas dan prediksi. |
| 11 | `frontend/src/hooks/usePrediction.js:10-27` | State `loading`, `success`, `error`. |
| 12 | `infra/nginx/nginx.conf:40-46` | Proxy `/api/` ke `backend:8000`. |
| 13 | `backend/app/main.py:59-65` | Pasang router dengan prefiks `/api/v1`. |
| 14 | `backend/app/api/routes_prediction.py:17-28` | Handler `POST /predictions`, timeout, threadpool. |
| 15 | `backend/app/schemas/prediction.py:9-35` | Validasi input dan fallback kilometer. |
| 16 | `backend/app/services/prediction_service.py:12-32` | Orkestrasi prediksi, SHAP, log, response. |
| 17 | `backend/app/services/model_manager.py:26-44` | Transformasi, prediksi XGBoost, agregasi SHAP. |
| 18 | `backend/app/ml/categorical_preprocessor.py:24-30` | Kategori native, nilai asing menjadi `pd.NA`. |
| 19 | `backend/app/repositories/prediction_repository.py:8-15` | Simpan log prediksi. |
| 20 | `backend/app/db/models.py:83-91` | Tabel `predictions` dengan payload JSONB. |

## 5. Detail fase form

| Urutan | Lokasi | Proses |
|---|---|---|
| 1 | `VehicleForm.jsx:74-82` | `preventDefault`, validasi, fokus ke error pertama. |
| 2 | `VehicleForm.jsx:27-44` | Cek field wajib, tahun, minimal satu KM, bilangan bulat non-negatif. |
| 3 | `VehicleForm.jsx:84-92` | Bentuk payload. KM kosong menjadi `null`. |
| 4 | `VehicleForm.jsx:19-25` dan `:129` | Hapus prefiks merek dari kolom tipe. |
| 5 | `VehicleForm.jsx:93-100` | Cek pasangan merek/tipe. Mismatch menghentikan submit. Tipe asing tetap lolos. |
| 6 | `backend/app/repositories/listing_repository.py:75-90` | Normalisasi nama, hapus prefiks merek, cocokkan tipe penuh atau awalan pada batas kata. |

## 6. Detail fase API

| Urutan | Lokasi | Proses |
|---|---|---|
| 1 | `backend/app/api/routes_prediction.py:17-28` | Timeout `INFERENCE_TIMEOUT_S`, kerja sinkron di threadpool, 504 bila lewat batas. |
| 2 | `backend/app/schemas/prediction.py:9-31` | `extra="forbid"`, batas tahun 1930 sampai 2026, KM maksimum 1.000.000, minimal satu KM. |
| 3 | `backend/app/schemas/prediction.py:33-35` | `effective_km_1` memakai `km_1`, fallback ke `km_2`. |
| 4 | `backend/app/services/prediction_service.py:14-17` | Susun 6 fitur dan panggil model manager. |
| 5 | `backend/app/services/model_manager.py:30-34` | `DMatrix` kategorikal, prediksi harga, `pred_contribs=True`. |
| 6 | `backend/app/services/model_manager.py:35-43` | Pisahkan base value, agregasi SHAP per fitur, urutkan nilai absolut. |
| 7 | `backend/app/services/prediction_service.py:18` | Bulatkan dan clamp harga minimal 0. |
| 8 | `backend/app/services/prediction_service.py:22-28` | Simpan log best-effort. Kegagalan database tidak menggagalkan prediksi. |
| 9 | `backend/app/services/prediction_service.py:29-32` | Bentuk response prediksi dan explanation. |
| 10 | `backend/app/schemas/prediction.py:49-54` | Serialisasi `prediction_id`, `model_version`, `predicted_price`, `currency`, `explanation`. |

## 7. Detail fase render hasil

| Urutan | Lokasi | Proses |
|---|---|---|
| 1 | `frontend/src/hooks/usePrediction.js:18-20` | Simpan data dan set status `success`. |
| 2 | `frontend/src/pages/Prediction.jsx:29-35` | Render kartu harga, waterfall, dan bar chart. |
| 3 | `frontend/src/components/PredictionCard.jsx:10-12` | Tampilkan harga Rupiah dan versi model. |
| 4 | `frontend/src/components/ShapWaterfall.jsx:22-39` | Tampilkan base value dan kontribusi per fitur. |
| 5 | `frontend/src/components/ShapBarChart.jsx:12-20` | Urutkan fitur berdasarkan pengaruh absolut. |

## 8. Invariant yang dijaga

- Preprocessing training dan inference memakai objek yang sama dari `preprocessing.joblib`.
- Model hanya berjalan di backend. Browser tidak menerima artefak model.
- `brand_type` high-cardinality tetap kategorikal native, tanpa one-hot encoding.
- Kategori asing dipetakan ke missing category dan prediksi tetap berjalan.
- SHAP dihitung di dalam request flow, bukan analisis offline terpisah.
- Additivitas dijaga: `base_value + jumlah shap_value` mendekati `predicted_price`.
- `model_version` dikembalikan pada response dan dicatat pada baris `predictions`.
- Port 80 hanya membuka endpoint publik. API admin, katalog model, dan detail prediksi hanya lewat port 8081 loopback.
- Kegagalan simpan log prediksi tidak menggagalkan respons prediksi.

## 9. Titik gagal yang perlu diketahui

| Titik | Dampak | Lokasi |
|---|---|---|
| Artefak model tidak lengkap | Backend gagal start karena load model gagal | `backend/app/main.py:40`, `backend/app/services/model_manager.py:19-23` |
| Postgres belum sehat | Backend menunggu, container lain belum tentu siap | `docker-compose.yml:36-38` |
| Nginx start sebelum backend siap | 502 sementara beberapa detik pertama | `docker-compose.yml:55-57` |
| Inference melebihi timeout | HTTP 504 | `backend/app/api/routes_prediction.py:25-28` |
| Input di luar batas | HTTP 422 | `backend/app/schemas/prediction.py:20-31` |
| Pasangan merek/tipe tidak cocok | Submit dihentikan di frontend | `frontend/src/components/VehicleForm.jsx:95-100` |
| Database log gagal | Prediksi tetap dikembalikan tanpa log | `backend/app/services/prediction_service.py:22-28` |
| Request detail prediksi lewat port 80 | HTTP 404 | `infra/nginx/nginx.conf:36-38` |
