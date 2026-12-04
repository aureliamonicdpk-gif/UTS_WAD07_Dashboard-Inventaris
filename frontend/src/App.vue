<script setup>
import { ref, computed, onMounted } from "vue";

const API_URL = "http://127.0.0.1:8000/barang";
const BATAS_MENIPIS = 10; // 0 = Habis, 1-10 = Menipis, >10 = Aman

const daftarBarang = ref([]);
const statusFetch = ref("loading"); // 'loading' | 'error' | 'kosong' | 'berhasil'
const pesanError = ref("");

// State pencarian & pengurutan
const kataKunci = ref("");
const urutanNama = ref("asc"); // 'asc' (A-Z) | 'desc' (Z-A)

// State lokal untuk form tambah barang
const tampilkanForm = ref(false);
const sedangMenyimpan = ref(false);
const pesanFormError = ref("");
const formBarang = ref({
  nama: "",
  kategori: "",
  jumlah_stok: 0,
  lokasi_gudang: "",
});

// State loading per item saat update stok +/-
const sedangUpdateId = ref(null);

async function ambilDataBarang() {
  statusFetch.value = "loading";
  pesanError.value = "";

  try {
    const response = await fetch(API_URL);
    if (!response.ok) {
      throw new Error(`HTTP Error: ${response.status}`);
    }

    const data = await response.json();
    daftarBarang.value = data;
    statusFetch.value = data.length === 0 ? "kosong" : "berhasil";
  } catch (err) {
    pesanError.value = "Gagal terhubung ke server backend. Pastikan FastAPI berjalan.";
    statusFetch.value = "error";
    console.error(err);
  }
}

async function tambahBarang() {
  pesanFormError.value = "";
  sedangMenyimpan.value = true;

  try {
    const payload = {
      nama: formBarang.value.nama.trim(),
      kategori: formBarang.value.kategori.trim(),
      jumlah_stok: Number(formBarang.value.jumlah_stok),
      lokasi_gudang: formBarang.value.lokasi_gudang.trim(),
    };

    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`Gagal menambah data (Status: ${response.status})`);
    }

    formBarang.value = {
      nama: "",
      kategori: "",
      jumlah_stok: 0,
      lokasi_gudang: "",
    };
    tampilkanForm.value = false;

    await ambilDataBarang();
  } catch (err) {
    pesanFormError.value =
      "Gagal menyimpan barang. Periksa kembali isian form dan koneksi backend.";
    console.error(err);
  } finally {
    sedangMenyimpan.value = false;
  }
}

