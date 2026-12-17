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
Saat ini, penentuan harga kendaraan bekas masih bertumpu pada penilaian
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

Gambar 4.1 memperlihatkan bagaimana seluruh komponen sistem saling terhubung. Pengguna umum dan pengembang mengakses sistem melalui Nginx yang berfungsi sebagai gerbang utama. Nginx menyajikan antarmuka portal dan meneruskan permintaan API ke backend FastAPI. Backend memproses data dengan model XGBoost dan menyimpan informasi ke basis data PostgreSQL. Seluruh komponen dijalankan dalam kontainer Docker yang diatur oleh Docker Compose.

## 4.2 Gambaran Sistem Dikembangkan

### 4.2.1 Fungsi Utama Produk

Sistem menyediakan tujuh fungsi utama (UC1 sampai UC7) yang melayani dua aktor,
yaitu User Umum dan Developer. UC1 dipakai bersama oleh kedua aktor: User Umum
membukanya dari menu Hitung Estimasi, Developer dari menu Playground. Tiga sub
use case melengkapi keterhubungan alur: UC8 Validasi Data dan UC9 Retraining Model
berelasi *include* dengan UC4 Data Management, serta UC5 Lihat Riwayat ETL juga
termasuk dalam UC4. UC10 Rollback ke Baseline berelasi *extend* dengan UC6.
Pemetaan use case disajikan pada Gambar 4.2.

```mermaid
flowchart LR
    U([User Umum])
    D([Developer])

    subgraph SYS[OtoValue]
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

Gambar 4.2 Fungsi utama produk dan sub use case pendukung

Gambar 4.2 memetakan tujuh fungsi utama (UC1 sampai UC7) beserta tiga sub use case pendukung (UC8 sampai UC10) yang dilayani oleh dua aktor, yaitu User Umum dan Developer. User Umum dapat menggunakan fungsi hitung estimasi dan melihat dashboard data. Developer memiliki akses ke fungsi hitung estimasi melalui Playground, mengelola data melalui Data Management, melihat riwayat ETL, melihat model dan metrik, serta menjelajahi API melalui Swagger. Tiga sub use case melengkapi alur: validasi data dan retraining model selalu berjalan di dalam Data Management, sedangkan riwayat ETL juga termasuk dalam Data Management. Rollback ke baseline memperluas fungsi melihat model dan metrik.

Rincian fungsionalitas dari setiap use case dijelaskan pada Tabel 4.1.

Tabel 4.1 Daftar fungsi utama produk

| Kode | Aktor | Fungsi | Relasi |
|---|---|---|---|
| UC1 | User Umum, Developer | Hitung estimasi harga melalui model XGBoost dan lihat penjelasan SHAP tiap fitur (User Umum dari menu Hitung Estimasi, Developer dari menu Playground) | - |
| UC2 | User Umum | Lihat dashboard statistik data listing | - |
| UC3 | Developer | Lihat overview sistem (backend, database, model, ETL) | - |
| UC4 | Developer | Mengelola data dan melatih ulang model melalui upload dataset CSV dengan mode Update atau Replace | *include* UC5, UC8, dan UC9 |
| UC5 | Developer | Lihat riwayat ETL | *include* pada UC4 |
| UC6 | Developer | Lihat model dan metrik per split | *extend* oleh UC10 |
| UC7 | Developer | Jelajahi API melalui Swagger UI | - |
| UC8 | Sistem (dipicu UC4) | Validasi header, tipe listing, tahun, kilometer, harga, dan kelengkapan field kategorikal sebelum baris disimpan | *include* pada UC4 |
| UC9 | Sistem (dipicu UC4) | Simpan snapshot dan latih ulang model versi berikutnya | *include* pada UC4 |
| UC10 | Developer | Kembalikan model aktif ke baseline xgb-v1 dan bersihkan versi lain | *extend* pada UC6 |

Diagram aktivitas UC1 sampai UC7 disajikan pada Gambar 4.3 sampai Gambar 4.9.
Tiga sub use case dijelaskan melalui diagram aktivitas tersendiri pada Gambar 4.10
sampai Gambar 4.12. Setiap diagram memakai swimlane aktor (`User / Developer`,
`User Umum`, `Developer`, atau `OtoValue`) untuk memisahkan tindakan pengguna dan
tindakan sistem. Diagram sekuens untuk UC8 sampai UC10 disajikan pada §4.4.3
bersama diagram sekuens alur utama.

#### Diagram aktivitas UC1: Hitung Estimasi Harga dan Penjelasan SHAP

```mermaid
swimlane-beta TB
    subgraph ACT["User / Developer"]
        A0((Mulai)):::start
        A1(Buka Portal dan Isi Data Mobil):::step
        A2(Klik Hitung Estimasi):::step
    end
    subgraph SYS["OtoValue"]
        D{Data Valid?}:::step
        S1(Tampilkan Pesan Error):::step
        S2(Hitung Estimasi dan SHAP):::step
        S3(Tampilkan Hasil Estimasi):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> A2 --> D
    D -- Tidak --> S1 --> A2
    D -- Ya --> S2 --> S3 --> E
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.3 Diagram aktivitas UC1, hitung estimasi harga dan penjelasan SHAP

Gambar 4.3 memperlihatkan Pengguna membuka portal dan mengisi data mobil, lalu menekan tombol hitung estimasi. Sistem memvalidasi data masukan; data tidak valid menampilkan pesan error dan mengembalikan ke formulir, sedangkan data valid dihitung estimasi harganya beserta penjelasan SHAP, lalu hasilnya ditampilkan kepada pengguna.

#### Diagram aktivitas UC2: Lihat Dashboard Data

```mermaid
swimlane-beta TB
    subgraph ACT["User Umum"]
        A0((Mulai)):::start
        A1(Buka Dashboard Data):::step
    end
    subgraph SYS["OtoValue"]
        S1(Ambil Statistik Listing):::step
        D{Data Tersedia?}:::step
        S2(Tampilkan Dashboard):::step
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

Gambar 4.4 memperlihatkan Pengguna membuka halaman dashboard data. Sistem mengambil statistik listing dari basis data; data berhasil dimuat ditampilkan dalam dashboard, sedangkan gagal dimuat menampilkan pesan error dan mengembalikan pengguna ke langkah sebelumnya.

#### Diagram aktivitas UC3: Lihat System Overview

```mermaid
swimlane-beta TB
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Overview Sistem):::step
    end
    subgraph SYS["OtoValue"]
        S1(Ambil Status Sistem):::step
        D{Status Tersedia?}:::step
        S2(Tampilkan Ringkasan):::step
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

Gambar 4.5 memperlihatkan Pengembang membuka halaman overview sistem. Sistem mengumpulkan status backend, basis data, model, dan ETL; status berhasil dimuat ditampilkan sebagai ringkasan sistem, sedangkan gagal dimuat menampilkan pesan error dan mengembalikan ke langkah sebelumnya.

#### Diagram aktivitas UC4: Data Management

```mermaid
swimlane-beta TB
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Unggah Berkas CSV):::step
        A2(Pilih Mode Update atau Replace):::step
    end
    subgraph SYS["OtoValue"]
        S1(Validasi Berkas dan Baris):::step
        D{Data Valid?}:::step
        S2(Tampilkan Pesan Error):::step
        S3(Simpan Data dan Buat Job Training):::step
        S4(Tampilkan Ringkasan):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> A2 --> S1 --> D
    D -- Tidak --> S2 --> A2
    D -- Ya --> S3 --> S4 --> E
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.6 Diagram aktivitas UC4, Data Management

Gambar 4.6 memperlihatkan Pengembang mengunggah berkas CSV dan memilih mode update atau replace. Sistem memvalidasi berkas dan baris data, menyimpan riwayat ETL, memvalidasi skema, dan melatih ulang model. Data tidak valid menampilkan pesan error dan mengembalikan ke formulir unggah, sedangkan data valid disimpan dan ringkasan ditampilkan.

#### Diagram aktivitas UC5: Lihat Riwayat ETL

```mermaid
swimlane-beta TB
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Riwayat ETL):::step
    end
    subgraph SYS["OtoValue"]
        S1(Ambil Daftar Job ETL):::step
        D{Data Tersedia?}:::step
        S2(Tampilkan Tabel Riwayat):::step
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

Gambar 4.7 Diagram aktivitas UC5, Lihat Riwayat ETL

Gambar 4.7 memperlihatkan Pengembang membuka halaman riwayat ETL. Riwayat ini termasuk dalam alur Data Management. Sistem mengambil daftar job ETL dari basis data; riwayat berhasil dimuat ditampilkan dalam tabel, sedangkan gagal dimuat menampilkan pesan error dan mengembalikan ke langkah sebelumnya.

#### Diagram aktivitas UC6: Lihat Model dan Metrik

