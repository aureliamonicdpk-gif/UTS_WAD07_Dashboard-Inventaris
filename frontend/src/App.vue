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
    pesanFormError.value = "Gagal menyimpan barang. Periksa kembali isian form dan koneksi backend.";
    console.error(err);
  } finally {
    sedangMenyimpan.value = false;
  }
}

async function ubahStok(item, selisih) {
  const stokBaru = item.jumlah_stok + selisih;
  if (stokBaru < 0) return;

  try {
    const response = await fetch(`${API_URL}/${item.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ jumlah_stok: stokBaru }),
    });

    if (!response.ok) {
      throw new Error(`Gagal update stok (Status: ${response.status})`);
    }

    const dataTerbaru = await response.json();
    const index = daftarBarang.value.findIndex((b) => b.id === item.id);
    if (index !== -1) {
      daftarBarang.value[index] = dataTerbaru;
    }
  } catch (err) {
    alert("Gagal memperbarui stok. Pastikan server backend aktif.");
    console.error(err);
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
          <input v-model="formBarang.nama" type="text" required placeholder="Contoh: Proyektor Epson" />
        </div>
        <div class="form-group">
          <label>Kategori</label>
          <input v-model="formBarang.kategori" type="text" required placeholder="Contoh: Elektronik" />
        </div>
        <div class="form-group">
          <label>Jumlah Stok</label>
          <input v-model.number="formBarang.jumlah_stok" type="number" min="0" required />
        </div>
        <div class="form-group">
          <label>Lokasi Gudang</label>
          <input v-model="formBarang.lokasi_gudang" type="text" required placeholder="Contoh: Rak A4" />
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
            <td>{{ item.id }}</td>
            <td>{{ item.nama }}</td>
            <td>{{ item.kategori }}</td>
            <td>
              <div class="stok-control">
                <button
                  @click="ubahStok(item, -1)"
                  class="btn-stok"
                  :disabled="item.jumlah_stok === 0"
                >
                  -
                </button>
                <span class="stok-angka">{{ item.jumlah_stok }}</span>
                <button @click="ubahStok(item, 1)" class="btn-stok">+</button>
              </div>
            </td>
            <td>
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
            <td>{{ item.lokasi_gudang }}</td>
            <td>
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

.form-card {
  background: #f9fafb;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 20px;
}

.form-card h2 {
  margin: 0 0 12px 0;
  font-size: 1.1rem;
}

.form-error {
  color: #991b1b;
  background: #fee2e2;
  padding: 8px 12px;
  border-radius: 6px;
  margin-bottom: 12px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.form-group label {
  font-size: 0.85rem;
  font-weight: 600;
  color: #374151;
}

.form-group input {
  padding: 8px 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
}

.form-actions {
  grid-column: 1 / -1;
  display: flex;
  justify-content: flex-end;
}

.btn {
  padding: 8px 14px;
  background-color: #1e40af;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.btn:disabled {
  opacity: 0.6;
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
  padding: 6px 10px;
  font-size: 0.85rem;
}

.stok-control {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.stok-angka {
  min-width: 24px;
  text-align: center;
}

.btn-stok {
  width: 26px;
  height: 26px;
  border: 1px solid #d1d5db;
  background: #f3f4f6;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
}

.btn-stok:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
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