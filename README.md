# Dashboard Inventaris Gudang

Aplikasi web full-stack untuk mengelola data inventaris barang gudang secara *real-time* menggunakan **FastAPI** (Backend) dan **Vue 3 + Vite** (Frontend).

## Fitur Utama
- **Ringkasan Statistik Otomatis:** 4 tile statistik (*Total Barang*, *Stok Menipis + Habis*, *Jumlah Kategori*, dan *Total Unit*) yang terhitung reaktif.
- **Pencarian & Pengurutan:** Cari barang berdasarkan nama atau kategori, serta urutkan daftar nama secara A–Z / Z–A.
- **Manajemen Data Barang (CRUD):**
  - **Tambah / Restok Barang:** Menambahkan barang baru melalui form; jika nama barang sudah terdaftar, jumlah stok otomatis ditambahkan ke data yang ada.
  - **Update Stok Cepat:** Tombol `-` dan `+` langsung pada daftar barang (`PATCH /barang/{id}`).
  - **Hapus Barang:** Menghapus item inventaris dengan konfirmasi (`DELETE /barang/{id}`).
- **Indikator Status Stok:** Badge otomatis untuk status **Aman** (>10), **Menipis** (1–10), dan **Habis** (0).
- **Desain Responsif:** Mendukung tampilan Desktop, Tablet (`768px`), hingga Mobile (`375px`) dengan mode kartu vertikal tanpa *scroll* horizontal.

---

## Struktur Proyek

```text
dashboard/
├── backend/
│   ├── main.py
│   ├── seed_data.json
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   └── style.css
│   └── package.json
└── README.md
