# Tugas-Proyek-Kelompok-4-DDP-1-I
# Dashboard Analisis & Prediksi Penjualan UKM

Aplikasi web interaktif berbasis **Python (Flask)** dan **Tailwind CSS + Chart.js** yang dirancang untuk membantu pelaku usaha retail dan UKM menganalisis data historis penjualan dari file CSV, memproyeksikan permintaan bulan berikutnya menggunakan metode *Simple Moving Average* (SMA), serta memberikan rekomendasi alokasi stok otomatis.

---

## Fitur Utama

1. **Manajemen Data CSV Terintegrasi**
   * Membaca dataset `data/sales_history.csv` secara otomatis saat aplikasi dijalankan.
   * **Auto-Fallback Dummy Data:** Membuat data contoh awal secara otomatis jika file CSV belum tersedia.
   * **Unggah, Unduh, & Reset CSV:** Mendukung impor file CSV ekspor sistem kasir (POS) / *e-commerce*, mengunduh laporan CSV terbaru, serta mengembalikan ke data awal.
   * **Input Transaksi Langsung:** Formulir web untuk menambahkan data penjualan bulanan baru langsung ke dalam file CSV.

2. **Proyeksi Penjualan Dinamis (*Simple Moving Average*)**
   * Menghitung rata-rata pergerakan (*moving average*) unit terjual dan pendapatan berdasarkan $N$ bulan terakhir.
   * Dilengkapi pengaturan interaktif *real-time* untuk **Periode SMA**, **Asumsi Pertumbuhan (%)**, dan **Stok Pengaman / *Buffer* (%)**.

3. **Identifikasi Produk Unggulan (*Top Products*)**
   * Menampilkan kategori dengan **kontribusi pendapatan tertinggi** dan **volume penjualan unit tertinggi** beserta persentase pangsa pasarnya.

4. **Rekomendasi Tindakan Bisnis Otomatis (*Rule-Based Insights*)**
   * Menganalisis arah tren tiap kategori (**Naik**, **Turun**, atau **Stabil**) untuk menghasilkan saran pencegahan *out-of-stock* (penambahan *buffer stock*) maupun *overstock* (evaluasi promosi).

5. **Visualisasi Dashboard Interaktif**
   * Grafik garis (*line chart*) tren penjualan bulanan per kategori dan diagram donat (*doughnut chart*) kontribusi omzet menggunakan **Chart.js**.

---

## Struktur Folder

```text
proyek-prediksi-penjualan-web/
├── data/
│   └── sales_history.csv       # Dataset utama transaksi penjualan
├── src/
│   ├── __init__.py             # Penanda package Python
│   ├── data_handler.py         # Modul baca, tulis, validasi CSV & pengurutan bulan
│   └── analyzer.py             # Modul perhitungan SMA, top products, & rekomendasi stok
├── templates/
│   └── index.html              # Antarmuka dashboard web (Tailwind CSS + Chart.js)
├── app.py                      # Server Flask & penyedia endpoint REST API
├── requirements.txt            # Daftar dependensi Python (Flask)
└── README.md                   # Dokumentasi proyek
```

---

## Penjelasan Inti Kodingan

### 1. Pengolahan & Validasi Data (`src/data_handler.py`)
* **Pembacaan Berbasis Header (`csv.DictReader`):** Data dibaca menggunakan nama kolom (`Bulan`, `Kategori_Produk`, `Jumlah_Terjual`, `Total_Pendapatan`) agar lebih aman dari kesalahan urutan indeks.
* **Pengurutan Kronologis Kalender (`MONTH_ORDER`):** Menggunakan pemetaan indeks bulan (`Januari = 1` hingga `Desember = 12`) pada fungsi `sort()` sehingga data terurut berdasarkan waktu kalender, bukan urutan abjad.
* **Validasi Input & Upload:** Memastikan nilai unit dan pendapatan berupa angka non-negatif serta nama bulan valid sebelum ditulis ke CSV.

### 2. Algoritma Analisis & Prediksi (`src/analyzer.py`)
* **Agregasi Bersarang (*Nested Dictionary*):** Mengelompokkan total unit dan pendapatan ke dalam struktur `{kategori: {bulan: {unit, pendapatan}}}`.
* **Perhitungan *Simple Moving Average* (SMA):** Mengambil irisan data $N$ bulan terakhir (`units_series[-sma_window:]`), menghitung rata-ratanya dengan `statistics.mean()`, lalu mengalikan dengan faktor pertumbuhan:
  $$\text{Prediksi Unit} = \text{round}\left(\text{Rata-rata SMA} \times (1 + \text{Pertumbuhan})\right)$$
* **Perhitungan *Buffer Stock*:** Menggunakan `math.ceil()` untuk membulatkan ke atas kebutuhan stok pengaman agar bisnis terhindar dari kekurangan stok.
* **Deteksi Tren & Rekomendasi:** Membandingkan penjualan bulan terakhir dengan bulan sebelumnya untuk menentukan status **Naik**, **Turun**, atau **Stabil**, lalu menyusun saran bisnis otomatis.

### 3. Server Backend & REST API (`app.py`)
Menghubungkan logika Python dengan halaman web melalui *endpoint* JSON:
* `GET /` — Menampilkan halaman utama `templates/index.html`.
* `GET /api/report` — Mengembalikan hasil analisis lengkap (KPI, grafik, tabel proyeksi, dan rekomendasi) sesuai parameter `sma`, `growth`, dan `buffer`.
* `POST /api/transactions` — Menyimpan baris transaksi baru ke `sales_history.csv`.
* `POST /api/upload` & `GET /api/download` — Menangani unggah dan unduh file CSV.
* `POST /api/reset` — Mengembalikan dataset ke data contoh awal.

### 4. Antarmuka Web (`templates/index.html`)
* Menggunakan **Fetch API** JavaScript untuk mengambil data dari `/api/report` setiap kali pengguna menggeser *slider* parameter, menambah transaksi, atau mengunggah CSV tanpa perlu me-*reload* halaman.
* Merender visualisasi data secara dinamis menggunakan **Chart.js** dan tata letak responsif berbasis **Tailwind CSS**.

---

## Cara Menjalankan Aplikasi

1. Masuk ke folder proyek dan buat *virtual environment*:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate
   ```
2. Instal dependensi yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan server Flask:
   ```bash
   python app.py
   ```
4. Buka browser dan akses **`http://127.0.0.1:5000`**.