```mermaid
swimlane-beta TB
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Model dan Metrik):::step
    end
    subgraph SYS["OtoValue"]
        S1(Ambil Versi Model dan Metrik):::step
        D{Data Tersedia?}:::step
        S2(Tampilkan Versi dan Metrik):::step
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

Gambar 4.8 memperlihatkan Pengembang membuka halaman model dan metrik. Sistem mengambil versi model dan metrik per split; data berhasil dimuat ditampilkan versi model dan metrik, sedangkan gagal dimuat menampilkan pesan error dan mengembalikan ke langkah sebelumnya.

#### Diagram aktivitas UC7: Jelajahi API via Swagger

```mermaid
swimlane-beta TB
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Swagger UI):::step
    end
    subgraph SYS["OtoValue"]
        D{Tersedia?}:::step
        S1(Tampilkan Dokumentasi API):::step
        S2(Tampilkan Pesan Error):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> D
    D -- Ya --> S1 --> E
    D -- Tidak --> S2 --> A1
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.9 Diagram aktivitas UC7, jelajahi API via Swagger

Gambar 4.9 memperlihatkan Pengembang membuka halaman Swagger UI. Sistem memeriksa ketersediaan Swagger UI; tersedia menampilkan dokumentasi endpoint dan skema, sedangkan tidak tersedia menampilkan pesan error dan mengembalikan ke langkah sebelumnya.

#### Diagram aktivitas UC8: Validasi Data

```mermaid
swimlane-beta TB
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Unggah Berkas CSV):::step
    end
    subgraph SYS["OtoValue"]
        S1(Baca Header Berkas):::step
        D{Header Lengkap?}:::step
        S2(Tampilkan Pesan Kolom Hilang):::step
        S3(Validasi Baris per Chunk):::step
        D2{Baris Valid?}:::step
        S4(Hitung Baris Ditolak):::step
        S5(Simpan Baris Valid):::step
        D3{Ada Baris Valid?}:::step
        S6(Tampilkan Pesan Tidak Ada Baris Valid):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> S1 --> D
    D -- Tidak --> S2 --> A1
    D -- Ya --> S3 --> D2
    D2 -- Tidak --> S4 --> S3
    D2 -- Ya --> S5 --> S3
    S3 -- Selesai --> D3
    D3 -- Tidak --> S6 --> E
    D3 -- Ya --> E
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.10 Diagram aktivitas UC8, Validasi Data

Gambar 4.10 memperlihatkan Pengembang mengunggah berkas CSV melalui Data Management. Sistem membaca header berkas dan menolak bila ada kolom wajib yang hilang. Setelah header lolos, sistem memvalidasi baris per chunk, menghitung baris yang ditolak, dan menyimpan baris yang valid. Bila tidak ada satu pun baris valid, sistem menampilkan pesan kesalahan agar dataset tidak berubah.

#### Diagram aktivitas UC9: Retraining Model

```mermaid
swimlane-beta TB
    subgraph ETL["Layanan ETL"]
        E0((Mulai)):::start
        E1(Simpan Listing Valid):::step
        E2(Tulis Snapshot Dataset):::step
        E3(Buat Job Training PENDING):::step
        E4(Commit Transaksi):::step
    end
    subgraph WRK["Training Worker"]
        W1(Ambil Job PENDING):::step
        W2(Jalankan Pelatihan Model):::step
        W3(Validasi Artifact dan Quality Gate):::step
        D{Gate Lolos dan Revisi Terbaru?}:::step
        W4(Tandai Gagal atau Ketinggalan):::step
        W5(Aktifkan Model Baru):::step
        E(((Selesai))):::stop
    end
    E0 --> E1 --> E2 --> E3 --> E4
    E4 --> W1 --> W2 --> W3 --> D
    D -- Tidak --> W4 --> E
    D -- Ya --> W5 --> E
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ETL fill:#fff,stroke:#111,stroke-width:2px
    style WRK fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.11 Diagram aktivitas UC9, Retraining Model

Gambar 4.11 memperlihatkan bahwa setelah data listing disimpan melalui Data Management, layanan ETL menulis snapshot dataset, membuat job training, dan mencatat transaksi. Worker mengambil job, menjalankan pelatihan model, lalu memvalidasi artifact dan quality gate. Bila gate lolos dan revisi dataset terbaru, model baru diaktifkan; jika tidak, job ditandai gagal atau ketinggalan sehingga model aktif tidak berubah.

#### Diagram aktivitas UC10: Rollback ke Baseline

```mermaid
swimlane-beta TB
    subgraph ACT["Developer"]
        A0((Mulai)):::start
        A1(Buka Model dan Isi Alasan):::step
        A2(Klik Kembalikan ke Baseline):::step
    end
    subgraph SYS["OtoValue"]
        S1(Cek Baseline):::step
        D{Baseline Valid?}:::step
        S2(Tampilkan Pesan Gagal):::step
        S3(Aktifkan Baseline):::step
        S4(Batalkan Job Training):::step
        S5(Hapus Artifact Versi Lain):::step
        S6(Tampilkan Status Model Aktif):::step
        E(((Selesai))):::stop
    end
    A0 --> A1 --> A2 --> S1 --> D
    D -- Tidak --> S2 --> E
    D -- Ya --> S3 --> S4 --> S5 --> S6 --> E
    classDef step fill:#7DD3FC,stroke:#0B3C5D,stroke-width:2px,color:#111,font-weight:bold
    classDef start fill:#111,stroke:#111,color:#fff,font-weight:bold
    classDef stop fill:#fff,stroke:#111,stroke-width:3px,color:#111,font-weight:bold
    style ACT fill:#fff,stroke:#111,stroke-width:2px
    style SYS fill:#fff,stroke:#111,stroke-width:2px
```

Gambar 4.12 Diagram aktivitas UC10, rollback ke baseline

Gambar 4.12 memperlihatkan Pengembang membuka halaman model, mengisi alasan, dan klik kembali ke baseline. Sistem memeriksa baseline; bila tidak valid, menampilkan pesan gagal dan proses berhenti. Bila valid, sistem mengaktifkan baseline, membatalkan job training, menghapus artifact versi lain, dan menampilkan status model aktif.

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

Batasan berikut menjaga ruang lingkup *proof-of-concept* tetap terkendali dan
fokus pada tujuan penelitian:

1. Model terfokus pada algoritma tunggal XGBoost Regressor. Pengujian komparasi
   multi-model seperti Random Forest, LightGBM, atau Voting Regressor berada di
   luar ruang lingkup Capstone Project dan direncanakan untuk tahap Tugas Akhir.
2. Penjelasan fitur menggunakan kontribusi pohon native XGBoost (*Tree SHAP
   in-engine*), bukan metode aproksimasi LIME atau library runtime SHAP eksternal
   saat melayani permintaan inferensi.
3. Baseline `xgb-v1` dilatih manual melalui skrip `ml/scripts/train_baseline.py`.
   Versi berikutnya (`xgb-v2` dan seterusnya) dijadwalkan otomatis oleh ETL yang
   berhasil, tetapi promosinya menunggu validasi artifact, quality gate, dan
   pemeriksaan revisi dataset pada proses retraining. Pelatihan tidak dapat
   dijalankan dari endpoint publik, dan model kandidat tidak pernah aktif tanpa
   melewati gate tersebut.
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
menjalankan lima kontainer Docker memiliki spesifikasi sebagai berikut:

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
| ML | XGBoost, pandas, NumPy, scikit-learn, Joblib | Pelatihan, inferensi, dan serialisasi |
| Pengujian | Pytest, Playwright (Python venv) | Unit test backend dan uji E2E browser |
| Basis data | PostgreSQL 16, SQLAlchemy 2.0 | Penyimpanan dan administrasi |
| Infrastruktur | Nginx Alpine, Docker Engine, Docker Compose v2 | Reverse proxy dan kontainerisasi |

### 4.3.3 Functional Requirement

### 4.3.3 Functional Requirement

Kebutuhan fungsional OtoValue mencakup fungsi-fungsi berikut:

1. Sistem memvalidasi data kendaraan yang dimasukkan pengguna sebelum menjalankan prediksi harga, termasuk merek, tipe merek, tipe mesin, lokasi, tahun kendaraan, dan jarak tempuh.
2. Sistem menghasilkan estimasi harga mobil bekas menggunakan model XGBoost serta menampilkan versi model dan mata uang yang digunakan.
3. Sistem menjelaskan hasil prediksi melalui SHAP dengan menampilkan nilai dasar dan kontribusi setiap fitur.
4. Sistem menyimpan catatan prediksi, termasuk data masukan dan hasil penjelasan SHAP, ke basis data tanpa menghambat proses utama.
5. Sistem menampilkan kembali detail hasil prediksi berdasarkan ID prediksi.
6. Sistem menampilkan informasi model yang sedang aktif beserta metrik evaluasi pada setiap pembagian data.
7. Sistem menampilkan daftar versi model yang tersedia beserta metriknya.
8. Sistem memvalidasi dan memproses unggahan berkas CSV dengan mode Update atau Replace.
9. Sistem menyediakan daftar dataset, detail dataset, dan riwayat pekerjaan ETL.
10. Sistem menampilkan ringkasan kondisi dan diagnostik sistem pada Developer Portal.
11. Sistem menyajikan statistik agregat data kendaraan untuk kebutuhan dashboard.
12. Sistem menyediakan pemeriksaan kesehatan layanan dan kesiapan model prediksi.
13. User Portal menampilkan formulir input kendaraan, kartu hasil estimasi harga, dan visualisasi SHAP.
14. Developer Portal menyediakan enam modul pengelolaan, yaitu Overview, Datasets, ETL, Models, Playground, dan API Explorer.
15. Sistem menampilkan status antrean retraining dan mengaktifkan versi baru setelah artefak serta quality gate lolos.
16. Sistem mengembalikan model aktif ke baseline `xgb-v1`, membatalkan job training, dan membersihkan artefak versi lain melalui port developer.

