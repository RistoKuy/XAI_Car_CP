**OTOVALUE: PERANCANGAN APLIKASI PREDIKSI HARGA MOBIL BEKAS MENGGUNAKAN XGBOOST** 

**CAPSTONE PROJECT** 

# HALAMAN JUDUL 

 **ARISTO BAADI 41823010006** 

**LAFRAN FABIAN ANANDADITYA** 

**41823010061** 

 **PROGRAM STUDI SISTEM INFORMASI** 

**FAKULTAS ILMU KOMPUTER UNIVERSITAS MERCU BUANA** 

**JAKARTA 2026**

**OTOVALUE: PERANCANGAN APLIKASI PREDIKSI HARGA MOBIL BEKAS MENGGUNAKAN XGBOOST** 

**CAPSTONE PROJECT** 

**ARISTO BAADI 41823010006** 

**LAFRAN FABIAN ANANDADITYA** 

**41823010061** 

**Diajukan Sebagai Salah Satu Syarat Untuk Memperoleh Gelar Sarjana**  

**PROGRAM STUDI SISTEM INFORMASI FAKULTAS ILMU KOMPUTER** 

**UNIVERSITAS MERCU BUANA** 

**JAKARTA 2026** 

i 

#  HALAMAN PENYATAAN KARYA SENDIRI 

 Saya yang bertanda tangan di bawah ini: 

| Nama  | : Aristo Baadi  |
| --- | ---: |
| NIM  | : 41823010006  |
| Program Studi  | : Sistem Informasi  |

 Menyatakan dengan sebenar-benarnya bahwa Capstone Project berjudul: “OtoValue: Perancangan Aplikasi Prediksi Harga Mobil Bekas Menggunakan XGBoost” adalah hasil karya saya sendiri, tidak mengandung unsur plagiarisme, pelanggaran hak cipta, atau konten ilegal dalam bentuk apapun dan tidak melanggar hukum atau hak pihak manapun. Apabila di kemudian hari ditemukan pelanggaran terhadap pernyataan ini, saya bersedia menanggung seluruh konsekuensi hukum dan membebaskan Universitas Mercu Buana dari segala bentuk tuntutan hukum dan saya siap mendapatkan sanksi akademis yang berlaku di Universitas Mercu Buana. Demikian pernyataan ini saya buat dengan sebenar-benarnya untuk digunakan sebagaimana mestinya. 

Jakarta, 24 November 2026 

Aristo Baadi 

ii 

iii 

iv 

# HALAMAN PERSETUJUAN  

| Laporan Skripsi ini diajukan oleh:  |  |
| --- | --- |
| Nama  | : Aristo Baadi  |
| NIM  | : 41823010006  |
| Program Studi  | : Sistem Informasi  |
| Skripsi  |  Bekas Menggunakan XGBoost  |

 Untuk dipertahankan pada sidang di hadapan Dewan Penguji sebagai bagian persyaratan yang diperlukan untuk memperoleh gelar Sarjana Strata 1 pada Program Studi Sistem Informasi, Fakultas Ilmu Komputer Universitas Mercu Buana. 

 Disetujui di Jakarta, 24 November 2026 

 **Disetujui dan diterima untuk diseminarkan** 

 **Mengetahui,** 

 **Dosen Pembimbing Dosen Pengampu Kelas** 

Yuwan Jumaryadi S.Kom, MM, M.Kom Nur Ani, ST, MMSI NIDN: 0319078704 NIDN: 0310117801 

v 

# HALAMAN PENGESAHAN 

 Laporan Skripsi ini diajukan oleh: 

Nama : ............................... NIM : ............................... 

Program Studi : ........................ Judul Laporan Skripsi : ........................ 

 Telah berhasil dipertahankan pada sidang di hadapan Dewan Penguji dan diterima sebagai bagian persyaratan yang diperlukan untuk memperoleh gelar Sarjana Strata 1 pada Program Studi Sistem Informasi, Fakultas Ilmu Komputer Universitas Mercu Buana. 

 Disahkan oleh: Pembimbing, 

(Nama dan Gelar) NIDN/NUPTK: 

 Jakarta,..............(tanggal) 

Mengetahui, 

Dekan Fakultas Ilmu Komputer Ketua Program Studi Sistem Informasi 

| Dr. Bambang Jokonowo, S.Si., M.T.I.  | Wawan Gunawan, S.Kom., M.T.,  |
| ---: | --- |
|  | M.Kom.  |
| NIDN: 0320037002  | NIDN: 0424108104  |

vi 

# HALAMAN PERNYATAAN PERSETUJUAN PUBLIKASI 

# CAPSTONE PROJECT DI REPOSITORI UMB 

 Sebagai sivitas akademik Universitas Mercu Buana, saya yang bertanda tangan di bawah ini: 

 Nama : Aristo Baadi 

NIM : 41823010006 Fakultas/Program Studi : Ilmu Komputer / Sistem Informasi 

Judul Capstone Project : OtoValue: Perancangan Aplikasi Prediksi Harga Mobil Bekas Menggunakan XGBoost 

 Demi pengembangan ilmu pengetahuan, dengan ini memberikan izin dan menyetujui untuk memberikan kepada Universitas Mercu Buana Hak Bebas Royalti Non-Eksklusif (Non-exclusive Royalty-Free Right) atas karya ilmiah saya yang berjudul di atas beserta perangkat yang ada (jika diperlukan). 

Dengan Hak Bebas Royalti Non-Eksklusif ini Universitas Mercu Buana berhak menyimpan, mengalihmedia/format-kan, mengelola dalam bentuk pangkalan data (database), merawat, dan mempublikasikan Capstone Project saya selama tetap mencantumkan nama saya sebagai penulis/pencipta dan sebagai pemilik Hak Cipta. Demikian pernyataan ini saya buat dengan sebenarnya. 

Jakarta, 24 November 2026 Yang menyatakan, 

Aristo Baadi 

vii 

 **OTOVALUE: PERANCANGAN APLIKASI PREDIKSI HARGA MOBIL** 

**BEKAS MENGGUNAKAN XGBOOST ARISTO BAADI (41823010006)** 

**LAFRAN FABIAN ANANDADITYA (41823010061)** 

# ABSTRAK 

Penelitian ini bertujuan untuk mengembangkan dan mengevaluasi OtoValue, yaitu prototipe sistem pendukung keputusan berbasis web untuk memperkirakan harga mobil bekas serta menjelaskan faktor-faktor yang memengaruhi hasil prediksi. Variabel target penelitian adalah harga kendaraan, sedangkan variabel prediktor terdiri atas karakteristik kendaraan, seperti merek dan tipe, tahun atau usia kendaraan, jarak tempuh dan tipe transmisi. Data penelitian merupakan dataset sekunder dari repositori GitHub Used-Car-Analysis-in-Indonesia yang memuat hasil pengambilan data dari portal Mobil123 pada tahun 2025. Dataset awal terdiri atas 22.679 listing dan 14 kolom. Sampel dipilih melalui penyaringan berdasarkan status kendaraan Bekas/Used sehingga diperoleh 21.553 listing untuk pemodelan. Selanjutnya, data dibagi menggunakan metode hold-out dengan rasio 80:20, yaitu 17.242 data latih dan 4.311 data uji, dengan random seed 42. Analisis dilakukan melalui pemeriksaan dan pembersihan data, pemilihan fitur, pemodelan menggunakan XGBoost Regressor, serta interpretasi dengan Tree SHAP. Kinerja model dievaluasi menggunakan MAE, RMSE, MAPE, dan R². Model xgb-v1 memperoleh MAE sebesar Rp25.446.042, RMSE Rp52.997.228, MAPE 8,40%, dan R² 0,9371. Perhitungan penjelasan Tree SHAP berlangsung kurang dari 15 milidetik per permintaan, dengan selisih aditivitas kurang dari Rp116. Model kemudian diintegrasikan ke prototipe web menggunakan ReactJS, FastAPI, dan PostgreSQL. Pengembangan sistem dilakukan melalui tujuh fase yang meliputi analisis kebutuhan, perancangan sistem, persiapan data dan machine learning, implementasi sistem, integrasi dan pengujian, deployment, serta pemeliharaan dan evaluasi. Hasil tersebut menunjukkan bahwa OtoValue mampu menyajikan estimasi harga beserta kontribusi karakteristik kendaraan sebagai informasi pendukung dalam menilai harga mobil bekas. Estimasi yang dihasilkan tetap perlu dipertimbangkan bersama kondisi aktual kendaraan dan situasi pasar sebelum transaksi dilakukan. 

**Kata Kunci:** Prediksi Harga Mobil Bekas, XGBoost Regressor, Tree SHAP, Explainable Artificial Intelligence, Sistem Pendukung Keputusan. 

viii 

**OTOVALUE: APPLICATION DESIGN OF A USED CAR PRICE** 

**PREDICTION SYSTEM USING XGBOOST ARISTO BAADI (41823010006)** 

**LAFRAN FABIAN ANANDADITYA (41823010061)** 

#  ABSTRACT 

This study aims to develop and evaluate OtoValue, a web-based decision-support prototype for estimating used-car prices and explaining the factors that influence its predictions. The target variable is vehicle price, while the predictor variables consist of vehicle characteristics, including make and model, model year or vehicle age, mileage and transmission type. The study uses a secondary dataset obtained from the GitHub repository Used-Car-Analysis-in-Indonesia, which contains data collected from the Mobil123 platform in 2025. The initial dataset comprised 22,679 listings and 14 columns. The sample was selected by filtering records classified as “Bekas/Used,” resulting in 21,553 listings for modeling. The data were then divided using a hold-out method at an 80:20 ratio, consisting of 17,242 training records and 4,311 testing records, with random seed 42. Data analysis involved data inspection and cleaning, feature selection, XGBoost Regressor modeling, and interpretation using Tree SHAP. Model performance was evaluated using MAE, RMSE, MAPE, and R². The xgb-v1 model achieved an MAE of IDR 25,446,042, an RMSE of IDR 52,997,228, a MAPE of 8.40%, and an R² of 0.9371. Tree SHAP explanations were computed in less than 15 milliseconds per request, with an additivity residual below IDR 116. The model was integrated into a web prototype using ReactJS, FastAPI, and PostgreSQL. System development was carried out across seven phases, covering requirements analysis, system design, data and machine learning preparation, system implementation, integration and testing, deployment, as well as maintenance and evaluation. These findings indicate that OtoValue can provide price estimates and explanations of vehicle-feature contributions as supporting information for assessing used-car prices. The estimates should still be considered alongside the vehicle's actual condition and prevailing market conditions before a transaction is made. 

**Keywords:** Used-Car Price Prediction, XGBoost Regressor, Tree SHAP, Explainable Artificial Intelligence, Decision Support System. 

ix 

**KATA PENGANTAR** 

Puji syukur saya panjatkan kepada Tuhan Yang Maha Esa, karena atas berkat dan rahmat-Nya, saya dapat menyelesaikan Laporan Skripsi ini. Penulisan Laporan Skripsi ini dilakukan dalam rangka memenuhi salah satu syarat untuk mencapai gelar Sarjana Komputer pada Fakultas Ilmu Komputer Universitas Mercu Buana. 

Saya menyadari bahwa tanpa bantuan dan bimbingan dari berbagai pihak, mulai dari masa perkuliahan hingga proses penyusunan skripsi ini, sangatlah sulit bagi saya untuk menyelesaikan Laporan Skripsi ini. Oleh karena itu, saya mengucapkan terima kasih kepada: 

1. Bapak Prof. Dr. Ir. Andi Adriansyah, M.Eng. selaku Rektor Universitas Mercu Buana. 
2. Bapak Dr. Bambang Jokonowo, S.Si., M.T.I. selaku Dekan Fakultas Ilmu Komputer Universitas Mercu Buana. 
3. Bapak Wawan Gunawan, S.Kom., M.T., M.Kom. selaku Ketua Program Studi Sistem Informasi Fakultas Ilmu Komputer Universitas Mercu Buana. 
4. Bapak Yuwan Jumaryadi selaku Dosen Pembimbing yang telah menyediakan waktu, tenaga, dan pikiran untuk memberikan arahan, bimbingan, serta masukan selama proses penyusunan skripsi ini. 
5. Seluruh dosen dan staf Fakultas Ilmu Komputer, khususnya Program Studi Sistem Informasi Universitas Mercu Buana, yang telah memberikan ilmu, pengalaman, dan bantuan selama masa perkuliahan. 
6. Kedua orang tua dan keluarga yang senantiasa memberikan doa, dukungan, motivasi, serta semangat sehingga saya dapat menyelesaikan skripsi ini. 
7. Teman-teman dan semua pihak yang telah memberikan bantuan, dukungan, serta motivasi selama proses penyusunan skripsi ini, yang tidak dapat saya sebutkan satu per satu. 

Akhir kata, saya berharap Tuhan Yang Maha Esa berkenan membalas segala kebaikan semua pihak yang telah membantu. Semoga Laporan Skripsi ini dapat memberikan manfaat bagi pengembangan ilmu pengetahuan, khususnya di bidang Sistem Informasi. 

Jakarta, 24 November 2026 

Aristo Baadi & Lafran Fabian Anandaditya 

x 

# DAFTAR ISI 

