#!/usr/bin/env python3
"""
Targeted fix for products using spec/group/features images instead of product photos.
Visits each bad product's page and finds the first proper product image.
"""
import json, os, re, hashlib, time, sys, subprocess

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'requests', 'beautifulsoup4', '--break-system-packages'], check=True)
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

# Image filenames that are NOT proper product photos
BAD_IMAGE_PATTERNS = [
    '-all.webp', 'all.webp', 'features', 'automation', 'application',
    'torque-recomm', 'CAS-100', 'schematic', 'poster', 'solution',
    'application1', 'application2',
]

def is_bad_image(url):
    fname = url.split('/')[-1].lower()
    return any(p.lower() in fname or p.lower() in url.lower() for p in BAD_IMAGE_PATTERNS)

def scrape_page_images(url, session):
    try:
        resp = session.get(url, timeout=15)
        if resp.status_code != 200:
            return []
        soup = BeautifulSoup(resp.content, 'html.parser')
        images = []
        seen = set()

        # img tags
        for img in soup.find_all('img'):
            src = img.get('src', '')
            if '/storage/architecture/product' in src:
                if not src.startswith('http'):
                    src = 'https://www.toposc.com' + src
                if src not in seen:
                    images.append(src)
                    seen.add(src)

        # data-src (lazy loading)
        for elem in soup.find_all(attrs={'data-src': True}):
            src = elem['data-src']
            if '/storage/architecture/product' in src:
                if not src.startswith('http'):
                    src = 'https://www.toposc.com' + src
                if src not in seen:
                    images.append(src)
                    seen.add(src)

        # srcset
        for img in soup.find_all(['img', 'source']):
            for part in img.get('srcset', '').split(','):
                u = part.strip().split(' ')[0]
                if '/storage/architecture/product' in u:
                    if not u.startswith('http'):
                        u = 'https://www.toposc.com' + u
                    if u not in seen:
                        images.append(u)
                        seen.add(u)

        return images
    except Exception as e:
        print(f"  ✗ Scrape error: {e}")
        return []

def pick_best(images, product_id):
    """Return the first image that doesn't look like a spec/group/features image."""
    good = [img for img in images if not is_bad_image(img)]
    if not good:
        return None
    # Prefer images that contain the product model keyword
    model_hint = product_id.lower().replace('-', '').replace('_', '')
    for img in good:
        fname = img.split('/')[-1].lower().replace('-', '').replace('_', '')
        if any(part in fname for part in model_hint.split() if len(part) > 2):
            return img
    return good[0]

def download_image(url):
    ext = os.path.splitext(url.split('?')[0])[1] or '.webp'
    fname = hashlib.md5(url.encode()).hexdigest() + ext
    local_path = os.path.join(IMAGES_DIR, fname)
    if os.path.exists(local_path) and os.path.getsize(local_path) > 500:
        return True
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200 and len(resp.content) > 500:
            with open(local_path, 'wb') as f:
                f.write(resp.content)
            return True
    except:
        pass
    return False

def main():
    with open(PRODUCTS_PATH) as f:
        products = json.load(f)

    # Find products with bad images
    bad_products = [(i, p) for i, p in enumerate(products) if is_bad_image(p.get('image', ''))]
    print(f"Found {len(bad_products)} products with spec/group images to fix:\n")
    for _, p in bad_products:
        print(f"  {p['id']}: {p.get('image','').split('/')[-1]}")

    print()
    session = requests.Session()
    session.headers.update(HEADERS)
    page_cache = {}
    updated = 0

    for i, p in bad_products:
        pid = p['id']
        page_url = p.get('url', '')
        current = p.get('image', '')
        print(f"\n[{pid}] ({p.get('model','')})")
        print(f"  Current: {current.split('/')[-1]}")

        if not page_url:
            print(f"  ⚠ No URL, skipping")
            continue

        if page_url not in page_cache:
            print(f"  Fetching: {page_url}")
            page_cache[page_url] = scrape_page_images(page_url, session)
            time.sleep(0.8)
        else:
            print(f"  (using cached page)")

        all_imgs = page_cache[page_url]
        print(f"  Found {len(all_imgs)} product images on page")

        best = pick_best(all_imgs, pid)
        if best and best != current:
            print(f"  ✓ New image: {best.split('/')[-1]}")
            products[i]['image'] = best
            dl = download_image(best)
            print(f"  {'✓ Downloaded' if dl else '⚠ Download failed'}")
            updated += 1
        elif best == current:
            print(f"  → Image unchanged (already best)")
        else:
            print(f"  ✗ Could not find better image")

    if updated > 0:
        print(f"\n{'='*50}")
        print(f"Updated {updated} product images. Saving products.json...")
        with open(PRODUCTS_PATH, 'w') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
        print("Rebuilding database...")
        result = subprocess.run([sys.executable, os.path.join(BASE_DIR, 'backend', 'init_db.py')],
                                capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Database rebuilt successfully")
        else:
            print(f"✗ DB rebuild error: {result.stderr[:200]}")
    else:
        print(f"\nNo changes needed.")

    print("\nDone! Refresh the browser to see changes.")

if __name__ == '__main__':
    main()
