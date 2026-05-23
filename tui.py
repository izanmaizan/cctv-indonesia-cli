#!/usr/bin/env python3
"""
CCTV Indonesia CLI - Hierarchical TUI
Navigation: Province → Kabupaten/Kota → CCTV Cameras
"""

import curses
import json
import subprocess
import time
import threading
from pathlib import Path
from typing import List, Dict, Optional
from collections import defaultdict

SCRIPT_DIR = Path(__file__).parent.resolve()
STREAMS_FILE = SCRIPT_DIR / "streams.json"

# ==================== DATA MANAGEMENT ====================
class DataManager:
    def __init__(self):
        self.data = {}
        self.provinces = {}  # {province: {region_id: region_data}}
        self.all_streams = []
        self.load()
    
    def load(self):
        if not STREAMS_FILE.exists():
            return
        try:
            self.data = json.loads(STREAMS_FILE.read_text(encoding='utf-8'))
            self._build_hierarchy()
        except:
            pass
    
    def _build_hierarchy(self):
        self.provinces = defaultdict(dict)
        self.all_streams = []
        
        for region in self.data.get("regions", []):
            province = region.get("province", "Lainnya")
            region_id = region.get("id", "unknown")
            streams = region.get("streams", [])
            
            # Add province and region info to each stream
            for s in streams:
                s["_province"] = province
                s["_region_id"] = region_id
                s["_region_name"] = region.get("name", region_id)
                self.all_streams.append(s)
            
            self.provinces[province][region_id] = {
                "id": region_id,
                "name": region.get("name", region_id),
                "source": region.get("source", ""),
                "streams": streams,
                "count": len(streams),
                "online": sum(1 for s in streams if s.get("status") == "verified")
            }
    
    def get_provinces(self) -> List[str]:
        return sorted(self.provinces.keys())
    
    def get_regions(self, province: str) -> List[Dict]:
        regions = list(self.provinces.get(province, {}).values())
        return sorted(regions, key=lambda x: x["name"])
    
    def get_streams(self, province: str = None, region_id: str = None) -> List[Dict]:
        if province and region_id:
            region = self.provinces.get(province, {}).get(region_id, {})
            return region.get("streams", [])
        elif province:
            streams = []
            for region in self.provinces.get(province, {}).values():
                streams.extend(region.get("streams", []))
            return streams
        return self.all_streams
    
    def get_url(self, stream: Dict) -> str:
        return stream.get('url') or stream.get('hls_url') or ''
    
    def total_streams(self) -> int:
        return len(self.all_streams)
    
    def total_verified(self) -> int:
        return sum(1 for s in self.all_streams if s.get("status") == "verified")

# ==================== COLORS ====================
class Colors:
    HEADER = 1
    SELECTED = 2
    NORMAL = 3
    ONLINE = 4
    OFFLINE = 5
    FOOTER = 6
    BREADCRUMB = 7
    TITLE = 8
    DIM = 9

def init_colors():
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(Colors.HEADER, curses.COLOR_CYAN, -1)
    curses.init_pair(Colors.SELECTED, curses.COLOR_BLACK, curses.COLOR_CYAN)
    curses.init_pair(Colors.NORMAL, curses.COLOR_WHITE, -1)
    curses.init_pair(Colors.ONLINE, curses.COLOR_GREEN, -1)
    curses.init_pair(Colors.OFFLINE, curses.COLOR_RED, -1)
    curses.init_pair(Colors.FOOTER, curses.COLOR_BLACK, curses.COLOR_WHITE)
    curses.init_pair(Colors.BREADCRUMB, curses.COLOR_YELLOW, -1)
    curses.init_pair(Colors.TITLE, curses.COLOR_MAGENTA, -1)
    curses.init_pair(Colors.DIM, curses.COLOR_WHITE, -1)

def safe_addstr(win, y, x, text, attr=0):
    try:
        h, w = win.getmaxyx()
        if 0 <= y < h and 0 <= x < w:
            win.addstr(y, x, str(text)[:w-x-1], attr)
    except:
        pass