|  |  |
| --- | ---: |
| [**HALAMAN JUDUL**](#halaman-judul) | [**i**](#halaman-judul) |
| [**HALAMAN PENYATAAN KARYA SENDIRI**](#halaman-penyataan-karya-sendiri) | [**ii**](#halaman-penyataan-karya-sendiri) |
| [**HALAMAN PERSETUJUAN**](#halaman-persetujuan) | [**v**](#halaman-persetujuan) |
| [**HALAMAN PERNYATAAN PERSETUJUAN PUBLIKASI**](#halaman-pernyataan-persetujuan-publikasi) | [**vii**](#halaman-pernyataan-persetujuan-publikasi) |
| [**CAPSTONE PROJECT DI REPOSITORI UMB**](#capstone-project-di-repositori-umb) | [**vii**](#capstone-project-di-repositori-umb) |
| [**ABSTRAK**](#abstrak) | [**viii**](#abstrak) |
| [**ABSTRACT**](#abstract) | [**ix**](#abstract) |
| [**DAFTAR ISI**](#daftar-isi) | [**xi**](#daftar-isi) |
| [**DAFTAR TABEL**](#daftar-tabel) | [**xiv**](#daftar-tabel) |
| [**DAFTAR GAMBAR**](#daftar-gambar) | [**xv**](#daftar-gambar) |
| [**DAFTAR LAMPIRAN**](#daftar-lampiran) | [**xvi**](#daftar-lampiran) |
| [**BAB I PENDAHULUAN**](#bab-i-pendahuluan) | [**1**](#bab-i-pendahuluan) |
| [1.1 Latar Belakang](#11-latar-belakang) | [1](#11-latar-belakang) |
| [1.2 Perumusan Masalah](#12-perumusan-masalah-berdasarkan-latar-belakang-yang-telah-dipaparkan-terdapat-permasalahan-dalam-prediksi-harga-mobil-bekas-baik-dari-sisi-akurasi-maupun-pemahaman-terhadap-faktor-yang-memengaruhi-hasil-prediksi-oleh-karena-itu-penelitian-ini-berfokus-pada-penerapan-xgboost-dan-shap-untuk-memprediksi-serta-menginterpretasikan-harga-mobil-bekas-rumusan-masalah-dalam-penelitian-ini-adalah-sebagai-berikut) | [3](#12-perumusan-masalah-berdasarkan-latar-belakang-yang-telah-dipaparkan-terdapat-permasalahan-dalam-prediksi-harga-mobil-bekas-baik-dari-sisi-akurasi-maupun-pemahaman-terhadap-faktor-yang-memengaruhi-hasil-prediksi-oleh-karena-itu-penelitian-ini-berfokus-pada-penerapan-xgboost-dan-shap-untuk-memprediksi-serta-menginterpretasikan-harga-mobil-bekas-rumusan-masalah-dalam-penelitian-ini-adalah-sebagai-berikut) |
| [1.3 Tujuan Penelitian](#13-tujuan-penelitian-tujuan-yang-ingin-dicapai-dalam-capstone-project-ini-adalah-sebagai-berikut) | [4](#13-tujuan-penelitian-tujuan-yang-ingin-dicapai-dalam-capstone-project-ini-adalah-sebagai-berikut) |
| [1.4 Manfaat Penelitian](#13-tujuan-penelitian-tujuan-yang-ingin-dicapai-dalam-capstone-project-ini-adalah-sebagai-berikut) | [4](#13-tujuan-penelitian-tujuan-yang-ingin-dicapai-dalam-capstone-project-ini-adalah-sebagai-berikut) |
| [1.5 Analisis Permasalahan](#15-analisis-permasalahan) | [4](#15-analisis-permasalahan) |
| [1.5.1 Analisis Aspek Manufakturabilitas (Software & ML Engineering Pipeline)](#151-analisis-aspek-manufakturabilitas-software--ml-engineering-pipeline) | [5](#151-analisis-aspek-manufakturabilitas-software--ml-engineering-pipeline) |
| [1.5.2 Analisis Aspek Sustainibilitas (Sustainability Aspect)](#151-analisis-aspek-manufakturabilitas-software--ml-engineering-pipeline) | [5](#151-analisis-aspek-manufakturabilitas-software--ml-engineering-pipeline) |
| [1.5.3 Analisis Karakteristik Produk](#153-analisis-karakteristik-produk-sistem-prediktif-terintegrasi-shap-ini-memiliki-karakteristik-produk-sebagai-berikut) | [6](#153-analisis-karakteristik-produk-sistem-prediktif-terintegrasi-shap-ini-memiliki-karakteristik-produk-sebagai-berikut) |
| [1.6 Skenario Pemanfaatan Produk](#16-skenario-pemanfaatan-produk) | [6](#16-skenario-pemanfaatan-produk) |
| [1.6.1 Skenario Penggunaan oleh Konsumen:](#161-skenario-penggunaan-oleh-konsumen) | [6](#161-skenario-penggunaan-oleh-konsumen) |
| [1.6.2 Skenario Penggunaan oleh Pengelola / Admin Sistem:](#162-skenario-penggunaan-oleh-pengelola--admin-sistem) | [6](#162-skenario-penggunaan-oleh-pengelola--admin-sistem) |
| [1.6.3 Susunan Tim dan Pembagian Tugas](#163-susunan-tim-dan-pembagian-tugas-pelaksanaan-pengembangan-sistem-dilakukan-oleh-dua-orang-anggota-dengan-pembagian-tugas-berdasarkan-tanggung-jawab-masing-masing-dalam-proses-perancangan-pengembangan-dan-pengelolaan-proyek-susunan-tim-dan-pembagian-tugas-adalah-sebagai-berikut) | [7](#163-susunan-tim-dan-pembagian-tugas-pelaksanaan-pengembangan-sistem-dilakukan-oleh-dua-orang-anggota-dengan-pembagian-tugas-berdasarkan-tanggung-jawab-masing-masing-dalam-proses-perancangan-pengembangan-dan-pengelolaan-proyek-susunan-tim-dan-pembagian-tugas-adalah-sebagai-berikut) |
| [**BAB II Tinjauan Pustaka**](#bab-ii-tinjauan-pustaka) | [**9**](#bab-ii-tinjauan-pustaka) |
| [2.1 Landasan Teori](#bab-ii-tinjauan-pustaka) | [9](#bab-ii-tinjauan-pustaka) |
| [2.1.1 Prediksi Harga Mobil Bekas dan Depresiasi Nilai Kendaraan](#211-prediksi-harga-mobil-bekas-dan-depresiasi-nilai-kendaraan) | [9](#211-prediksi-harga-mobil-bekas-dan-depresiasi-nilai-kendaraan) |
| [2.1.2 Algoritma XGBoost Regressor ( eXtreme Gradient Boosting )](#212-algoritma-xgboost-regressor--extreme-gradient-boosting-) | [10](#212-algoritma-xgboost-regressor--extreme-gradient-boosting-) |
| [2.1.3 Explainable Artificial Intelligence (XAI) dan Kerangka SHAP](#213-explainable-artificial-intelligence-xai-dan-kerangka-shap-meskipun-xgboost-mampu-menghasilkan-tingkat-akurasi-prediktif-serta) | [12](#213-explainable-artificial-intelligence-xai-dan-kerangka-shap-meskipun-xgboost-mampu-menghasilkan-tingkat-akurasi-prediktif-serta) |
| [2.1.4 Metrik Evaluasi Regresi dan Pra-Pemrosesan Data](#214-metrik-evaluasi-regresi-dan-pra-pemrosesan-data-guna-mengukur-kinerja-prediktif-dari-model-xgboost-regressor-diterapkan) | [14](#214-metrik-evaluasi-regresi-dan-pra-pemrosesan-data-guna-mengukur-kinerja-prediktif-dari-model-xgboost-regressor-diterapkan) |
| [2.2 Teknologi Pengembangan](#22-teknologi-pengembangan-untuk-merealisasikan-dan-mengimplementasikan-sistem-prediksi-harga) | [15](#22-teknologi-pengembangan-untuk-merealisasikan-dan-mengimplementasikan-sistem-prediksi-harga) |
| [2.2.1 Python](#22-teknologi-pengembangan-untuk-merealisasikan-dan-mengimplementasikan-sistem-prediksi-harga) | [15](#22-teknologi-pengembangan-untuk-merealisasikan-dan-mengimplementasikan-sistem-prediksi-harga) |
| [2.2.2 XGBoost](#222-xgboost-xgboost-merupakan-pustaka-machine-learning-berbasis-python-yang) | [16](#222-xgboost-xgboost-merupakan-pustaka-machine-learning-berbasis-python-yang) |

xi 

|  |  |
| --- | ---: |
| [2.2.3 SHAP](#222-xgboost-xgboost-merupakan-pustaka-machine-learning-berbasis-python-yang) | [16](#222-xgboost-xgboost-merupakan-pustaka-machine-learning-berbasis-python-yang) |
| [2.3 Penelitian Terdahulu](#222-xgboost-xgboost-merupakan-pustaka-machine-learning-berbasis-python-yang) | [16](#222-xgboost-xgboost-merupakan-pustaka-machine-learning-berbasis-python-yang) |
| [2.4 Research Gap](#24-research-gap-meskipun-penelitian-prediksi-harga-mobil-bekas-telah-banyak-memanfaatkan) | [26](#24-research-gap-meskipun-penelitian-prediksi-harga-mobil-bekas-telah-banyak-memanfaatkan) |
| [**BAB III METODE PENGEMBANGAN**](#bab-iii-metode-pengembangan) | [**28**](#bab-iii-metode-pengembangan) |
| [3.1 Tahapan Pengembangan](#31-tahapan-pengembangan) | [28](#31-tahapan-pengembangan) |
| [3.1.1 Fase 1 - Analisis Kebutuhan](#311-fase-1---analisis-kebutuhan) | [29](#311-fase-1---analisis-kebutuhan) |
| [3.1.2 Fase 2 - Perancangan Sistem](#312-fase-2---perancangan-sistem) | [29](#312-fase-2---perancangan-sistem) |
| [3.1.3 Fase 3 - Persiapan Data dan Machine Learning](#313-fase-3---persiapan-data-dan-machine-learning) | [29](#313-fase-3---persiapan-data-dan-machine-learning) |
| [3.1.4 Fase 4 - Implementasi Sistem](#314-fase-4---implementasi-sistem) | [30](#314-fase-4---implementasi-sistem) |
| [3.1.5 Fase 5 - Integrasi dan Pengujian](#315-fase-5---integrasi-dan-pengujian) | [30](#315-fase-5---integrasi-dan-pengujian) |
| [3.1.6 Fase 6 - Deployment](#316-fase-6---deployment) | [30](#316-fase-6---deployment) |
| [3.1.7 Fase 7 - Pemeliharaan dan Evaluasi](#317-fase-7---pemeliharaan-dan-evaluasi) | [31](#317-fase-7---pemeliharaan-dan-evaluasi) |
| [3.2 Instrumen Penelitian](#317-fase-7---pemeliharaan-dan-evaluasi) | [31](#317-fase-7---pemeliharaan-dan-evaluasi) |
| [3.3 Ouput Instrumen Penelitian](#33-ouput-instrumen-penelitian) | [32](#33-ouput-instrumen-penelitian) |
| [**BAB IV GAMBARAN PENGEMBANGAN PRODUK**](#bab-iv-gambaran-pengembangan-produk) | [**32**](#bab-iv-gambaran-pengembangan-produk) |
| [4.1 Gambaran Sistem](#41-gambaran-sistem-gambaran-sistem-menjelaskan-kondisi-layanan-berbasis-web-yang) | [33](#41-gambaran-sistem-gambaran-sistem-menjelaskan-kondisi-layanan-berbasis-web-yang) |
| [4.1.1 Gambaran Sistem Saat Ini](#41-gambaran-sistem-gambaran-sistem-menjelaskan-kondisi-layanan-berbasis-web-yang) | [33](#41-gambaran-sistem-gambaran-sistem-menjelaskan-kondisi-layanan-berbasis-web-yang) |
| [4.1.2 Target Produk yang Dikembangkan](#41-gambaran-sistem-gambaran-sistem-menjelaskan-kondisi-layanan-berbasis-web-yang) | [33](#41-gambaran-sistem-gambaran-sistem-menjelaskan-kondisi-layanan-berbasis-web-yang) |
| [4.1.3 Gambaran Umum Produk yang Dikembangkan](#413-gambaran-umum-produk-yang-dikembangkan) | [34](#413-gambaran-umum-produk-yang-dikembangkan) |
| [4.2 Gambaran Sistem yang Dikembangkan](#413-gambaran-umum-produk-yang-dikembangkan) | [35](#413-gambaran-umum-produk-yang-dikembangkan) |
| [4.2.1 Fungsi Utama Produk](#42-gambaran-sistem-yang-dikembangkan-bagian-ini-menguraikan-kondisi-sistem-yang-akan-di-kembangkan) | [35](#42-gambaran-sistem-yang-dikembangkan-bagian-ini-menguraikan-kondisi-sistem-yang-akan-di-kembangkan) |
| [4.2.2 Karakteristik Pengguna](#42-gambaran-sistem-yang-dikembangkan-bagian-ini-menguraikan-kondisi-sistem-yang-akan-di-kembangkan) | [35](#42-gambaran-sistem-yang-dikembangkan-bagian-ini-menguraikan-kondisi-sistem-yang-akan-di-kembangkan) |
| [4.2.3 Batasan Produk Dikembangkan](#42-gambaran-sistem-yang-dikembangkan-bagian-ini-menguraikan-kondisi-sistem-yang-akan-di-kembangkan) | [35](#42-gambaran-sistem-yang-dikembangkan-bagian-ini-menguraikan-kondisi-sistem-yang-akan-di-kembangkan) |
| [4.3 Requirement Pengembangan Produk](#43-requirement-pengembangan-produk) | [36](#43-requirement-pengembangan-produk) |
| [4.3.1 Hardware](#43-requirement-pengembangan-produk) | [36](#43-requirement-pengembangan-produk) |
| [4.3.2 Software](#432-software-perangkat-lunak-yang-digunakan-dalam-pengembangan-otovalue-meliputi) | [37](#432-software-perangkat-lunak-yang-digunakan-dalam-pengembangan-otovalue-meliputi) |
| [4.3.3 Functional Requirement](#432-software-perangkat-lunak-yang-digunakan-dalam-pengembangan-otovalue-meliputi) | [37](#432-software-perangkat-lunak-yang-digunakan-dalam-pengembangan-otovalue-meliputi) |
| [4.3.4 Non-Functional Requirement](#434-non-functional-requirement-kebutuhan-non-fungsional-ditetapkan-untuk-menjaga-konsistensi-hasil-prediksi) | [38](#434-non-functional-requirement-kebutuhan-non-fungsional-ditetapkan-untuk-menjaga-konsistensi-hasil-prediksi) |
| [4.4 Solusi Ditawarkan](#44-solusi-ditawarkan) | [40](#44-solusi-ditawarkan) |
| [4.4.1 Solusi 1](#44-solusi-ditawarkan) | [40](#44-solusi-ditawarkan) |
| [4.4.2 Proses Pemilihan Solusi](#44-solusi-ditawarkan) | [40](#44-solusi-ditawarkan) |
| [4.4.3 Desain Produk Diusulkan](#443-desain-produk-diusulkan-perancangan-sistem-otovalue-dilakukan-untuk-menggambarkan-bagaimana) | [41](#443-desain-produk-diusulkan-perancangan-sistem-otovalue-dilakukan-untuk-menggambarkan-bagaimana) |
| [4.4.4 Persiapan Data dan Pemodelan ](#444-persiapan-data-dan-pemodelan-machine-learning-persiapan-data-dan-pengembangan-model-prediksi-harga-mobil-bekas-dilakukan)[_Machine Learning_](#444-persiapan-data-dan-pemodelan-machine-learning-persiapan-data-dan-pengembangan-model-prediksi-harga-mobil-bekas-dilakukan) | [50](#444-persiapan-data-dan-pemodelan-machine-learning-persiapan-data-dan-pengembangan-model-prediksi-harga-mobil-bekas-dilakukan) |
| [4.4.5 Rencana Implementasi dan Pengujian](#445-rencana-implementasi-dan-pengujian-rencana-implementasi-otovalue-dilakukan-selama-lima-minggu-melalui-tahapan-berikut) | [51](#445-rencana-implementasi-dan-pengujian-rencana-implementasi-otovalue-dilakukan-selama-lima-minggu-melalui-tahapan-berikut) |
| [4.5 Implementasi](#45-implementasi-tahap-implementasi-merupakan-proses-menerapkan-rancangan-sistem-yang) | [53](#45-implementasi-tahap-implementasi-merupakan-proses-menerapkan-rancangan-sistem-yang) |

xii 

|  |  |
| --- | ---: |
| [4.5.1 Aplikasi Dokumen](#45-implementasi-tahap-implementasi-merupakan-proses-menerapkan-rancangan-sistem-yang) | [53](#45-implementasi-tahap-implementasi-merupakan-proses-menerapkan-rancangan-sistem-yang) |
| [4.5.2 Tampilan Produk](#452-tampilan-produk) | [56](#452-tampilan-produk) |
| [**BAB V Kesimpulan**](#bab-v-kesimpulan) | [**64**](#bab-v-kesimpulan) |
| [5.1 Kesimpulan](#51-kesimpulan) | [64](#51-kesimpulan) |
| [5.2 Saran](#52-saran) | [65](#52-saran) |
| [**DAFTAR PUSTAKA**](#daftar-pustaka) | [**66**](#daftar-pustaka) |
| [**LAMPIRAN**](#lampiran) | [**69**](#lampiran) |

xiii 

# DAFTAR TABEL 

| **DAFTAR TABEL**  |  |
| --- | ---: |
| [Tabel 1.1 Susunan Pembagian Tugas](#163-susunan-tim-dan-pembagian-tugas-pelaksanaan-pengembangan-sistem-dilakukan-oleh-dua-orang-anggota-dengan-pembagian-tugas-berdasarkan-tanggung-jawab-masing-masing-dalam-proses-perancangan-pengembangan-dan-pengelolaan-proyek-susunan-tim-dan-pembagian-tugas-adalah-sebagai-berikut) | [7](#163-susunan-tim-dan-pembagian-tugas-pelaksanaan-pengembangan-sistem-dilakukan-oleh-dua-orang-anggota-dengan-pembagian-tugas-berdasarkan-tanggung-jawab-masing-masing-dalam-proses-perancangan-pengembangan-dan-pengelolaan-proyek-susunan-tim-dan-pembagian-tugas-adalah-sebagai-berikut) |
| [Tabel 2.1 Penelitian Terdahulu](#tabel-21-penelitian-terdahulu) | [17](#tabel-21-penelitian-terdahulu) |
| [Tabel 3.1 Instrumen penelitian](#317-fase-7---pemeliharaan-dan-evaluasi) | [31](#317-fase-7---pemeliharaan-dan-evaluasi) |
| Tabel 4.1 Jadwal Rencana Pelaksanaan Proyek | 52 |

xiv 

# DAFTAR GAMBAR 

| **DAFTAR GAMBAR**  |  |
| --- | ---: |
| [Gambar 3.1 Tahapan Pengembangan](#bab-iii-metode-pengembangan) | [28](#bab-iii-metode-pengembangan) |
| [Gambar 3.2 Alur Pengembangan](#311-fase-1---analisis-kebutuhan) | [29](#311-fase-1---analisis-kebutuhan) |
| [Gambar 4.1 Topologi Sistem](#443-desain-produk-diusulkan-perancangan-sistem-otovalue-dilakukan-untuk-menggambarkan-bagaimana) | [41](#443-desain-produk-diusulkan-perancangan-sistem-otovalue-dilakukan-untuk-menggambarkan-bagaimana) |
| Gambar 4.2 Use Case Diagram Otovalue | 43 |
| Gambar 4.3 Diagram Sekuens Alur Estimasi Harga dan Penjelasan SHAP | 43 |
| Gambar 4.4 Diagram sekuens alur upload dataset dan eksekusi ETL | 44 |
| Gambar 4.5 ERD enam tabel basis data OtoValue | 45 |
| Gambar 4.6 Activity Diagram Estimasi Harga | 46 |
| Gambar 4.7 Activity Diagram Proses ETL | 47 |
| Gambar 4.8 Activity Diagram Dashboard | 48 |
| Gambar 4.9 Activity Diagram API Explorer | 48 |
| Gambar 4.10 Activity Diagram Model | 49 |
| Gambar 4.11 Activity Diagram Overview | 49 |
| [Gambar 4.12 Tampilan Homepage](#452-tampilan-produk) | [56](#452-tampilan-produk) |
| Gambar 4.13 Tampilan Hitung Estimasi Mobil | 57 |
| Gambar 4.14 Tampilan Hasil Estimasi Harga Mobil | 58 |
| Gambar 4.15 Tampilan Halaman Data Keseluruhan | 59 |
| Gambar 4.16 Tampilan Halaman Ringkasan Statistik | 60 |
| Gambar 4.17 Tampilan Halaman Admin | 61 |
| Gambar 4.18 Tampilan Halaman Dataset Management | 61 |
| Gambar 4.19 Tampilan Halaman ETL Management | 62 |
| Gambar 4.20 Tampilan Halaman Model Management | 62 |
| Gambar 4.21 Tampilan Halaman API Explorer | 63 |

xv 

# DAFTAR LAMPIRAN 

[Lampiran 1 Kartu Asistensi Aristo Baadi ............................................................. 69 ](#lampiran)

Lampiran 2 Kartu Asistensi Lafran Fabian Anandaditya ..................................... 70 

xvi 

# BAB I PENDAHULUAN 

## 1.1 Latar Belakang 

Jumlah kendaraan penumpang di Indonesia terus bertambah. Data Badan Pusat Statistik menunjukkan bahwa jumlah mobil penumpang meningkat dari 16.413.348 unit pada 2021 menjadi 17.168.862 unit pada 2022 (Herlangga et al. 2025). Perkembangan tersebut turut diikuti aktivitas pasar mobil bekas. Prayogi et al. (2026) melaporkan kenaikan penjualan mobil bekas sebesar 18,3% secara tahunan (_year-on-year_) pada 2024. Kriswantara dan Sadikin (2022) juga mencatat peningkatan permintaan kendaraan bekas yang berkisar antara 15% hingga 20%. Besarnya pasar ini tercermin pula dalam catatan historis yang menyebutkan bahwa akumulasi penjualan mobil bekas di Indonesia pernah mencapai 8,6 juta unit dalam satu periode pasar (Freddyandika et al., 2024). Di sisi lain, tingginya aktivitas pasar belum tentu membuat konsumen mudah menentukan kendaraan yang sesuai. Prayogi et al. (2026) menemukan bahwa 53,1% calon pembeli masih mengalami kesulitan dalam memilih mobil bekas, salah satunya karena belum memiliki acuan harga yang jelas. 

Penentuan harga mobil bekas masih banyak bergantung pada penilaian pemilik kendaraan maupun pihak _showroom_ (Maulana et al., 2025). Jika dasar penilaian yang digunakan berbeda, kendaraan dengan spesifikasi serupa dapat ditawarkan pada harga yang tidak sama. Situasi ini berpotensi menimbulkan asimetri informasi dan meningkatkan risiko kerugian bagi pihak yang terlibat dalam transaksi (Anggara et al., 2025). Persoalan tersebut tidak terlepas dari banyaknya faktor yang memengaruhi harga jual kembali kendaraan, mulai dari usia dan jarak tempuh hingga kapasitas mesin, jenis bahan bakar, serta tipe transmisi (Hasibuan et al., 2022). Pengaruh setiap atribut juga dapat berubah bergantung pada kombinasi karakteristik kendaraan. Karena itu, regresi linier berganda memiliki keterbatasan ketika digunakan untuk menangkap hubungan nonlinier dan interaksi yang kompleks di antara berbagai fitur tersebut. 

Pendekatan _machine learning_ dapat digunakan untuk mempelajari pola hubungan antara spesifikasi kendaraan dan harga berdasarkan data historis transaksi (Safitri et al., 2025). Salah satu algoritma yang dapat diterapkan adalah _eXtreme Gradient Boosting_ (XGBoost), yang dikembangkan untuk mempelajari pola data terstruktur melalui proses _gradient boosting_ secara bertahap (Anggara et al., 2025). Guo dan Zhang (2024) melaporkan nilai koefisien determinasi 𝑅2 sebesar 0,9817 dan MAE sebesar 0,1885 dalam eksperimen menggunakan puluhan ribu catatan transaksi kendaraan. Hasil tersebut menunjukkan bahwa XGBoost mampu menghasilkan prediksi yang baik pada dataset yang mereka gunakan. Algoritma ini juga menerapkan regularisasi L1 dan L2 untuk mengendalikan kompleksitas model selama pelatihan (Phu et al., 2026). Meski demikian, penggunaan regularisasi tidak serta-merta menghilangkan pengaruh pencilan (_outlier_) atau mencegah kebocoran data (_data leakage_). Kedua persoalan tersebut tetap perlu diperhatikan ketika mempersiapkan dataset dan menyusun proses evaluasi model. 

Kinerja prediksi saja belum cukup untuk menjelaskan alasan suatu kendaraan memperoleh estimasi harga tertentu. XGBoost menggabungkan banyak pohon keputusan, sehingga kontribusi setiap karakteristik kendaraan tidak selalu mudah ditelusuri melalui hasil prediksi akhirnya (Li, 2025). Untuk menjelaskan hubungan tersebut, pendekatan _Explainable Artificial Intelligence_ (XAI) dapat diterapkan melalui SHAP (_SHapley Additive exPlanations_), yang menggunakan konsep Nilai Shapley dari teori permainan kooperatif untuk menghitung kontribusi fitur terhadap prediksi model (Aşlıyan, 2026). Dalam penelitian Li (2025), hasil analisis SHAP menunjukkan bahwa daya mesin (_power_), tahun produksi (_year_), jarak tempuh (_kilometers driven_), tipe transmisi (_transmission_), dan kapasitas mesin (_engine_) termasuk lima fitur yang paling berpengaruh terhadap prediksi harga mobil bekas. Asliyan et al. (2026) juga menggabungkan optimasi Algoritma Genetika dengan XGBoost dan _TreeSHAP_, serta mengidentifikasi nama singkat model kendaraan (_short name_), usia kendaraan (_car age_), kategori merek berdasarkan segmen pasar (_brand tier_), dan jarak tempuh (_kms driven_) sebagai faktor penting dalam prediksi harga. Temuan Bergmann dan Feuerriegel (2025) turut menunjukkan bahwa usia kendaraan dan jarak tempuh memiliki kontribusi negatif yang besar terhadap nilai kendaraan berdasarkan analisis SHAP. Hasil-hasil 

tersebut memperlihatkan bahwa metode interpretasi dapat membantu menjelaskan faktor yang digunakan model dalam memperkirakan harga. 

Hasil interpretasi model perlu disajikan dalam bentuk yang mudah dipahami dan diakses oleh pengguna. Oleh karena itu, pengembangan aplikasi prediksi harga mobil bekas mencakup perancangan antarmuka, integrasi model prediksi dengan visualisasi SHAP, serta pengujian fungsi aplikasi (Hasibuan et al., 2022). Pengujian _black-box_ dilakukan untuk memeriksa apakah fitur input kendaraan, proses prediksi, dan tampilan hasil interpretasi berjalan sesuai dengan kebutuhan yang telah ditentukan (Safitri et al., 2025). 

Berdasarkan kebutuhan tersebut, proyek Capstone ini mengembangkan OtoValue yaitu sistem pendukung keputusan berbasis web yang mengintegrasikan XGBoost dan SHAP. XGBoost digunakan untuk memperkirakan harga berdasarkan karakteristik kendaraan, sedangkan SHAP menampilkan kontribusi fitur yang memengaruhi hasil estimasi. Sistem dikembangkan dalam bentuk prototipe website yang dilengkapi fitur prediksi dan visualisasi agar pengguna dapat memahami hasil estimasi beserta faktor yang mendasarinya. OtoValue diharapkan dapat membantu konsumen dan penjual dalam mempertimbangkan harga mobil bekas berdasarkan informasi dari model prediksi, dengan tetap memperhatikan kondisi aktual kendaraan dan situasi pasar (Belinda Eka Sarah Dewi et al., 2024). 

## 1.2 Perumusan Masalah Berdasarkan latar belakang yang telah dipaparkan, terdapat permasalahan dalam prediksi harga mobil bekas, baik dari sisi akurasi maupun pemahaman terhadap faktor yang memengaruhi hasil prediksi. Oleh karena itu, penelitian ini berfokus pada penerapan XGBoost dan SHAP untuk memprediksi serta menginterpretasikan harga mobil bekas. Rumusan masalah dalam penelitian ini adalah sebagai berikut: 

1. Bagaimana performa awal XGBoost Regressor dalam melakukan prediksi harga mobil bekas berdasarkan dataset sekunder yang ada? 
2. Bagaimana pendekatan Explainable AI (SHAP) menginterpretasikan kontribusi serta pengaruh variabel-variabel kunci spesifikasi kendaraan 

(seperti usia mobil, jarak tempuh, dan transmisi mobil) terhadap luaran prediksi harga XGBoost? 

3. Bagaimana implementasi model XGBoost dan SHAP ke dalam prototipe aplikasi untuk memprediksi harga mobil bekas serta memberikan informasi yang mudah dipahami pengguna? 

## 1.3 Tujuan Penelitian Tujuan yang ingin dicapai dalam Capstone Project ini adalah sebagai berikut: 

1. Menerapkan dan mengevaluasi performa awal algoritma XGBoost Regressor dalam melakukan prediksi harga mobil bekas. 
2. Menganalisis kontribusi variabel kendaraan, khususnya usia, jarak tempuh, dan jenis transmisi, terhadap prediksi harga menggunakan SHAP. 
3. Mengintegrasikan XGBoost dan SHAP ke dalam prototipe aplikasi web yang menampilkan estimasi harga mobil bekas beserta faktor yang memengaruhi prediksi. 

## 1.4 Manfaat Penelitian Penelitian ini diharapkan dapat memberikan manfaat teoretis dan praktis sebagai berikut: 

1. Bagi Pembeli dan Konsumen: Memberikan pemahaman transparan mengenai faktor-faktor penentu harga wajar kendaraan bekas sehingga mencegah risiko kerugian akibat membayar di atas harga pasar (_overpaying_) 
2. Bagi Penjual dan Pelaku Bisnis Otomotif: Menjadi rujukan dalam menetapkan harga jual yang objektif, rasional, dan berdaya saing berbasis data historis untuk mempercepat transaksi 
3. Bagi Pengembang dan Akademisi: Menjadi bukti eksperimental awal mengenai penerapan kombinasi algoritma XGBoost dan _Explainable AI_ (SHAP) pada pemodelan regresi aset otomotif 

## 1.5 Analisis Permasalahan 

### 1.5.1 Analisis Aspek Manufakturabilitas (Software & ML Engineering Pipeline) 

Dalam rekayasa sistem pembelajaran mesin, aspek manufakturabilitas berfokus pada kemudahan alur pemrosesan data, pelatihan model, dan integrasi komponen Explainable AI: 

1. Jalur Pra-pemrosesan Data (Data Pipeline): Dataset sekunder mobil bekas yang diperoleh dari repositori GitHub diproses melalui pemeriksaan kualitas data, penanganan nilai hilang (_missing values_) dan data duplikat, pemeriksaan pencilan (_outlier_), serta pengodean atribut kategorikal (_categorical encoding_) sesuai kebutuhan. Tahapan ini dilakukan untuk memastikan data berada dalam format yang sesuai sebelum digunakan dalam pelatihan model XGBoost. 
2. Integrasi Model XGBoost & SHAP TreeExplainer: Pemodelan XGBoost dikalibrasi melalui _hyperparameter tuning_ dan divalidasi menggunakan _K-_ _Fold Cross Validation_. Model biner yang dihasilkan dipadukan dengan pustaka SHAP (_TreeExplainer_) untuk menghasilkan grafik deskriptif (_Summary Plot_, _Beeswarm Plot_, dan _Bar Plot_) tanpa membebani daya komputasi sistem secara berlebihan 
3. Kemudahan Serialisasi: Model XGBoost yang telah dilatih disimpan sebagai _artifact_ _\`model.json\`_, sedangkan _preprocessor_ disimpan dalam _\`preprocessing.joblib\`_. _Backend_ memuat keduanya saat startup untuk melayani permintaan prediksi dari aplikasi _web_ untuk pengujian langsung 

### 1.5.2 Analisis Aspek Sustainibilitas (Sustainability Aspect) Penelitian ini mendukung prinsip keberlanjutan dari tiga dimensi utama: 

1. Sustainabilitas Ekonomi: Meningkatkan efisiensi dan transparansi transaksi di pasar mobil bekas serta menekan asimetri informasi yang merugikan salah satu pihak 
2. Sustainabilitas Lingkungan: Mengakselerasi ekosistem daur ulang dan penggunaan ulang (_reuse/second-hand market_) barang tahan lama seperti kendaraan, yang membantu menekan emisi karbon pemfakturan mobil baru 
3. Sustainabilitas Teknis: Penggunaan model XGBoost dan SHAP berbasis Python memberikan arsitektur yang modular, mudah dikalibrasi ulang 

ketika ada penambahan dataset baru di masa mendatang, serta siap diintegrasikan ke layanan komputasi awan (_cloud services_) 

### 1.5.3 Analisis Karakteristik Produk Sistem prediktif terintegrasi SHAP ini memiliki karakteristik produk sebagai berikut: 

1. Masukan Sistem (Input Attributes): Mengakomodasi variabel numerik dan kategorikal kendaraan meliputi tahun produksi/usia mobil, jarak tempuh (_km\_driven_), kapasitas mesin (_engine_), daya maksimum (_max power_), tipe transmisi, jenis bahan bakar, dan fitur relevan lainnya dari dataset hasil web scraping. 
2. Mesin Pemroses (Engine & XAI): Menggunakan algoritma XGBoost Regressor sebagai fondasi estimasi kuantitatif harga dan _SHAP explainer engine_ untuk mengekstraksi nilai _Shapley_ 
3. Luaran Sistem (Output & Explanation): Menghasilkan dua bentuk luaran utama: Angka estimasi harga kendaraan dalam format nilai kontinu, dan Visualisasi grafik interpretasi SHAP yang menjelaskan dampak setiap atribut kendaraan terhadap angka prediksi akhir secara transparan 

## 1.6 Skenario Pemanfaatan Produk 

### 1.6.1 Skenario Penggunaan oleh Konsumen: 

1. Pengguna mengunggah atau memasukkan rincian spesifikasi mobil bekas yang ingin dibeli (seperti usia mobil 5 tahun, daya mesin 100 bhp, jarak tempuh 50.000 km, dan transmisi otomatis) 
2. Sistem memberikan estimasi harga pasar wajar dan menampilkan grafik SHAP _waterfall/force plot_ 
3. Pembeli dapat melihat alasan logis di balik harga tersebut (misalnya: "Daya mesin yang tinggi menaikkan estimasi harga sebesar Rp 15 juta, namun usia kendaraan menurunkan nilai sebesar Rp 8 juta"), sehingga pembeli memiliki posisi tawar yang kuat saat bernegosiasi 

### 1.6.2 Skenario Penggunaan oleh Pengelola / Admin Sistem: 

1. Penjual memasukkan data inventaris kendaraan bekas ke dalam aplikasi prediktif 
2. Sistem merekomendasikan batas harga jual optimal beserta penjelasan kontribusi variabel utama 
3. Penjual dapat menunjukkan transparansi penilaian harga tersebut kepada calon pelanggan guna meningkatkan kepercayaan dan mempercepat konversi penjualan 

### 1.6.3 Susunan Tim dan Pembagian Tugas Pelaksanaan pengembangan sistem dilakukan oleh dua orang anggota dengan pembagian tugas berdasarkan tanggung jawab masing-masing dalam proses perancangan, pengembangan, dan pengelolaan proyek. Susunan tim dan pembagian tugas adalah sebagai berikut: 

_Tabel 1.1 Susunan Pembagian Tugas_ 

| No  | Nama / NIM  | Jabatan  | Pembagian Tugas  |
| ---: | --- | --- | --- |
| 1  | Aristo Baadi / 41823010006  | Software Developer  | Bertanggung jawab dalam perancangan dan pengembangan aplikasi web, meliputi pengembangan _frontend_, _backend_, integrasi model _machine learning_, pengelolaan basis data, serta pengujian teknis aplikasi.  |
| 2  | Lafran Fabian Anandaditya / 41823010061  | Business Analyst  | Bertanggung jawab dalam perencanaan dan koordinasi proyek, penyusunan kebutuhan sistem, pengelolaan jadwal dan pembagian tugas, dokumentasi, koordinasi pengembangan model _machine learning_, serta memastikan keseluruhan proyek berjalan sesuai tujuan yang telah ditetapkan.  |

 Pembagian tugas dalam tim dilakukan secara koordinatif sesuai dengan tanggung jawab masing-masing anggota. Aristo Baadi bertanggung jawab terhadap pelaksanaan dan implementasi teknis aplikasi, meliputi pengembangan sistem, integrasi komponen, serta pengujian teknis. Lafran Fabian Anandaditya 

bertanggung jawab terhadap koordinasi dan pengelolaan proyek, meliputi 

perencanaan kegiatan, pengelolaan kebutuhan sistem, dokumentasi, penyusunan 

laporan. 

# BAB II Tinjauan Pustaka 

## 2.1 Landasan Teori  Bagian ini menguraikan teori-teori dasar yang menjadi landasan dalam penelitian sistem prediksi harga mobil bekas berbasis web. Pembahasan meliputi konsep prediksi harga kendaraan bekas, algoritma _XGBoost Regressor_, konsep _Explainable Artificial Intelligence_ (XAI) menggunakan SHAP, serta metrik evaluasi yang digunakan untuk mengukur kinerja model. 

### 2.1.1 Prediksi Harga Mobil Bekas dan Depresiasi Nilai Kendaraan 

Harga jual kembali mobil bekas dipengaruhi oleh kondisi kendaraan, spesifikasi teknis, dan riwayat pemakaiannya (Bergmann & Feuerriegel, 2025). Perbedaan karakteristik tersebut membuat harga kendaraan sejenis tidak selalu sama dan dapat menyulitkan konsumen dalam menentukan harga yang wajar (Jabeen et al., 2026). Penilaian yang hanya mengandalkan perkiraan berpotensi menimbulkan perbedaan harga dan asimetri informasi antara penjual dan pembeli (Robiul R et al., 2025). Karena itu, informasi harga yang didukung data diperlukan untuk membantu konsumen memilih kendaraan dan mempertimbangkan keputusan transaksi (Prayogi et al., 2025). 

Penelitian oleh Bergmann Feuerriegel (2025) serta Bukvić et al. (2022) mengonfirmasi bahwa usia kendaraan dan jarak tempuh (_mileage_) merupakan prediktor utama yang menentukan tingkat penyusutan nilai kendaraan. Selain itu, faktor spesifikasi teknis seperti merek, tipe varian, jenis transmisi, dan kapasitas mesin merupakan variabel inti yang membedakan segmentasi harga pasar. Faktor lain, seperti kapasitas mesin, daya maksimum, merek, dan kondisi kendaraan, juga dapat memengaruhi harga (Li, 2025). Hubungan antarvariabel tersebut tidak selalu linear, sehingga regresi konvensional dapat mengalami keterbatasan dalam menangkap pola yang kompleks. Pendekatan _machine learning_ dapat digunakan untuk mempelajari pola harga dari data historis, sedangkan analisis multikriteria membantu menyusun pertimbangan berdasarkan sejumlah atribut kendaraan (Abdurrachman et al., 2023). Penelitian mengenai pemilihan mobil bekas juga 

mempertimbangkan tahun produksi, kondisi mesin, dan kemudahan perawatan sebagai kriteria penilaian (Freddyandika et al., 2024). 

Penggunaan model prediksi memungkinkan estimasi harga dilakukan berdasarkan karakteristik kendaraan yang tersedia dalam dataset (Guo & Zhang, 2024). Untuk mengetahui faktor yang memengaruhi hasil estimasi, _feature importance_ dan _Explainable Artificial Intelligence_ dapat digunakan untuk menganalisis kontribusi setiap variabel (Li, 2025). Dengan menggabungkan prediksi berbasis data dan penjelasan faktor yang memengaruhinya, sistem prediksi harga mobil bekas dapat membantu pengguna menilai kewajaran harga sebelum mengambil keputusan transaksi (Jabeen et al., 2026). 

### 2.1.2 Algoritma XGBoost Regressor ( eXtreme Gradient Boosting ) 

 _eXtreme Gradient Boosting_ (XGBoost) merupakan algoritma _tree-based ensemble learning_ yang dikembangkan oleh Tianqi Chen dan Carlos Guestrin dengan pendekatan _gradient boosting_ untuk membangun model prediksi pada data terstruktur (Zhu, 2023). Proses pembelajarannya dilakukan secara bertahap, yaitu dengan menambahkan pohon keputusan untuk memperbaiki kesalahan prediksi yang dihasilkan oleh model sebelumnya (Khotimah et al., 2025). Mekanisme ini berbeda dari _bagging_, yang membangun sejumlah pohon secara independen dan menggabungkan hasilnya menjadi satu prediksi (Kriswantara & Sadikin, 2022). XGBoost juga menggunakan regularisasi (L1) dan (L2) dalam fungsi objektif untuk mengendalikan kompleksitas model dan mengurangi risiko _overfitting_ (Khoirunnisa et al., 2026). Selain itu, pendekatan aproksimasi Deret Taylor orde kedua digunakan untuk mengoptimalkan fungsi kerugian dengan mempertimbangkan gradien dan turunan keduanya, sehingga proses pembentukan model dapat dilakukan secara lebih terarah (Bukvić et al., 2022). Berbagai mekanisme tersebut mendukung efisiensi komputasi dan proses optimasi XGBoost dalam mempelajari pola hubungan yang kompleks pada data (Cui et al., 2022). 

**Fungsi Tujuan dan Regularisasi (Objective Function)** Pada iterasi ke-𝑡, algoritma XGBoost mengoptimalkan fungsi tujuan 𝐿(𝑡) yang memadukan fungsi kerugian terdeferensiasi (_differentiable loss_ 

_function_) dan komponen regularisasi (Guo & Zhang, 2024). Pengintegrasian penalti regularisasi L1 dan L2 tersebut berfungsi untuk mengontrol kompleksitas struktur model sekaligus mencegah timbulnya _overfitting_ (Aşlıyan, 2026). 

𝓛⁽ᵗ⁾ = ∑ᵢ₌₁ⁿ l(yᵢ, ŷᵢ⁽ᵗ⁻¹⁾ + fₜ(xᵢ)) + Ω(fₜ) **(1)** 

Keterangan: 

- 𝓛⁽ᵗ⁾ :nilai fungsi objektif pada iterasi ke-t. 
- n: jumlah seluruh data observasi. 
- yᵢ: nilai aktual harga mobil bekas pada observasi ke-i. 
- ŷᵢ⁽ᵗ⁻¹⁾: hasil prediksi model pada iterasi sebelumnya. 
- fₜ(xᵢ): kontribusi prediksi pohon keputusan baru pada iterasi ke-t. 
- l: fungsi kerugian (loss function) yang mengukur selisih antara nilai aktual dan prediksi. 
- Ω(fₜ): komponen regularisasi untuk mengendalikan kompleksitas pohon keputusan. 

Komponen regularisasi 𝛺(𝑓𝑡) didefinisikan sebagai: 

𝑇 𝑇

1 2 𝛺(𝑓𝑡) = 𝛾𝑇 + 𝜆 ∑ 𝑤𝑗 + 𝛼 ∑ \|𝑤𝑗\| **(2)** 

2

𝑗=1 𝑗=1

Keterangan: 

- 𝛺(𝑓𝑡): nilai regularisasi pohon keputusan ke-t. 
- 𝛾: parameter penalti untuk setiap penambahan jumlah daun (leaf node). 
- 𝑇: jumlah daun pada pohon keputusa n. 
- 𝜆: parameter regularisasi L2 yang mengendalikan besarnya bobot daun. 
- 𝑤𝑗: skor atau bobot prediksi pada daun ke-j. 

Pada persamaan tersebut, 𝑇 menyatakan jumlah total daun (_leaves_) pada struktur pohon, sementara 𝑤𝑗 melambangkan bobot nilai prediksi pada daun 

ke-𝑗 (Aşlıyan, 2026) Simbol 𝛾 bertindak sebagai ambang batas minimal pemisahan simpul, serta 𝜆 dan 𝛼 masing-masing menyatakan parameter penalti regularisasi L2 (_Ridge_) dan L1 (_Lasso_) (Phu et al., 2026) 

1. **Aproksimasi Deret Taylor Tingkat Kedua (Second-Order Taylor Expansion)** Guna mempercepat proses optimasi fungsi tujuan, algoritma XGBoost mengadopsi pendekatan ekspansi deret Taylor orde kedua (Aşlıyan, 2026).Pendekatan aproksimasi tersebut memperhitungkan nilai gradien orde pertama (𝑔𝑖) serta Hessian orde kedua (ℎ𝑖) secara langsung (Cui et al., 2022).  

𝑔𝑖 = 𝜕𝑦̂(𝑡−1)𝑙(𝑦𝑖, 𝑦̂(𝑡−1)), ℎ𝑖 = 𝜕𝑦2̂(𝑡−1)𝑙(𝑦𝑖, 𝑦̂(𝑡−1)) **(3)** 

Keterangan: 

- 𝑔𝑖: turunan pertama fungsi kerugian terhadap hasil prediksi sebelumnya. 
- ℎ𝑖: turunan kedua fungsi kerugian terhadap hasil prediksi sebelumnya. 
- 𝑙(𝑦𝑖, 𝑦̂(𝑡−1)): nilai kerugian sebelum kontribusi pohon baru ditambahkan. 

Nilai 𝑔𝑖 merupakan gradien orde pertama, sedangkan ℎ𝑖 merupakan turunan kedua atau _Hessian_. Penggunaan informasi gradien dan _Hessian_ memungkinkan XGBoost melakukan proses optimasi secara lebih terarah dalam membangun pohon berikutnya (Guo & Zhang, 2024). 

### 2.1.3 Explainable Artificial Intelligence (XAI) dan Kerangka SHAP Meskipun XGBoost mampu menghasilkan tingkat akurasi prediktif serta 

skor 𝑅2 yang tinggi, kompleksitas struktur _ensemble gradient boosting_ yang melibatkan ratusan pohon keputusan membuat model ini dikategorikan sebagai sistem _"black-box"_ (Li, 2025). Sifat _"black-box"_ tersebut muncul akibat sulitnya melacak alur logika internal model dalam merumuskan estimasi harga secara eksplisit (Robiul R et al., 2025). Dalam praktiknya, ketiadaan transparansi mengenai rasionalisasi di balik nominal harga dapat memicu keraguan bagi pengguna akhir (Jabeen et al., 2026). Kurangnya penjelasan yang memadai ini 

berpotensi menurunkan tingkat kepercayaan (_trust_) pengguna terhadap sistem (Guo & Zhang, 2024). Guna mengatasi tantangan tersebut, _Explainable Artificial Intelligence_ (XAI) dikembangkan untuk menjembatani kesenjangan antara akurasi prediktif dan transparansi model (Robiul R et al., 2025). Penerapan XAI memungkinkan model komputasi yang kompleks tetap mempertahankan akurasi tinggi tanpa mengorbankan keterjelasan alur keputusannya (Jabeen et al., 2026). Salah satu kerangka kerja XAI dengan landasan matematis yang paling kokoh adalah SHAP (_SHapley Additive exPlanations_) yang pertama kali dirumuskan oleh Scott Lundberg dan Su-In Lee (2017). 

1. **Konsep Nilai Shapley (Shapley Values)** Kerangka kerja SHAP berakar secara matematis dari Teori Permainan Kooperatif (_Cooperative Game Theory_) (Li, 2025). Dalam konteks ini, setiap atribut input kendaraan seperti _max power_, _car age_, _mileage_, dan jenis transmisi dianalogikan sebagai "pemain" yang berkolaborasi untuk merumuskan nilai taksiran harga akhir (Asliyan, 2026). Selanjutnya, Nilai Shapley (𝜙𝑖) dihitung untuk menguantifikasi rata-rata kontribusi marginal dari fitur ke-𝑖 terhadap seluruh kemungkinan kombinasi subset fitur 𝑆 ⊆ 𝐹 ∖ {𝑖}: 

\|𝑆\|! (\|𝐹\| − \|𝑆\| − 1)! **(4)** 𝜙𝑖(𝑥) = ∑ \[𝑓𝑥(𝑆 ∪ {𝑖})

\|𝐹\|!

𝑆⊆𝐹∖{𝑖}

− 𝑓𝑥(𝑆)\] 

 Keterangan: 

- ϕi(x): nilai Shapley untuk fitur ke-iii pada observasi x. 
- F: himpunan seluruh fitur input kendaraan. 
- S: subset fitur yang tidak mencakup fitur ke-i. 
- ∣_S_∣: jumlah fitur dalam subset S. 
- ∣_F_∣: jumlah seluruh fitur input. 
- fx(S∪{ 𝑖 }: prediksi model ketika fitur ke- 𝑖 ditambahkan ke subset 

<div></div>

- fx(S): prediksi model berdasarkan subset _S_ sebelum fitur ke- 𝑖 ditambahkan. 
- !: operator faktorial, yang digunakan untuk memberikan bobot pada setiap subset fitur. 

2\. **Modul SHAP TreeExplainer** Khusus untuk algoritma berbasis pohon seperti XGBoost, diterapkan modul TreeSHAP (TreeExplainer) guna melakukan kalkulasi keterjelasan secara presisi (Li, 2025). Modul ini memanfaatkan hirarki internal dari struktur pohon keputusan untuk menghitung nilai Shapley secara eksak (Aşlıyan, 2026). Melalui mekanisme tersebut, proses komputasi dapat berjalan dalam waktu polinomial yang jauh lebih efisien dibandingkan teknik sampling berbasis permutasi umum (Li, 2025). 

### 2.1.4 Metrik Evaluasi Regresi dan Pra-Pemrosesan Data Guna mengukur kinerja prediktif dari model XGBoost Regressor, diterapkan 

tiga metrik evaluasi regresi kuantitatif (Li, 2025). Penggunaan metrik evaluasi standar tersebut bertujuan untuk menilai akurasi serta presisi estimasi model secara terukur (Phu et al., 2026). 

1. **R-Squared (**𝑹𝟐 **Score / Koefisien Determinasi)** Mengukur seberapa besar proporsi varians dari variabel target (_Price_) yang berhasil dijelaskan oleh fitur-fitur prediktor dalam model: 

1 − ∑ᵢ₌₁ⁿ (𝑦ᵢ − ŷᵢ)² **(5)** 𝑅² = 

∑ᵢ₌₁ⁿ (𝑦ᵢ − 𝑦̄ )²

Keterangan: 

- 𝑅2: koefisien determinasi yang menunjukkan kemampuan model dalam menjelaskan variasi nilai aktual. 
- 𝑦𝑖: nilai aktual harga mobil bekas. 
- 𝑦̂𝑖: nilai harga yang diprediksi model. 
- 𝑦̄: rata-rata nilai aktual harga mobil bekas. 
- 𝑛: jumlah observasi. 

2. **Mean Absolute Error (MAE)** 

Mengukur rata-rata besarnya kesalahan absolut antara harga prediksi dan harga aktual: 

𝑀𝐴𝐸 = 1/𝑛 ∑ᵢ₌₁ⁿ \|𝑦ᵢ − ŷᵢ\| 

Keterangan: 

- 𝑀𝐴𝐸: rata-rata nilai absolut kesalahan prediksi. 
- 𝑦𝑖: nilai aktual harga mobil bekas.  
- 𝑦̂: nilai harga yang diprediksi model. 
- 𝑛: jumlah observasi. 
- \|𝑦𝑖 − 𝑦̂𝑖\|: selisih absolut antara harga aktual dan harga prediksi. 

3. **Root Mean Squared Error (RMSE)** Mengukur akar kuadrat dari rata-rata kuadrat kesalahan prediksi yang memberikan penalti lebih berat pada kesalahan berskala besar: 

𝑛

1 2 𝑅𝑀𝑆𝐸 = √ ∑(𝑦𝑖 − 𝑦̂𝑖) **(7)** 

𝑛

𝑖=1

 Keterangan: 

- 𝑅𝑀𝑆𝐸: akar kuadrat dari rata-rata kuadrat kesalahan prediksi. 
- 𝑦𝑖: nilai aktual harga mobil bekas. 
- 𝑦̂𝑖: nilai harga yang diprediksi model. 
- 𝑛: jumlah observasi. 
- (𝑦𝑖 − 𝑦̂𝑖)2:kuadrat selisih antara harga aktual dan harga prediksi. 

## 2.2 Teknologi Pengembangan Untuk merealisasikan dan mengimplementasikan sistem prediksi harga 

mobil bekas berbasis web yang terintegrasi dengan kerangka XAI, digunakan sekumpulan perangkat lunak dan pustaka (_libraries_) berbasis Python sebagai berikut: 

### 2.2.1 Python Python digunakan sebagai bahasa pemrograman utama dalam seluruh 

tahapan alur kerja penelitian, mulai dari pra-pemrosesan data hingga pelatihan model (Hasibuan et al., 2022). Selain itu, bahasa ini diandalkan untuk 

mengeksekusi kalkulasi SHAP serta mengoperasikan antarmuka aplikasi web secara terintegrasi (Anggara et al., 2025). Pemilihan Python didasari oleh ketersediaan ekosistem komputasi ilmiah (scientific computing) yang kaya, stabil, dan terstruktur secara modular (Hasibuan et al., 2022). 

### 2.2.2 XGBoost XGBoost merupakan pustaka machine learning berbasis Python yang 

digunakan untuk mengimplementasikan algoritma eXtreme Gradient Boosting (Anggara et al., 2025). Pustaka ini memungkinkan pembangunan model regresi yang efisien dan akurat melalui modul XGBRegressor (Li, 2025). Dalam penelitian ini, XGBoost diandalkan untuk melatih model prediksi harga mobil bekas berdasarkan fitur kendaraan yang telah melalui tahap pra-pemrosesan (Anggara et al., 2025). Selain itu, pustaka ini memfasilitasi kustomisasi hyperparameter pembelajaran guna mengoptimalkan proses inferensi prediksi pada data kendaraan baru (Li, 2025). 

### 2.2.3 SHAP SHAP merupakan library Python khusus yang dikembangkan untuk 

mengimplementasikan kerangka kerja Explainable Artificial Intelligence (XAI) (Robiul R et al., 2025). Pustaka ini memungkinkan pembongkaran alur keputusan internal model komputasi secara transparan dan terukur (Aşlıyan, 2026). Dalam praktiknya, modul shap.TreeExplainer dihubungkan secara langsung dengan objek model XGBRegressor yang telah dilatih guna mengekstraksi nilai Shapley (Li, 2025). Selain itu, fungsi visualisasi seperti shap.summary\_plot, shap.plots.beeswarm, dan shap.plots.waterfall dimanfaatkan untuk menghasilkan grafik keterjelasan global maupun lokal yang intuitif (Robiul R et al., 2025). 

## 2.3 Penelitian Terdahulu  Tinjauan terhadap penelitian terdahulu dilakukan untuk memahami berbagai metode yang telah digunakan dalam prediksi harga mobil bekas, termasuk pendekatan pemodelan dan interpretabilitas yang diterapkan. Tinjauan ini juga digunakan untuk mengidentifikasi persamaan, perbedaan, serta celah penelitian yang menjadi dasar pelaksanaan penelitian ini. Berikut beberapa penelitian terdahulu yang relevan. 

### _Tabel 2.1 Penelitian Terdahulu_ 

| **No**  | **1**  |
| --- | --- |
| **Peneliti & Tahun**  | M. M. Abdurrachman, L. Junaedi, dan A. Muchayan (2023)  |
| **Judul Penelitian**  | Pengembangan Website Sistem Pendukung Keputusan menggunakan Metode Analytical Hierarchy Process untuk Menentukan Pembelian Mobil  |
| **Metode / Algoritma**  | Analytical Hierarchy Process (AHP) dan sistem pendukung keputusan berbasis website. Kriteria yang digunakan meliputi tahun pembuatan, kapasitas mesin, warna, harga beli, kepemilikan awal, jarak tempuh, servis berkala, dan kondisi bodi.  |
| **Hasil Penelitian**  | Penelitian menghasilkan rancangan sistem pendukung keputusan berbasis website untuk membantu proses pemilihan mobil baru maupun bekas dengan mempertimbangkan delapan kriteria. Abstrak yang tersedia tidak mencantumkan nilai evaluasi prediksi atau metrik kinerja numerik.  |
| **Perbedaan / Research Gap**  | Penelitian berfokus pada pemeringkatan alternatif kendaraan berdasarkan bobot kriteria AHP. Pendekatan tersebut berbeda dari regresi yang memperkirakan harga sebagai nilai kontinu berdasarkan data historis. Penjelasan kontribusi fitur pada model prediksi menggunakan SHAP tidak menjadi bagian dari pembahasan.  |
| **Link Jurnal**  | [https://doi.org/10.47927/jikb.v14i2a.684 ](https://doi.org/10.47927/jikb.v14i2a.684) |
| **No**  | **2**  |
| **Peneliti & Tahun**  | J. Anggara, F. R. Ramadhan, A. F. Syofian, A. A. Panjaitan, dan R. F. Fithra (2025)  |
| **Judul Penelitian**  | Pengembangan Sistem Prediksi Harga dan Rekomendasi Mobil Bekas Berbasis Machine Learning  |
| **Metode / Algoritma**  | XGBoost Regressor untuk prediksi harga, dibandingkan dengan Linear Regression, Lasso, dan Ridge; sistem rekomendasi menggunakan metode berbasis aturan (\*rule-based\*) dan diimplementasikan melalui aplikasi web Flask.  |
| **Hasil Penelitian**  | Model XGBoost memperoleh R² sebesar 97,79% pada data latih dan 89,90% pada data uji, dengan MSE 2,3129 dan RMSE 1,5208. Sistem juga menyediakan rekomendasi kendaraan berdasarkan kriteria yang ditentukan pengguna.  |
| **Perbedaan / Research Gap**  | Penelitian menggabungkan prediksi harga dengan rekomendasi kendaraan dan menggunakan XGBoost sebagai salah satu komponen utama sistem. Pembahasan menekankan kinerja prediksi serta fungsi rekomendasi; analisis kontribusi fitur menggunakan SHAP belum dilaporkan.  |
| **Link Jurnal**  | [https://doi.org/10.37802/joti.v7i1.987 ](https://doi.org/10.37802/joti.v7i1.987) |
| **No**  | **3**  |
| **Peneliti & Tahun**  | R. Aşlıyan (2026)  |

| **Judul Penelitian**  | Genetic Algorithm Based Hyperparameter Optimization of XGBoost for Car Price Determination with Smooth Target Encoding and SHAP-Based Interpretability  |
| --- | --- |
| **Metode / Algoritma**  | XGBoost Regressor, optimasi hyperparameter menggunakan Genetic Algorithm, Smooth Target Encoding, 5-fold cross-validation, dan TreeSHAP.  |
| **Hasil Penelitian**  | XGBoost yang dioptimasi dengan Genetic Algorithm memperoleh R² Log sebesar 0,7576 dan MAE sebesar 113.458 INR. SHAP digunakan untuk menganalisis kontribusi fitur terhadap prediksi harga.  |
| **Perbedaan / Research Gap**  | Penelitian memiliki keterkaitan langsung karena menggunakan XGBoost dan SHAP, tetapi fokus utamanya adalah optimasi hiperparameter melalui Genetic Algorithm dan penggunaan Smooth Target Encoding. Dengan demikian, kontribusi studi terutama berada pada strategi optimasi model, sedangkan fokus implementasi dan penyajian penjelasan SHAP pada prototipe sistem merupakan ruang pembahasan yang berbeda.  |
| **Link Jurnal**  | [https://as-proceeding.com/index.php/ijanser/article/view/3194 ](https://as-proceeding.com/index.php/ijanser/article/view/3194) |
| **No**  | **4**  |
| **Peneliti & Tahun**  | B. E. S. Dewi, S. Haikal, H. S. Sulistyowati, R. Fitriani, dan D. P. Kuswandono (2024)  |
| **Judul Penelitian**  | Penerapan Machine Learning Menggunakan Algoritma Random Forest untuk Prediksi Harga Mobil Bekas  |
| **Metode / Algoritma**  | Random Forest menggunakan data historis kendaraan dengan atribut seperti model, tahun produksi, kapasitas mesin, jarak tempuh, transmisi, bahan bakar, dan wilayah. Model dikembangkan sebagai aplikasi web.  |
| **Hasil Penelitian**  | Model Random Forest dilaporkan mampu menjelaskan sekitar 90% variasi harga berdasarkan masukan pengguna. Aplikasi web memungkinkan pengguna memasukkan spesifikasi kendaraan dan memperoleh estimasi harga.  |
| **Perbedaan / Research Gap**  | Penelitian menggunakan Random Forest untuk memprediksi harga mobil bekas. Fokusnya berada pada penerapan dan kinerja model tersebut, sedangkan penggunaan XGBoost sebagai model prediksi serta SHAP untuk menjelaskan kontribusi fitur belum dibahas.  |
| **Link Jurnal**  | [https://doi.org/10.65624/tridi.v2i2.38 ](https://doi.org/10.65624/tridi.v2i2.38) |
| **No**  | **5**  |
| **Peneliti & Tahun**  | S. Bergmann dan S. Feuerriegel (2025)  |
| **Judul Penelitian**  | Machine Learning for Predicting Used Car Resale Prices Using Granular Vehicle Equipment Information  |

| **Metode / Algoritma**  | Pendekatan machine learning pada data penjualan kendaraan nyata, dengan pemrosesan informasi perlengkapan kendaraan yang sangat rinci. Studi melibatkan dataset 92.239 transaksi serta lebih dari 50.000 opsi perlengkapan; metode yang dicantumkan dalam daftar pustaka meliputi LightGBM, Random Forest, Neural Network, dan SHAP.  |
| --- | --- |
| **Hasil Penelitian**  | Penambahan informasi perlengkapan kendaraan meningkatkan performa prediksi, dengan penurunan MAE sebesar 3,27%. Penelitian menekankan bahwa konfigurasi kendaraan yang lebih rinci membantu estimasi nilai jual kembali.  |
| **Perbedaan / Research Gap**  | Penelitian menekankan pemanfaatan informasi perlengkapan kendaraan yang sangat terperinci untuk meningkatkan prediksi nilai jual kembali dan menggunakan SHAP untuk mengkaji pengaruh fitur. Fokus tersebut berbeda dari penggunaan XGBoost sebagai model utama dengan penjelasan SHAP pada fitur kendaraan yang digunakan dalam sistem prediksi.  |
| **Link Jurnal**  | [https://doi.org/10.1016/j.eswa.2024.125640 ](https://doi.org/10.1016/j.eswa.2024.125640) |
| **No**  | **6**  |
| **Peneliti & Tahun**  | L. Bukvić, J. Pašagić Škrinjar, T. Fratrović, dan B. Abramović (2022)  |
| **Judul Penelitian**  | Price Prediction and Classification of Used-Vehicles Using Supervised Machine Learning  |
| **Metode / Algoritma**  | Pengumpulan data kendaraan dari platform Njuškalo di Kroasia, pembersihan nilai kosong dan data berulang, analisis atribut, serta pendekatan supervised learning yang melibatkan regresi linier dan klasifikasi untuk menganalisis harga serta tren pasar.  |
| **Hasil Penelitian**  | Pada dataset kedua, model regresi linier dilaporkan memprediksi kenaikan harga dengan akurasi 95%. Analisis menunjukkan rata-rata harga kendaraan naik sekitar EUR 1.391 per kendaraan, sedangkan rata-rata jarak tempuh turun sekitar 8.060 km di antara dua periode pengumpulan data.  |
| **Perbedaan / Research Gap**  | Penelitian mengevaluasi beberapa metode supervised learning untuk prediksi dan klasifikasi harga kendaraan berdasarkan data pasar Kroasia. Pembahasan berfokus pada performa model dan karakteristik pasar, sedangkan penggunaan XGBoost beserta analisis kontribusi fitur melalui SHAP belum menjadi fokus.  |
| **Link Jurnal**  | [https://doi.org/10.3390/su142417034 ](https://doi.org/10.3390/su142417034) |
| **No**  | **7**  |
| **Peneliti & Tahun**  | B. Cui, Z. Ye, H. Zhao, Z. Renqing, L. Meng, dan Y. Yang (2022)  |
| **Judul Penelitian**  | Used Car Price Prediction Based on the Iterative Framework of XGBoost+LightGBM  |
| **Metode / Algoritma**  | Kerangka iteratif DXL yang mengombinasikan XGBoost dan LightGBM dengan Deep Residual Network (ResNet). Hasil prediksi jaringan residual digabungkan dengan fitur awal, kemudian diproses melalui kerangka iteratif.  |

| **Hasil Penelitian**  | Kerangka DXL mencapai akurasi 75% pada eksperimen yang dilaporkan, dibandingkan 51% untuk Random Forest, 53% untuk XGBoost, 55% untuk LightGBM, dan 63% untuk ResNet.  |
| --- | --- |
| **Perbedaan / Research Gap**  | Penelitian mengembangkan kerangka iteratif yang menggabungkan XGBoost, LightGBM, dan ResNet untuk meningkatkan kinerja prediksi. Pendekatan tersebut berfokus pada fusi fitur dan pelatihan iteratif, sementara penjelasan hasil prediksi menggunakan SHAP tidak dilaporkan.  |
| **Link Jurnal**  | [https://doi.org/10.3390/electronics11182932 ](https://doi.org/10.3390/electronics11182932) |
| **No**  | **8**  |
| **Peneliti & Tahun**  | I Komang Febbry Freddyandika, K. O. Sanjaya, dan I. K. N. A. Jaya (2024)  |
| **Judul Penelitian**  | Sistem Pendukung Keputusan Pemilihan Mobil Bekas Berkualitas Menggunakan Metode MOORA  |
| **Metode / Algoritma**  | Metode Multi-Objective Optimization on the basis of Ratio Analysis (MOORA), diimplementasikan menggunakan Python. Sistem mempertimbangkan tujuh kriteria untuk memeringkat 17 alternatif mobil bekas.  |
| **Hasil Penelitian**  | Harga menjadi kriteria dengan bobot terbesar, yaitu 21,06%. Alternatif yang memperoleh peringkat tertinggi adalah Suzuki APV dengan nilai 0,1657. Akurasi peringkat yang dilaporkan mencapai 88,24% untuk tiga atau empat alternatif teratas dan 76,47% untuk lima alternatif teratas.  |
| **Perbedaan / Research Gap**  | Penelitian menggunakan MOORA untuk memeringkat alternatif mobil berdasarkan sejumlah kriteria. Pendekatan ini berorientasi pada pengambilan keputusan multikriteria, bukan estimasi harga kontinu dari data historis menggunakan XGBoost atau penjelasan kontribusi fitur melalui SHAP.  |
| **Link Jurnal**  | [https://doi.org/10.32795/resi.v3i1.5810 ](https://doi.org/10.32795/resi.v3i1.5810) |
| **No**  | **9**  |
| **Peneliti & Tahun**  | S. Guo dan B. Zhang (2024)  |
| **Judul Penelitian**  | Revolutionizing the Used Car Market: Predicting Prices with XGBoost  |
| **Metode / Algoritma**  | XGBoost Regressor pada lebih dari 110.000 data mobil bekas di Inggris, dengan pembanding seperti Decision Tree, Random Forest, ExtraTrees, dan Linear Regression. Tahap pengolahan data mencakup penanganan nilai tidak valid, pencilan, dan data kategorikal.  |
| **Hasil Penelitian**  | XGBoost memperoleh R² sebesar 0,9817, MAE sebesar 0,1885, dan MSE sebesar 0,0665 pada eksperimen yang dilaporkan.  |
| **Perbedaan / Research Gap**  | Penelitian membandingkan XGBoost dengan beberapa algoritma lain dan melaporkan kinerja prediksinya pada data pasar mobil bekas. Fokusnya adalah perbandingan performa, sedangkan kontribusi fitur terhadap hasil prediksi belum dianalisis menggunakan SHAP.  |
| **Link Jurnal**  | [https://doi.org/10.54254/2755-2721/48/20241349 ](https://doi.org/10.54254/2755-2721/48/20241349) |
| **No**  | **10**  |

| **Peneliti & Tahun**  | E. Hasibuan dan A. Karim (2022)  |
| --- | --- |
| **Judul Penelitian**  | Implementasi Machine Learning untuk Prediksi Harga Mobil Bekas dengan Algoritma Regresi Linear Berbasis Web  |
| **Metode / Algoritma**  | Regresi Linear menggunakan dataset harga mobil bekas dari Kaggle. Data latih dan uji digunakan untuk membangun model, kemudian hasil prediksi disajikan melalui website.  |
| **Hasil Penelitian**  | Model regresi linier dilaporkan mencapai tingkat akurasi sebesar 76% pada pengujian data latih dan data uji.  |
| **Perbedaan / Research Gap**  | Penelitian menerapkan regresi linear pada aplikasi berbasis web untuk memperkirakan harga mobil bekas. Pendekatan tersebut berfokus pada pemodelan linier dan penyajian prediksi, sedangkan XGBoost untuk mempelajari pola nonlinier serta SHAP untuk menjelaskan kontribusi fitur belum digunakan.  |
| **Link Jurnal**  | [https://doi.org/10.32409/jikstik.21.4.3327 ](https://doi.org/10.32409/jikstik.21.4.3327) |
| **No**  | **11**  |
| **Peneliti & Tahun**  | K. Jabeen, P. Latha, G. Mahitha, dan S. Indranil (2026)  |
| **Judul Penelitian**  | A Comparative Analysis of Regression Models for Used Car Price Prediction  |
| **Metode / Algoritma**  | Perbandingan Linear Regression, Random Forest, RNN, LSTM, CNN+LSTM, dan Voting Regressor pada data CarDekho. SHAP dan LIME digunakan untuk menjelaskan kontribusi fitur, dan model diterapkan dalam aplikasi web berbasis Flask.  |
| **Hasil Penelitian**  | Voting Regressor dilaporkan memperoleh R² sebesar 0,957 dengan MAPE 13,1%, sedangkan Random Forest memperoleh R² sebesar 0,934. SHAP dan LIME digunakan untuk meningkatkan transparansi penjelasan hasil prediksi.  |
| **Perbedaan / Research Gap**  | Penelitian membandingkan berbagai model regresi dan deep learning serta menggunakan Voting Regressor yang menggabungkan beberapa model berbeda. Cakupannya luas dan berorientasi pada perbandingan performa serta penjelasan hasil model. Fokus penggunaan XGBoost yang disertai SHAP secara khusus lebih terarah pada kontribusi fitur terhadap prediksi yang dihasilkan oleh model XGBoost.  |
| **Link Jurnal**  | [https://doi.org/10.15662/ijeetr.2026.0802247 ](https://doi.org/10.15662/ijeetr.2026.0802247) |
| **No**  | **12**  |
| **Peneliti & Tahun**  | S. Khoirunnisa, N. Rahaninsih, I. Ali, dan W. Prihartono (2026)  |
| **Judul Penelitian**  | Analisis Faktor Penentu Harga Mobil Bekas Menggunakan Model Random Forest Regressor serta Perbandingan Linear  |
| **Metode / Algoritma**  | Random Forest Regressor dibandingkan dengan Multiple Linear Regression pada 4.009 data kendaraan dari Kaggle. Proses mencakup data cleaning, rekayasa fitur, penanganan pencilan menggunakan IQR, GridSearchCV, serta evaluasi R², MAE, MSE, dan RMSE.  |

| **Hasil Penelitian**  | Random Forest memperoleh R² sebesar 0,6827, lebih tinggi daripada Multiple Linear Regression sebesar 0,5673. Mileage dan usia kendaraan teridentifikasi sebagai faktor dominan berdasarkan analisis feature importance.  |
| --- | --- |
| **Perbedaan / Research Gap**  | Penelitian membandingkan Random Forest dengan regresi linier dan membahas faktor yang berhubungan dengan harga mobil bekas. Fokusnya berada pada model Random Forest dan penanganan data, sedangkan penggunaan XGBoost serta analisis kontribusi fitur dengan SHAP belum dibahas.  |
| **Link Jurnal**  | [https://jurnal.fikom.umi.ac.id/index.php/LINIER/article/view/3346 ](https://jurnal.fikom.umi.ac.id/index.php/LINIER/article/view/3346) |
| **No**  | **13**  |
| **Peneliti & Tahun**  | E. K. Khotimah, D. I. Swasono, dan G. W. Fajarianto (2025)  |
| **Judul Penelitian**  | Forecasting Used Car Prices Using Machine Learning  |
| **Metode / Algoritma**  | Artificial Neural Network (ANN), Random Forest Regression, dan evaluasi menggunakan Mean Absolute Error (MAE). Dataset berasal dari sumber Kaggle sebagaimana dilaporkan dalam artikel.  |
| **Hasil Penelitian**  | ANN memperoleh MAE sebesar 0,035, lebih rendah dibandingkan Random Forest Regression dengan MAE sebesar 0,047. Berdasarkan metrik yang dilaporkan, ANN menghasilkan kesalahan prediksi yang lebih rendah pada eksperimen tersebut.  |
| **Perbedaan / Research Gap**  | Penelitian membandingkan Artificial Neural Network dan Random Forest menggunakan MAE. Cakupan tersebut belum mencakup XGBoost sebagai model prediksi maupun pemanfaatan SHAP untuk menjelaskan kontribusi fitur terhadap estimasi harga.  |
| **Link Jurnal**  | [https://doi.org/10.25299/itjrd.2025.18031 ](https://doi.org/10.25299/itjrd.2025.18031) |
| **No**  | **14**  |
| **Peneliti & Tahun**  | B. Kriswantara dan R. Sadikin (2022)  |
| **Judul Penelitian**  | Used Car Price Prediction with Random Forest Regressor Model  |
| **Metode / Algoritma**  | Random Forest Regressor pada 8.128 data dan 13 atribut dari Kaggle, dengan proses transformasi atribut kategorikal dan pengujian terhadap data uji. Penelitian juga membandingkan hasil dengan beberapa pendekatan regresi lain.  |
| **Hasil Penelitian**  | Random Forest menghasilkan MAE sebesar 1,006, RMSE sebesar 1,452, dan R² sebesar 0,89. Nilai ini lebih baik dibandingkan hasil KNN yang dicantumkan sebagai pembanding, yaitu R² 0,85, MAE 2,01, dan RMSE 4,01.  |
| **Perbedaan / Research Gap**  | Penelitian menggunakan Random Forest Regressor dan Decision Tree untuk memperkirakan harga kendaraan. Fokusnya berada pada pemodelan berbasis Random Forest dan analisis hubungan antarvariabel; penggunaan XGBoost dan penjelasan hasil prediksi dengan SHAP belum menjadi bagian kajian.  |

| **Link Jurnal**  | [https://doi.org/10.52362/jisicom.v6i1.752 ](https://doi.org/10.52362/jisicom.v6i1.752)atau [http://journal.stmikjayakarta.ac.id/index.php/jisicom ](http://journal.stmikjayakarta.ac.id/index.php/jisicom) |
| --- | --- |
| **No**  | **15**  |
| **Peneliti & Tahun**  | T. Li (2025)  |
| **Judul Penelitian**  | Used Car Price Prediction and Feature Importance Analysis Using XGBoost and SHAP  |
| **Metode / Algoritma**  | XGBoost Regressor dibandingkan dengan Linear Regression, Ridge, Lasso, dan Random Forest pada 7.253 data mobil bekas dari India. SHAP digunakan untuk menganalisis pengaruh fitur terhadap harga.  |
| **Hasil Penelitian**  | XGBoost memperoleh skor R² sebesar 0,87 dan RMSE terendah di antara model yang dibandingkan. SHAP menunjukkan bahwa power, year, km\_driven, transmission, dan engine merupakan fitur penting.  |
| **Perbedaan / Research Gap**  | Penelitian membandingkan XGBoost dengan Random Forest, Linear Regression, Ridge, dan Lasso serta menggunakan SHAP untuk mengidentifikasi fitur penting. Pembahasan utamanya adalah evaluasi komparatif model dan analisis feature importance. Fokus tersebut berbeda dari penerapan XGBoost yang disertai penyajian penjelasan SHAP dalam prototipe sistem prediksi.  |
| **Link Jurnal**  | [https://doi.org/10.54097/kv2fnv60 ](https://doi.org/10.54097/kv2fnv60) |
| **No**  | **16**  |
| **Peneliti & Tahun**  | A. A. Maulana, K. Latifah, dan N. D. Saputro (2025)  |
| **Judul Penelitian**  | Implementasi Algoritma Random Forest Regression untuk Estimasi Harga Mobil Bekas Merek Toyota  |
| **Metode / Algoritma**  | Random Forest Regression untuk data kendaraan Toyota dari Kaggle. Tahapan mencakup CRISP-DM, penghapusan data duplikat, Label Encoding, pembagian data 80:20, GridSearchCV, dan 5-Fold Cross Validation.  |
| **Hasil Penelitian**  | Setelah 39 data duplikat dihapus, dataset berisi 6.699 data valid. Model terbaik menghasilkan MAE sebesar 768,82 GBP, RMSE sebesar 1.232,07 GBP, dan R² sebesar 0,962.  |
| **Perbedaan / Research Gap**  | Penelitian dibatasi pada estimasi harga mobil bekas merek Toyota menggunakan Random Forest. Cakupan merek dan algoritmanya lebih spesifik, sedangkan pemodelan menggunakan XGBoost dan penjelasan kontribusi fitur dengan SHAP belum dibahas.  |
| **Link Jurnal**  | [https://doi.org/10.51401/jinteks.v7i3.6439 ](https://doi.org/10.51401/jinteks.v7i3.6439) |
| **No**  | **17**  |
| **Peneliti & Tahun**  | B. Q. Phu, P. H. Phuc, dan P. T. Son (2026)  |
| **Judul Penelitian**  | Car Price Analysis Using Data Collected from an Online Sales Platform  |

| **Metode / Algoritma**  | Pengumpulan data harga kendaraan dari platform penjualan daring ChoTot di Vietnam, diikuti exploratory data analysis, preprocessing, dan eksperimen pemilihan model prediksi. XGBoost digunakan untuk membangun model prediksi pada data yang dikumpulkan langsung dari pasar.  |
| --- | --- |
| **Hasil Penelitian**  | Model XGBoost memperoleh R² sebesar 0,776 dengan parameter default dan 0,779 setelah optimasi parameter.  |
| **Perbedaan / Research Gap**  | Penelitian menggunakan data penjualan nyata dari platform ChoTot dan mengoptimalkan XGBoost untuk menganalisis harga kendaraan. Nilai utamanya terletak pada pemanfaatan data pasar daring dan evaluasi model; analisis kontribusi fitur menggunakan SHAP belum menjadi fokus yang dilaporkan.  |
| **Link Jurnal**  | [https://doi.org/10.5815/ijitcs.2026.01.07 ](https://doi.org/10.5815/ijitcs.2026.01.07) |
| **No**  | **18**  |
| **Peneliti & Tahun**  | N. Prayogi, P. Sudarmaningtyas, dan A. Arrosyidi (2025)  |
| **Judul Penelitian**  | Sistem Pendukung Keputusan Pemilihan Mobil Bekas Berbasis Web Menggunakan Metode Weighted Product  |
| **Metode / Algoritma**  | Weighted Product (WP) pada sistem pendukung keputusan berbasis web. Validasi dilakukan dengan membandingkan peringkat yang dihasilkan sistem dengan perhitungan manual dan melalui white-box testing.  |
| **Hasil Penelitian**  | Peringkat yang dihasilkan aplikasi sesuai dengan perhitungan manual. Pengujian white-box melaporkan perhitungan WP berjalan tanpa kesalahan dan nilai Cyclomatic Complexity sebesar 10.  |
| **Perbedaan / Research Gap**  | Penelitian menggunakan Weighted Product untuk memeringkat kendaraan berdasarkan bobot kriteria. Pendekatan ini berbeda dari prediksi harga kontinu berbasis data historis dengan XGBoost dan tidak mencakup penjelasan prediksi menggunakan SHAP.  |
| **Link Jurnal**  | [https://doi.org/10.52158/jacost.v6i2.1224 ](https://doi.org/10.52158/jacost.v6i2.1224) |
| **No**  | **19**  |
| **Peneliti & Tahun**  | D. Robiul R, M. Al-Adib, R. Antoni, D. Mollana F, R. S, F. Hamdi R, dan A. Setiawan (2025)  |
| **Judul Penelitian**  | Explainable Machine Learning untuk Prediksi Harga Mobil Bekas dan Analisis Faktor Penentu Harga  |
| **Metode / Algoritma**  | Perbandingan Linear Regression dan Random Forest pada 2.059 data mobil bekas dengan 19 fitur rekayasa. SHAP digunakan untuk menjelaskan kontribusi fitur pada model dengan kinerja terbaik.  |
| **Hasil Penelitian**  | Random Forest memperoleh R² sebesar 0,819 dan MAE sebesar 294.591, lebih baik daripada Linear Regression dengan R² 0,771 dan MAE 716.221,3. SHAP menunjukkan max power, usia kendaraan, panjang, lebar, dan mileage sebagai faktor dominan.  |

| **Perbedaan / Research Gap**  | Penelitian menerapkan Random Forest dan SHAP untuk memprediksi harga mobil bekas serta mengidentifikasi faktor penentu harga. Perbedaannya terletak pada penggunaan Random Forest sebagai model utama, sedangkan XGBoost sebagai model prediksi merupakan pendekatan yang berbeda untuk dianalisis dengan SHAP.  |
| --- | --- |
| **Link Jurnal**  | [https://doi.org/10.56689/infokom.v13i1.2322 ](https://doi.org/10.56689/infokom.v13i1.2322) |
| **No**  | **20**  |
| **Peneliti & Tahun**  | R. Safitri, I. R. Mauliyani, R. Risnawati, A. Lestari, dan S. Nurdiani (2025)  |
| **Judul Penelitian**  | Pengembangan Aplikasi Prediksi Harga Mobil Bekas Menggunakan Algoritma Random Forest  |
| **Metode / Algoritma**  | Random Forest menggunakan dataset CarDekho Used Car Prices dari Kaggle. Proses meliputi pengumpulan data, EDA, pemeriksaan missing values, encoding kategori, pembagian data latih dan uji 80:20, serta implementasi aplikasi menggunakan Streamlit.  |
| **Hasil Penelitian**  | Model memperoleh R² sebesar 0,9505, MAE sebesar 130.309, dan RMSE sebesar 212.103 dalam satuan harga dataset yang dilaporkan artikel. Fitur km\_driven, vehicle\_age, max\_power, dan mileage menjadi faktor penting dalam prediksi.  |
| **Perbedaan / Research Gap**  | Penelitian mengembangkan aplikasi prediksi harga mobil bekas menggunakan Random Forest. Fokus utama berada pada penerapan model tersebut dalam aplikasi, sedangkan penggunaan XGBoost dan penjelasan kontribusi fitur melalui SHAP belum menjadi cakupan kajian.  |
| **Link Jurnal**  | [https://jnkti.serambimekkah.org/jnkti/index.php/jnkti ](https://jnkti.serambimekkah.org/jnkti/index.php/jnkti) |
| **No**  | **21**  |
| **Peneliti & Tahun**  | Y. Zhu (2023)  |
| **Judul Penelitian**  | Prediction of the Price of Used Cars Based on Machine Learning Algorithms  |
| **Metode / Algoritma**  | XGBoost, Neural Network, dan Support Vector Machine (SVM) untuk membandingkan kinerja prediksi harga mobil bekas.  |
| **Hasil Penelitian**  | XGBoost dilaporkan memperoleh R² sekitar 0,98, lebih tinggi dibandingkan Neural Network (0,57) dan SVM (0,22) pada eksperimen yang dilaporkan.  |
| **Perbedaan / Research Gap**  | Penelitian membandingkan XGBoost dengan Neural Network dan SVM serta menitikberatkan evaluasi kinerja prediksi. Penjelasan kontribusi fitur dengan SHAP belum dibahas, sehingga alasan yang mendasari prediksi model belum menjadi bagian utama analisis.  |
| **Link Jurnal**  | [https://doi.org/10.54254/2755-2721/6/20230917 ](https://doi.org/10.54254/2755-2721/6/20230917) |

## Dalam penelitian Li (2025), hasil analisis SHAP menunjukkan bahwa daya 

## mesin (_power_), tahun produksi (_year_), jarak tempuh (_kilometers driven_), tipe 

transmisi (_transmission_), dan kapasitas mesin (_engine_) termasuk lima fitur yang paling berpengaruh terhadap prediksi harga mobil bekas. Aşlıyan (2026) menggabungkan optimasi Algoritma Genetika dengan XGBoost dan _TreeSHAP_ untuk meningkatkan kinerja prediksi sekaligus menjelaskan kontribusi fitur. Penelitian Bergmann dan Feuerriegel (2025) juga menunjukkan bahwa informasi perlengkapan kendaraan yang lebih rinci dapat meningkatkan hasil prediksi, dengan penurunan MAE sebesar 3,27%. Analisis SHAP dalam penelitian tersebut turut memperlihatkan bahwa usia kendaraan dan jarak tempuh memberikan kontribusi negatif yang besar terhadap nilai jual kendaraan. Temuan serupa juga dijumpai dalam penelitian Robiul R et al. (2025), yang mengidentifikasi daya maksimum, usia kendaraan, dimensi kendaraan, dan jarak tempuh sebagai faktor penting dalam prediksi harga menggunakan Random Forest dan SHAP. Hasil penelitian tersebut menunjukkan bahwa karakteristik kendaraan memiliki kontribusi yang berbeda terhadap nilai prediksi dan dapat dianalisis menggunakan metode interpretasi model. 

Dari sisi pengembangan model prediksi, penelitian Anggara et al. (2025) menunjukkan bahwa XGBoost mampu memperoleh nilai R² sebesar 89,90% pada data pengujian untuk memprediksi harga mobil bekas. Hasil yang sejalan dilaporkan oleh Zhu (2023), yang memperoleh nilai R² sekitar 0,98 menggunakan XGBoost, serta Guo dan Zhang (2024) dengan nilai R² sebesar 0,9817. Sementara itu, penelitian lain menggunakan Random Forest dan regresi linear sebagai pendekatan untuk memperkirakan harga kendaraan berdasarkan karakteristiknya. Berdasarkan berbagai penelitian tersebut, OtoValue dikembangkan dengan mengintegrasikan XGBoost Regressor dan _Tree SHAP_ ke dalam aplikasi web yang menggunakan dataset mobil bekas di Indonesia. Sistem ini tidak hanya menghasilkan estimasi harga, tetapi juga menyajikan kontribusi fitur secara global dan lokal agar pengguna dapat memahami faktor yang memengaruhi hasil prediksi. 

## 2.4 Research Gap Meskipun penelitian prediksi harga mobil bekas telah banyak memanfaatkan 

machine learning, masih terdapat peluang untuk menguji beberapa algoritma dalam satu kerangka evaluasi yang sama. Guo dan Zhang (2024) menunjukkan 

kemampuan XGBoost dalam menghasilkan prediksi harga dengan nilai R² di atas 0,98, tetapi ketepatan prediksi saja belum cukup untuk menjelaskan faktor yang mendasari hasil estimasi. Sifat model ensemble yang kompleks dapat menyulitkan pengguna dalam memahami kontribusi setiap variabel terhadap harga yang diprediksi (Li, 2025). Untuk menjawab kebutuhan tersebut, Aşlıyan (2026) menerapkan SHAP pada model XGBoost yang telah dioptimasi agar kontribusi atribut kendaraan dapat dianalisis secara kuantitatif. Berdasarkan kajian tersebut, penelitian ini diarahkan pada pengembangan sistem yang menggabungkan prediksi harga dan interpretasi SHAP dalam antarmuka web interaktif, sehingga pengguna tidak hanya memperoleh estimasi harga mobil bekas, tetapi juga informasi mengenai faktor yang memengaruhi hasil prediksi. 

Celah penelitian utama lainnya terletak pada ketidakselarasan antara pemodelan _machine learning_ presisi tinggi dengan implementasi aplikasi web yang siap pakai bagi masyarakat umum. Studi Sistem Pendukung Keputusan berbasis web seperti Prayogi et al. (2026) mampu menyediakan antarmuka pengguna, namun gagal menghasilkan estimasi nilai nominal harga yang presisi secara kuantitatif. Sebaliknya, studi prediktif berakurasi tinggi seperti pada penelitian Anggara et al. (2025) sering kali berhenti pada tahap eksperimen pemodelan tanpa melengkapi sistem webnya dengan visualisasi interpretabilitas SHAP. Guna menjembatani celah metodologis, transparansi, dan implementasi tersebut, proyek Capstone ini mengembangkan platform OtoValue yang mengintegrasikan mesin prediktif XGBoost dan antarmuka SHAP ke dalam aplikasi web berbasis rekayasa sistem Waterfall yang diadaptasi (Safitri et al., 2025). Melalui pendekatan terpadu ini, platform OtoValue secara evaluatif menghadirkan solusi prediksi harga mobil bekas yang tidak hanya akurat dan transparan secara visual, tetapi juga dapat diakses secara intuitif oleh pengguna akhir (Belinda Eka Sarah Dewi et al., 2024). 

# BAB III METODE PENGEMBANGAN 

## 3.1 Tahapan Pengembangan 

Pengembangan Capstone Project OtoValue dimulai dengan pengumpulan dan persiapan dataset sekunder mobil bekas yang diperoleh dari GitHub. Data tersebut digunakan untuk membangun model prediksi harga menggunakan XGBoost, sedangkan SHAP diterapkan untuk menjelaskan faktor-faktor yang memengaruhi hasil prediksi. Kedua metode kemudian diintegrasikan ke dalam prototipe sistem pendukung keputusan berbasis web yang dilengkapi fitur prediksi dan visualisasi. Hasil pengembangan ini menjadi dasar bagi Tugas Akhir yang berfokus pada analisis TF-IDF serta perbandingan kinerja Random Forest, XGBoost, LightGBM, dan Voting Regressor. Penggambaran bisa dilihat Gambar 3.1. 

_Gambar 3.1 Tahapan Pengembangan_ 

OtoValue dikembangkan dengan tujuh fase sesuai Gambar 3.2, mulai dari analisis kebutuhan hingga pemeliharaan. Keluaran setiap fase menjadi acuan bagi fase berikutnya. 

_Gambar 3.2 Alur Pengembangan_ 

### 3.1.1 Fase 1 - Analisis Kebutuhan 

- Aktivitas: Memetakan prinsip estimasi harga dan penjelasan SHAP, mengidentifikasi dua aktor (User Umum dan Developer), mendefinisikan use case, serta menetapkan ruang lingkup proyek. 
- Data/Input: Kebutuhan fungsional dan non-fungsional, domain estimasi harga mobil bekas, prinsip XAI (SHAP), dan batasan ruang lingkup. 
- Tools: UML modeling. 
- Output: Spesifikasi kebutuhan fungsional, batasan proyek, serta diagram pemodelan aktor dan use case. 

### 3.1.2 Fase 2 - Perancangan Sistem 

- Aktivitas: Merancang arsitektur berlapis, skema ERD, kontrak REST API, dan topologi reverse proxy Nginx dua port. 
- Data/Input: Dokumen spesifikasi kebutuhan, skema atribut kendaraan, spesifikasi REST API, dan kebutuhan isolasi jaringan. 
- Tools: UML Modeler, Swagger/OpenAPI spec, Nginx configuration rules. 
- Output: Diagram arsitektur berlapis, skema ERD, spesifikasi kontrak REST API, dan topologi Nginx dua port. 

### 3.1.3 Fase 3 - Persiapan Data dan Machine Learning 

- Aktivitas: Memfilter dataset mentah, memproses fitur kategorikal dengan pandas. Melatih model XGBoost, mengevaluasi metrik, serta mengekspor artefak terversi. 
- Data/Input: Dataset sekunder hasil scraping Mobil123 tahun 2025. 

<div></div>

- Tools: Python 3.11+, pandas, NumPy, XGBoost, scikit-learn, Joblib. 
- Output: Dataset terfilter dan model XGBoost yang sudah dilatih. 

### 3.1.4 Fase 4 - Implementasi Sistem 

- Aktivitas: Membangun _backend_ FastAPI berbasis layered architecture, mengintegrasikan engine Tree SHAP native, menyusun dua portal ReactJS terisolasi (User Portal dan Developer Portal) dengan Vite multi-page build dan Tailwind CSS, serta mengimplementasikan streaming ETL engine. 
- Data/Input: Kontrak REST API, model XGBoost yang sudah dilatih, skema Pydantic, dan data listing awal untuk seeding. 
- Tools Python 3.11+, FastAPI, Uvicorn, Pydantic, ReactJS (Vite multi- page), Tailwind CSS, PostgreSQL 16, SQLAlchemy 2.0 ORM, Node.js. 
- Output: Source code _backend_ FastAPI, _frontend_ ReactJS, skema database PostgreSQL 6 tabel, dan skrip auto-seed. 

### 3.1.5 Fase 5 - Integrasi dan Pengujian 

- Aktivitas: Mengeksekusi 5 suite pengujian terpusat: Data Validation, Unit Testing, Integration Testing, Functional Testing, dan Model/XAI Validation. 
- Data/Input: Skrip program pengujian, payload pengujian REST API, test split dataset, dan model XGBoost yang sudah dilatih. 
- Tools: Pytest, compileall, cURL / HTTP client, Vite build audit tools, Python test orchestrator. 
- Output: Laporan hasil pengujian, bukti metrik performa model, dan bukti validasi aditivitas Tree SHAP. 

### 3.1.6 Fase 6 - Deployment 

- Aktivitas: Mengontainerisasi seluruh layanan menggunakan Docker Compose, menyusun reverse proxy Nginx dua port, mengonfigurasi environment variables passwordless lokal, serta mengisolasi Developer Portal pada interface loopback. 
- Data/Input: Dockerfile (_backend_ & _frontend_), docker-compose.yml, file env, konfigurasi Nginx, dan model XGBoost yang sudah dilatih. 
- Tools: Docker Engine, Docker Compose v2, Nginx Alpine. 

<div></div>

- Output: Stack kontainer Docker yang berjalan via docker compose, serta lingkungan terisolasi di port publik dan port loopback. 

### 3.1.7 Fase 7 - Pemeliharaan dan Evaluasi 

- Aktivitas: Menjalankan pengujian penerimaan berbasis matriks kriteria penerimaan, menentukan verdict GO/NO-GO, mencatat log prediksi ke PostgreSQL, serta mendokumentasikan keterbatasan sistem untuk acuan pemeliharaan. 
- Data/Input: Matriks kriteria penerimaan, log prediksi, dan laporan hasil pengujian. 
- Tools: PostgreSQL 16. 
- Output: Laporan evaluasi penerimaan dengan verdict GO resmi, audit trail riwayat prediksi dan ETL job, serta dokumentasi keterbatasan sistem. 

## 3.2 Instrumen Penelitian Penelitian ini memakai instrumen perangkat keras, perangkat lunak, serta 

aset data yang dijelaskan berikut. 

_Tabel 3.1 Instrumen penelitian_ 

| Kategori  | Instrumen  |
| --- | --- |
| Hardware  | Komputer pengembangan/server lokal berspesifikasi Ryzen 7 5700X + 2x16GB RAM + RTX 3050 6GB + SSD NVME  |
| Bahasa  | Python 3.11+, JavaScript/Node.js  |
| _Backend_  | FastAPI, Uvicorn, Pydantic  |
| _Frontend_  | ReactJS (Vite multi-page), Tailwind CSS  |
| Machine Learning  | XGBoost (native categorical), pandas, NumPy, Joblib, scikit-learn, Pytest  |
| Basis data  | PostgreSQL 16, SQLAlchemy 2.0.  |

| Infrastruktur  | Nginx Alpine, Docker Engine, Docker Compose v2  |
| --- | --- |
| Data  | dataset sekunder website Mobil123 tahun 2025 (22.679 baris / 21.553 terfilter), artefak xgb-v1  |

## 3.3 Ouput Instrumen Penelitian 

Output yang dihasilkan dari capstone project ini meliputi: 

- Informasi hasil prediksi harga mobil bekas menggunakan algoritma XGBoost Regressor. 
- Informasi faktor-faktor kendaraan yang memengaruhi hasil prediksi harga berdasarkan analisis SHAP, khususnya usia kendaraan, jarak tempuh, dan transmisi. 
- Visualisasi kontribusi variabel kendaraan terhadap hasil prediksi harga melalui grafik SHAP. 
- Prototipe aplikasi prediksi harga mobil bekas yang mengintegrasikan model XGBoost dan SHAP untuk menyajikan hasil prediksi beserta faktor-faktor yang memengaruhinya secara lebih mudah dipahami oleh pengguna. 

Output tersebut menjadi dasar dalam mengevaluasi performa awal model XGBoost Regressor serta kemudahan interpretasi hasil prediksi harga mobil bekas melalui penerapan SHAP pada prototipe aplikasi. 

# BAB IV GAMBARAN PENGEMBANGAN PRODUK 

## 4.1 Gambaran Sistem Gambaran sistem menjelaskan kondisi layanan berbasis web yang 

digunakan untuk mencari informasi dan memperkirakan harga mobil bekas di Indonesia, serta solusi yang dikembangkan melalui sistem OtoValue. Pembahasan ini bertujuan untuk mengidentifikasi karakteristik layanan yang telah tersedia dan kebutuhan pengguna dalam memperoleh estimasi harga kendaraan yang lebih terstruktur sebagai bahan pertimbangan sebelum melakukan transaksi. 

### 4.1.1 Gambaran Sistem Saat Ini  Penentuan harga mobil bekas di Indonesia masih sering didasarkan pada pengalaman pemilik kendaraan, penjual, atau pengelola showroom (Hasibuan et al., 2022). Dalam praktiknya, proses penentuan harga umumnya melibatkan beberapa pertimbangan berikut: 

1. **Penilaian Kondisi Kendaraan:** Menilai kondisi kendaraan berdasarkan pengamatan dan pengalaman pihak yang menentukan harga. 
2. **Perbandingan Spesifikasi:** Membandingkan karakteristik dan spesifikasi kendaraan untuk mempertimbangkan kesesuaian harga. 
3. **Penetapan Harga Penawaran:** Menentukan harga jual berdasarkan hasil penilaian dan pertimbangan masing-masing pihak. 

Proses tersebut memiliki kelemahan, yaitu **perbedaan penilaian harga** karena setiap pihak dapat menggunakan pertimbangan yang berbeda dalam menilai kendaraan. Akibatnya, mobil dengan karakteristik serupa dapat ditawarkan dengan harga yang berbeda (Kriswantara & Sadikin, 2022). Kondisi ini juga berpotensi menimbulkan **asimetri informasi** antara penjual dan pembeli, khususnya ketika salah satu pihak tidak memiliki acuan yang memadai untuk menilai kewajaran harga kendaraan (Anggara et al., 2025). 

### 4.1.2 Target Produk yang Dikembangkan Target utama dari pengembangan produk ini adalah membangun sistem 

pendukung keputusan berbasis web yang membantu pengguna memperkirakan harga mobil bekas berdasarkan karakteristik kendaraan. Target spesifik produk meliputi: 

1. **Input Kendaraan:** Menyediakan formulir untuk memasukkan informasi kendaraan sesuai dengan variabel yang tersedia dalam dataset. 
2. **Prediksi Harga:** Menghasilkan estimasi harga mobil bekas secara otomatis menggunakan model _eXtreme Gradient Boosting_ (XGBoost). 
3. **Interpretasi Hasil:** Menampilkan visualisasi SHAP untuk membantu pengguna memahami kontribusi setiap fitur terhadap hasil prediksi harga. 

### 4.1.3 Gambaran Umum Produk yang Dikembangkan 

Produk yang dikembangkan diberi nama OtoValue, sebuah sistem pendukung keputusan berbasis web yang dirancang untuk memperkirakan harga mobil bekas dan menjelaskan faktor yang memengaruhi hasil prediksi. Secara garis besar, cara kerja sistem adalah sebagai berikut: 

1. **Input:** Pengguna memasukkan karakteristik kendaraan melalui formulir yang tersedia, seperti merek, usia kendaraan, jarak tempuh, kapasitas mesin, daya maksimum, jenis bahan bakar, dan tipe transmisi. 
2. **Proses:** Sistem memproses data masukan melalui tahapan prapemrosesan yang disesuaikan dengan proses pelatihan model. Data tersebut kemudian digunakan oleh _XGBoost Regressor_ untuk menghasilkan estimasi harga mobil bekas. Setelah prediksi diperoleh, metode SHAP menghitung kontribusi setiap fitur terhadap hasil tersebut. 
3. **Output:** Sistem menampilkan estimasi harga mobil bekas beserta visualisasi SHAP yang membantu pengguna memahami faktor-faktor yang memengaruhi hasil prediksi. 

## 4.2 Gambaran Sistem yang Dikembangkan Bagian ini menguraikan kondisi sistem yang akan di kembangkan. 

### 4.2.1 Fungsi Utama Produk OtoValue dirancang dengan fungsi-fungsi berikut. 

- Modul Input Kendaraan. Menyediakan formulir untuk memasukkan spesifikasi kendaraan, termasuk usia, jarak tempuh, kapasitas mesin, daya maksimum, jenis bahan bakar, dan tipe transmisi, sesuai fitur yang digunakan dalam model. 
- Modul Prediksi Harga. Memproses data masukan menggunakan XGBoost Regressor untuk menghasilkan estimasi harga mobil bekas. 
- Modul Interpretasi SHAP. Menampilkan visualisasi kontribusi fitur untuk membantu pengguna memahami faktor yang memengaruhi hasil prediksi. 

### 4.2.2 Karakteristik Pengguna Sistem OtoValue dirancang untuk mendukung kebutuhan beberapa kelompok 

pengguna dengan karakteristik sebagai berikut: 

- **Calon Pembeli:** Memerlukan referensi harga untuk menilai kewajaran harga mobil bekas sebelum melakukan transaksi. 
- **Pemilik Kendaraan:** Membutuhkan estimasi harga sebagai salah satu pertimbangan dalam menentukan harga jual kembali mobil. 
- **Pengelola Showroom atau Dealer:** Memanfaatkan hasil estimasi untuk membantu proses penilaian kendaraan dan memberikan informasi harga kepada pelanggan. 
- **Kebutuhan Pengambilan Keputusan:** Pengguna dapat menjadikan hasil prediksi sebagai bahan pertimbangan, dengan tetap memperhatikan kondisi fisik kendaraan, riwayat perawatan, dan situasi pasar sebelum menentukan harga transaksi. 

### 4.2.3 Batasan Produk Dikembangkan Untuk menjaga pengembangan tetap sesuai dengan tujuan Capstone Project, 

OtoValue memiliki beberapa batasan sebagai berikut: 

- **Model Prediksi:** Sistem hanya menggunakan XGBoost Regressor untuk memperkirakan harga mobil bekas. 
- **Penjelasan dan Pelatihan Model:** Sistem menggunakan Tree SHAP untuk menunjukkan kontribusi setiap fitur terhadap hasil prediksi. Pelatihan model dilakukan secara manual dan belum dilengkapi fitur untuk melatih ulang atau memperbarui model secara otomatis. 
- **Penggunaan Data:** Sistem tidak memantau perubahan pola data dari waktu ke waktu. OtoValue juga tidak menyediakan fitur untuk mengurutkan mobil berdasarkan berbagai kriteria sekaligus maupun mengambil data langsung dari situs web. Data yang digunakan merupakan dataset sekunder hasil pengambilan data dari situs Mobil123 pada tahun 2025, yang diperoleh melalui repositori GitHub. 
- **Keamanan dan Akses:** Sistem belum menerapkan pengaturan hak akses pengguna berdasarkan peran secara kompleks. Untuk kebutuhan demonstrasi, akses ke Developer Portal dibatasi melalui jaringan lokal pada komputer yang menjalankan sistem. Selain itu, pengguna tidak dapat memasukkan dan menjalankan kode program mereka sendiri melalui situs web. 

## 4.3 Requirement Pengembangan Produk 

### 4.3.1 Hardware Perangkat keras yang digunakan untuk mengembangkan, menguji, dan 

menjalankan sistem OtoValue meliputi: 

- **Processor (CPU):** AMD Ryzen 7 5700X untuk menjalankan proses pengolahan data, pelatihan model XGBoost, dan layanan _backend_. 
- **Memori (RAM):** 32 GB (2 × 16 GB) untuk mendukung pengolahan dataset, penyimpanan model dalam memori, dan operasional lima kontainer Docker. 
- **Kartu Grafis (GPU):** NVIDIA GeForce RTX 3050 6 GB untuk mendukung kebutuhan komputasi dan grafis selama pengembangan. 
- **Penyimpanan (Storage):** SSD NVMe untuk menyimpan dataset, artefak model, dan basis data PostgreSQL. 

### 4.3.2 Software Perangkat lunak yang digunakan dalam pengembangan OtoValue meliputi: 

- **Bahasa Pemrograman:** Python 3.11 atau versi lebih baru untuk _backend_ dan pemodelan machine learning, serta JavaScript dan Node.js untuk pengembangan _frontend_. 
- ***Backend*****:** FastAPI, Uvicorn, dan Pydantic untuk menangani permintaan API, menjalankan layanan prediksi, dan memvalidasi data masukan. 
- ***Frontend*****:** ReactJS dengan Vite untuk membangun dua portal web, serta Tailwind CSS untuk mengatur tampilan antarmuka. 
- **Machine Learning:** XGBoost, pandas, NumPy, scikit-learn, Joblib, dan Pytest untuk mendukung pelatihan model, pengolahan data, penyimpanan artefak, inferensi, dan pengujian sistem. 
- **Database:** PostgreSQL 16 sebagai tempat penyimpanan data, SQLAlchemy 

2.0 untuk menghubungkan aplikasi dengan basis data. 

- **Infrastruktur:** Nginx Alpine sebagai pengatur lalu lintas permintaan ke layanan web, Docker Engine untuk menjalankan kontainer, dan Docker Compose v2 untuk mengelola layanan dalam satu konfigurasi. 

### 4.3.3 Functional Requirement Kebutuhan fungsional OtoValue mencakup fungsi-fungsi berikut: 

1. Sistem harus dapat memvalidasi data kendaraan yang dimasukkan pengguna sebelum menjalankan prediksi harga, termasuk merek, tipe merek, tipe mesin, lokasi, tahun kendaraan, dan data jarak tempuh. 
2. Sistem harus dapat menghasilkan estimasi harga mobil bekas menggunakan model XGBoost serta menampilkan versi model dan mata uang yang digunakan. 
3. Sistem harus dapat menjelaskan hasil prediksi melalui SHAP dengan menampilkan nilai dasar (_base value_) dan kontribusi setiap fitur (_SHAP value_). 

<div></div>

4. Sistem harus dapat menyimpan catatan prediksi, termasuk data masukan dan hasil penjelasan SHAP, ke PostgreSQL tanpa menghambat proses utama apabila penyimpanan log mengalami kegagalan. 
5. Sistem harus dapat menampilkan kembali detail hasil prediksi berdasarkan ID prediksi. 
6. Sistem harus dapat menampilkan informasi model yang sedang aktif beserta metrik evaluasi pada setiap pembagian data. 
7. Sistem harus dapat menampilkan daftar versi model yang tersedia beserta metrik evaluasinya. 
8. Sistem harus dapat memvalidasi dan memproses unggahan berkas CSV dengan pilihan pembaruan data (_Update_) atau penggantian data (_Replace_). 
9. Sistem harus dapat menampilkan daftar dataset, detail dataset, dan riwayat pekerjaan ETL (_Extract, Transform, Load_). 
10. Sistem harus dapat menampilkan ringkasan kondisi dan diagnostik sistem pada Developer Portal. 
11. Sistem harus dapat menyajikan statistik agregat dari data kendaraan untuk kebutuhan dashboard. 
12. Sistem harus menyediakan endpoint kesehatan untuk memeriksa kondisi layanan dan kesiapan model prediksi. 
13. User Portal harus dapat menampilkan formulir input kendaraan, kartu hasil estimasi harga, dan visualisasi SHAP. 
14. Developer Portal harus menyediakan enam modul pengelolaan, yaitu _Overview_, _Datasets_, _ETL_, _Models_, _Playground_, dan _API Explorer_. 

### 4.3.4 Non-Functional Requirement Kebutuhan non-fungsional ditetapkan untuk menjaga konsistensi hasil prediksi, 

keamanan akses, dan kelancaran operasional sistem. Kebutuhan tersebut meliputi: 

- **Reproducibility:** Proses pelatihan model menggunakan _random seed_ 42 dan pembagian data 80% untuk pelatihan serta 20% untuk pengujian. Konfigurasi pelatihan juga disimpan bersama artefak model yang memiliki versi. 

<div></div>

- **Validasi Input:** Sistem membatasi tahun kendaraan pada rentang 1930 sampai 2026 dan jarak tempuh pada rentang 0 hingga 1.000.000 km. Harga hasil prediksi tidak boleh bernilai negatif. Batas tersebut dapat diatur melalui konfigurasi lingkungan. 
- **Performa:** Proses inferensi memiliki batas waktu yang diatur melalui INFERENCE\_TIMEOUT\_S. Jika waktu tersebut terlampaui, sistem mengembalikan status HTTP 504. 
- **Efisiensi:** Model prediksi dimuat satu kali ke dalam memori saat sistem pertama kali dijalankan agar proses estimasi berjalan cepat tanpa membaca ulang media penyimpanan. Setelah proses pemuatan model selesai, sistem membersihkan sisa memori awal menggunakan rutin _malloc\_trim_. Mekanisme ini menjaga penggunaan RAM _backend_ tetap rendah dan stabil di kisaran 150 MB hingga 160 MB selama aplikasi melayani permintaan prediksi. 
- **Keamanan Jaringan:** Sistem memisahkan hak akses menggunakan proksi Nginx. Port 80 publik hanya melayani halaman pengguna umum dan fungsi estimasi harga. Seluruh rute administratif pengembang, seperti audit log, riwayat data, dan dokumentasi Swagger, diblokir dari akses luar dengan mengembalikan status HTTP 404. Fungsi administratif tersebut hanya dapat diakses melalui Port 8081 pada jaringan lokal komputer pengembang (127.0.0.1). Basis data PostgreSQL juga tidak dibuka untuk akses jaringan luar. 
- **Isolasi Portal:** Modul pengembang tidak disertakan dalam berkas _frontend_ publik. Proses unggah data menggunakan metode _streaming_ agar seluruh isi berkas tidak perlu dimuat sekaligus ke dalam RAM. 
- **Usability:** Antarmuka menyesuaikan ukuran layar pada breakpoint 768 piksel, mendukung navigasi menggunakan keyboard, memenuhi standar kontras WCAG AA, dan tidak menggunakan karakter emoji. 
- **Pencatatan Sistem:** Log prediksi disimpan ke basis data secara _best-effort_, sehingga kegagalan pencatatan tidak menghentikan proses utama atau menghambat respons kepada pengguna. 

<div></div>

- **Portabilitas:** Seluruh layanan harus dapat dijalankan melalui Docker Compose dengan konfigurasi yang dikelola menggunakan berkas .env. 
- **Keamanan Artefak Model:** Berkas model dipasang pada kontainer _backend_ dalam mode hanya baca (_read-only_) untuk mencegah perubahan langsung terhadap artefak model selama sistem berjalan. 

## 4.4 Solusi Ditawarkan 

### 4.4.1 Solusi 1 Solusi yang ditawarkan adalah pembangunan Aplikasi Web Terintegrasi 

**(OtoValue)**. Sistem ini membantu pengguna memperkirakan harga mobil bekas menggunakan model XGBoost Regressor dan memahami faktor yang memengaruhi hasil prediksi melalui visualisasi SHAP. Dengan demikian, pengguna memiliki referensi tambahan untuk mempertimbangkan kewajaran harga sebelum melakukan transaksi. 

### 4.4.2 Proses Pemilihan Solusi Pemilihan rancangan sistem OtoValue didasarkan pada beberapa pertimbangan: 

- **Efektivitas:** OtoValue menggabungkan prediksi harga mobil bekas menggunakan XGBoost dengan visualisasi SHAP untuk menjelaskan faktor yang memengaruhi hasil prediksi. Pendekatan ini membantu pengguna memperoleh perkiraan harga sekaligus memahami dasar pertimbangan di balik hasil tersebut. 
- **Ketersediaan Sumber Daya dan Teknologi:** Pengembangan sistem menggunakan teknologi yang sesuai dengan kebutuhan aplikasi, yaitu ReactJS untuk antarmuka, FastAPI untuk layanan _backend_, XGBoost untuk prediksi harga, dan PostgreSQL untuk penyimpanan data. Kombinasi ini mendukung pengembangan sistem yang terintegrasi tanpa memerlukan banyak layanan terpisah. 
- **Aksesibilitas:** OtoValue dikembangkan sebagai aplikasi berbasis web yang dapat diakses melalui peramban tanpa perlu memasang aplikasi tambahan. Dengan demikian, pengguna dapat memanfaatkan sistem melalui komputer atau perangkat lain yang mendukung peramban modern. 

### 4.4.3 Desain Produk Diusulkan Perancangan sistem OtoValue dilakukan untuk menggambarkan bagaimana 

sistem disusun dan bagaimana setiap komponennya saling terhubung dalam mendukung proses prediksi harga mobil bekas. Perancangan ini mencakup arsitektur produk, alur interaksi antara pengguna dan sistem, struktur basis data, komunikasi antarkomponen, serta pengaturan layanan dan akses jaringan. Setiap bagian dijelaskan melalui diagram dan tabel untuk mempermudah pemahaman mengenai cara kerja sistem secara keseluruhan. 

1. **Arsitektur Produk** 

Arsitektur OtoValue dirancang dengan memisahkan komponen sistem berdasarkan fungsi masing-masing agar proses prediksi, pengelolaan data, dan interaksi pengguna dapat berjalan secara terstruktur. Perancangan produk meliputi beberapa aspek berikut: 

_Gambar 4.1 Topologi Sistem_ 

- **Antarmuka Pengguna:** Menyediakan dua portal, yaitu _User Portal_ untuk pengguna umum dan _Developer Portal_ untuk pengelolaan sistem. 
- **Pengaturan Akses:** Nginx mengatur lalu lintas permintaan dan menyaring akses pengguna. Sistem secara otomatis menolak permintaan ke menu pengembang yang datang dari port publik dengan mengembalikan kode HTTP 404. Akses ke menu teknis hanya diizinkan 

melalui port khusus pengembang pada jaringan komputer lokal. 

- ***Backend*****:** Menggunakan FastAPI untuk memproses permintaan, memeriksa data masukan, dan menghubungkan antarmuka dengan layanan prediksi maupun pengolahan dataset. 
- **Prediksi dan Penjelasan:** Menggunakan XGBoost untuk memperkirakan harga mobil bekas dan Tree SHAP untuk menjelaskan kontribusi karakteristik kendaraan terhadap hasil prediksi. 
- **Penyimpanan Data:** Menggunakan PostgreSQL untuk menyimpan riwayat prediksi, informasi model, dataset, dan catatan pengolahan data. 
- **Deployment:** Menggunakan Docker dan Docker Compose untuk menjalankan serta mengelola layanan aplikasi dalam beberapa kontainer yang terpisah. 

2. **Use Case Diagram** 

Use Case Diagram menggambarkan fungsi-fungsi utama yang dapat diakses oleh pengguna dalam system Otovalue, pada rancangan ini terdapat dua actor yang berinteraksi dengan system, yaitu User dan Developer masing-masing actor memiliki hak akses sesuai dengan kebutuhan dan perannya dalam sistem. 

_Gambar 4.2 Use Case Diagram Otovalue_ Pada Gambar 4.2, User dapat mengakses dua fungsi utama, yaitu 

lihat Dashboard Data untuk melihat informasi yang disajikan dalam dashboard dan prediksi harga mobil untuk menggunakan fitur estimasi harga kendaraan. Sementara itu, Developer memiliki akses terhadap beberapa fungsi pengelolaan dan pemantauan system, meliputi Upload Dataset Baru (ETL), lihat Riwayat ETL, melihat model + Metrix, melihat API Swagger, dan _System Overview._ Melalui fungsi upload Dataset Baru (ETL), Developer dapat memasukkan dataset terbaru untuk melakukan pembaruan ke dalam Data system, Developer juga mampu melihat riwayat dari proses ETL yang telah dilakukan, memeriksa model beserta metrik yang digunakan, mengakses dokumentasi API, serta melihat ringkasan kondisi system. 

3. **Desain Perancangan Sistem (*****Unified Modeling Language*****)** Untuk menggambarkan urutan interaksi pengguna dengan sistem dan proses yang berlangsung di balik antarmuka, perancangan dilakukan menggunakan diagram sekuens sebagai berikut:  

_Gambar 4.3 Diagram Sekuens Alur Estimasi Harga dan Penjelasan SHAP_ Diagram sekuens pada Gambar 4.3 menggambarkan alur proses 

prediksi harga mobil bekas dalam sistem OtoValue. Proses dimulai ketika pengguna memasukkan karakteristik kendaraan, kemudian sistem memeriksa dan mengolah data tersebut sebelum diproses oleh XGBoost 

untuk menghasilkan estimasi harga. Selanjutnya, Tree SHAP menghitung kontribusi setiap fitur terhadap hasil prediksi agar pengguna dapat memahami faktor yang memengaruhi estimasi harga yang ditampilkan. 

_Gambar 4.4 Diagram sekuens alur upload dataset dan eksekusi ETL_ Sementara itu, Gambar 4.4 menunjukkan alur pengelolaan dataset 

yang dilakukan oleh pengembang melalui Developer Portal. Proses dimulai dari pengunggahan berkas CSV, dilanjutkan dengan pemeriksaan struktur data dan pemrosesan sesuai pilihan yang tersedia, yaitu pembaruan atau penggantian dataset. Setelah proses selesai, sistem menyimpan ringkasan hasil pengolahan ke dalam riwayat ETL sebagai catatan aktivitas pengelolaan data. 

4. **Desain Basis Data (*****Entity-Relationship Diagram*****)** 

Struktur basis data dirancang menggunakan PostgreSQL dengan enam tabel yang saling berhubungan. Setiap tabel menyimpan informasi sesuai kebutuhan sistem, seperti data kendaraan, riwayat prediksi, informasi model, dan catatan pengolahan dataset. Hubungan antartabel ditampilkan melalui _Entity-Relationship Diagram_ (ERD) pada Gambar 4.5. 

_Gambar 4.5 ERD enam tabel basis data OtoValue_ Berdasarkan Gambar 4.5, tabel _datasets_ berfungsi menyimpan 

informasi dataset yang digunakan, sedangkan tabel _listings_ menyimpan rincian kendaraan, seperti merek, tipe kendaraan, tahun, jarak tempuh, lokasi, dan harga. Setiap dataset dapat memiliki beberapa data kendaraan dan catatan proses pengolahan yang disimpan pada tabel _etl\_jobs_. Pada bagian pengelolaan model, tabel _model\_versions_ menyimpan informasi versi model yang digunakan, sementara tabel _model\_metrics_ mencatat hasil evaluasi berdasarkan pembagian data, meliputi MAE, RMSE, MAPE, dan R². Tabel _predictions_ digunakan untuk menyimpan riwayat hasil prediksi, termasuk informasi model yang digunakan, data masukan, hasil penjelasan SHAP, dan estimasi harga kendaraan. Dengan hubungan tersebut, basis data OtoValue dapat mengelola informasi kendaraan, proses pengolahan dataset, evaluasi model, serta riwayat prediksi dalam satu struktur penyimpanan yang saling terhubung. 

5. **Desain Alur Aktivitas (*****Activity Diagram*****)** Activity diagram digunakan untuk menggambarkan alur aktivitas 

yang berlangsung dalam sistem OtoValue, mulai dari tindakan yang dilakukan oleh pengguna hingga proses yang dijalankan oleh sistem. Pada perancangan ini, activity diagram dibagi menjadi dua bagian, yaitu aktivitas 

estimasi harga mobil bekas dan aktivitas pengelolaan dataset melalui proses ETL. 

_Gambar 4.6 Activity Diagram Estimasi Harga_ 

1. **Activity Diagram Estimasi Harga Mobil Bekas:** Gambar 4.6 menjelaskan alur pengguna dalam melakukan estimasi harga kendaraan. Proses dimulai ketika pengguna membuka User Portal dan memilih menu estimasi harga. Pengguna kemudian memasukkan karakteristik kendaraan, seperti merek, tahun produksi, jarak tempuh, kapasitas mesin, jenis bahan bakar, dan transmisi. Setelah data dikirim, sistem melakukan validasi terhadap masukan tersebut. Jika terdapat data yang tidak sesuai, sistem menampilkan pesan kesalahan dan pengguna diminta untuk memperbaikinya. Apabila data telah sesuai, sistem meneruskan masukan ke model XGBoost untuk menghasilkan estimasi harga. Selanjutnya, Tree SHAP digunakan untuk menghitung kontribusi setiap karakteristik kendaraan terhadap hasil prediksi. Sistem kemudian menampilkan estimasi harga beserta penjelasan faktor yang memengaruhinya, sekaligus menyimpan hasil tersebut ke dalam riwayat prediksi. 

 _Gambar 4.4 Activity Diagram Proses ETL_ 

2. **Activity Diagram Pengelolaan Dataset dan Proses ETL:** Gambar 

4.7 menggambarkan aktivitas pengembang dalam mengelola dataset melalui Developer Portal. Proses dimulai ketika pengembang membuka halaman pengelolaan dataset dan mengunggah berkas CSV. Sistem kemudian memeriksa format berkas serta kesesuaian struktur kolom yang digunakan. Jika berkas tidak memenuhi ketentuan, sistem menampilkan pesan kesalahan agar pengembang dapat melakukan perbaikan dan mengunggah ulang berkas. Setelah pemeriksaan berhasil, pengembang menentukan tindakan yang akan dilakukan, yaitu memperbarui (_update_) atau mengganti (_replace_) dataset. Sistem selanjutnya menjalankan tahapan ETL yang terdiri dari proses pengambilan data (_Extract_), pembersihan dan penyesuaian data (_Transform_), serta penyimpanan hasil pengolahan ke dalam basis data (_Load_). Setelah seluruh tahapan selesai, sistem mencatat status dan ringkasan proses ke dalam riwayat ETL serta menampilkan informasi bahwa pengelolaan dataset telah berhasil dilakukan. 

_Gambar 4.5 Activity Diagram Dashboard_ 

3. **Activity Diagram Dashboard:** Gambar 4.8 menjelaskan aktivitas pengguna Ketika mengakses dashboard melalui Portal User Umum, pengguna terlebih dahulu membuka portal umum, kemudian memilih menu Data yang tersedia pada portal tersebut. Setelah menu dipilih sistem akan menampilkan Dashboard sebagai tampilan informasi yang dapat diakses oleh pengguna. 

_Gambar 4.6 Activity Diagram API Explorer_ 

4. **Activity Diagram Pengguna API Explorer:** Gambar 4.9 menggambarkan aktivitas pengembang dalm melihat dokumentasi dan penjelasan API melalui Developer Portal,Proses akan dimulai Ketika pengembang membuka halaman Developer Portal, kemudian memilih menu API Explorer. Setelah menu tersebut dipilih system akan menampilkan ringkasan penjelasan API yang dapat digunakan pengembang sebagai referensi untuk memahami layanan API yang tersedia oleh system. 

_Gambar 4.7 Activity Diagram Model_ 

5. **Activity Diagram Melihat Model yang digunakan:** Gambar 4.10 menggambarkan alur aktivitas Developer dalam melihat informasi model yang digunakan pada system, dimana Developer dimulai dari membukka Developer Portal lalu memilih menu Models, sistem selanjutnya menampilkan informasi mengenai model yang sedang digunakan. 

_Gambar 4.8 Activity Diagram Overview_ 

6. **Activity Diagram Melihat Ringkasan Sistem Berjalan:** Gambar 

4.11 menggambarkan aktivitas Developer Ketika mengkases informasi umum mengenai kondisi system melalui Developer Portal, proses diawali dengan Deveoper membuka Developer Portal lalu memilih menu Overview, setelah itu sistem akan menampilkan ringkasan spesifikasi sistem yang sedang berjalan. 

### 4.4.4 Persiapan Data dan Pemodelan _Machine Learning_ Persiapan data dan pengembangan model prediksi harga mobil bekas dilakukan 

melalui beberapa tahapan: 

1. **Persiapan Dataset** Data yang digunakan merupakan dataset sekunder hasil 

pengambilan data dari situs Mobil123 pada tahun 2025, yang diperoleh melalui repositori GitHub _Used-Car-Analysis-in-Indonesia_ milik Ali Abdurrahman. Dataset awal terdiri atas 22.679 baris dan 14 kolom. Sebelum digunakan, data diperiksa untuk memastikan kesesuaiannya dengan tujuan penelitian. 

2. **Pembersihan dan Pemilihan Data** Data mobil bekas dipisahkan dari data mobil baru sehingga 

diperoleh 21.553 data yang sesuai dengan objek penelitian. Kolom yang hanya berfungsi sebagai indeks dan teks deskripsi yang tidak digunakan dalam prediksi dikeluarkan dari pemodelan. Data jarak tempuh yang memiliki informasi hampir sama juga disederhanakan agar model tidak memproses informasi yang berulang. 

3. **Pembagian Data** Dataset dibagi menjadi 80% data latih dan 20% data uji, yaitu 

sebanyak 17.242 data untuk pelatihan dan 4.311 data untuk pengujian. Pembagian menggunakan _random seed_ 42 agar hasil eksperimen dapat direproduksi dengan pengaturan yang sama. 

4. **Pelatihan Model** Model XGBoost Regressor dilatih menggunakan data latih dengan 

pengaturan parameter yang telah ditentukan. Metode pengolahan kategori dipilih untuk menangani variasi tipe kendaraan yang mencapai 2.002 kategori tanpa menghasilkan terlalu banyak kolom tambahan. Model yang telah dilatih kemudian disimpan bersama informasi konfigurasi, struktur input, dan hasil evaluasinya agar dapat digunakan kembali oleh sistem. 

5. **Pengujian Kinerja Model** Kinerja model dievaluasi menggunakan data uji melalui empat 

metrik, yaitu MAE, RMSE, MAPE, dan koefisien determinasi R². Hasil evaluasi model aktif OtoValue, yaitu xgb-v1, menunjukkan nilai MAE sebesar Rp25.446.042, RMSE sebesar Rp52.997.228, MAPE sebesar 8,40%, dan R² sebesar 0,9371. 

6. **Penjelasan Hasil Prediksi** OtoValue menggunakan Tree SHAP untuk menunjukkan kontribusi 

setiap karakteristik kendaraan terhadap hasil prediksi harga. Perhitungan dilakukan langsung melalui fitur bawaan XGBoost sehingga sistem tidak memerlukan pustaka SHAP tambahan ketika melayani permintaan prediksi. Hasil penjelasan dikirimkan bersama estimasi harga agar pengguna dapat memahami faktor yang memengaruhi nilai tersebut. 

Pengujian teknis menunjukkan bahwa proses perhitungan kontribusi fitur membutuhkan waktu kurang dari 15 milidetik per permintaan. Selisih antara hasil prediksi dan penjumlahan nilai dasar dengan kontribusi SHAP tercatat kurang dari Rp116, masih berada di bawah batas toleransi Rp1.000 yang ditetapkan dalam pengujian. 

### 4.4.5 Rencana Implementasi dan Pengujian  Rencana implementasi OtoValue dilakukan selama lima minggu melalui tahapan berikut: 

1. **Analisis Kebutuhan:** Mengidentifikasi kebutuhan pengguna dan fungsi yang harus tersedia pada sistem. 
2. **Perancangan Sistem:** Menyusun rancangan arsitektur, antarmuka, basis data, dan alur kerja aplikasi. 
3. **Persiapan Data dan Model:** Mengolah dataset mobil bekas, melatih model XGBoost, dan mengevaluasi hasil prediksi. 
4. **Implementasi Sistem:** Membangun antarmuka web, layanan _backend_, basis data, dan fitur penjelasan hasil prediksi menggunakan SHAP. 

<div></div>

5. **Integrasi dan Pengujian:** Menghubungkan seluruh komponen sistem dan memeriksa apakah setiap fungsi berjalan sesuai kebutuhan. 
6. **Deployment:** Menjalankan aplikasi menggunakan Docker dan Docker Compose agar seluruh layanan dapat digunakan dalam satu lingkungan. 
7. **Pemeliharaan dan Evaluasi:** Memeriksa hasil implementasi, mengevaluasi kinerja sistem, dan melakukan perbaikan apabila ditemukan kendala. 

Jadwal pelaksanaan setiap tahapan dirangkum pada Tabel 4.1. 

_Tabel 4.1 Jadwal Rencana Pelaksanaan Proyek_ 

| **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** | **Timeline** |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NO | Nama | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** | **Penelitian** |
| NO | Nama | Sept | Sept | Sept | Sept | Okt | Okt | Okt | Okt | Nov | Nov | Nov | Nov |
| NO | Nama | 1 | 2 | 3 | 4 | 1 | 2 | 3 | 4 | 1 | 2 | 3 | 4 |
| 1 | Analisis Kebutuhan |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Perancangan Sistem |  |  |  |  |  |  |  |  |  |  |  |  |
| 3 | Persiapan Data dan Model |  |  |  |  |  |  |  |  |  |  |  |  |
| 4 | Implementasi Sistem |  |  |  |  |  |  |  |  |  |  |  |  |
| 5 | Integrasi dan Pengujian |  |  |  |  |  |  |  |  |  |  |  |  |
| 6 | Deployment |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Pemeliharaan dan Evaluasi |  |  |  |  |  |  |  |  |  |  |  |  |

Sesuai Tabel 4.1, Pengujian OtoValue dilakukan melalui lima rangkaian pengujian untuk memastikan bahwa data, fitur aplikasi, keamanan akses, dan model prediksi telah memenuhi kriteria yang ditetapkan. Pengujian tersebut meliputi: 

1. **Validasi Data:** Memeriksa jumlah data, kesesuaian data mobil bekas, hubungan antarvariabel, dan kemampuan sistem menolak masukan yang tidak valid. 
2. **Pengujian Unit:** Memeriksa fungsi _backend_ secara terpisah, termasuk validasi data dan pemformatan harga dalam mata uang Rupiah. 
3. **Pengujian Integrasi:** Memastikan endpoint API berfungsi dengan benar dan pemisahan akses antara User Portal dan Developer Portal berjalan sesuai rancangan. 
4. **Pengujian Fungsional:** Memeriksa fungsi antarmuka, pemisahan komponen kedua portal, serta kesesuaian fitur dengan skenario penggunaan yang telah ditentukan. 

<div></div>

5. **Validasi Model dan SHAP:** Memeriksa kelengkapan berkas model, konsistensi proses pelatihan, hasil evaluasi prediksi, dan kesesuaian perhitungan kontribusi SHAP dengan hasil prediksi. 

## 4.5 Implementasi Tahap implementasi merupakan proses menerapkan rancangan sistem yang 

telah dibuat pada tahap sebelumnya ke dalam bentuk aplikasi web yang dapat dijalankan. Implementasi OtoValue dilakukan dengan mengintegrasikan antarmuka pengguna, _backend_, basis data, serta model XGBoost dan metode SHAP. Integrasi tersebut bertujuan agar pengguna dapat memasukkan karakteristik kendaraan, memperoleh estimasi harga mobil bekas, dan melihat penjelasan mengenai faktor yang memengaruhi hasil prediksi sesuai dengan kebutuhan fungsional sistem. 

### 4.5.1 Aplikasi Dokumen  Implementasi aplikasi OtoValue dilakukan dengan menerapkan rancangan sistem yang telah disusun ke dalam aplikasi web yang dapat digunakan sesuai kebutuhan pengguna. Implementasi mencakup User Portal untuk melakukan estimasi harga mobil bekas dan Developer Portal untuk mengelola dataset, memantau model, serta memeriksa kondisi sistem. Setiap fitur dikembangkan sesuai dengan fungsi yang telah direncanakan, mulai dari proses prediksi harga dan penjelasan menggunakan SHAP hingga pengelolaan data dan model. Rincian implementasi setiap fitur dijelaskan pada bagian berikut: 

1. **Implementasi User Portal dan Formulir Prediksi** User Portal merupakan halaman yang digunakan pengguna untuk 

memperkirakan harga mobil bekas. Pengguna memasukkan karakteristik kendaraan melalui formulir yang tersedia, meliputi merek, tipe kendaraan, tipe mesin, tahun kendaraan, jarak tempuh, dan lokasi. Data yang dimasukkan kemudian diperiksa oleh sistem sebelum diproses oleh model XGBoost Regressor untuk menghasilkan estimasi harga. 

2. **Implementasi Hasil Prediksi dan Visualisasi SHAP** Halaman hasil prediksi menampilkan estimasi harga mobil bekas 

berdasarkan data kendaraan yang telah dimasukkan. Sistem juga 

menyediakan visualisasi SHAP untuk menjelaskan kontribusi setiap karakteristik kendaraan terhadap hasil prediksi. Melalui informasi ini, pengguna dapat mengetahui fitur yang mendorong nilai prediksi lebih tinggi atau lebih rendah, sehingga hasil estimasi dapat dipahami dengan lebih baik. 

3. **Implementasi Dashboard Developer Portal** Developer Portal menyediakan halaman ringkasan untuk membantu 

pengelola memantau kondisi sistem. Informasi yang ditampilkan mencakup status layanan _backend_, koneksi basis data, model yang sedang digunakan, dan proses pengolahan dataset. Ringkasan ini membantu pengembang memeriksa kondisi aplikasi tanpa harus memeriksa setiap layanan secara terpisah. 

4. **Implementasi Pengelolaan Dataset** Fitur pengelolaan dataset digunakan untuk menampilkan informasi 

mengenai dataset yang tersedia dalam sistem. Pengembang dapat melihat daftar dataset, memeriksa rincian data, dan mengunggah berkas CSV untuk memperbarui data kendaraan. Sistem menyediakan pilihan untuk menambahkan data baru (_Update_) atau mengganti data yang tersimpan (_Replace_), setelah berkas melewati pemeriksaan struktur dan format yang ditentukan. 

5. **Implementasi Pengolahan Data (ETL)** Fitur ETL digunakan untuk memproses data kendaraan yang 

diunggah sebelum disimpan ke dalam basis data. Sistem memeriksa kesesuaian struktur berkas, memproses data sesuai pilihan pengembang, dan mencatat hasil pemrosesan ke dalam riwayat pekerjaan ETL. Informasi tersebut dapat digunakan untuk mengetahui status pengolahan dan jumlah data yang diproses. 

6. **Implementasi Pengelolaan Model Machine Learning** Fitur pengelolaan model menampilkan informasi mengenai model 

prediksi yang tersedia dan model yang sedang aktif digunakan oleh sistem. Informasi yang disajikan mencakup versi model dan metrik evaluasi, seperti 

MAE, RMSE, MAPE, dan koefisien determinasi R². Melalui fitur ini, pengembang dapat memeriksa kinerja model dan menelusuri versi model yang digunakan dalam proses prediksi. 

7. **Implementasi Playground dan API Explorer** Playground disediakan untuk mendukung pengujian proses prediksi 

melalui lingkungan pengelolaan teknis. Sementara itu, API Explorer membantu pengembang memeriksa endpoint yang tersedia dan memahami cara _backend_ menerima serta memberikan respons terhadap permintaan. Kedua fitur ini mendukung pemeriksaan fungsi sistem tanpa mengharuskan pengembang berinteraksi langsung dengan kode program. 

8. **Hasil Implementasi Aplikasi** Implementasi OtoValue mencakup fitur prediksi harga mobil bekas, 

penjelasan hasil prediksi menggunakan SHAP, serta portal pengembang untuk pengelolaan dataset dan pemantauan model. Integrasi antara antarmuka ReactJS, _backend_ FastAPI, model XGBoost, dan basis data PostgreSQL memungkinkan setiap komponen menjalankan fungsi sesuai rancangan sistem. Hasil pengujian pada tahap berikutnya digunakan untuk menilai kesesuaian implementasi dengan kebutuhan fungsional dan nonfungsional yang telah ditetapkan. 

### 4.5.2 Tampilan Produk 

1. Tampilan Homepage 

_Gambar 4.9 Tampilan Homepage_ 

Gambar 4.12 menampilkan halaman beranda OtoValue sebagai tampilan awal bagi pengguna. Halaman ini dirancang untuk memberikan gambaran mengenai fungsi utama sistem dalam membantu pengguna memperoleh estimasi harga mobil bekas berdasarkan karakteristik kendaraan. Navigasi pada halaman beranda tersedia untuk mengakses halaman Beranda, Data, dan Hitung Estimasi. Informasi mengenai model prediksi beserta ringkasan metrik R², MAPE, dan MAE juga ditampilkan. Pengguna dapat langsung melakukan estimasi harga atau melihat dataset mobil bekas yang tersedia. 

2. Tampilan Hasil Hitung Mobil 

_Gambar 4.10 Tampilan Hitung Estimasi Mobil_ 

Gambar 4.13 menampilkan halaman input estimasi yang digunakan pengguna untuk memasukkan informasi kendaraan yang ingin diprediksi harganya. Formulir menyediakan atribut, seperti merek, tipe kendaraan, transmisi, lokasi, tahun kendaraan, dan jarak tempuh. Pengguna mengisi informasi sesuai kondisi kendaraan agar sistem dapat memproses data menggunakan model prediksi yang tersedia. Setelah seluruh atribut dilengkapi, pengguna dapat menekan tombol “Hitung Estimasi” untuk menjalankan proses prediksi harga kendaraan. 

3. Tampilan Hasil Estimasi Harga Mobil 

_Gambar 4.11 Tampilan Hasil Estimasi Harga Mobil_ 

Gambar 4.14 menampilkan hasil estimasi harga mobil bekas dalam bentuk nominal rupiah berdasarkan informasi kendaraan yang telah dimasukkan pengguna. Sistem juga menyajikan penjelasan faktor yang memengaruhi hasil prediksi melalui metode SHAP. Kontribusi setiap fitur ditampilkan menggunakan visualisasi batang yang menunjukkan arah pengaruhnya terhadap estimasi, baik meningkatkan maupun menurunkan nilai prediksi. Besarnya pengaruh relatif setiap fitur ditampilkan sehingga pengguna dapat mengetahui karakteristik kendaraan yang paling berkontribusi terhadap hasil estimasi. 

4. Data Keseluruhan 

_Gambar 4.12 Tampilan Halaman Data Keseluruhan_ 

Gambar 4.15 menampilkan ringkasan statistik pada halaman Data yang digunakan sebagai sumber informasi model prediksi. Halaman ini menyajikan jumlah data, rata-rata harga, median harga, harga minimum, harga maksimum, dan informasi statistik karakteristik kendaraan. Visualisasi distribusi harga berbentuk histogram juga tersedia untuk memperlihatkan persebaran nilai harga kendaraan. Informasi tersebut membantu pengguna memahami karakteristik data yang digunakan dalam pengembangan model prediksi. 

5. Halaman Ringkasan Statistik 

_Gambar 4.13 Tampilan Halaman Ringkasan Statistik_ 

Gambar 4.16 menampilkan visualisasi karakteristik kendaraan pada halaman ringkasan statistik. Diagram lingkaran dan grafik batang digunakan untuk menggambarkan persebaran tahun kendaraan, lokasi atau asal data, serta merek kendaraan dalam dataset. Visualisasi tersebut memberikan gambaran mengenai komposisi data sehingga pengguna dapat mengetahui karakteristik kendaraan yang paling banyak ditemukan. 

6. Tampilan Admin Page 

_Gambar 4.14 Tampilan Halaman Admin_ 

Gambar 4.17 menampilkan halaman _System Overview_ pada _Developer Portal_ yang digunakan untuk memantau kondisi utama sistem OtoValue. Halaman ini menyajikan ringkasan status layanan _backend_, koneksi basis data, dataset aktif, model prediksi yang digunakan, dan proses ETL. Informasi tersebut membantu pengembang memastikan bahwa layanan _backend_, basis data, dataset, dan model prediksi berada dalam kondisi siap digunakan. 

7. Halaman Dataset Management 

_Gambar 4.15 Tampilan Halaman Dataset Management_ 

Gambar 4.18 menampilkan halaman _Dataset Management_ yang digunakan untuk mengelola dataset yang tersimpan dalam sistem. Pengembang dapat 

mengunggah dataset baru dalam format CSV melalui fitur unggah berkas. Sistem menyediakan mode _Update_ untuk menambahkan data baru dan mode _Replace_ untuk mengganti dataset lama. Setelah memilih berkas dan mode pengelolaan, pengembang dapat menjalankan proses unggah sekaligus ETL. Informasi dataset yang tersimpan, termasuk jumlah data dan status validasi, juga ditampilkan pada halaman ini. 

8. Halaman ETL Management 

_Gambar 4.16 Tampilan Halaman ETL Management_ 

Gambar 4.19 menampilkan halaman ETL _Management_ yang digunakan untuk mengelola dan memantau proses _Extract, Transform, Load_ (ETL). Melalui halaman ini, pengembang dapat melihat informasi pekerjaan ETL beserta status pelaksanaannya. Pada tangkapan layar tersebut, belum terdapat pekerjaan ETL yang tercatat. Sistem mengarahkan pengembang untuk menjalankan proses unggah melalui halaman _Dataset Management_ agar proses pemrosesan dan pembaruan data dapat dimulai. 

8. Halaman Model Mangement 

_Gambar 4.17 Tampilan Halaman Model Management_ 

Gambar 4.20 menampilkan halaman _Model Management_ yang digunakan untuk mengelola model prediksi yang telah diregistrasikan dalam sistem. Informasi yang ditampilkan mencakup identitas dan versi model, status model aktif, dataset yang digunakan, serta hasil evaluasi model. Metrik yang ditampilkan meliputi MAE, RMSE, MAPE, dan R². Pada tangkapan layar tersebut, model aktif adalah XGBoost dengan versi xgb-v1. 

9. Halaman API Explorer 

_Gambar 4.18 Tampilan Halaman API Explorer_ 

Gambar 4.21 menampilkan halaman API Explorer yang berisi daftar endpoint API yang tersedia pada sistem OtoValue. Setiap endpoint dilengkapi metode HTTP, alamat endpoint, dan fungsi penggunaannya. Endpoint yang tersedia mencakup pemeriksaan status _backend_, proses prediksi harga, pengambilan riwayat prediksi, informasi model aktif, pengelolaan dataset, dan pemantauan pekerjaan ETL. Halaman ini juga menyediakan akses menuju _Swagger UI_ untuk dokumentasi dan pengujian API sehingga proses integrasi antara antarmuka pengguna dan layanan _backend_ dapat dikelola secara terstruktur. 

# BAB V Kesimpulan 

## 5.1 Kesimpulan 

Berdasarkan proses pengembangan dan hasil evaluasi yang telah dilakukan pada Capstone Project OtoValue, dapat diambil beberapa kesimpulan sebagai berikut: 

1. Model XGBoost Regressor berhasil diterapkan untuk memprediksi harga mobil bekas menggunakan dataset sekunder hasil pengambilan data dari situs Mobil123 tahun 2025. Dari 22.679 data awal, sebanyak 21.553 data mobil bekas digunakan dalam proses pemodelan, dengan pembagian 80% data latih dan 20% data uji. Hasil evaluasi model menunjukkan nilai MAE sebesar Rp25.446.042, RMSE sebesar Rp52.997.228, MAPE sebesar 8,40%, dan koefisien determinasi (R²) sebesar 0,9371. Hasil tersebut menunjukkan bahwa model mampu menjelaskan sekitar 93,71% variasi harga pada data pengujian. 
2. Penerapan _Explainable Artificial Intelligence_ (XAI) menggunakan Tree SHAP berhasil memberikan penjelasan mengenai kontribusi setiap karakteristik kendaraan terhadap hasil prediksi. Informasi tersebut disajikan melalui visualisasi yang menunjukkan arah dan besarnya kontribusi fitur, sehingga pengguna dapat mengetahui faktor yang memengaruhi kenaikan maupun penurunan estimasi harga. Pengujian teknis juga menunjukkan bahwa proses perhitungan kontribusi fitur membutuhkan waktu kurang dari 15 milidetik per permintaan, dengan selisih perhitungan aditivitas SHAP kurang dari Rp116 atau masih berada di bawah batas toleransi Rp1.000. 
3. OtoValue berhasil dikembangkan sebagai prototipe sistem pendukung keputusan berbasis web yang mengintegrasikan model XGBoost dan Tree SHAP. Sistem menyediakan User Portal untuk memasukkan karakteristik kendaraan dan memperoleh estimasi harga, serta Developer Portal untuk mengelola dataset, memantau proses ETL, melihat informasi model, dan memeriksa layanan API. Integrasi ReactJS, FastAPI, PostgreSQL, dan Docker memungkinkan komponen aplikasi dijalankan dalam satu sistem yang saling terhubung. Dengan demikian, OtoValue dapat digunakan 

sebagai sarana untuk memperoleh referensi estimasi harga mobil bekas beserta penjelasan faktor yang memengaruhi hasil prediksi. 

## 5.2 Saran 

Berdasarkan hasil pengembangan dan batasan yang masih terdapat pada OtoValue, beberapa hal yang dapat dipertimbangkan untuk pengembangan selanjutnya adalah: 

1. Dataset yang digunakan dapat diperluas dengan menambahkan sumber data kendaraan dari periode dan platform yang berbeda. Penambahan data transaksi aktual juga dapat dipertimbangkan agar model tidak hanya mempelajari harga penawaran, tetapi memiliki referensi yang lebih mendekati harga jual beli kendaraan sebenarnya. 
2. Penelitian selanjutnya dapat menambahkan variabel yang belum tercakup dalam dataset, seperti kondisi fisik kendaraan, riwayat perawatan, riwayat kepemilikan, dan kelengkapan dokumen. Informasi tersebut dapat membantu model menghasilkan estimasi yang lebih sesuai dengan kondisi kendaraan yang sebenarnya. 
3. Pengembangan model dapat dilanjutkan dengan membandingkan XGBoost terhadap algoritma lain, seperti Random Forest dan LightGBM, serta menguji kombinasi ketiganya menggunakan Voting Regressor. Pengujian sebaiknya menggunakan dataset, pembagian data, dan metrik evaluasi yang sama agar perbedaan kinerja setiap model dapat dianalisis secara objektif. 
4. Pengembangan aplikasi dapat dilanjutkan dengan menambahkan mekanisme pembaruan model secara terjadwal dan pemantauan perubahan karakteristik data. 
5. Pengujian aplikasi selanjutnya dapat melibatkan pengguna secara langsung untuk mengetahui kemudahan penggunaan formulir prediksi dan pemahaman terhadap visualisasi SHAP. Hasil pengujian tersebut dapat digunakan untuk memperbaiki tampilan informasi agar estimasi harga dan faktor yang memengaruhinya lebih mudah dipahami oleh calon pembeli maupun penjual mobil bekas. 

# DAFTAR PUSTAKA 

Abdurrachman, M. M., Junaedi, L., & Muchayan, A. (2023). Pengembangan Website Sistem Pendukung Keputusan menggunakan Metode Analytical Hierarchy Process untuk Menentukan Pembelian Mobil. _Jurnal Ilmu Komputer Dan Bisnis_, _14_(2a), 214–226. https://doi.org/10.47927/jikb.v14i2a.684 

Anggara, J., Ramadhan, F. R., Syofian, A. F., Panjaitan, A. A., & Fithra, R. F. (2025). Pengembangan Sistem Prediksi Harga dan Rekomendasi Mobil Bekas Berbasis Machine Learning. _Journal of Technology and Informatics (JoTI)_, _7_(1), 11–23. https://doi.org/10.37802/joti.v7i1.987 

Aşlıyan, R. (2026). _Araştırma Makalesi Genetic Algorithm Based Hyperparameter Optimization of XGBoost for Car Price Determination with Smooth Target Encoding and SHAP-Based Interpretability_. 21–28. 

Belinda Eka Sarah Dewi, Haikal, S., Sulistyowati, H. S., Fitriani, R., & Pranowo Kuswandono, D. (2024). Penerapan Machine Learning Menggunakan Algoritma Random Forest Untuk Prediksi Harga Mobil Bekas. _Jurnal Teknologi Informasi Dan Digital_, _2_(2), 20–31. https://doi.org/10.65624/tridi.v2i2.38 

Bergmann, S., & Feuerriegel, S. (2025). Machine learning for predicting used car resale prices using granular vehicle equipment information. _Expert Systems with Applications_, _263_(October 2024). https://doi.org/10.1016/j.eswa.2024.125640 

Bukvić, L., Pašagić Škrinjar, J., Fratrović, T., & Abramović, B. (2022). Price Prediction and Classification of Used-Vehicles Using Supervised Machine Learning. _Sustainability (Switzerland)_, _14_(24). https://doi.org/10.3390/su142417034 

Cui, B., Ye, Z., Zhao, H., Renqing, Z., Meng, L., & Yang, Y. (2022). Used Car Price Prediction Based on the Iterative Framework of XGBoost+LightGBM. _Electronics (Switzerland)_, _11_(18). https://doi.org/10.3390/electronics11182932 

Freddyandika, I Komang Febbry, Sanjaya, K. O., & Jaya, I. K. N. A. (2024). Sistem Pendukung Keputusan Pemilihan Mobil Bekas Berkualitas Menggunakan 

Metode MOORA. _RESI Jurnal Riset Sistem Informasi_, _3_(1), 228–242. https://doi.org/10.32795/resi.v3i1.5810 

Guo, S., & Zhang, B. (2024). Revolutionizing the used car market: Predicting prices with XGBoost. _Applied and Computational Engineering_, _48_(1), 173–180. https://doi.org/10.54254/2755-2721/48/20241349 

Hasibuan, E., Informasi, S., Ilmu, F., Informasi, T., Gunadarma, U., Margonda, J., No, R., Cina, P., & Jawa, D. (2022). Implementasi Machine Learning untuk Prediksi Harga Mobil Bekas dengan Algoritma Regresi Linear berbasis Web. _Jurnal Ilmiah Komputasi_, _21_(4), 595–602. https://doi.org/10.32409/jikstik.21.4.3327 

Herlangga, Menur Wahyu Pangestika, S. P. A. A. (2025). _Jurnal Computer Science and Information Technology ( CoSciTech ) Used Car Price Prediction Using the Support Vector Regression Algorithm_. _6_(3), 399–404. 

Jabeen, K., Latha, P., Mahitha, G., & Indranil, S. (2026). A Comparative Analysis of Regression Models for used Car Price Prediction. _International Journal of Engineering & Extended Technologies Research_, _08_(02), 2632–2642. https://doi.org/10.15662/ijeetr.2026.0802247 

Khoirunnisa, S., Rahaninsih, N., Ali, I., & Prihartono, W. (2026). Analisis Faktor Penentu Harga Mobil Bekas Menggunakan Model Random Forest Regressor serta Perbandingan Linear. _LINIER: Literatur Informatika Dan Komputer_, _2_(4), 609–618. https://jurnal.fikom.umi.ac.id/index.php/LINIER/article/view/3346 

Khotimah, E. K., Swasono, D. I., & Fajarianto, G. W. (2025). Forecasting Used Car Prices Using Machine Learning. _IT Journal Research and Development_, _9_(2), 123–139. https://doi.org/10.25299/itjrd.2025.18031 

Kriswantara, B., & Sadikin, R. (2022). Used Car Price Prediction with Random Forest Regressor Model. _Journal of Information Systems, Informatics and Computing Issue Period_, _6_(1), 40–49. https://doi.org/10.52362/jisicom.v6i1.752 

Li, T. (2025). Used Car Price Prediction and Feature Importance Analysis Using XGBoost and SHAP. _Highlights in Business, Economics and Management_, _65_, 460–465. https://doi.org/10.54097/kv2fnv60 

Maulana, A. A., Latifah, K., & Saputro, N. D. (2025). _IMPLEMENTASI ALGORITMA RANDOM FOREST REGRESSIONUNTUK ESTIMASI HARGA MOBIL BEKAS MEREK TOYOTA_. _7_, 1294–1303. 

Phu, B. Q., Phuc, P. H., & Son, P. T. (2026). Car Price Analysis Using Data Collected from an Online Sales Platform. _International Journal of Information Technology and Computer Science_, _18_(1), 124–139. https://doi.org/10.5815/ijitcs.2026.01.07 

Prayogi, N., Sudarmaningtyas, P., & Arrosyidi, A. (2025). Sistem Pendukung Keputusan Pemilihan Mobil Bekas Berbasis Web Menggunakan Metode Weighted Product. _Journal of Applied Computer Science and Technology_, _6_(2), 162–174. https://doi.org/10.52158/jacost.v6i2.1224 

Robiul R, D., M. Al-Adib, Antoni, R., Mollana F, D., S, R., Hamdi R, F., & Setiawan, A. (2025). Explainable Machine Learning Untuk Prediksi Harga Mobil Bekas Dan Analisis Faktor Penentu Harga. _INFOKOM (Informatika & Komputer)_, _13_(1), 127–141. https://doi.org/10.56689/infokom.v13i1.2322 

Safitri, R., Mauliyani, I. R., Risnawati, R., Lestari, A., & Nurdiani, S. (2025). Pengembangan Aplikasi Prediksi Harga Mobil Bekas Menggunakan Algoritma Random Forest. _Jurnal Nasional Komputasi Dan Teknologi Informasi (JNKTI)_, _8_(6), 3200–3208. https://doi.org/10.32672/jnkti.v8i6.10030 

Zhu, Y. (2023). Prediction of the price of used cars based on machine learning algorithms. _Applied and Computational Engineering_, _6_(1), 671–677. https://doi.org/10.54254/2755-2721/6/20230917 

# LAMPIRAN 

_Lampiran 1 Kartu Asistensi Aristo Baadi_ 

_Lampiran 2 Kartu Asistensi Lafran Fabian Anandaditya_ 
