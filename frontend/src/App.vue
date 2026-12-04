<script setup>
import { ref, computed, onMounted } from "vue";

const API_URL = "http://127.0.0.1:8000/barang";
const BATAS_MENIPIS = 10; // 0 = Habis, 1-10 = Menipis, >10 = Aman

const daftarBarang = ref([]);
const statusFetch = ref("loading"); // 'loading' | 'error' | 'kosong' | 'berhasil'
const pesanError = ref("");

const kataKunci = ref("");
const urutanNama = ref("asc"); // 'asc' (A-Z) | 'desc' (Z-A)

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

const barangTersaring = computed(() => {
  const query = kataKunci.value.trim().toLowerCase();
  if (!query) return daftarBarang.value;

  return daftarBarang.value.filter(
    (item) =>
      item.nama.toLowerCase().includes(query) ||
      item.kategori.toLowerCase().includes(query)
  );
});


const barangTerurut = computed(() => {
  return [...barangTersaring.value].sort((a, b) => {
    const hasil = a.nama.localeCompare(b.nama, "id", { sensitivity: "base" });
    return urutanNama.value === "asc" ? hasil : -hasil;
  });
});


const totalBarang = computed(() => daftarBarang.value.length);

const stokMenipisDanHabis = computed(() => {
  return daftarBarang.value.filter((item) => item.jumlah_stok <= BATAS_MENIPIS).length;
});

const jumlahKategori = computed(() => {
  const daftarKategori = daftarBarang.value.map((item) => item.kategori.trim().toLowerCase());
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

    <!-- Toolbar Pencarian & Urutkan -->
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

    <!-- Status Kosong (dari backend maupun hasil pencarian) -->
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
            <th>Lokasi Gudang</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in barangTerurut" :key="item.id">
            <td>{{ item.id }}</td>
            <td>{{ item.nama }}</td>
            <td>{{ item.kategori }}</td>
            <td>{{ item.jumlah_stok }}</td>
            <td>{{ item.lokasi_gudang }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
  font-family: system-ui, -apple-system, sans-serif;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}

.tile {
  background: #f9fafb;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.tile-label {
  font-size: 0.85rem;
  color: #4b5563;
}

.tile-value {
  font-size: 1.5rem;
  color: #111827;
}

.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}

.search-input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 0.95rem;
}

.btn {
  padding: 8px 14px;
  background-color: #1e40af;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.btn-secondary {
  background-color: #374151;
}

.state-box {
  padding: 24px;
  text-align: center;
  background: #f3f4f6;
  border-radius: 8px;
}

.state-box.error {
  background: #fee2e2;
  color: #991b1b;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  text-align: left;
}

th {
  background-color: #f9fafb;
}
</style>