### 4.3.4 Non-Functional Requirement

Kebutuhan non-fungsional ditetapkan untuk menjaga konsistensi hasil prediksi, keamanan akses, dan kelancaran operasional sistem. Kebutuhan tersebut meliputi:

- **Reproducibility:** Proses pelatihan model menggunakan random seed 42 dan membagi data 80 persen untuk pelatihan serta 20 persen untuk pengujian. Konfigurasi pelatihan disimpan bersama artefak model yang memiliki versi.
- **Validasi Input:** Sistem membatasi tahun kendaraan pada rentang 1930 sampai 2026 dan jarak tempuh pada rentang 0 hingga 1.000.000 km. Harga hasil prediksi tidak boleh bernilai negatif. Batas tersebut dapat diatur melalui konfigurasi lingkungan.
- **Performa:** Proses inferensi memiliki batas waktu. Jika waktu tersebut terlampaui, sistem mengembalikan status HTTP 504.
- **Efisiensi:** Model prediksi dimuat satu kali ke dalam memori saat sistem pertama kali dijalankan agar proses estimasi berjalan cepat tanpa membaca ulang media penyimpanan.
- **Keamanan Jaringan:** Basis data tidak diekspos ke host publik, Developer Portal hanya diikat pada jaringan lokal komputer pengembang, dan Nginx memblokir akses silang antar portal dengan mengembalikan status HTTP 404.
- **Isolasi Rilis:** Modul pengembang tidak pernah masuk ke dalam frontend publik; unggahan diproses secara streaming tanpa memuat seluruh isi berkas ke RAM.
- **Usability:** Antarmuka menyesuaikan ukuran layar pada breakpoint 768 piksel, mendukung navigasi menggunakan keyboard, memenuhi standar kontras WCAG AA, dan bebas dari karakter emoji.
- **Pencatatan Sistem:** Log prediksi dicatat ke basis data secara best-effort, sehingga kegagalan pencatatan tidak menghambat proses utama atau respons kepada pengguna.
- **Portabilitas:** Seluruh layanan berjalan menggunakan docker compose up dan bergantung pada berkas konfigurasi .env.
- **Keandalan Artefak Model:** Berkas model dipasang pada kontainer backend dalam mode hanya baca untuk mencegah perubahan langsung terhadap artefak model selama sistem berjalan.

## 4.4 Solusi Ditawarkan

### 4.4.1 Solusi 1

Solusi yang dirancang adalah sistem pendukung keputusan estimasi harga mobil bekas
berbasis algoritma XGBoost Regressor dengan penjelasan terintegrasi (*Explainable AI*)
menggunakan Tree SHAP, yang disajikan melalui arsitektur aplikasi web portal ganda:

- Model prediksi memanfaatkan keunggulan XGBoost dalam mengelola fitur kategorikal
  secara native (`enable_categorical=true`). Karakteristik berkardinalitas tinggi
  seperti `brand_type` (mencapai 2.002 nilai unik) dipertahankan sebagai tipe data
  `pandas.Categorical` murni tanpa ekspansi One-Hot Encoding yang membebani dimensi.
- Penjelasan lokal dihitung menggunakan kontribusi pohon native XGBoost yang diagregasi kembali ke enam fitur
  semantik, menjaga aditivitas matematis dan selesai dalam hitungan milidetik.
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
| Explainability | Library Python `shap`, kontribusi pohon native XGBoost | Kontribusi native pohon XGBoost | Menjamin sifat aditif `base_value + sum(shap) = prediksi`, waktu inferensi dalam hitungan milidetik, dan meniadakan dependensi library eksternal saat runtime |
| Representasi kilometer | Mempertahankan `KM_1` dan `KM_2`, memilih satu fitur | Memilih `km_1` | `KM_1` dan `KM_2` memiliki nilai korelasi Pearson 0,999 sehingga bersifat redundan |
| Arsitektur portal | Aplikasi tunggal gabungan, portal terpisah | Dua portal terpisah | Mengisolasi akses fungsi publik dari fungsi administratif dan dataset, dengan Developer Portal diikat ke alamat lokal loopback |
| Pelatihan model | Pelatihan manual penuh, retraining otomatis tanpa gate, retraining otomatis dengan quality gate | Baseline `xgb-v1` manual dan versi berikutnya otomatis dengan quality gate | Baseline tetap reproducible, sedangkan versi baru hanya aktif setelah artifact valid, gate `R2`/`MAPE` lolos, dan revisi datasetnya terbaru |
| Fitur teks mentah | Mengekstrak teks deskripsi, mengecualikan teks mentah | Mengecualikan teks mentah | Menghindari risiko kebocoran data (*data leakage*) dan menjaga ruang lingkup model pada atribut kendaraan yang terukur |

### 4.4.3 Desain Produk Diusulkan

Desain arsitektur produk mengintegrasikan interaksi antara pengguna, gerbang
keamanan web, layanan backend, engine pembelajaran mesin, serta basis data
penyimpanan. Topologi arsitektur sistem digambarkan pada Gambar 4.13.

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
        WRK["Training Worker\n(pemrosesan job retraining)"]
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
    API --> WRK
    WRK --> DB
    WRK --> ART

    ART -.->|Load| PRE
```

Gambar 4.13 Ringkasan topologi sistem OtoValue

Gambar 4.13 memperlihatkan bagaimana sistem dibagi menjadi beberapa lapisan yang saling terhubung. Pengguna mengakses sistem melalui antarmuka portal di sisi klien. Permintaan diteruskan oleh gerbang Nginx ke backend, yang memproses data dan menjalankan model machine learning. Model dan penjelasan fitur diproses di dalam engine machine learning, sementara semua data disimpan dalam basis data. Artefak model disimpan dalam volume yang hanya bisa dibaca oleh backend. Sistem terdiri dari lapisan klien, gateway aplikasi, engine machine learning, dan penyimpanan data.

Untuk memperjelas urutan pertukaran pesan antar komponen dalam sistem, interaksi
antar layer dimodelkan menggunakan diagram sekuens (*sequence diagram*). Gambar 4.14
sampai Gambar 4.20 menyajikan diagram sekuens untuk tujuh *use case* utama (UC1
sampai UC7), sedangkan Gambar 4.21 sampai Gambar 4.23 memerinci diagram sekuens
sub *use case* UC8, UC9, dan UC10.

```mermaid
sequenceDiagram
    autonumber
    actor User as User Umum
    participant UI as User Portal
    participant API as FastAPI Backend
    participant ML as XGBoost & SHAP
    participant DB as PostgreSQL
    activate User
    User->>+UI: Isi data mobil, klik Hitung Estimasi
    UI->>+API: POST /api/v1/predictions
    API->>+ML: Prapemrosesan, prediksi harga, dan hitung SHAP
    ML-->>-API: Harga estimasi dan nilai SHAP
    API->>+DB: Simpan riwayat prediksi
    deactivate DB
    API-->>-UI: Respons JSON estimasi dan SHAP
    UI-->>-User: Tampilkan harga dan grafik SHAP
    deactivate User
```

Gambar 4.14 Diagram sekuens alur estimasi harga dan penjelasan SHAP

Gambar 4.14 memperlihatkan alur estimasi harga dan penjelasan fitur. User Portal mengirim data kendaraan ke FastAPI Backend, lalu modul XGBoost dan SHAP memproses fitur, menghitung estimasi harga, dan mengekstrak kontribusi tiap faktor. Riwayat prediksi disimpan ke PostgreSQL sebelum hasil dikembalikan ke antarmuka pengguna.

```mermaid
sequenceDiagram
    autonumber
    actor User as User Umum
    participant UI as User Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    activate User
    User->>+UI: Buka halaman Data Dashboard
    UI->>+API: GET /api/v1/stats/dataset
    API->>+DB: Query statistik agregat listing
    DB-->>-API: Data ringkasan dan distribusi
    API-->>-UI: Respons JSON statistik
    UI-->>-User: Tampilkan kartu ringkasan dan grafik
    deactivate User