# ==================== TUI APPLICATION ====================
class CCTVTUI:
    # View modes
    VIEW_PROVINCES = "provinces"
    VIEW_REGIONS = "regions"
    VIEW_STREAMS = "streams"
    VIEW_ALL = "all"
    VIEW_HELP = "help"
    VIEW_SEARCH = "search"
    
    def __init__(self, stdscr):
        self.scr = stdscr
        self.dm = DataManager()
        
        # Navigation state
        self.view = self.VIEW_PROVINCES
        self.cur = 0
        self.offset = 0
        self.selected_province = None
        self.selected_region = None
        
        # Search
        self.search_text = ""
        self.search_results = []
        
        # Items for current view
        self.items = []
        
        self.running = True
        init_colors()
        curses.curs_set(0)
        stdscr.keypad(True)
        stdscr.timeout(100)
        
        self._update_items()
    
    def _update_items(self):
        """Update items list based on current view"""
        if self.view == self.VIEW_PROVINCES:
            provinces = self.dm.get_provinces()
            self.items = []
            for p in provinces:
                regions = self.dm.get_regions(p)
                total = sum(r["count"] for r in regions)
                online = sum(r["online"] for r in regions)
                self.items.append({
                    "type": "province",
                    "name": p,
                    "regions": len(regions),
                    "total": total,
                    "online": online
                })
        
        elif self.view == self.VIEW_REGIONS:
            self.items = []
            for r in self.dm.get_regions(self.selected_province):
                self.items.append({
                    "type": "region",
                    "id": r["id"],
                    "name": r["name"],
                    "source": r["source"],
                    "total": r["count"],
                    "online": r["online"]
                })
        
        elif self.view == self.VIEW_STREAMS:
            self.items = self.dm.get_streams(self.selected_province, self.selected_region)
        
        elif self.view == self.VIEW_ALL:
            self.items = self.dm.all_streams
        
        elif self.view == self.VIEW_SEARCH:
            self.items = self.search_results
        
        self.cur = min(self.cur, max(0, len(self.items) - 1))
    
    def _visible_height(self):
        h, _ = self.scr.getmaxyx()
        return h - 7  # header(2) + breadcrumb(1) + footer(2) + padding(2)
    
    def _fix_scroll(self):
        v = self._visible_height()
        if self.cur < self.offset:
            self.offset = self.cur
        elif self.cur >= self.offset + v:
            self.offset = self.cur - v + 1
        self.offset = max(0, self.offset)
    
    def _get_breadcrumb(self):
        parts = ["🏠 Indonesia"]
        if self.selected_province:
            parts.append(self.selected_province)
        if self.selected_region:
            region = self.dm.provinces.get(self.selected_province, {}).get(self.selected_region, {})
            parts.append(region.get("name", self.selected_region))
        return " › ".join(parts)
    
    def _play_stream(self, stream: Dict, low_latency=False):
        url = self.dm.get_url(stream)
        if not url:
            return
        
        name = stream.get("name", "Unknown")
        curses.endwin()
        
        cmd = ["mpv", "--force-window=yes"]
        if low_latency:
            cmd.extend(["--no-cache", "--untimed", "--profile=low-latency"])
        if "youtube" in url.lower():
            pass  # mpv handles YouTube URLs
        else:
            cmd.extend(["--demuxer-lavf-format=hls"])
        cmd.extend([f"--title=CCTV: {name}", url])
        
        try:
            subprocess.run(cmd)
        except FileNotFoundError:
            print("Error: mpv not found!")
            time.sleep(2)
        
        self.scr.refresh()
    
    def _do_search(self, query: str):
        q = query.lower()
        self.search_results = []
        for s in self.dm.all_streams:
            name = s.get("name", "").lower()
            loc = s.get("location", "").lower()
            prov = s.get("_province", "").lower()
            region = s.get("_region_name", "").lower()
            if q in name or q in loc or q in prov or q in region:
                self.search_results.append(s)
        self.view = self.VIEW_SEARCH
        self._update_items()
        self.cur = 0
        self.offset = 0
    
    # ==================== DRAWING ====================
    def draw(self):
        self.scr.clear()
        h, w = self.scr.getmaxyx()
        
        # Header
        title = "📺 CCTV INDONESIA CLI"
        stats = f"Total: {self.dm.total_streams()} | Verified: {self.dm.total_verified()}"
        safe_addstr(self.scr, 0, 2, title, curses.color_pair(Colors.HEADER) | curses.A_BOLD)
        safe_addstr(self.scr, 0, w - len(stats) - 2, stats, curses.color_pair(Colors.DIM))
        
        # Breadcrumb
        if self.view == self.VIEW_ALL:
            breadcrumb = "📋 Semua CCTV"
        elif self.view == self.VIEW_SEARCH:
            breadcrumb = f"🔍 Hasil pencarian: '{self.search_text}'"
        elif self.view == self.VIEW_HELP:
            breadcrumb = "❓ Bantuan"
        else:
            breadcrumb = self._get_breadcrumb()
        safe_addstr(self.scr, 1, 2, breadcrumb, curses.color_pair(Colors.BREADCRUMB))
        
        # Divider
        safe_addstr(self.scr, 2, 0, "─" * (w-1), curses.A_DIM)
        
        # Content
        if self.view == self.VIEW_HELP:
            self._draw_help()
        else:
            self._draw_list()
        
        # Footer
        self._draw_footer()
        
        self.scr.refresh()
    
    def _draw_list(self):
        h, w = self.scr.getmaxyx()
        start_y = 3
        visible = self._visible_height()
        
        if not self.items:
            safe_addstr(self.scr, start_y + 2, 4, "Tidak ada data.", curses.A_DIM)
            return
        
        for i in range(visible):
            idx = self.offset + i
            y = start_y + i
            
            if y >= h - 2 or idx >= len(self.items):
                continue
            
            item = self.items[idx]
            is_sel = idx == self.cur
            attr = curses.color_pair(Colors.SELECTED) | curses.A_BOLD if is_sel else 0
            
            if is_sel:
                safe_addstr(self.scr, y, 0, " " * (w-1), attr)
            
            if self.view == self.VIEW_PROVINCES:
                name = item["name"]
                regions = item["regions"]
                total = item["total"]
                online = item["online"]
                line = f"  📍 {name:<30} {regions} Kab/Kota | {total} CCTV ({online} online)"
                safe_addstr(self.scr, y, 0, line[:w-1], attr)
            
            elif self.view == self.VIEW_REGIONS:
                name = item["name"]
                total = item["total"]
                online = item["online"]
                status = "🟢" if online > 0 else "🔴"
                line = f"  {status} {name:<35} {total} CCTV ({online} online)"
                safe_addstr(self.scr, y, 0, line[:w-1], attr)
            
            else:  # streams
                status = item.get("status", "unknown")
                ch = "●" if status == "verified" else "○" if status == "offline" else "◌"
                color = curses.color_pair(Colors.ONLINE) if status == "verified" else curses.color_pair(Colors.OFFLINE) if status == "offline" else 0
                
                name = item.get("name", "Unknown")[:35]
                loc = item.get("location", "-")[:20]
                
                if is_sel:
                    line = f"  {idx+1:>3} {ch} {name:<37} {loc}"
                    safe_addstr(self.scr, y, 0, line[:w-1], attr)
                else:
                    safe_addstr(self.scr, y, 2, f"{idx+1:>3} ", 0)
                    safe_addstr(self.scr, y, 6, f"{ch} ", color)
                    safe_addstr(self.scr, y, 8, f"{name:<37} {loc}"[:w-10], 0)
    
    def _draw_help(self):
        h, w = self.scr.getmaxyx()
        lines = [
            "",
            "  ╔══════════════════════════════════════════════════╗",
            "  ║          CCTV INDONESIA CLI - BANTUAN            ║",
            "  ╠══════════════════════════════════════════════════╣",
            "  ║  NAVIGASI                                        ║",
            "  ║  ─────────────────────────────────────────────── ║",
            "  ║  j / ↓        Pindah ke bawah                    ║",
            "  ║  k / ↑        Pindah ke atas                     ║",
            "  ║  Enter / l    Masuk / Pilih                      ║",
            "  ║  Backspace/h  Kembali                            ║",
            "  ║  g            Ke atas                            ║",
            "  ║  G            Ke bawah                           ║",
            "  ║                                                  ║",
            "  ║  AKSI                                            ║",
            "  ║  ─────────────────────────────────────────────── ║",
            "  ║  Enter        Putar stream (di level CCTV)       ║",
            "  ║  p            Putar low-latency                  ║",
            "  ║  /            Cari stream                        ║",
            "  ║  a            Lihat semua stream                 ║",
            "  ║  R            Reload data                        ║",
            "  ║  ?            Tampilkan bantuan ini              ║",
            "  ║  q            Keluar                             ║",
            "  ║                                                  ║",
            "  ║  TIPS                                            ║",
            "  ║  ─────────────────────────────────────────────── ║",
            "  ║  ● = Verified/Online   ○ = Offline   ◌ = Unknown ║",
            "  ║                                                  ║",
            "  ╚══════════════════════════════════════════════════╝",
            "",
            "              Tekan tombol apa saja untuk kembali"
        ]
        for i, line in enumerate(lines):
            if i + 3 < h - 2:
                safe_addstr(self.scr, i + 3, 2, line, curses.color_pair(Colors.TITLE) if i < 4 else 0)
    
    def _draw_footer(self):
        h, w = self.scr.getmaxyx()
        
        if self.view in [self.VIEW_PROVINCES, self.VIEW_REGIONS]:
            hint = " [j/k] Nav  [Enter] Masuk  [a] Semua  [/] Cari  [?] Help  [q] Keluar"
        else:
            hint = " [j/k] Nav  [Enter] Play  [p] Low-latency  [Backspace] Kembali  [?] Help  [q] Keluar"
        
        try:
            self.scr.attron(curses.color_pair(Colors.FOOTER))
            safe_addstr(self.scr, h-1, 0, " " * (w-1), curses.color_pair(Colors.FOOTER))
            safe_addstr(self.scr, h-1, 0, hint[:w-1], curses.color_pair(Colors.FOOTER))
            self.scr.attroff(curses.color_pair(Colors.FOOTER))
        except:
            pass
    
    # ==================== INPUT HANDLING ====================
    def handle_input(self, key):
        if self.view == self.VIEW_HELP:
            self.view = self.VIEW_PROVINCES if not self.selected_province else (
                self.VIEW_REGIONS if not self.selected_region else self.VIEW_STREAMS
            )
            self._update_items()
            return
        
        # Navigation
        if key in (ord('j'), curses.KEY_DOWN):
            self.cur = min(self.cur + 1, len(self.items) - 1)
        elif key in (ord('k'), curses.KEY_UP):
            self.cur = max(self.cur - 1, 0)
        elif key == ord('g'):
            self.cur = 0
            self.offset = 0
        elif key == ord('G'):
            self.cur = max(0, len(self.items) - 1)
        elif key == curses.KEY_PPAGE:
            self.cur = max(self.cur - self._visible_height(), 0)
        elif key == curses.KEY_NPAGE:
            self.cur = min(self.cur + self._visible_height(), len(self.items) - 1)
        
        # Enter / Select
        elif key in (ord('\n'), ord('l'), curses.KEY_RIGHT):
            self._handle_enter()
        
        # Back
        elif key in (curses.KEY_BACKSPACE, 127, ord('h'), curses.KEY_LEFT):
            self._handle_back()
        
        # Play low latency
        elif key == ord('p'):
            if self.view in [self.VIEW_STREAMS, self.VIEW_ALL, self.VIEW_SEARCH]:
                if self.items and 0 <= self.cur < len(self.items):
                    self._play_stream(self.items[self.cur], low_latency=True)
        
        # View all
        elif key == ord('a'):
            self.view = self.VIEW_ALL
            self.selected_province = None
            self.selected_region = None
            self._update_items()
            self.cur = 0
            self.offset = 0
        
        # Search
        elif key == ord('/'):
            self._start_search()
        
        # Reload
        elif key == ord('R'):
            self.dm.load()
            self._update_items()
        
        # Help
        elif key == ord('?'):
            self.view = self.VIEW_HELP
        
        # Quit
        elif key == ord('q'):
            self.running = False
        
        self._fix_scroll()
    
    def _handle_enter(self):
        if not self.items or self.cur >= len(self.items):
            return
        
        item = self.items[self.cur]
        
        if self.view == self.VIEW_PROVINCES:
            self.selected_province = item["name"]
            self.view = self.VIEW_REGIONS
            self._update_items()
            self.cur = 0
            self.offset = 0
        
        elif self.view == self.VIEW_REGIONS:
            self.selected_region = item["id"]
            self.view = self.VIEW_STREAMS
            self._update_items()
            self.cur = 0
            self.offset = 0
        
        elif self.view in [self.VIEW_STREAMS, self.VIEW_ALL, self.VIEW_SEARCH]:
            self._play_stream(item)
    
    def _handle_back(self):
        if self.view == self.VIEW_STREAMS:
            self.selected_region = None
            self.view = self.VIEW_REGIONS
        elif self.view == self.VIEW_REGIONS:
            self.selected_province = None
            self.view = self.VIEW_PROVINCES
        elif self.view in [self.VIEW_ALL, self.VIEW_SEARCH]:
            self.view = self.VIEW_PROVINCES
            self.selected_province = None
            self.selected_region = None
        
        self._update_items()
        self.cur = 0
        self.offset = 0
    
    def _start_search(self):
        h, w = self.scr.getmaxyx()
        curses.echo()
        curses.curs_set(1)
        
        safe_addstr(self.scr, h-1, 0, " " * (w-1), curses.color_pair(Colors.FOOTER))
        safe_addstr(self.scr, h-1, 0, " 🔍 Cari: ", curses.color_pair(Colors.FOOTER))
        self.scr.refresh()
        
        try:
            self.scr.timeout(-1)  # blocking
            query = self.scr.getstr(h-1, 10, 50).decode('utf-8', errors='ignore')
            if query.strip():
                self.search_text = query.strip()
                self._do_search(self.search_text)
        except:
            pass
        finally:
            curses.noecho()
            curses.curs_set(0)
            self.scr.timeout(100)
    
    # ==================== MAIN LOOP ====================
    def run(self):
        while self.running:
            self.draw()
            try:
                key = self.scr.getch()
                if key != -1:
                    self.handle_input(key)
            except KeyboardInterrupt:
                break

def main(stdscr):
    app = CCTVTUI(stdscr)
    app.run()

if __name__ == '__main__':
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
