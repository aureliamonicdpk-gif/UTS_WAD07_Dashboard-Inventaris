import json
from pathlib import Path
from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="API Dashboard Inventaris",
    description="REST API untuk mengelola data barang inventaris gudang (UTS Web Application Development).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BarangCreate(BaseModel):
    nama: str = Field(..., min_length=1, description="Nama barang inventaris")
    kategori: str = Field(..., min_length=1, description="Kategori barang")
    jumlah_stok: int = Field(..., ge=0, description="Jumlah stok (angka, minimal 0)")
    lokasi_gudang: str = Field(..., min_length=1, description="Lokasi penyimpanan di gudang")


class BarangUpdateStok(BaseModel):
    jumlah_stok: int = Field(..., ge=0, description="Jumlah stok baru (minimal 0)")


class BarangOut(BarangCreate):
    id: int


DATA_FILE = Path(__file__).parent / "seed_data.json"


def load_seed_data() -> List[dict]:
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


inventaris_db: List[dict] = load_seed_data()


@app.get("/", tags=["Root"])
def root():
    return {"message": "API Dashboard Inventaris berjalan"}


@app.get(
    "/barang",
    response_model=List[BarangOut],
    tags=["Barang"],
    summary="Ambil semua data barang",
)
def get_semua_barang():
    """Mengembalikan seluruh daftar barang inventaris yang tersimpan di memori."""
    return inventaris_db


@app.post(
    "/barang",
    response_model=BarangOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Barang"],
    summary="Tambah barang baru atau tambah stok barang yang sudah ada",
)
def tambah_barang(barang: BarangCreate):
    """Jika nama barang sudah ada, jumlah stok otomatis ditambahkan ke data lama tanpa membuat ID baru."""
    nama_input = barang.nama.strip().lower()
    for item in inventaris_db:
        if item["nama"].strip().lower() == nama_input:
            item["jumlah_stok"] += barang.jumlah_stok
            item["kategori"] = barang.kategori.strip()
            item["lokasi_gudang"] = barang.lokasi_gudang.strip()
            return item

    next_id = max((item["id"] for item in inventaris_db), default=0) + 1
    barang_baru = {
        "id": next_id,
        "nama": barang.nama.strip(),
        "kategori": barang.kategori.strip(),
        "jumlah_stok": barang.jumlah_stok,
        "lokasi_gudang": barang.lokasi_gudang.strip(),
    }
    inventaris_db.append(barang_baru)
    return barang_baru


@app.patch(
    "/barang/{barang_id}",
    response_model=BarangOut,
    tags=["Barang"],
    summary="Update jumlah stok barang",
)
def update_stok_barang(barang_id: int, data: BarangUpdateStok):
    """Memperbarui jumlah stok barang berdasarkan ID."""
    for item in inventaris_db:
        if item["id"] == barang_id:
            item["jumlah_stok"] = data.jumlah_stok
            return item
    raise HTTPException(status_code=404, detail="Barang tidak ditemukan")


@app.delete(
    "/barang/{barang_id}",
    tags=["Barang"],
    summary="Hapus barang berdasarkan ID",
)
def hapus_barang(barang_id: int):
    """Menghapus barang dari daftar inventaris berdasarkan ID."""
    for index, item in enumerate(inventaris_db):
        if item["id"] == barang_id:
            deleted = inventaris_db.pop(index)
            return {
                "message": f"Barang '{deleted['nama']}' berhasil dihapus",
                "id": barang_id,
            }
    raise HTTPException(status_code=404, detail="Barang tidak ditemukan")