```

Gambar 4.15 Diagram sekuens UC2, Lihat Dashboard Data

Gambar 4.15 memperlihatkan alur pengambilan statistik agregat pada halaman Data Dashboard. User Portal meminta data statistik ke FastAPI Backend, yang kemudian menjalankan kueri agregasi pada PostgreSQL untuk memperoleh ringkasan dan distribusi listing kendaraan sebelum menampilkannya sebagai kartu ringkasan dan grafik.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    activate Dev
    Dev->>+PORTAL: Buka modul System Overview
    PORTAL->>+API: GET /api/v1/developer/overview
    API->>+DB: Cek status database, dataset, dan model aktif
    DB-->>-API: Status komponen sistem
    API-->>-PORTAL: Respons JSON ringkasan sistem
    PORTAL-->>-Dev: Tampilkan status kesehatan sistem
    deactivate Dev
```

Gambar 4.16 Diagram sekuens UC3, Lihat System Overview

Gambar 4.16 memperlihatkan bagaimana Developer Portal memantau kesehatan operasional sistem. FastAPI Backend memeriksa status database, dataset, dan model aktif di PostgreSQL, lalu mengembalikan ringkasan status komponen agar pengembang dapat memastikan kesiapan sistem.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    activate Dev
    Dev->>+PORTAL: Unggah CSV dan pilih mode Update/Replace
    PORTAL->>+API: POST /api/v1/datasets/upload
    API->>API: Validasi skema dan filter listing Bekas/Used
    API->>+DB: Simpan data listing dan riwayat ETL
    DB-->>-API: Konfirmasi tersimpan
    API-->>-PORTAL: Respons JSON ringkasan ETL
    PORTAL-->>-Dev: Tampilkan status dan metrik ETL
    deactivate Dev
```

Gambar 4.17 Diagram sekuens alur upload dataset dan eksekusi ETL (UC4)

Gambar 4.17 memperlihatkan pengembang mengunggah berkas CSV dengan mode Update atau Replace melalui Developer Portal. FastAPI Backend memvalidasi skema, menyaring listing `Bekas`/`Used`, lalu menyimpan data listing dan riwayat ETL ke PostgreSQL sebelum mengembalikan ringkasan metrik ETL.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    activate Dev
    Dev->>+PORTAL: Buka modul ETL Management
    PORTAL->>+API: GET /api/v1/etl/jobs
    API->>+DB: Query riwayat pekerjaan ETL
    DB-->>-API: Daftar log ETL
    API-->>-PORTAL: Respons JSON riwayat ETL
    PORTAL-->>-Dev: Tampilkan tabel riwayat ETL
    deactivate Dev
```

Gambar 4.18 Diagram sekuens UC5, Lihat Riwayat ETL

Gambar 4.18 memperlihatkan pengambilan daftar riwayat eksekusi ETL. Developer Portal meminta riwayat ke FastAPI Backend, yang mengambil catatan pekerjaan ETL dari PostgreSQL untuk ditampilkan dalam tabel pemantauan.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    activate Dev
    Dev->>+PORTAL: Buka modul Model Management
    PORTAL->>+API: GET /api/v1/models & /api/v1/training/jobs
    API->>+DB: Query versi model, metrik, dan antrean training
    DB-->>-API: Daftar model, metrik, dan status job
    API-->>-PORTAL: Respons JSON katalog model
    PORTAL-->>-Dev: Tampilkan katalog model dan metrik evaluasi
    deactivate Dev
```

Gambar 4.19 Diagram sekuens UC6, Lihat Model dan Metrik

Gambar 4.19 memperlihatkan alur pemantauan katalog versi model dan antrean pelatihan ulang. Developer Portal meminta daftar model, metrik evaluasi, dan status job training ke FastAPI Backend yang mengambil datanya dari PostgreSQL.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant SWAGGER as Swagger UI (/docs)
    participant API as FastAPI Backend
    activate Dev
    Dev->>+SWAGGER: Buka dokumentasi API (/docs)
    SWAGGER->>+API: GET /openapi.json
    API-->>-SWAGGER: Skema OpenAPI endpoint
    SWAGGER-->>-Dev: Tampilkan daftar endpoint interaktif
    Dev->>+SWAGGER: Pilih endpoint dan klik Execute
    SWAGGER->>+API: Kirim request uji ke /api/v1/*
    API-->>-SWAGGER: Respons HTTP dan JSON
    SWAGGER-->>-Dev: Tampilkan hasil eksekusi
    deactivate Dev
```

Gambar 4.20 Diagram sekuens UC7, Jelajahi API via Swagger

Gambar 4.20 memperlihatkan interaksi pengembang saat menguji endpoint melalui Swagger UI. Swagger UI memuat skema OpenAPI dari FastAPI Backend untuk menampilkan daftar endpoint, lalu meneruskan permintaan uji ke `/api/v1/*` dan menampilkan respons JSON-nya.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    activate Dev
    Dev->>+PORTAL: Unggah berkas CSV
    PORTAL->>+API: POST /api/v1/datasets/upload
    API->>API: Periksa kelengkapan header CSV
    alt Header tidak lengkap
        API-->>PORTAL: HTTP 400 pesan validasi
    else Header lengkap
        API->>API: Validasi tipe dan batas nilai per baris
        API->>+DB: Simpan baris valid ke database
        deactivate DB
        API-->>PORTAL: HTTP 200 ringkasan valid dan ditolak
    end
    deactivate API
    PORTAL-->>-Dev: Tampilkan hasil validasi data
    deactivate Dev
```

Gambar 4.21 Diagram sekuens UC8, Validasi Data

Gambar 4.21 memperlihatkan alur validasi data saat pengembang mengunggah CSV. FastAPI Backend memeriksa kelengkapan header terlebih dahulu dan menolak berkas tidak lengkap dengan HTTP 400. Jika header lengkap, sistem memvalidasi tiap baris, menyimpan data yang lolos ke PostgreSQL, lalu mengembalikan ringkasan jumlah baris valid dan ditolak.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    participant WRK as Training Worker
    activate Dev
    Dev->>+PORTAL: Unggah dataset baru
    PORTAL->>+API: POST /api/v1/datasets/upload
    API->>+DB: Simpan snapshot dataset dan buat job training
    deactivate DB
    API-->>-PORTAL: HTTP 200 ringkasan ETL
    deactivate PORTAL
    deactivate Dev
    activate WRK
    WRK->>+DB: Ambil job PENDING dari antrean
    deactivate DB
    WRK->>WRK: Latih model baru dan cek quality gate
    alt Gate gagal atau usang
        WRK->>+DB: Tandai job FAILED/SUPERSEDED
        deactivate DB
    else Gate lolos
        WRK->>+DB: Simpan metrik dan aktifkan model baru
        deactivate DB
    end
    deactivate WRK
```

Gambar 4.22 Diagram sekuens UC9, Retraining Model

Gambar 4.22 memperlihatkan alur retraining model otomatis setelah unggah dataset. FastAPI Backend menyimpan snapshot dataset dan membuat job training di PostgreSQL. Training Worker kemudian mengambil job berstatus `PENDING`, melatih model baru, memeriksa *quality gate*, dan mengaktifkan model baru jika lolos.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant PORTAL as Developer Portal
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    activate Dev
    Dev->>+PORTAL: Isi alasan dan klik Kembalikan ke xgb-v1
    PORTAL->>+API: POST /api/v1/models/rollback
    API->>API: Validasi artifact baseline xgb-v1
    alt Baseline tidak valid
        API-->>PORTAL: HTTP 409 detail kegagalan
    else Baseline valid
        API->>+DB: Aktifkan xgb-v1, batalkan job, hapus artifact lain
        deactivate DB
        API-->>PORTAL: HTTP 200 model_version xgb-v1
    end
    deactivate API
    PORTAL-->>-Dev: Tampilkan status model aktif
    deactivate Dev
