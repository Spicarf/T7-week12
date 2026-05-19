# T7-week12 — Dashboard Visualisasi Data

> **Mata Kuliah:** Pemrograman Visual
> 
> **Nama:** Raffi Fatthoni
> **NIM:** F1D02310133
> 
> **Kelas:** C

---

## Deskripsi

Aplikasi dashboard **PySide6** yang menampilkan data penjualan Superstore secara interaktif.
Data dibaca dari file CSV Kaggle, diolah dengan **Pandas**, lalu divisualisasikan menggunakan
**Matplotlib** yang di-embed langsung ke dalam aplikasi melalui `FigureCanvasQTAgg` — bukan window terpisah.

---

## Dataset

| Info | Detail |
|------|--------|
| **Nama** | Superstore Sales |
| **Sumber** | [Kaggle — ishanshrivastava28/superstore-sales](https://www.kaggle.com/datasets/ishanshrivastava28/superstore-sales) |
| **Jumlah baris** | ~9.994 transaksi |
| **Format** | CSV (`Superstore.csv`) |

### Penjelasan Kolom Utama

| Kolom | Tipe | Keterangan |
|-------|------|------------|
| `Order ID` | string | ID unik tiap order |
| `Order Date` | date | Tanggal order ditempatkan |
| `Ship Date` | date | Tanggal pengiriman |
| `Ship Mode` | kategori | Metode pengiriman: Second Class, Standard Class, First Class, Same Day |
| `Segment` | kategori | Segmen pelanggan: Consumer, Corporate, Home Office |
| `Region` | kategori | Wilayah penjualan: Central, East, South, West |
| `Category` | kategori | Kategori produk: Furniture, Office Supplies, Technology |
| `Sub-Category` | kategori | Sub-kategori (17 jenis), misal: Chairs, Phones, Binders |
| `Sales` | float (USD) | Nilai penjualan kotor |
| `Quantity` | integer | Jumlah item yang dibeli |
| `Discount` | float 0–1 | Persentase diskon yang diberikan |
| `Profit` | float (USD) | Keuntungan bersih (bisa negatif jika merugi) |

---

## Fitur Aplikasi

### Filter (sidebar kiri)
- **Tahun** — filter seluruh data berdasarkan tahun order (opsi diisi otomatis dari data)
- **Region** — filter berdasarkan wilayah penjualan
- **Category** — filter berdasarkan kategori produk
- **Segment** — filter berdasarkan segmen pelanggan
- Semua filter bersifat kumulatif dan berlaku untuk summary cards, chart, dan tabel sekaligus

### Summary Cards
Lima kartu ringkasan yang diperbarui otomatis setiap kali filter berubah:

| Kartu | Keterangan |
|-------|------------|
| Total Orders | Jumlah order unik |
| Total Sales | Total nilai penjualan (USD) |
| Total Profit | Total keuntungan bersih — hijau jika positif, merah jika negatif |
| Customers | Jumlah pelanggan unik |
| Profit Margin | Rasio profit terhadap sales (%) |

### Visualisasi (8 tipe chart)
Dua chart selalu ditampilkan berdampingan dan bisa dipilih dari dropdown:

| # | Pilihan | Chart Kiri | Chart Kanan |
|---|---------|-----------|-------------|
| 1 | Sales & Profit per Category | Bar — Sales | Bar — Profit |
| 2 | Sales & Profit per Region | Bar — Sales | Bar — Profit |
| 3 | Sales & Profit per Sub-Category | Horizontal bar — Sales | Horizontal bar — Profit |
| 4 | Tren per Bulan | Line — Sales bulanan | Line — Profit bulanan |
| 5 | Tren per Kuartal | Line — Sales per kuartal | Line — Profit per kuartal |
| 6 | Distribusi Segment & Ship Mode | Pie — per Segment | Pie — per Ship Mode |
| 7 | Scatter: Discount vs Profit | Scatter Discount–Profit | Scatter Discount–Sales |
| 8 | Scatter: Sales vs Profit | Scatter Sales–Profit | Scatter Quantity–Profit |

> **Catatan:** Judul chart tren (pilihan 4 & 5) otomatis menyertakan tahun yang dipilih,
> contoh: *"Tren Sales Bulanan (2016)"*. Jika filter tahun "Semua tahun", judul tanpa suffix.

### Tabel Data Mentah
- Menampilkan hingga **300 baris** pertama setelah filter diterapkan
- Kolom yang ditampilkan: Order Date, Region, Segment, Category, Sub-Category, Product Name, Sales, Quantity, Discount, Profit
- Kolom **Profit** diwarnai: teks hijau jika positif, merah jika negatif
- Lebar kolom preset agar tidak terpotong

### Lainnya
- Tombol **Export** — simpan chart kiri atau kanan sebagai file PNG (resolusi 180 dpi)
- Konten area dapat di-scroll secara vertikal maupun horizontal
- Tombol **Refresh** untuk menerapkan filter secara manual

---

## Struktur Project

```
T7-week12/
├── main.py               # Entry point — jalankan ini
├── data_loader.py        # Load & preprocessing CSV
├── chart_widget.py       # Matplotlib canvas (FigureCanvasQTAgg)
├── dashboard_window.py   # Main window, sidebar, layout, styles
├── Superstore.csv        # Dataset (download dari Kaggle)
└── README.md
```

---

## Cara Menjalankan

### 1. Install dependencies

```bash
pip install PySide6 pandas matplotlib
```

### 2. Download dataset

Download dari: https://www.kaggle.com/datasets/ishanshrivastava28/superstore-sales

Letakkan file CSV di folder yang sama dengan `main.py` dan pastikan namanya **`Superstore.csv`**.
Jika nama file berbeda, sesuaikan variabel `CSV_PATH` di `main.py`.

### 3. Jalankan

```bash
python main.py
```

---

## Catatan Teknis

| Komponen | Implementasi |
|----------|-------------|
| GUI framework | PySide6 (`QMainWindow`, `QWidget`, `QScrollArea`) |
| Visualisasi | Matplotlib `FigureCanvasQTAgg` — chart embed langsung, tidak buka window baru |
| Data processing | Pandas: `groupby`, `sum`, `to_datetime`, filter boolean |
| Layout tabel | `setUpdatesEnabled(False/True)` + lebar kolom preset untuk mencegah freeze |
| Chart layout | `tight_layout()` otomatis — margin menyesuaikan panjang label nyata |
| Styling UI | Qt Style Sheets (QSS) — sidebar gelap, konten terang, warna fungsional saja |
