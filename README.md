# 📺 CCTV Indonesia CLI

Terminal-based CCTV viewer for Indonesian public streams.

## ✨ Features

- 📺 Watch live CCTV streams via mpv
- 🎯 Hierarchical navigation: Province → Region → CCTV
- 📹 Record streams to file
- 📷 Take screenshots
- 🔍 Search functionality
- ⚡ Low-latency mode

## 🗺️ Verified Streams

### Sumatera Barat
- **Kota Padang** - 44 CCTV ✅ (Pasar, Balaikota, Puskesmas, Pantai)
- **Kab. Pesisir Selatan** - 4 CCTV ✅ (Pantai Carocok 4K, Mesjid Terapung 4K)

### Jawa Tengah
- **Kab. Demak** - 2 CCTV ✅ (YouTube Live)

## 🚀 Quick Start

```bash
# Install dependencies (Arch)
sudo pacman -S python mpv ffmpeg

# Extract & run
unzip cctv-indonesia-cli.zip
cd cctv-indonesia-cli
chmod +x cctv tui.py json_helper.py

# Interactive TUI
./cctv tui

# CLI commands
./cctv list
./cctv list --filter "Padang"
./cctv play 1
./cctv play "Pantai Carocok"
./cctv record 1 -d 60
./cctv snapshot 1
```

## 🎮 TUI Navigation

```
j/↓     Move down
k/↑     Move up
Enter   Select/Play
Backspace  Go back
/       Search
a       View all streams
p       Play low-latency
?       Help
q       Quit
```

## 📖 Full Documentation

See [docs/PANDUAN.md](docs/PANDUAN.md) for complete guide in Indonesian.

## 📁 Structure

```
cctv-indonesia-cli/
├── cctv             # Main executable
├── tui.py           # Terminal UI  
├── json_helper.py   # JSON utilities
├── streams.json     # CCTV database
├── docs/PANDUAN.md  # Full guide
├── captures/        # Recordings
└── snapshots/       # Screenshots
```

## ⚠️ Notes

- All streams are **public** CCTV from Indonesian government
- Some streams may be offline/maintenance
- Best accessed from Indonesian network

---
Made with ❤️ for Indonesia 🇮🇩
