#!/usr/bin/env python3
"""JSON Helper for CCTV Indonesia CLI"""

import json
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Optional
from collections import defaultdict

def load_streams(filepath: Path) -> tuple:
    if not filepath.exists():
        return [], {}
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    streams = []
    if "regions" in data:
        for region in data.get("regions", []):
            province = region.get("province", "")
            region_name = region.get("name", region.get("id", ""))
            for s in region.get("streams", []):
                s.setdefault("province", province)
                s["_region"] = region_name
                s["_region_id"] = region.get("id", "")
                streams.append(s)
    else:
        streams = data.get("streams", [])
    
    return streams, data

def find_stream(streams: List[Dict], identifier: str) -> Optional[Dict]:
    if not identifier:
        return None
    
    if identifier.isdigit():
        idx = int(identifier) - 1
        if 0 <= idx < len(streams):
            return streams[idx]
    
    for s in streams:
        if s.get('id', '').lower() == identifier.lower():
            return s
    
    identifier_lower = identifier.lower()
    for s in streams:
        if identifier_lower in s.get('name', '').lower():
            return s
    
    return None

def get_url(stream: Dict) -> str:
    return stream.get('url') or stream.get('hls_url') or stream.get('rtsp_url') or ''

def filter_streams(streams: List[Dict], query: str) -> List[Dict]:
    if not query:
        return streams
    
    q = query.lower()
    result = []
    for s in streams:
        name = s.get('name', '').lower()
        prov = s.get('province', '').lower()
        loc = s.get('location', '')
        loc = ' '.join(str(v) for v in loc.values()).lower() if isinstance(loc, dict) else str(loc).lower()
        reg = s.get('_region', '').lower()
        
        if q in name or q in prov or q in loc or q in reg:
            result.append(s)
    return result

def cmd_list(streams: List[Dict], args):
    filtered = filter_streams(streams, args.filter) if args.filter else streams
    
    if args.json:
        print(json.dumps(filtered, indent=2, ensure_ascii=False))
        return
    
    if args.by_region:
        regions = defaultdict(list)
        for s in filtered:
            key = f"{s.get('_region', 'Unknown')} ({s.get('province', '')})"
            regions[key].append(s)
        
        for reg, items in sorted(regions.items()):
            print(f"\n═══ {reg.upper()} - {len(items)} streams ═══")
            for i, s in enumerate(items, 1):
                status = s.get('status', 'unknown')
                ch = "●" if status == "verified" else "○" if status == "offline" else "◌"
                print(f"  {i:>3} {ch}  {s.get('name', 'Unknown')}")
    else:
        current_prov = ""
        for i, s in enumerate(filtered, 1):
            prov = s.get('province', '')
            if prov != current_prov:
                print(f"\n  ─── {prov} ───")
                current_prov = prov
            
            status = s.get('status', 'unknown')
            ch = "●" if status == "verified" else "○" if status == "offline" else "◌"
            name = s.get('name', 'Unknown')[:40]
            loc = s.get('location', '-')
            loc = loc.get('alamat', '-') if isinstance(loc, dict) else str(loc)[:25]
            print(f"  {i:>3} {ch}  {name:<42} {loc}")

def cmd_get_url(streams: List[Dict], identifier: str):
    stream = find_stream(streams, identifier)
    if not stream:
        sys.exit(1)
    
    url = get_url(stream)
    if url:
        print(url)

def cmd_info(streams: List[Dict], identifier: str, as_json: bool = False):
    stream = find_stream(streams, identifier)
    if not stream:
        print("Stream not found", file=sys.stderr)
        sys.exit(1)
    
    if as_json:
        print(json.dumps(stream, indent=2, ensure_ascii=False))
    else:
        print(f"\n📺 Stream Information")
        print("=" * 50)
        print(f"  Name:     {stream.get('name', 'N/A')}")
        print(f"  ID:       {stream.get('id', 'N/A')}")
        print(f"  Province: {stream.get('province', 'N/A')}")
        print(f"  Region:   {stream.get('_region', 'N/A')}")
        print(f"  Location: {stream.get('location', 'N/A')}")
        print(f"  URL:      {get_url(stream)}")
        print(f"  Type:     {stream.get('type', 'HLS')}")
        print(f"  Status:   {stream.get('status', 'unknown')}")
        print()

def cmd_count(streams: List[Dict], args):
    filtered = filter_streams(streams, args.filter) if hasattr(args, 'filter') and args.filter else streams
    print(len(filtered))

def cmd_stats(streams: List[Dict], data: Dict):
    print(f"\n📊 STATISTIK DATABASE:")
    print(f"   Total Streams: {len(streams)}")
    
    by_prov = defaultdict(int)
    for s in streams:
        by_prov[s.get('province', 'Unknown')] += 1
    
    print(f"\n   Per Provinsi:")
    for p, c in sorted(by_prov.items(), key=lambda x: -x[1]):
        print(f"     - {p}: {c}")
    
    by_status = defaultdict(int)
    for s in streams:
        by_status[s.get('status', 'unknown')] += 1
    
    icons = {'online': '●', 'verified': '✓', 'discovered': '◉', 'offline': '○', 'unknown': '◌'}
    
    print(f"\n   Per Status:")
    for st, c in sorted(by_status.items(), key=lambda x: -x[1]):
        print(f"     {icons.get(st, '?')} {st}: {c}")
    print()

def cmd_get_stream(streams: List[Dict], identifier: str, as_json: bool = False):
    stream = find_stream(streams, identifier)
    if not stream:
        sys.exit(1)
    
    if as_json:
        print(json.dumps(stream, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(stream, ensure_ascii=False))

def main():
    parser = argparse.ArgumentParser(description='JSON Helper for CCTV CLI')
    parser.add_argument('-f', '--file', type=Path, required=True)
    
    sub = parser.add_subparsers(dest='cmd')
    
    p = sub.add_parser('list')
    p.add_argument('--filter')
    p.add_argument('--json', action='store_true')
    p.add_argument('--by-region', action='store_true')
    
    p = sub.add_parser('get-stream')
    p.add_argument('identifier')
    p.add_argument('--json', action='store_true')
    
    p = sub.add_parser('get-url')
    p.add_argument('identifier')
    
    p = sub.add_parser('info')
    p.add_argument('identifier')
    p.add_argument('--json', action='store_true')
    
    p = sub.add_parser('count')
    p.add_argument('--filter')
    
    sub.add_parser('stats')
    
    args = parser.parse_args()
    
    if not args.cmd:
        parser.print_help()
        sys.exit(1)
    
    streams, data = load_streams(args.file)
    
    if args.cmd == 'list':
        cmd_list(streams, args)
    elif args.cmd == 'get-stream':
        cmd_get_stream(streams, args.identifier, getattr(args, 'json', False))
    elif args.cmd == 'get-url':
        cmd_get_url(streams, args.identifier)
    elif args.cmd == 'info':
        cmd_info(streams, args.identifier, getattr(args, 'json', False))
    elif args.cmd == 'count':
        cmd_count(streams, args)
    elif args.cmd == 'stats':
        cmd_stats(streams, data)

if __name__ == '__main__':
    main()
