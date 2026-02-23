#!/usr/bin/env python3
"""Apply confirmed image fixes from sitemap research."""

import json
import hashlib
import os
import requests
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

# Confirmed correct image URLs from sitemap analysis
FIXES = {
    # IR QX Series
    'IR-QXXD':          'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~192/QXXD/QXXD-Angle-20v.webp',
    'IR-QX-TORQUE-MULT':'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~192/QX/QXM-1.webp',
    'IR-QX-LIMITLESS':  'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~192/QX-Limitless/QX-20V-Pistol-ETS-QTR.webp',

    # Stanley B Series
    'STANLEY-B12LA':    'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~159/Stanley-B12LA/stanley-b-b12la.webp',
    'STANLEY-B12LB':    'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~159/featured-product-thumb-series-b-b12lb.webp',
    'STANLEY-B12P':     'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~159/featured-product-thumb-series-b-b12pp.webp',
    'STANLEY-B23LA':    'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~159/featured-product-thumb-series-b-b23l.webp',
    'STANLEY-B23LB':    'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~159/stanley-b23-33lb.webp',
    'STANLEY-B33LA':    'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~159/product~220/featured-product-thumb-series-b-b33l.webp',
    'STANLEY-B44L':     'https://www.toposc.com/storage/architecture/product~126/product~134/product~136/product~159/thumbnail-tools-sat-b44l.webp',

    # HANTAS Controllers
    'HANTAS-MD-CTL':    'https://www.toposc.com/storage/architecture/product~126/product~134/product~137/product~168/MD-C.webp',
    'HANTAS-MD-MINI-CTL':'https://www.toposc.com/storage/architecture/product~126/product~134/product~137/product~168/Mini/MD-mini.webp',
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.toposc.com/',
}

def download_image(url, img_dir):
    """Download image and return local path (MD5 hash filename)."""
    url_hash = hashlib.md5(url.encode()).hexdigest()
    ext = url.split('.')[-1].lower()
    local_path = os.path.join(img_dir, f"{url_hash}.{ext}")
    
    if os.path.exists(local_path):
        size = os.path.getsize(local_path)
        print(f"  ✓ Already cached ({size} bytes): {url.split('/')[-1]}")
        return local_path
    
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200 and len(resp.content) > 1000:
            with open(local_path, 'wb') as f:
                f.write(resp.content)
            print(f"  ✓ Downloaded ({len(resp.content)} bytes): {url.split('/')[-1]}")
            return local_path
        else:
            print(f"  ✗ Failed (HTTP {resp.status_code}, {len(resp.content)} bytes): {url}")
            return None
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return None

def main():
    products_path = os.path.join(BASE, 'data/products.json')
    img_dir = os.path.join(BASE, 'data/images')
    os.makedirs(img_dir, exist_ok=True)

    with open(products_path) as f:
        products = json.load(f)

    updated = 0
    for product in products:
        pid = product['id']
        if pid not in FIXES:
            continue

        new_url = FIXES[pid]
        old_url = product.get('image', '')
        
        print(f"\n[{pid}]")
        print(f"  Old: {old_url.split('/')[-1]}")
        print(f"  New: {new_url.split('/')[-1]}")
        
        # Download the image to cache
        local = download_image(new_url, img_dir)
        if local:
            product['image'] = new_url
            updated += 1
        else:
            print(f"  ⚠ Skipping update - download failed")

    print(f"\n{'='*50}")
    print(f"Updated {updated}/{len(FIXES)} products")

    if updated > 0:
        with open(products_path, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
        print(f"✓ Saved products.json")

        # Rebuild database
        print("\nRebuilding database...")
        result = subprocess.run(
            [sys.executable, 'backend/init_db.py'],
            cwd=BASE, capture_output=True, text=True
        )
        if result.returncode == 0:
            print("✓ Database rebuilt successfully")
            print(result.stdout)
        else:
            print("✗ Database rebuild failed:")
            print(result.stderr)
    else:
        print("No updates made.")

if __name__ == '__main__':
    main()
