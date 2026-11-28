# Status Stream CCTV Sumatera Barat

## Ringkasan Total
- **Total Region**: 10
- **Total Stream**: 141
- **Stream Aktif**: 133 (94.3%)
- **Stream Offline**: 8 (5.7%)

## Daftar Stream Mati

### 1. Kabupaten Pesisir Selatan (8 stream)
- **Alasan**: API `live.pesisirselatankab.go.id` mengembalikan 404 Not Found
- **Alternatif yang Dicari**:
  - [ ] Instagram: @cctv.pesisirselatan
  - [ ] Website resmi kabupaten: Cek https://pesisirselatankab.go.id/
  - [ ] Media sosial lokal

### 2. Kota Padang Panjang (16 stream)  
- **Alasan**: API `cctv.padangpanjang.go.id/admin/json_cctv` mengembalikan 404 Not Found
- **Alternatif yang Dicari**:
  - [ ] Coba akses https://cctv.padangpanjang.go.id/ langsung (mungkin ada endpoint baru)
  - [ ] Instagram/Twitter kota: @cctv.padangpanjang
  - [ ] YouTube: Channel resmi kota

## Wilayah yang Belum Tercover

| Kabupaten/Kota | Status |
|----------------|--------|
| Kota Sawahlunto | Tidak ada CCTV publik |
| Kabupaten Pariaman | Tidak ada CCTV publik |
| Kabupaten Batusangkar | Tidak ada CCTV publik |
| Kabupaten Solok | Tidak ada CCTV publik |
| Kabupaten Agam | Tidak ada CCTV publik |
| Kabupaten Lima Puluh Kota | Tidak ada CCTV publik |
| Kabupaten Pasaman | Tidak ada CCTV publik |
| Kabupaten Pasaman Barat | Tidak ada CCTV publik |
| Kabupaten Dharmasraya | Tidak ada CCTV publik |
| Kabupaten Sijunjung | Tidak ada CCTV publik |
| Kabupaten Kepulauan Mentawai | Tidak ada CCTV publik |

## Catatan Penting

1. **Stream YouTube** (Payakumbuh, Padang Pariaman) adalah stream komunitas, bukan CCTV resmi
2. **Stream Binamarga** (Padang Pariaman, Padang Sidempuan) menggunakan sistem RTSP-to-Web milik PUPR
3. **API Bukittinggi** (`hls.bukittinggikota.go.id/api/get-list-camera`) aktif dengan 47 stream

## Langkah Selanjutnya
- [ ] Update streams.json jika sumber baru ditemukan
- [ ] Tambahkan region Kabupaten lain jika ada sumber baru
- [ ] Export data ke format lain (CSV, GeoJSON)
