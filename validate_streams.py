#!/usr/bin/env python3
"""
Script validasi otomatis stream CCTV
Usage: python3 validate_streams.py [--output]
"""

import json
import urllib.request
import ssl
import sys
from datetime import datetime

STREAMS_FILE = "streams.json"

def validate_streams():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    with open(STREAMS_FILE, 'r') as f:
        data = json.load(f)
    
    results = {"valid": [], "invalid": [], "total": 0}
    
    print(f"Validasi stream - {datetime.now()}")
    print("=" * 50)
    
    for region in data['regions']:
        print(f"\n{region['name']}:")
        region_valid = 0
        region_invalid = 0
        
        for s in region['streams']:
            results["total"] += 1
            try:
                req = urllib.request.Request(s['url'], method='HEAD')
                req.add_header('User-Agent', 'Mozilla/5.0')
                resp = urllib.request.urlopen(req, timeout=3, context=ctx)
                if resp.status < 400:
                    print(f"  ✓ {s['id'][:8]} {s['name'][:25]}")
                    results["valid"].append(s)
                    region_valid += 1
                else:
                    print(f"  ✗ {s['id'][:8]} HTTP {resp.status}")
                    results["invalid"].append(s)
                    region_invalid += 1
            except Exception as e:
                print(f"  ✗ {s['id'][:8]} ERROR")
                results["invalid"].append(s)
                region_invalid += 1
        
        print(f"  → {region_valid} aktif, {region_invalid} mati")
    
    print(f"\n{'=' * 50}")
    print(f"Total: {results['total']} | Aktif: {len(results['valid'])} | Mati: {len(results['invalid'])}")
    
    return results

if __name__ == "__main__":
    validate_streams()