```

Gambar 4.23 Diagram sekuens UC10, rollback ke baseline

Gambar 4.23 memperlihatkan alur rollback model ke baseline `xgb-v1`. FastAPI Backend memvalidasi artifact baseline terlebih dahulu dan mengembalikan HTTP 409 jika tidak valid. Jika valid, sistem mengaktifkan kembali `xgb-v1` di PostgreSQL, membatalkan job training aktif, dan menghapus artifact versi lain.

Struktur basis data relasional dirancang menggunakan delapan tabel terhubung. Diagram
hubungan entitas (*Entity-Relationship Diagram*) disajikan pada Gambar 4.24.

```mermaid
erDiagram
    DATASETS ||--o{ ETL_JOBS : "memiliki"
    DATASETS ||--o{ LISTINGS : "memuat"
    DATASETS ||--o{ TRAINING_JOBS : "melatih"
    DATASETS ||--o{ MODEL_VERSIONS : "mendasari"
    ETL_JOBS ||--o| TRAINING_JOBS : "memicu"
    MODEL_VERSIONS ||--o{ MODEL_METRICS : "memiliki"
    MODEL_VERSIONS ||--o{ PREDICTIONS : "menghasilkan"
    MODEL_VERSIONS ||--o{ MODEL_ACTIVATIONS : "menggantikan"
    MODEL_VERSIONS ||--o{ MODEL_ACTIVATIONS : "diaktivasi"

    DATASETS {
        uuid id PK
        string name
        string source
        string version
        string status
        bigint row_count
        bigint valid_rows
        bigint rejected_rows
    }
    ETL_JOBS {
        uuid id PK
        uuid dataset_id FK
        string status
        string mode
        string filename
        bigint total_rows
        bigint valid_rows
        bigint rejected_rows
        int dataset_revision
        string snapshot_path
    }
    TRAINING_JOBS {
        uuid id PK
        uuid etl_job_id FK
        uuid dataset_id FK
        int dataset_revision
        string snapshot_path
        string model_version
        string status
        string activation_reason
    }
    LISTINGS {
        int id PK
        uuid dataset_id FK
        string listing_type
        string brand
        string brand_type
        string machine_type
        string location
        int year
        int km_1
        int km_2
        bigint price
    }
    MODEL_VERSIONS {
        uuid id PK
        uuid dataset_id FK
        string model_name
        string version
        string artifact_path
        string preprocessing_path
        bool active
    }
    MODEL_METRICS {
        uuid id PK
        uuid model_version_id FK
        string split_name
        numeric mae
        numeric rmse
        numeric mape
        numeric r2
    }
    PREDICTIONS {
        uuid id PK
        uuid model_version_id FK
        int listing_id FK
        bigint predicted_price
        jsonb input_payload
        jsonb shap_payload
    }
    MODEL_ACTIVATIONS {
        uuid id PK
        uuid previous_model_version_id FK
        uuid new_model_version_id FK
        string source_sha256
        string reason
    }
```

Gambar 4.24 ERD delapan tabel basis data OtoValue

Gambar 4.24 memperlihatkan DATASETS berelasi satu-ke-banyak dengan ETL_JOBS, LISTINGS, TRAINING_JOBS, dan MODEL_VERSIONS. ETL_JOBS memicu TRAINING_JOBS. MODEL_VERSIONS memiliki MODEL_METRICS, PREDICTIONS, dan MODEL_ACTIVATIONS. Prediksi mencatat input dan penjelasan SHAP dalam format JSONB, sedangkan jejak aktivasi mencatat versi model sebelumnya dan baru beserta hash sumber serta alasan operator.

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
| GET | `/training/jobs` | Status antrean training | Daftar job training dan statusnya; port 8081 saja |
| POST | `/models/rollback` | Rollback ke baseline | Mengaktifkan `xgb-v1`, membatalkan job `PENDING`/`RUNNING`, menghapus artifact versi lain; port 8081 saja |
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
| `frontend` | Multi-stage `node:22-alpine` / `nginx:alpine` | Internal container | Menyajikan dua entry point terisolasi: `index.html` publik dan `developer.html` |
| `backend` | `python:3.11-slim` | Internal container | Menjalankan FastAPI, runtime XGBoost, kalkulator Tree SHAP, dan parser ETL |
| `training_worker` | `python:3.11-slim` | Internal container | Memproses antrean training, memvalidasi artifact dan quality gate, lalu mencatat aktivasi model |
| `postgres` | `postgres:16-alpine` | Jaringan internal Docker | Menyimpan 8 tabel relasional; tidak diekspos langsung ke port jaringan host |

### 4.4.4 Arsitektur Data dan Pipeline Machine Learning

Tahap persiapan data dan pemodelan machine learning mengikuti temuan eksplorasi
data mentah dan kaidah reproduksibilitas ilmiah.

#### 1. Karakteristik Dataset dan Seleksi Atribut

**Catatan Sumber Dataset**:
Dataset mentah `dataset.csv` yang digunakan dalam penelitian dan pengembangan sistem ini merupakan **dataset sekunder** hasil penarikan data (*web scraping*) pada portal jual-beli mobil **Mobil123** pada tahun 2025. Dataset ini bersumber dari repositori terbuka https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia oleh Ali Abdurrahman. Sistem OtoValue memanfaatkan dataset sekunder terkurasi ini untuk pelatihan, validasi, dan pengujian model, serta tidak melakukan aktivitas *scraping* secara langsung (*real-time scraping*) terhadap situs web pihak ketiga.

Dataset mentah memuat 22.679 baris dan 14 kolom tanpa nilai kosong maupun baris duplikat. Dari 14 kolom tersebut, tahap pelatihan hanya memakai enam fitur masukan dan satu target harga, sedangkan tujuh kolom lainnya dipakai untuk penyaringan atau dikecualikan:

- Kolom jenis listing dipakai untuk menyaring kendaraan berstatus bekas (21.553 baris) sekaligus membuang 1.126 baris kendaraan baru, lalu dilepas sebelum pelatihan.
- Kolom harga menjadi target prediksi dalam Rupiah, dengan rentang Rp11.800.000 sampai Rp995.000.000 pada data terfilter.
- Dua fitur numerik meliputi tahun pembuatan (1975 sampai 2025) dan jarak tempuh utama (7 sampai 153.420 km).
- Empat fitur kategorikal meliputi merek (47 nilai unik), tipe kendaraan (1.883 nilai unik pada data terfilter dari 2.002 nilai unik pada data mentah), jenis transmisi (otomatis dan manual), serta lokasi (21 nilai unik).
- Enam kolom lainnya dikecualikan dari pelatihan: satu kolom nomor indeks baris; tiga kolom teks bebas berupa judul dan cuplikan iklan yang berisiko menimbulkan kebocoran data (*data leakage*); satu kolom teks rentang jarak tempuh (seperti `"85 - 90K"`) yang sudah terwakili oleh angka eksak jarak tempuh utama; serta satu kolom jarak tempuh kedua yang memiliki korelasi Pearson 0,999 terhadap jarak tempuh utama sehingga redundan, meskipun tetap disiapkan sebagai nilai cadangan (*fallback*) apabila jarak tempuh utama kosong saat prediksi.

#### 2. Tahapan Data Cleaning dan Preprocessing

Proses menyiapkan data mentah hingga siap diprediksi terbagi menjadi tiga tahap yang saling tersambung antara pelatihan offline dan layanan prediksi.

**a. Pembersihan data mentah (*data cleaning*)**

Tahap pembersihan dijalankan pada dataset mentah sebelum pembagian data dengan urutan berikut:
1. Menyaring jenis listing agar hanya menyertakan mobil bekas, sehingga jumlah data turun dari 22.679 menjadi 21.553 baris.
2. Menyeragamkan penamaan kolom jarak tempuh utama agar skema pelatihan sama dengan kontrak masukan API.
3. Menghapus baris duplikat penuh. Dataset awal memiliki 0 duplikat, tetapi langkah ini menjaga kebersihan data saat model dilatih ulang dengan pembaruan dataset.
4. Memilih enam fitur dan target harga lalu membuang baris yang memiliki nilai kosong pada kolom-kolom tersebut. Karena dataset awal memiliki 0 nilai kosong, seluruh 21.553 baris lolos ke tahap berikutnya.

**b. Prapemrosesan fitur kategorikal**

Sebelum mempelajari kategori data, proses pelatihan membagi 21.553 baris bersih menjadi 80% data latih (17.242 baris) dan 20% data uji (4.311 baris) secara acak terkendali dengan *random seed* 42. Pembagian dilakukan lebih dulu agar daftar kategori dari data uji tidak bocor ke proses pelatihan.

Selanjutnya, komponen prapemrosesan kategorikal mempelajari daftar nilai unik dari data latih untuk keempat fitur kategorikal (merek, jenis transmisi, lokasi, dan tipe kendaraan). Cara ini menghindari One-Hot Encoding yang menambah ribuan kolom jarang (*sparse matrix*) pada tipe kendaraan sekaligus menghindari Ordinal Encoding yang memaksakan urutan angka buatan. Saat transformasi berjalan, urutan enam fitur (tahun pembuatan, jarak tempuh utama, merek, jenis transmisi, lokasi, dan tipe kendaraan) dikunci dan keempat atribut kategorikal diubah menjadi tipe kategorikal bawaan dengan daftar kategori tetap dari tahap pelatihan.

Apabila data uji atau masukan pengguna memuat nilai kategori yang belum pernah muncul pada data latih (*unseen categories*), komponen prapemrosesan memetakannya sebagai nilai kosong yang dikenali langsung oleh dukungan kategorikal bawaan XGBoost. Pohon keputusan kemudian mengarahkannya ke cabang default sehingga prediksi tetap berjalan tanpa kegagalan. Objek prapemrosesan yang sudah dipelajari disimpan sebagai artefak tersendiri agar tahap pelatihan dan tahap prediksi memakai definisi kategori yang sama.

**c. Prapemrosesan input saat prediksi**

Saat permintaan prediksi diterima backend, lapisan validasi skema menolak atribut tambahan di luar kontrak, memastikan keempat atribut kategorikal tidak kosong dan berada dalam batas panjang teks yang diizinkan, memeriksa rentang tahun pembuatan (1930 sampai 2026) serta jarak tempuh (0 sampai 1.000.000 km), dan mewajibkan minimal satu nilai jarak tempuh terisi. Jika jarak tempuh utama kosong, sistem mengambil nilai jarak tempuh cadangan.

Setelah validasi lolos, layanan prediksi menyusun keenam atribut tersebut ke format tabel sesuai urutan pelatihan dan memprosesnya memakai artefak prapemrosesan kategorikal yang sama. Data hasil transformasi kemudian diubah ke matriks masukan yang mendukung fitur kategorikal bawaan XGBoost untuk diprediksi oleh model, lalu nilainya dibulatkan ke bilangan bulat Rupiah dan dijaga agar tidak bernilai negatif.

#### 3. Pipeline Pelatihan dan Artefak Terversi

Pelatihan model dijalankan melalui skrip pelatihan mandiri dengan tata urutan yang dapat direproduksi:
1. Menjalankan pembersihan data mentah hingga menghasilkan 21.553 baris bersih.
2. Membagi dataset menjadi 80% data latih (17.242 baris) dan 20% data uji (4.311 baris) secara acak terkendali dengan *random seed* 42.
3. Melatih pipeline gabungan prapemrosesan kategorikal dan model regresi XGBoost dengan konfigurasi 300 pohon, kedalaman maksimum 6, laju pembelajaran (*learning rate*) 0,05, rasio sampel baris 0,8, rasio sampel fitur per pohon 0,8, *random seed* 42, serta dukungan fitur kategorikal bawaan aktif.
4. Mengevaluasi kinerja model pada data uji (*test set*).
5. Mengekspor bundel artefak terversi `xgb-v1` yang terdiri atas enam berkas kontrak: arsitektur dan bobot pohon model, objek prapemrosesan kategorikal, definisi skema fitur, skor evaluasi per pembagian data, konfigurasi pelatihan beserta *random seed*, serta konfigurasi penjelasan SHAP.

Baseline `xgb-v1` dibekukan setelah keenam artefak lengkap. Setiap unggahan dataset baru dengan mode Update atau Replace yang berhasil akan menyimpan salinan data tetap (*immutable snapshot*) dan menjadwalkan satu pekerjaan pelatihan untuk versi berikutnya (`xgb-v2`, `xgb-v3`, dan seterusnya). Layanan pekerja pelatihan (*training worker*) menjalankan pelatihan di luar permintaan unggah, memeriksa kelengkapan enam artefak, mengevaluasi ambang batas kualitas model (nilai minimum $R^2$ dan maksimum MAPE), lalu mengaktifkan kandidat hanya jika revisi datasetnya masih terbaru. Pekerjaan yang gagal atau tertinggal revisi ditandai gagal atau usang sehingga model aktif tidak berubah.

Model aktif `xgb-v1` menghasilkan skor evaluasi performa pada data uji sebagai berikut:
- *Mean Absolute Error* (MAE): Rp25.446.042
- *Root Mean Squared Error* (RMSE): Rp52.997.228
- *Mean Absolute Percentage Error* (MAPE): 8,40%
- *Koefisien Determinasi* ($R^2$): 0,9371

#### 4. Komputasi Tree SHAP dan Jaminan Aditivitas

Penjelasan nilai kontribusi fitur dihitung langsung di backend menggunakan mesin pohon bawaan XGBoost. Metode ini mengekstrak nilai dasar ekspektasi rata-rata (*base value*) dan nilai kontribusi lokal ($\phi_i$) untuk setiap fitur pada kendaraan yang diprediksi. Formulasi aditivitas terpenuhi secara matematis:

$$\text{Prediksi} = \text{Base Value} + \sum_{i=1}^{m} \phi_i$$

Karena kalkulasi dijalankan langsung oleh mesin pohon C++ bawaan XGBoost, proses penjelasan fitur selesai dalam waktu di bawah 15 milidetik per permintaan tanpa memerlukan pustaka eksternal SHAP saat layanan inferensi berjalan. Selisih residu antara penjumlahan nilai SHAP dan angka prediksi terverifikasi berada di bawah Rp116 (diakibatkan oleh pembulatan presisi angka desimal 32-bit), jauh di bawah batas toleransi deviasi yang ditetapkan yaitu Rp1.000.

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
| Suite 2 | `2_unit_testing.py` | Unit test backend Pytest dalam memori SQLite dan analisis statis | Menjalankan seluruh uji unit backend, kompilasi statis `compileall` bersih, dan uji pemformat mata uang Rupiah |
| Suite 3 | `3_integration_testing.py` | Integrasi endpoint REST API live dan isolasi keamanan Nginx | API user tetap tersedia di port 80; endpoint administratif/detail prediction diblokir 404 di port 80 dan tersedia di port 8081; upload publik ditolak, upload developer dan penolakan data invalid teruji |
| Suite 4 | `4_functional_testing.py` | Verifikasi build produksi, audit frontend, dan browser E2E | Memverifikasi pemisahan chunk developer, 0 emoji, mismatch merek/tipe tanpa request prediksi, tipe asing menghasilkan estimasi, dan UC1 sampai UC7 |
| Suite 5 | `5_model_xai_validation.py` | Integritas artefak model, reproduksibilitas, dan aditivitas SHAP | Menjamin keberadaan 6 berkas artefak, keberhasilan retrain seed 42 ($R^2 \ge 0,93$, MAPE $\le 9\%$), dan residu SHAP $\le \text{Rp1.000}$ |

## 4.5 Implementasi

### 4.5.1 Aplikasi Dokumen

Seluruh kode program, konfigurasi infrastruktur, dan dokumentasi proyek dikelola
secara tersentralisasi pada repositori publik GitHub:

- **Tautan Repositori Resmi**: [https://github.com/RistoKuy/XAI_Car_CP](https://github.com/RistoKuy/XAI_Car_CP)

#### Dokumen dan Berkas Pendukung Repositori
Repositori proyek memuat berkas-berkas utama yang mendefinisikan keseluruhan sistem:
- `README.md`: Berkas dokumentasi utama yang memuat panduan penggunaan, arsitektur, spesifikasi teknis, dan laporan pengujian produk.
- `dataset.csv`: Berkas dataset sekunder mentah berisi 22.679 baris data pasar mobil bekas hasil *scraping* portal Mobil123 pada tahun 2025 dari repositori https://github.com/aliabdurrahman10/Used-Car-Analysis-in-Indonesia.
- `AGENTS.md`: Dokumen kontrak teknis, aturan rekayasa, dan panduan standar eksekusi.
- `docker-compose.yml`: Berkas konfigurasi orkestrasi multi-kontainer Docker untuk lima
  layanan utama.
- `.env.example`: Berkas templat variabel lingkungan untuk konfigurasi sistem yang
  aman tanpa *hardcoding*.
- Direktori `artifacts/models/xgboost/xgb-v1/`: Paket artefak terversi yang menyimpan
  bobot model `model.json`, preprocessor `preprocessing.joblib`, skema fitur, dan
  metrik evaluasi.
- Direktori `testing/`: Skrip orkestrator dan lima suite pengujian otomatis (`run_all.py`
  serta `1_data_validation.py` sampai `5_model_xai_validation.py`).
- Direktori `docs/figures/`: Aset gambar laporan. `bab4/` menyimpan 19 PNG RGBA
  transparan untuk Gambar 4.1-4.19. Sepuluh diagram aktivitas UC1-UC7 dan sub
  use case UC8-UC10 (Gambar 4.3-4.12) tersedia sebagai PNG dengan nama file
  sesuai aktivitas dan sumber Mermaid inline pada §4.2.1. Lima diagram sekuens
  (Gambar 4.14-4.23) diekspor dari sumber Mermaid inline §4.4.3.
  Dua PNG aktivitas lama tanpa swimlane tetap disimpan sebagai aset arsip berawalan `arsip-`. `views/` menyimpan 10
  tangkapan layar antarmuka (Gambar 4.25-4.34) yang dilampirkan pada §4.5.2.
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
  app/                     # Route handler, konfigurasi, basis data, ML, repository, skema, dan layanan domain
testing/                   # Rangkaian lima suite pengujian otomatis mandiri
  run_all.py               # Skrip master orchestrator pengujian
  1_data_validation.py     # Suite 1: Validasi data dan aturan ingestion ETL
  2_unit_testing.py        # Suite 2: Unit testing backend dan analisis statis
  3_integration_testing.py # Suite 3: Pengujian integrasi REST API dan batas isolasi port
  4_functional_testing.py  # Suite 4: Pengujian fungsional UI dan audit kualitas frontend
  5_model_xai_validation.py # Suite 5: Validasi integritas artefak dan aditivitas Tree SHAP
ml/scripts/                # Skrip offline untuk profiling dan pelatihan model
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

#### Penjelasan Arsitektur Codebase
Codebase OtoValue dibangun mengikuti prinsip pemisahan tanggung jawab (*Separation
of Concerns*) melalui tujuh lapisan arsitektur utama:

1. **Presentation Layer**:
   Antarmuka dibangun dengan dua halaman terisolasi: User Portal untuk pengguna umum dan Developer Portal untuk pengembang. Kode pengembang dikelola dalam chunk terpisah agar tidak membebani dan tidak bocor ke bundle publik. Tata letak menyesuaikan ukuran layar: desktop menggunakan navigasi sidebar statis, layar kecil beralih ke menu hamburger dan bilah navigasi bawah. Komponen inti seperti formulir kendaraan, kartu hasil estimasi, grafik air terjun SHAP, dan grafik batang digunakan secara konsisten di kedua portal. Dashboard data menyajikan distribusi listing mobil bekas dengan elemen visual SVG murni tanpa library visualisasi pihak ketiga. Layanan klien mengelola panggilan jaringan dengan timeout, state machine inferensi (siap, memuat, selesai, error), dan pemformatan nilai moneter ke standar Rupiah.

2. **Ingress & Reverse Proxy Layer**:
   Port 80 menyajikan User Portal dan meneruskan API publik yang dibutuhkan portal. Nginx membalas 404 untuk halaman dan aset developer, API administratif, dan detail prediction. Port 8081 dibatasi pada antarmuka lokal loopback. Gerbang ini melayani Developer Portal, menyediakan akses ke dokumentasi interaktif Swagger UI, dan mem-proxy permintaan API. Akses ke antarmuka publik dari port ini diblokir dengan kode status HTTP 404.

3. **API & Web Gateway Layer**:
   Kontroler siklus hidup mengatur aplikasi saat startup: sinkronisasi pembuatan tabel basis data relasional, pemanasan model aktif ke memori, dan eksekusi seed otomatis untuk metadata serta listing awal. Rute modular mencakup pemeriksaan kesehatan, inferensi dan log audit, katalog model, unggah berkas, pemantauan riwayat ETL, diagnosa sistem, statistik listing, dan validasi kecocokan merek/tipe. Validasi skema memeriksa parameter input (tahun pembuatan, nilai kilometer, dan harga) sebelum payload mencapai lapisan service, sehingga data di luar batas ditolak lebih awal.

4. **Domain & Service Layer**:
   Model dan preprocessor dimuat sekali saat inisialisasi aplikasi, meniadakan latensi disk I/O per request. Pipeline inferensi lengkap dieksekusi melalui evaluasi nilai fallback kilometer, transformasi kategorikal, pemanggilan booster pohon XGBoost, ekstraksi nilai kontribusi Tree SHAP native, agregasi nilai kembali ke enam fitur semantik, serta pencatatan log prediksi ke basis data tanpa menghambat waktu tanggap pengguna. Ingestion berkas CSV multipart dielola dengan mekanisme pembacaan streaming chunk, memvalidasi skema header, menyaring tipe listing, serta mengeksekusi operasi penulisan basis data dalam mode penambahan maupun penggantian. Layanan statistik menghitung metrik analitik ringkasan langsung dari basis data (total unit, mean, median, min, max harga, distribusi transmisi, dan agregasi tahun dan lokasi) untuk kebutuhan visualisasi dashboard.

5. **Machine Learning & XAI Engine**:
   Tipe data kategori native dipertahankan untuk fitur kardinalitas tinggi. Kategori baru yang belum pernah dilihat saat pelatihan dikonversi menjadi kategori hilang yang didukung langsung oleh struktur percabangan pohon XGBoost. Penjelasan lokal dihitung langsung di backend melalui fitur internal booster XGBoost, menghasilkan nilai dasar dan kontribusi per fitur secara aditif dalam hitungan milidetik tanpa membutuhkan paket runtime eksternal. Artefak model disimpan dalam direktori terstruktur per versi, menjamin integritas antara bobot model, skema fitur, preprocessor, dan metrik performa yang tercatat.

6. **Repository & Persistence Layer**:
   Pola Repository mengisolasi kueri basis data dari logika bisnis aplikasi. Log prediksi disimpan dengan format terstruktur untuk memudahkan penelusuran audit. ORM mengelola connection pooling dan transaksi basis data relasional PostgreSQL 16 secara efisien.

7. **Pipeline ML Offline & Reproducibility**:
   Skrip untuk pembersihan dan profiling dataset mentah. Skrip pelatihan mandiri yang reproducible dengan pembagian data latih dan uji. Skrip untuk inisialisasi basis data PostgreSQL secara terpisah.

### 4.5.2 Tampilan Produk

Antarmuka produk menyediakan alur terpisah untuk pengguna umum dan pengembang.
Tangkapan layar setiap halaman tersimpan di `docs/figures/views/` dan dilampirkan
pada bagian ini.

#### 1. User Portal (Port 80)
User Portal melayani kebutuhan publik melalui tiga halaman utama:
- **Halaman Beranda**: Menyajikan pengantar sistem, ringkasan metodologi penaksiran
  harga berbasis data, serta menampilkan metrik evaluasi model aktif secara dinamis
  yang diambil langsung dari API backend.
- **Halaman Data Dashboard**: Menyajikan visualisasi data listing mobil bekas
  yang diambil langsung dari API melalui elemen grafik SVG native. Dashboard mencakup kartu ringkasan
  statistik (total listing, rata-rata harga, harga tengah), visualisasi histogram
  sebaran harga, diagram rasio jenis transmisi, perbandingan merek dan wilayah,
  serta sebaran tahun perakitan kendaraan.
- **Halaman Hitung Estimasi**: Menyediakan formulir masukan spesifikasi mobil
  (merek, tipe model, transmisi, lokasi, tahun pembuatan, dan jarak tempuh).
  Setelah pengguna menekan tombol hitung, sistem menampilkan kartu hasil estimasi
  harga dalam format Rupiah, disertai visualisasi penjelasan kontribusi fitur
  menggunakan grafik *waterfall* dan grafik batang yang membedakan pengaruh
  penambah harga (warna hijau/positif) dan pengurang harga (warna merah/negatif).

![Halaman Beranda User Portal](docs/figures/views/beranda.jpeg)

Gambar 4.25 Halaman Beranda User Portal

Gambar 4.25 memperlihatkan tampilan utama yang dilihat pengguna saat pertama kali membuka sistem. Halaman beranda menyajikan pengantar singkat mengenai OtoValue, ringkasan metodologi penaksiran harga berbasis data, serta menampilkan metrik evaluasi model aktif yang diambil langsung dari backend. Pengguna dapat melihat informasi tentang akurasi model dan cara sistem menghasilkan estimasi harga mobil bekas.

![Halaman Data Dashboard User Portal](docs/figures/views/data.jpeg)

Gambar 4.26 Halaman Data Dashboard User Portal

Gambar 4.26 memperlihatkan visualisasi data listing mobil bekas yang diambil langsung dari API. Dashboard mencakup kartu ringkasan statistik seperti total listing, rata-rata harga, dan harga tengah. Selain itu, terdapat visualisasi histogram sebaran harga, diagram rasio jenis transmisi, perbandingan merek dan wilayah, serta sebaran tahun perakitan kendaraan. Semua informasi ditampilkan menggunakan grafik SVG murni tanpa library visualisasi eksternal.

![Formulir Hitung Estimasi User Portal](docs/figures/views/hitung.jpeg)

Gambar 4.27 Formulir Hitung Estimasi User Portal

Gambar 4.27 memperlihatkan formulir masukan spesifikasi mobil yang ingin diprediksi harganya. Pengguna diharuskan mengisi atribut kendaraan, yaitu merek, tipe kendaraan, transmisi, lokasi, tahun pembuatan, dan jarak tempuh. Sebelum prediksi dilakukan, sistem memeriksa kecocokan pasangan merek dan tipe kendaraan. Setelah seluruh atribut diisi dengan lengkap, pengguna dapat menekan tombol untuk menjalankan proses prediksi harga.

![Hasil Estimasi Harga dan Visualisasi Tree SHAP](docs/figures/views/hitung_hasil.jpeg)

Gambar 4.28 Hasil estimasi harga dan visualisasi kontribusi Tree SHAP

Gambar 4.28 memperlihatkan setelah proses prediksi selesai, halaman ini menampilkan kartu hasil estimasi harga dalam format Rupiah. Di samping hasil estimasi, terdapat visualisasi penjelasan kontribusi fitur menggunakan grafik air terjun dan grafik batang. Grafik ini membedakan fitur yang menambah harga (berwarna positif) dan fitur yang mengurangi harga (berwarna negatif), sehingga pengguna dapat memahami arah serta bobot kontribusi tiap faktor terhadap estimasi yang dihasilkan model.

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

Gambar 4.29 Modul Business/System Overview Developer Portal

Gambar 4.29 memperlihatkan status operasional sistem secara keseluruhan. Pengembang dapat melihat ketersediaan koneksi basis data, versi model aktif, dan kesiapan data ETL. Informasi ini memberikan gambaran cepat tentang kondisi sistem dan apakah semua komponen berfungsi dengan baik.

![Modul Dataset Management Developer Portal](docs/figures/views/admin/dataset_management.jpeg)

Gambar 4.30 Modul Dataset Management Developer Portal

Gambar 4.30 memperlihatkan antarmuka untuk mengunggah berkas CSV multipart. Pengembang dapat memilih mode Update untuk menambahkan data atau mode Replace untuk mengganti semua data lama dengan data baru. Tabel pemantauan dataset menampilkan informasi mengenai data yang telah diunggah dan diproses oleh sistem.

![Modul ETL Management Developer Portal](docs/figures/views/admin/riwayat_etl.jpeg)

Gambar 4.31 Modul ETL Management Developer Portal (keadaan kosong sebelum ETL pertama)

Gambar 4.31 memperlihatkan riwayat eksekusi pekerjaan ETL secara terperinci, mencakup nama berkas, waktu pemrosesan, mode yang dipilih, serta perincian baris valid dan baris yang ditolak. Pada tampilan di atas, modul masih dalam keadaan kosong karena belum ada proses ETL yang pernah dijalankan.

![Modul Model Management Developer Portal](docs/figures/views/admin/model.jpeg)

Gambar 4.32 Modul Model Management Developer Portal

Gambar 4.32 memperlihatkan katalog seluruh versi model yang terdaftar pada sistem, termasuk status keaktifan model dan metrik evaluasi (MAE, RMSE, MAPE, R²) pada masing-masing split data. Pengembang dapat memantau model mana yang sedang aktif dan melihat performa evaluasi dari setiap versi model.

![Modul API Explorer Developer Portal](docs/figures/views/admin/api_exp.jpeg)

Gambar 4.33 Modul API Explorer Developer Portal

Gambar 4.33 memperlihatkan katalog endpoint REST sistem yang terhubung langsung ke antarmuka dokumentasi interaktif Swagger UI. Pengembang dapat melihat daftar semua endpoint yang tersedia, termasuk parameter input dan format respons yang dihasilkan oleh API.

![Swagger UI pada /docs](docs/figures/views/swagger.jpeg)

Gambar 4.34 Dokumentasi interaktif Swagger UI pada `/docs`

Gambar 4.34 memperlihatkan dokumentasi interaktif API yang memungkinkan pengembang untuk mencoba setiap endpoint secara langsung melalui browser. Pengembang dapat melihat skema request dan response, serta menguji endpoint prediksi, model, dataset, dan statistik tanpa perlu menulis kode tambahan.

#### 3. Standar Desain dan Aksesibilitas
- *Adaptasi Responsif*: Antarmuka secara dinamis menyesuaikan diri terhadap ukuran
  layar. Pada tampilan desktop, sistem menggunakan navigasi sidebar statis. Pada
  tampilan ponsel pintar (*mobile* $\le 768\text{px}$), sistem beralih menggunakan
  menu *hamburger* dan bilah navigasi bawah (*bottom bar*).
- *Nol Karakter Emoji*: Seluruh elemen grafis, tombol tindakan, dan indikator status
  menggunakan ikon SVG inline dan lencana tipografi yang bersih.
- *Aksesibilitas Tinggi*: Memenuhi rasio kontras visual standar WCAG AA, mendukung
  navigasi penuh menggunakan papan ketik (*keyboard-friendly*), serta menyediakan
  status penanganan formulir yang informatif (keadaan kosong, pemuatan, dan error).

### 4.5.3 Pengujian Produk

Pengujian resmi dijalankan pada 13 Oktober 2026 (commit `e96a380`) dengan hasil
akhir **GO**. Enam kategori lulus penuh (0 FAIL, 0 SKIPPED), seperti disajikan pada
Tabel 4.11.

Tabel 4.11 Hasil eksekusi pengujian resmi sistem (13 Oktober 2026)

| Kategori | Status | Bukti kunci hasil pengujian |
|---|:---:|---|
| 0. Pre-task Validation | PASS | Working tree git bersih, kepatuhan batas lingkungan terverifikasi |
| 1. Data Validation | PASS | 22.679 baris mentah, 21.553 baris Bekas/Used, 0 nilai null, 0 duplikat, 8 kasus uji aturan ETL lolos, korelasi jarak tempuh 0,998979 |
| 2. Unit Testing | PASS | 17 unit test Pytest lolos dalam 1,29 detik, kompilasi statis `compileall` bersih, pemformat moneter `formatCurrency.js` valid |
| 3. Integration Testing | PASS | Endpoint health, predictions, models, dataset, etl, dan stats mengembalikan HTTP 200; penolakan berkas dan mode invalid mengembalikan HTTP 400; isolasi port 80 dan port 8081 terkonfirmasi |
| 4. Functional Testing | PASS | Build produksi Vite multi-page selesai dalam 1,37 detik, chunk modul developer (16,5 KB) terisolasi penuh, 0 karakter emoji, use case UC1 sampai UC7 tervalidasi |
| 5. Model & XAI Validation | PASS | 6 berkas artefak model terverifikasi utuh, pelatihan ulang reproducible dengan seed 42 menghasilkan $R^2 = 0,9364$ dan $\text{MAPE} = 8,19\%$, selisih residu aditivitas Tree SHAP $\le \text{Rp116}$, latensi inferensi maksimum 14,5 ms |
| TOTAL KESELURUHAN | PASS | 6 dari 6 kategori PASS (0 FAIL, 0 SKIPPED) |

Angka pada tabel adalah rekaman commit `e96a380`. Eksekusi suite backend terkini
pada program yang sama mencatat 33 unit test lulus, sehingga cakupan pengujian
bertambah tanpa mengubah verdict GO.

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
penjumlahan kontribusi Tree SHAP ($\text{Base Value} + \sum \phi_i$) berada pada rentang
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
dinyatakan terpenuhi:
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
mengorkestrasi lima layanan dalam satu jaringan privat:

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
Training Worker -> Antrean training_jobs, snapshot dataset, dan artifact store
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
- **Variabel Utama Sistem**: Mengatur `MODEL_DIR`, `MODEL_VERSION`,
  `INFERENCE_TIMEOUT_S`, `MAX_UPLOAD_MB`, `SEED_ON_STARTUP`, `CORS_ORIGINS`, batas
  validasi data (`MIN_YEAR`, `MAX_YEAR`, `MAX_KM`), serta parameter retraining
  (`DATASET_SNAPSHOT_DIR`, `MIN_MODEL_R2`, `MAX_MODEL_MAPE`,
  `TRAINING_TIMEOUT_S`, `TRAINING_POLL_INTERVAL_S`).

#### Prosedur Eksekusi Operasional
Sistem dapat dijalankan dengan instruksi standar Docker Compose:

```bash
# 1. Menyiapkan berkas variabel lingkungan (opsional, default telah siap pakai)
cp .env.example .env

# 2. Membangun dan menjalankan kelima kontainer di latar belakang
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
Pemeliharaan bertumpu pada artifact terversi dan antrean training yang tercatat.
Setelah data listing baru masuk melalui Developer Portal, alur pemeliharaan
berjalan sebagai berikut:
1. Developer mengunggah CSV dengan mode Update atau Replace. Layanan ETL
   memvalidasi baris, menyimpan listing valid, menaikkan revisi dataset, dan
   menulis snapshot immutable.
2. ETL membuat `TrainingJob` berstatus `PENDING` untuk versi berikutnya. Job dan
   reservasi versi di-commit dalam transaksi yang sama.
3. Training worker mengambil job, menjalankan `train_baseline.py` pada snapshot,
   lalu memvalidasi enam artifact serta quality gate `MIN_MODEL_R2` dan
   `MAX_MODEL_MAPE`.
4. Versi baru diaktifkan dan `ModelActivation` dicatat hanya jika gate lolos dan
   revisi dataset masih terbaru. Job gagal atau usang ditandai `FAILED` atau
   `SUPERSEDED`.
5. Developer memantau antrean melalui `GET /training/jobs`. Bila versi baru
   bermasalah, rollback ke `xgb-v1` tersedia melalui `POST /models/rollback`.
6. Baseline `xgb-v1` tetap dapat dilatih ulang manual dengan
   `ml/scripts/train_baseline.py`, misalnya saat dataset acuan berubah dan
   baseline perlu dibekukan ulang.

#### Keterbatasan Produk Capstone Project
Sebagai prototipe *proof-of-concept*, sistem memiliki batasan operasional yang
perlu diperhatikan:
1. **Model Tunggal**: Sistem menggunakan algoritma tunggal XGBoost Regressor.
   Eksplorasi algoritma lain seperti Random Forest dan LightGBM ditunda ke tahap
   Tugas Akhir.
2. **Kompilasi Pustaka SHAP pada Lingkungan Lokal**: Library Python `shap` mengalami
   kendala kompilasi C++ pada sistem operasi Windows dengan versi Python 3.13 lokal.
   Kendala ini berhasil dimitigasi secara arsitektural dengan memanfaatkan fitur
   perhitungan kontribusi pohon internal XGBoost, sehingga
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
