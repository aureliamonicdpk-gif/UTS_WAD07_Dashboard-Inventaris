<script setup>
import { ref, onMounted } from "vue";

const API_URL = "http://127.0.0.1:8000/barang";

const daftarBarang = ref([]);
const statusFetch = ref("loading"); // 'loading' | 'error' | 'kosong' | 'berhasil'
const pesanError = ref("");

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

    if (data.length === 0) {
      statusFetch.value = "kosong";
    } else {
      statusFetch.value = "berhasil";
    }
  } catch (err) {
    pesanError.value = "Gagal terhubung ke server backend. Pastikan FastAPI berjalan.";
    statusFetch.value = "error";
    console.error(err);
  }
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
    <div v-else-if="statusFetch === 'kosong'" class="state-box">
      Belum ada data barang inventaris.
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
          <tr v-for="item in daftarBarang" :key="item.id">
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

.btn {
  padding: 8px 14px;
  background-color: #1e40af;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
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