async function ubahStok(item, perubahan) {
  const stokBaru = item.jumlah_stok + perubahan;
  if (stokBaru < 0) return;

  sedangUpdateId.value = item.id;
  try {
    const response = await fetch(`${API_URL}/${item.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ jumlah_stok: stokBaru }),
    });

    if (!response.ok) {
      throw new Error(`Gagal update stok (Status: ${response.status})`);
    }

    const updated = await response.json();
    item.jumlah_stok = updated.jumlah_stok;
  } catch (err) {
    alert("Gagal memperbarui stok. Pastikan server backend aktif.");
    console.error(err);
  } finally {
    sedangUpdateId.value = null;
  }
}

async function hapusBarang(id, nama) {
  if (!confirm(`Yakin ingin menghapus "${nama}"?`)) return;

  try {
    const response = await fetch(`${API_URL}/${id}`, {
      method: "DELETE",
    });

    if (!response.ok) {
      throw new Error(`Gagal menghapus data (Status: ${response.status})`);
    }

    await ambilDataBarang();
  } catch (err) {
    alert("Gagal menghapus barang. Pastikan server backend aktif.");
    console.error(err);
  }
}

function getLabelStatus(stok) {
  if (stok === 0) return "Habis";
  if (stok <= BATAS_MENIPIS) return "Menipis";
  return "Aman";
}

// 1. Computed Pencarian berdasarkan nama atau kategori (.filter)
const barangTersaring = computed(() => {
  const query = kataKunci.value.trim().toLowerCase();
  if (!query) return daftarBarang.value;

  return daftarBarang.value.filter(
    (item) =>
      item.nama.toLowerCase().includes(query) ||
      item.kategori.toLowerCase().includes(query)
  );
});

// 2. Computed Berantai di atas hasil pencarian untuk urutkan A-Z / Z-A (.sort)
const barangTerurut = computed(() => {
  return [...barangTersaring.value].sort((a, b) => {
    const hasil = a.nama.localeCompare(b.nama, "id", { sensitivity: "base" });
    return urutanNama.value === "asc" ? hasil : -hasil;
  });
});

// 3. Empat Tile Ringkasan Statistik (computed murni dari daftarBarang)
const totalBarang = computed(() => daftarBarang.value.length);

const stokMenipisDanHabis = computed(() => {
  return daftarBarang.value.filter((item) => item.jumlah_stok <= BATAS_MENIPIS).length;
});

const jumlahKategori = computed(() => {
  const daftarKategori = daftarBarang.value.map((item) =>
    item.kategori.trim().toLowerCase()
  );
  return new Set(daftarKategori).size;
});

const totalUnit = computed(() => {
  return daftarBarang.value.reduce((total, item) => total + item.jumlah_stok, 0);
});

function toggleUrutan() {
  urutanNama.value = urutanNama.value === "asc" ? "desc" : "asc";
}

onMounted(() => {
  ambilDataBarang();
});
</script>

<template>
  <div class="container">
    <header class="header">
      <h1>Dashboard Inventaris Gudang</h1>
      <button @click="ambilDataBarang" class="btn">Muat Ulang</button>
    </header>

    <!-- 4 Tile Ringkasan Statistik -->
    <section class="summary-grid">
      <div class="tile">
        <span class="tile-label">Total Barang</span>
        <strong class="tile-value">{{ totalBarang }}</strong>
      </div>
      <div class="tile">
        <span class="tile-label">Stok Menipis + Habis</span>
        <strong class="tile-value">{{ stokMenipisDanHabis }}</strong>
      </div>
      <div class="tile">
        <span class="tile-label">Jumlah Kategori</span>
        <strong class="tile-value">{{ jumlahKategori }}</strong>
      </div>
      <div class="tile">
        <span class="tile-label">Total Unit</span>
        <strong class="tile-value">{{ totalUnit }}</strong>
      </div>
    </section>

    <!-- Toolbar Pencarian, Urutkan, & Tambah -->
    <section class="toolbar">
      <input
        v-model="kataKunci"
        type="text"
        placeholder="Cari nama barang atau kategori..."
        class="search-input"
      />
      <button @click="toggleUrutan" class="btn btn-secondary">
        Urutkan Nama: {{ urutanNama === "asc" ? "A - Z" : "Z - A" }}
      </button>
      <button @click="tampilkanForm = !tampilkanForm" class="btn btn-primary">
        {{ tampilkanForm ? "Tutup Form" : "+ Tambah Barang" }}
      </button>
    </section>

    <!-- Form Tambah Barang Baru / Update Stok -->
    <section v-if="tampilkanForm" class="form-card">
      <h2>Tambah Barang / Update Stok</h2>
      <p v-if="pesanFormError" class="form-error">{{ pesanFormError }}</p>
      <form @submit.prevent="tambahBarang" class="form-grid">
        <div class="form-group">
          <label>Nama Barang</label>
          <input
            v-model="formBarang.nama"
            type="text"
            required
            placeholder="Contoh: Proyektor Epson"
          />
        </div>
        <div class="form-group">
          <label>Kategori</label>
          <input
            v-model="formBarang.kategori"
            type="text"
            required
            placeholder="Contoh: Elektronik"
          />
        </div>
        <div class="form-group">
          <label>Jumlah Stok</label>
          <input v-model.number="formBarang.jumlah_stok" type="number" min="0" required />
        </div>
        <div class="form-group">
          <label>Lokasi Gudang</label>
          <input
            v-model="formBarang.lokasi_gudang"
            type="text"
            required
            placeholder="Contoh: Rak A4"
          />
        </div>
        <div class="form-actions">
          <button type="submit" class="btn btn-primary" :disabled="sedangMenyimpan">
            {{ sedangMenyimpan ? "Menyimpan..." : "Simpan Barang" }}
          </button>
        </div>
      </form>
    </section>

    <!-- Status Loading -->
    <div v-if="statusFetch === 'loading'" class="state-box">
      Memuat data inventaris...
    </div>

    <!-- Status Error -->
    <div v-else-if="statusFetch === 'error'" class="state-box error">
      <p>{{ pesanError }}</p>
      <button @click="ambilDataBarang" class="btn">Coba Lagi</button>
    </div>

    <!-- Status Kosong -->
    <div v-else-if="statusFetch === 'kosong' || barangTerurut.length === 0" class="state-box">
      {{
        kataKunci
          ? `Tidak ada barang yang cocok dengan "${kataKunci}".`
          : "Belum ada data barang inventaris."
      }}
    </div>

    <!-- Status Berhasil -->
    <div v-else class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Nama Barang</th>
            <th>Kategori</th>
            <th>Stok</th>
            <th>Status</th>
            <th>Lokasi Gudang</th>
            <th>Aksi</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in barangTerurut" :key="item.id">
            <td data-label="ID">{{ item.id }}</td>
            <td data-label="Nama Barang">{{ item.nama }}</td>
            <td data-label="Kategori">{{ item.kategori }}</td>
            <td data-label="Stok">
              <div class="stok-control">
                <button
                  @click="ubahStok(item, -1)"
                  class="btn-stok"
                  :disabled="item.jumlah_stok <= 0 || sedangUpdateId === item.id"
                  aria-label="Kurangi stok"
                >
                  -
                </button>
                <span class="stok-angka">{{ item.jumlah_stok }}</span>
                <button
                  @click="ubahStok(item, 1)"
                  class="btn-stok"
                  :disabled="sedangUpdateId === item.id"
                  aria-label="Tambah stok"
                >
                  +
                </button>
              </div>
            </td>
            <td data-label="Status">
              <span
                class="badge"
                :class="{
                  'badge-habis': item.jumlah_stok === 0,
                  'badge-menipis': item.jumlah_stok > 0 && item.jumlah_stok <= BATAS_MENIPIS,
                  'badge-aman': item.jumlah_stok > BATAS_MENIPIS,
                }"
              >
                {{ getLabelStatus(item.jumlah_stok) }}
              </span>
            </td>
            <td data-label="Lokasi Gudang">{{ item.lokasi_gudang }}</td>
            <td data-label="Aksi">
              <button @click="hapusBarang(item.id, item.nama)" class="btn btn-danger">
                Hapus
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.container,
.container * {
  box-sizing: border-box;
}

.container {
  width: 100%;
  max-width: 1080px;
  margin: 0 auto;
  padding: 24px 20px;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  color: #111827;
}

/* Header */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.header h1 {
  margin: 0;
  font-size: 1.65rem;
  line-height: 1.25;
}

/* 4 Tile Ringkasan Statistik */
.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}

.tile {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
}

.tile-label {
  font-size: 0.85rem;
  color: #4b5563;
}

.tile-value {
  font-size: 1.6rem;
  font-weight: 700;
  color: #111827;
}

/* Toolbar */
.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}

.search-input {
  flex: 1;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 0.95rem;
  background: #ffffff;
}

.search-input:focus,
.form-group input:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
}

/* Form Tambah Barang */
.form-card {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 18px;
  margin-bottom: 20px;
}

.form-card h2 {
  margin: 0 0 14px 0;
  font-size: 1.1rem;
}

.form-error {
  color: #991b1b;
  background: #fee2e2;
  padding: 10px 12px;
  border-radius: 6px;
  margin-bottom: 12px;
  font-size: 0.9rem;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.form-group label {
  font-size: 0.85rem;
  font-weight: 600;
  color: #374151;
}

.form-group input {
  width: 100%;
  padding: 9px 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 0.95rem;
  background: #ffffff;
}

.form-actions {
  grid-column: 1 / -1;
  display: flex;
  justify-content: flex-end;
  margin-top: 4px;
}

/* Tombol */
.btn {
  padding: 10px 14px;
  background-color: #1e40af;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  transition: opacity 0.15s ease;
}

.btn:hover:not(:disabled) {
  opacity: 0.9;
}

.btn:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.btn-secondary {
  background-color: #374151;
}

.btn-primary {
  background-color: #15803d;
}

.btn-danger {
  background-color: #b91c1c;
  padding: 6px 12px;
  font-size: 0.82rem;
}

/* Kontrol Stok +/- */
.stok-control {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.stok-angka {
  min-width: 24px;
  text-align: center;
  font-weight: 600;
}

.btn-stok {
  width: 28px;
  height: 28px;
  border: 1px solid #d1d5db;
  background: #f3f4f6;
  color: #111827;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 700;
  line-height: 1;
}

.btn-stok:hover:not(:disabled) {
  background: #e5e7eb;
}

.btn-stok:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Badge Status */
.badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  white-space: nowrap;
}

.badge-aman {
  background-color: #dcfce7;
  color: #166534;
}

.badge-menipis {
  background-color: #fef3c7;
  color: #92400e;
}

.badge-habis {
  background-color: #fee2e2;
  color: #991b1b;
}

/* State Box */
.state-box {
  padding: 28px 16px;
  text-align: center;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  color: #374151;
}

.state-box.error {
  background: #fee2e2;
  border-color: #fecaca;
  color: #991b1b;
}

/* Tabel Desktop & Tablet */
.table-wrapper {
  width: 100%;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  background: #ffffff;
  overflow: hidden;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 12px;
  border-bottom: 1px solid #e5e7eb;
  text-align: left;
  font-size: 0.92rem;
}

th {
  background-color: #f9fafb;
  font-weight: 600;
  color: #374151;
  white-space: nowrap;
}

tbody tr:last-child td {
  border-bottom: none;
}

tbody tr:hover {
  background-color: #f9fafb;
}

/* Tablet (<= 768px) */
@media (max-width: 768px) {
  .container {
    padding: 18px 16px;
  }

  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .toolbar {
    flex-wrap: wrap;
  }

  .search-input {
    flex: 1 1 100%;
  }

  .toolbar .btn {
    flex: 1 1 calc(50% - 5px);
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}

/* Mobile (<= 640px, termasuk 375px) */
@media (max-width: 640px) {
  .container {
    padding: 14px 12px;
  }

  .header {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }

  .header h1 {
    font-size: 1.35rem;
  }

  .header .btn {
    width: 100%;
  }

  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }

  .tile {
    padding: 12px;
  }

  .tile-label {
    font-size: 0.78rem;
  }

  .tile-value {
    font-size: 1.35rem;
  }

  .toolbar {
    flex-direction: column;
  }

  .toolbar .btn,
  .form-actions .btn {
    width: 100%;
  }

  .table-wrapper {
    border: none;
    background: transparent;
    overflow: visible;
  }

  thead {
    display: none;
  }

  table,
  tbody {
    display: block;
    width: 100%;
  }

  tbody {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  tbody tr {
    display: block;
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 6px 14px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  }

  tbody tr:hover {
    background-color: #ffffff;
  }

  tbody td {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 9px 0;
    border-bottom: 1px solid #f3f4f6;
    font-size: 0.88rem;
    text-align: right;
  }

  tbody td:last-child {
    border-bottom: none;
  }

  tbody td::before {
    content: attr(data-label);
    font-weight: 600;
    color: #4b5563;
    text-align: left;
    flex-shrink: 0;
  }
}
</style>