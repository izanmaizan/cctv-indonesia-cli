# 📺 CCTV INDONESIA CLI - BUKU PANDUAN LENGKAP

## Daftar Isi

1. [Pendahuluan](#pendahuluan)
2. [Instalasi](#instalasi)
3. [Mode TUI (Interaktif)](#mode-tui-interaktif)
4. [Perintah CLI](#perintah-cli)
5. [Contoh Penggunaan](#contoh-penggunaan)
6. [Daftar Stream Tersedia](#daftar-stream-tersedia)
7. [Troubleshooting](#troubleshooting)
8. [FAQ](#faq)

---

## Pendahuluan

CCTV Indonesia CLI adalah aplikasi terminal untuk menonton, merekam, dan mengelola stream CCTV publik dari berbagai daerah di Indonesia. Aplikasi ini menggunakan `mpv` sebagai media player.

### Fitur Utama

- 📺 **Streaming CCTV** - Tonton CCTV langsung di terminal
- 🎯 **Navigasi Hierarkis** - Provinsi → Kabupaten/Kota → CCTV
- 📹 **Rekam Video** - Simpan rekaman ke file
- 📷 **Screenshot** - Ambil gambar dari stream
- 🔍 **Pencarian** - Cari stream berdasarkan nama/lokasi
- ⚡ **Low Latency** - Mode latency rendah untuk streaming real-time

### Persyaratan Sistem

- Linux (Arch, Ubuntu, dll)
- Python 3.8+
- mpv media player
- ffmpeg (untuk rekam/screenshot)

---

## Instalasi

### Arch Linux

```bash
# Install dependencies
sudo pacman -S python mpv ffmpeg

# Extract dan jalankan
unzip cctv-indonesia-cli.zip
cd cctv-indonesia-cli
chmod +x cctv tui.py json_helper.py

# Test
./cctv --help
```

### Ubuntu/Debian

```bash
# Install dependencies
sudo apt update
sudo apt install python3 mpv ffmpeg

# Extract dan jalankan
unzip cctv-indonesia-cli.zip
cd cctv-indonesia-cli
chmod +x cctv tui.py json_helper.py

# Test
./cctv --help
```

---

## Mode TUI (Interaktif)

Mode TUI menyediakan interface interaktif dengan navigasi hierarkis.

### Menjalankan TUI

```bash
./cctv tui
```

### Navigasi Hierarkis

TUI menggunakan sistem navigasi 3 level:

```
Level 1: PROVINSI
├── Sumatera Barat (50 CCTV)
├── Jawa Tengah (2 CCTV)
└── ...

Level 2: KABUPATEN/KOTA (setelah pilih provinsi)
├── Kota Padang (44 CCTV)
├── Kabupaten Pesisir Selatan (8 CCTV)
└── ...

Level 3: DAFTAR CCTV (setelah pilih kab/kota)
├── 1 ● UPTD Pasar Alai 1
├── 2 ● UPTD Pasar Alai 2
├── 3 ● Balaikota - Bundaran
└── ...
```

### Keyboard Shortcuts

| Tombol | Fungsi |
|--------|--------|
| `j` / `↓` | Pindah ke bawah |
| `k` / `↑` | Pindah ke atas |
| `Enter` / `l` | Masuk/Pilih/Play |
| `Backspace` / `h` | Kembali |
| `g` | Ke item pertama |
| `G` | Ke item terakhir |
| `PgUp` | Scroll halaman atas |
| `PgDn` | Scroll halaman bawah |
| `p` | Play low-latency |
| `/` | Cari stream |
| `a` | Lihat semua stream (flat list) |
| `R` | Reload data |
| `?` | Tampilkan bantuan |
| `q` | Keluar |

### Status Icon

| Icon | Arti |
|------|------|
| `●` | Verified/Online - Stream terverifikasi berfungsi |
| `○` | Offline - Stream tidak aktif |
| `◌` | Unknown - Belum diverifikasi |

---

## Perintah CLI

### Sintaks Umum

```bash
./cctv <perintah> [opsi] [argumen]
```

### Daftar Perintah

#### 1. `tui` - Mode Interaktif

```bash
./cctv tui
```

Membuka interface TUI dengan navigasi hierarkis.

#### 2. `list` - Tampilkan Daftar

```bash
# Semua stream
./cctv list

# Filter berdasarkan kata kunci
./cctv list --filter "Padang"
./cctv list -f "Carocok"

# Kelompokkan per region
./cctv list --by-region

# Output JSON
./cctv list --json
```

#### 3. `play` - Putar Stream

```bash
# Play berdasarkan nomor
./cctv play 1
./cctv play 5

# Play berdasarkan nama (partial match)
./cctv play "Pantai Carocok"
./cctv play "Balaikota"

# Play dengan low latency
./cctv play 1 --low-latency
```

#### 4. `record` - Rekam Stream

```bash
# Rekam 60 detik (default)
./cctv record 1

# Rekam dengan durasi tertentu
./cctv record 1 -d 120        # 2 menit
./cctv record 1 --duration 300 # 5 menit

# Rekam dengan nama file custom
./cctv record 1 -d 60 -o ~/video.mp4
```

File tersimpan di folder `captures/`.

#### 5. `snapshot` - Ambil Screenshot

```bash
# Screenshot
./cctv snapshot 1
./cctv snapshot "Pantai Padang"

# Dengan nama file custom
./cctv snapshot 1 -o ~/foto.jpg
```

File tersimpan di folder `snapshots/`.

#### 6. `info` - Detail Stream

```bash
./cctv info 1
./cctv info "Mesjid Terapung"

# Output JSON
./cctv info 1 --json
```

Contoh output:
```
📺 Stream Information
==================================================
  Name:     Pantai Carocok 1
  ID:       pessel-carocok-01
  Province: Sumatera Barat
  Region:   Kabupaten Pesisir Selatan
  Location: Pantai Carocok
  URL:      https://live.pesisirselatankab.go.id/...
  Type:     HLS
  Status:   verified
```

#### 7. `test` - Test Koneksi

```bash
./cctv test 1
./cctv test "Pantai Carocok"
```

#### 8. `stats` - Statistik Database

```bash
./cctv stats
```

Output:
```
📊 STATISTIK DATABASE:
   Total Streams: 52

   Per Provinsi:
     - Sumatera Barat: 50
     - Jawa Tengah: 2

   Per Status:
     ✓ verified: 48
     ○ offline: 4
```

---

## Contoh Penggunaan

### Skenario 1: Nonton CCTV Padang

```bash
# Cara 1: Via TUI
./cctv tui
# Pilih "Sumatera Barat" → "Kota Padang" → Pilih CCTV → Enter

# Cara 2: Via CLI
./cctv list --filter Padang
./cctv play 1
```

### Skenario 2: Rekam Pantai Carocok 5 Menit

```bash
# Cari dulu
./cctv list --filter Carocok

# Rekam
./cctv record "Pantai Carocok 1" -d 300
```

### Skenario 3: Monitoring Low Latency

```bash
# Untuk monitoring real-time dengan delay minimal
./cctv play 1 --low-latency
```

### Skenario 4: Screenshot Semua CCTV Pesisir Selatan

```bash
# Lihat daftar
./cctv list --filter "Pesisir Selatan"

# Screenshot satu-satu
./cctv snapshot 1
./cctv snapshot 2
./cctv snapshot 3
```

### Skenario 5: Cari dan Tonton via TUI

```bash
./cctv tui
# Tekan / untuk search
# Ketik "Masjid"
# Enter untuk search
# Pilih hasil → Enter untuk play
```

---

## Daftar Stream Tersedia

### Sumatera Barat

#### Kota Padang (44 CCTV) ✅ Verified
- UPTD Pasar Alai (4 kamera)
- Kec. Koto Tangah (3 kamera)
- Balaikota Padang (7 kamera)
- UPTD Pasar Nanggalo (4 kamera)
- UPTD Pasar Belimbing (4 kamera)
- Kec. Kuranji (3 kamera)
- UPTD Pasar Bandar Buat (4 kamera)
- Puskesmas Pengambiran (4 kamera)
- Puskesmas Pemancungan (2 kamera)
- MPP Plaza Andalas (2 kamera)
- BAPENDA (1 kamera)
- Pantai Padang (2 kamera)
- Puskesmas Ulak Karang (2 kamera)

#### Kabupaten Pesisir Selatan (8 CCTV)
- Pantai Carocok (3 kamera) ✅ Verified (termasuk 4K)
- Mesjid Terapung (1 kamera) ✅ Verified 4K
- Taman Spora (3 kamera) - Offline
- Batas Kota (1 kamera) - Offline

### Jawa Tengah

#### Kabupaten Demak (2 CCTV)
- YouTube Live Stream 1 ✅ Verified
- YouTube Live Stream 2 ✅ Verified

---

## Troubleshooting

### 1. "mpv not found"

```bash
# Arch Linux
sudo pacman -S mpv

# Ubuntu
sudo apt install mpv
```

### 2. Stream Tidak Dapat Diputar

Kemungkinan penyebab:
- Server sedang offline/maintenance
- Koneksi internet lambat
- Stream memerlukan akses dari jaringan Indonesia

Solusi:
```bash
# Test koneksi
./cctv test 1

# Coba stream lain yang verified
./cctv list --filter verified
```

### 3. Permission Denied

```bash
chmod +x cctv tui.py json_helper.py
```

### 4. Python Module Error

```bash
# Arch Linux
sudo pacman -S python

# Ubuntu
sudo apt install python3
```

### 5. Rekaman Gagal

```bash
# Install ffmpeg
sudo pacman -S ffmpeg  # Arch
sudo apt install ffmpeg # Ubuntu
```

---

## FAQ

### Q: Apakah legal mengakses CCTV ini?

A: Ya, semua stream dalam database adalah CCTV **publik** yang disediakan oleh pemerintah daerah untuk kepentingan umum (monitoring lalu lintas, pariwisata, dll).

### Q: Mengapa beberapa stream offline?

A: Server pemerintah kadang dalam maintenance atau sedang sibuk. Coba lagi nanti atau gunakan stream yang status-nya "verified".

### Q: Bagaimana cara menambah stream baru?

A: Edit file `streams.json` dan tambahkan entry baru di region yang sesuai dengan format:
```json
{
  "id": "unique-id",
  "name": "Nama CCTV",
  "url": "https://url-stream.m3u8",
  "location": "Lokasi",
  "province": "Nama Provinsi",
  "type": "HLS",
  "status": "verified"
}
```

### Q: Bagaimana cara update database?

A: Download versi terbaru atau edit `streams.json` secara manual.

### Q: Apakah bisa dijalankan di Windows?

A: Saat ini hanya mendukung Linux. Untuk Windows, bisa menggunakan WSL (Windows Subsystem for Linux).

---

## Struktur File

```
cctv-indonesia-cli/
├── cctv                    # Main executable
├── tui.py                  # Terminal UI
├── json_helper.py          # JSON utilities
├── streams.json            # Database CCTV
├── docs/
│   └── PANDUAN.md          # Panduan ini
├── captures/               # Folder rekaman
└── snapshots/              # Folder screenshot
```

---

## Kredit

Dibuat untuk komunitas Indonesia 🇮🇩

Data CCTV bersumber dari:
- streamcctv.padang.go.id
- live.pesisirselatankab.go.id
- YouTube (untuk beberapa kota)

---

*Versi 3.0 - Januari 2026*
