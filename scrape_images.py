#!/usr/bin/env python3
"""
Scrape individual product images from toposc.com and cache locally.
Run on your Mac: python3 scrape_images.py

This script:
1. Visits each product's page URL on toposc.com
2. Finds the main product image (not the shared group photo)
3. Downloads it to data/images/
4. Updates products.json with the correct image URL
5. Rebuilds the SQLite database

Requirements: pip install requests beautifulsoup4
"""
import json
import os
import re
import hashlib
import time
import sys

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Installing required packages...")
    os.system(f"{sys.executable} -m pip install requests beautifulsoup4 --break-system-packages 2>/dev/null || {sys.executable} -m pip install requests beautifulsoup4")
    import requests
    from bs4 import BeautifulSoup

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_PATH = os.path.join(BASE_DIR, 'data', 'products.json')
IMAGES_DIR = os.path.join(BASE_DIR, 'data', 'images')

os.makedirs(IMAGES_DIR, exist_ok=True)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.toposc.com/',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)


def download_image(url, product_id):
    """Download an image and return the local filename."""
    if not url:
        return None
    ext = os.path.splitext(url.split('?')[0])[1] or '.webp'
    fname = hashlib.md5(url.encode()).hexdigest() + ext
    local_path = os.path.join(IMAGES_DIR, fname)

    if os.path.exists(local_path) and os.path.getsize(local_path) > 500:
        return fname  # Already cached

    try:
        resp = SESSION.get(url, timeout=15)
        if resp.status_code == 200 and len(resp.content) > 500:
            with open(local_path, 'wb') as f:
                f.write(resp.content)
            return fname
        else:
            print(f"    ⚠ Bad response for {product_id}: HTTP {resp.status_code}, {len(resp.content)} bytes")
            return None
    except Exception as e:
        print(f"    ✗ Download failed for {product_id}: {e}")
        return None


def scrape_product_page(url):
    """Visit a product page and extract all image URLs."""
    try:
        resp = SESSION.get(url, timeout=15)
        if resp.status_code != 200:
            return []
        soup = BeautifulSoup(resp.content, 'html.parser')

        images = set()

        # 1. Look for img tags with src containing /storage/
        for img in soup.find_all('img'):
            src = img.get('src', '')
            if '/storage/' in src:
                if not src.startswith('http'):
                    src = 'https://www.toposc.com' + src
                images.add(src)

        # 2. Look for background-image in style attributes
        for elem in soup.find_all(style=True):
            style = elem.get('style', '')
            urls = re.findall(r'url\(["\']?([^"\'()]+)["\']?\)', style)
            for u in urls:
                if '/storage/' in u:
                    if not u.startswith('http'):
                        u = 'https://www.toposc.com' + u
                    images.add(u)

        # 3. Look for data-src or data-image attributes (lazy loading)
        for elem in soup.find_all(attrs={'data-src': True}):
            src = elem.get('data-src', '')
            if '/storage/' in src:
                if not src.startswith('http'):
                    src = 'https://www.toposc.com' + src
                images.add(src)

        # 4. Look in any JSON-LD or script tags
        for script in soup.find_all('script'):
            text = script.string or ''
            found = re.findall(r'https?://www\.toposc\.com/storage/[^\s"\'<>]+\.(?:webp|png|jpg|jpeg)', text)
            images.update(found)

        # 5. Look for srcset attributes
        for img in soup.find_all(['img', 'source']):
            srcset = img.get('srcset', '')
            if srcset:
                for part in srcset.split(','):
                    url_part = part.strip().split(' ')[0]
                    if '/storage/' in url_part:
                        if not url_part.startswith('http'):
                            url_part = 'https://www.toposc.com' + url_part
                        images.add(url_part)

        return sorted(images)
    except Exception as e:
        print(f"    ✗ Scrape failed: {e}")
        return []


def pick_best_image(images, product_id, current_image):
    """From a list of image URLs, pick the best one for this product."""
    if not images:
        return current_image

    # Filter out tiny icons, logos, favicons
    product_images = [
        img for img in images
        if '/storage/architecture/product' in img
        and not any(x in img.lower() for x in ['logo', 'favicon', 'icon', 'banner'])
    ]

    if not product_images:
        return current_image

    # If there's only one product image, use it
    if len(product_images) == 1:
        return product_images[0]

    # If current image is in the list, it's already correct
    if current_image in product_images:
        # But check if there's a more specific one (larger, or with product model in name)
        model_lower = product_id.lower().replace('-', '').replace('_', '')
        for img in product_images:
            fname = img.split('/')[-1].lower().replace('-', '').replace('_', '')
            if any(part in fname for part in model_lower.split() if len(part) > 2):
                return img

    # Prefer images with higher resolution indicators
    for img in product_images:
        fname = img.split('/')[-1].lower()
        if '500' in fname or '324' in fname or '1024' in fname:
            return img

    # Return the first non-shared product image
    return product_images[0]


def main():
    with open(PRODUCTS_PATH) as f:
        products = json.load(f)

    print(f"Scraping images for {len(products)} products from toposc.com...")
    print(f"Images will be saved to: {IMAGES_DIR}\n")

    # Track stats
    stats = {'scraped': 0, 'updated': 0, 'downloaded': 0, 'failed': 0, 'skipped': 0}

    # Group products by page URL (some share a page)
    page_cache = {}

    for i, product in enumerate(products):
        pid = product['id']
        page_url = product.get('url', '')
        current_image = product.get('image', '')

        print(f"[{i+1}/{len(products)}] {pid} ({product.get('model', '')})")

        # Scrape the product page (cached per URL)
        if page_url and page_url not in page_cache:
            print(f"  Visiting: {page_url}")
            page_images = scrape_product_page(page_url)
            page_cache[page_url] = page_images
            stats['scraped'] += 1
            time.sleep(0.5)  # Be polite
        elif page_url:
            page_images = page_cache[page_url]
            print(f"  (cached page)")
        else:
            page_images = []
            print(f"  ⚠ No page URL")

        if page_images:
            print(f"  Found {len(page_images)} images on page")

        # Pick the best image
        best_image = pick_best_image(page_images, pid, current_image)

        if best_image != current_image:
            print(f"  → Updated image: ...{best_image.split('/')[-1]}")
            product['image'] = best_image
            stats['updated'] += 1

        # Download the image locally
        if product.get('image'):
            result = download_image(product['image'], pid)
            if result:
                stats['downloaded'] += 1
                print(f"  ✓ Cached: {result}")
            else:
                stats['failed'] += 1
                print(f"  ✗ Failed to download")
        else:
            stats['skipped'] += 1

    # Save updated products.json
    with open(PRODUCTS_PATH, 'w') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Updated {PRODUCTS_PATH}")

    # Rebuild SQLite database
    print("\nRebuilding SQLite database...")
    os.system(f"{sys.executable} {os.path.join(BASE_DIR, 'backend', 'init_db.py')}")

    # Summary
    print(f"\n{'='*50}")
    print(f"SUMMARY:")
    print(f"  Pages scraped: {stats['scraped']}")
    print(f"  Images updated: {stats['updated']}")
    print(f"  Images downloaded: {stats['downloaded']}")
    print(f"  Download failures: {stats['failed']}")
    print(f"  Skipped (no image): {stats['skipped']}")
    print(f"  Total cached images: {len(os.listdir(IMAGES_DIR))}")
    print(f"\nDone! Restart the server to see the changes.")


if __name__ == '__main__':
    main()
