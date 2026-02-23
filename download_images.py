#!/usr/bin/env python3
"""
Download all product images from toposc.com to local cache.
Run this once after setup:  python3 download_images.py

Tries 3 methods per image:
  1. Python urllib (fast)
  2. wget with headers (robust)
  3. curl with headers (fallback)

Images are cached in data/images/ and served by Flask's /api/img proxy.
"""
import json
import os
import hashlib
import subprocess
import time

try:
    import urllib.request
    HAS_URLLIB = True
except ImportError:
    HAS_URLLIB = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_PATH = os.path.join(BASE_DIR, 'data', 'products.json')
IMAGES_DIR = os.path.join(BASE_DIR, 'data', 'images')

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
REFERER = 'https://www.toposc.com/'

os.makedirs(IMAGES_DIR, exist_ok=True)


def fname_for(url):
    ext = os.path.splitext(url.split('?')[0])[1] or '.webp'
    return hashlib.md5(url.encode()).hexdigest() + ext


def try_urllib(url, dest):
    """Method 1: Python urllib."""
    req = urllib.request.Request(url)
    req.add_header('User-Agent', UA)
    req.add_header('Referer', REFERER)
    req.add_header('Accept', 'image/webp,image/apng,image/*,*/*;q=0.8')
    resp = urllib.request.urlopen(req, timeout=20)
    data = resp.read()
    if len(data) < 200:
        raise ValueError(f"Too small: {len(data)} bytes")
    with open(dest, 'wb') as f:
        f.write(data)
    return len(data)


def try_wget(url, dest):
    """Method 2: wget."""
    result = subprocess.run([
        'wget', '-q', '-O', dest,
        '--header', f'User-Agent: {UA}',
        '--header', f'Referer: {REFERER}',
        '--header', 'Accept: image/webp,image/apng,image/*,*/*;q=0.8',
        '--no-check-certificate',
        '--timeout=20',
        '--tries=2',
        url
    ], capture_output=True, timeout=30)
    if result.returncode != 0:
        if os.path.exists(dest):
            os.remove(dest)
        raise RuntimeError(f"wget failed (exit {result.returncode})")
    sz = os.path.getsize(dest) if os.path.exists(dest) else 0
    if sz < 200:
        if os.path.exists(dest):
            os.remove(dest)
        raise ValueError(f"Too small: {sz} bytes")
    return sz


def try_curl(url, dest):
    """Method 3: curl."""
    result = subprocess.run([
        'curl', '-sS', '-L', '-o', dest,
        '-H', f'User-Agent: {UA}',
        '-H', f'Referer: {REFERER}',
        '-H', 'Accept: image/webp,image/apng,image/*,*/*;q=0.8',
        '--connect-timeout', '20',
        '--max-time', '30',
        '-k',
        url
    ], capture_output=True, timeout=35)
    if result.returncode != 0:
        if os.path.exists(dest):
            os.remove(dest)
        raise RuntimeError(f"curl failed (exit {result.returncode}): {result.stderr.decode()[:80]}")
    sz = os.path.getsize(dest) if os.path.exists(dest) else 0
    if sz < 200:
        if os.path.exists(dest):
            os.remove(dest)
        raise ValueError(f"Too small: {sz} bytes")
    return sz


def download(url, dest):
    """Try all 3 methods in order."""
    methods = []
    if HAS_URLLIB:
        methods.append(('urllib', try_urllib))
    methods.append(('wget', try_wget))
    methods.append(('curl', try_curl))

    last_err = None
    for name, fn in methods:
        try:
            sz = fn(url, dest)
            return sz, name
        except Exception as e:
            last_err = f"{name}: {e}"
            continue

    raise RuntimeError(last_err)


def main():
    with open(PRODUCTS_PATH) as f:
        products = json.load(f)

    # Collect unique URLs with product IDs
    urls = {}
    for p in products:
        img = p.get('image', '')
        if img:
            urls.setdefault(img, []).append(p['id'])

    print(f"╔══════════════════════════════════════════════╗")
    print(f"║  Downloading {len(urls):>3} images for {len(products)} products       ║")
    print(f"║  Saving to: data/images/                     ║")
    print(f"╚══════════════════════════════════════════════╝\n")

    stats = {'downloaded': 0, 'cached': 0, 'failed': 0}
    errors = []

    for i, (url, pids) in enumerate(urls.items(), 1):
        fname = fname_for(url)
        dest = os.path.join(IMAGES_DIR, fname)

        # Skip if already cached
        if os.path.exists(dest) and os.path.getsize(dest) > 200:
            stats['cached'] += 1
            print(f"  [{i:>3}/{len(urls)}] ● {pids[0]:<30s} (cached)")
            continue

        try:
            sz, method = download(url, dest)
            stats['downloaded'] += 1
            print(f"  [{i:>3}/{len(urls)}] ✓ {pids[0]:<30s} {sz//1024:>4d}KB via {method}")
            time.sleep(0.3)
        except Exception as e:
            stats['failed'] += 1
            errors.append((pids, url, str(e)[:120]))
            print(f"  [{i:>3}/{len(urls)}] ✗ {pids[0]:<30s} FAILED")

    # Retry failures once more with longer timeout
    if errors:
        print(f"\n--- Retrying {len(errors)} failures with longer timeout ---\n")
        retry_errors = []
        for pids, url, _ in errors:
            fname = fname_for(url)
            dest = os.path.join(IMAGES_DIR, fname)
            try:
                sz, method = download(url, dest)
                stats['downloaded'] += 1
                stats['failed'] -= 1
                print(f"  ✓ {pids[0]:<30s} {sz//1024:>4d}KB via {method} (retry)")
                time.sleep(0.5)
            except Exception as e:
                retry_errors.append((pids, url, str(e)[:120]))
                print(f"  ✗ {pids[0]:<30s} STILL FAILED: {str(e)[:60]}")
        errors = retry_errors

    # Summary
    total_cached = len([f for f in os.listdir(IMAGES_DIR) if os.path.getsize(os.path.join(IMAGES_DIR, f)) > 200])
    print(f"\n{'='*50}")
    print(f"  Downloaded:  {stats['downloaded']}")
    print(f"  Cached:      {stats['cached']}")
    print(f"  Failed:      {stats['failed']}")
    print(f"  Total files: {total_cached} / {len(urls)}")
    print(f"{'='*50}")

    if errors:
        print(f"\n⚠ Failed images ({len(errors)}):")
        for pids, url, err in errors:
            print(f"  {pids[0]}: {err}")
            print(f"    URL: {url}")
        print(f"\nTip: Try opening these URLs in your browser to check if they exist.")
    else:
        print(f"\n✓ All {len(urls)} images downloaded successfully!")


if __name__ == '__main__':
    main()
