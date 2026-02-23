"""
Download all product images and cache them locally in data/images/.
Run from repo root:
  cd /Users/kevin/coding/OSC/toposc_knowledge_base_v2
  source .venv/bin/activate
  python -u backend/download_images.py
"""

import sqlite3, os, time, urllib.request, urllib.error

DB_PATH  = "data/toposc.db"
IMG_DIR  = "data/images"
BASE_URL = "https://www.toposc.com"

HEADERS = {
    "User-Agent":      "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept":          "image/webp,image/avif,image/*,*/*;q=0.8",
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
    "Referer":         "https://www.toposc.com/",
}

os.makedirs(IMG_DIR, exist_ok=True)


def download_image(url: str) -> str | None:
    """Download image to IMG_DIR; return local filename on success, None on failure."""
    fname = os.path.basename(url.split("?")[0])
    local = os.path.join(IMG_DIR, fname)
    if os.path.exists(local) and os.path.getsize(local) > 0:
        return fname   # already cached

    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        if len(data) < 100:
            return None
        with open(local, "wb") as f:
            f.write(data)
        return fname
    except Exception as e:
        print(f"    ERROR downloading {url}: {e}")
        return None


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    rows = conn.execute(
        "SELECT id, brand, model, image FROM products WHERE image IS NOT NULL AND image != ''"
    ).fetchall()

    total = len(rows)
    print(f"Downloading images for {total} products...\n")

    ok = skip = fail = 0

    # Deduplicate: same image URL used by multiple products → download once
    seen: dict[str, str | None] = {}  # url → local filename (or None on failure)

    for i, row in enumerate(rows, 1):
        pid, brand, model, img_url = row["id"], row["brand"], row["model"], row["image"]
        prefix = f"[{i:3}/{total}] {brand:15s} / {model}"

        if img_url in seen:
            fname = seen[img_url]
            if fname:
                skip += 1
                print(f"  REUSE  {prefix}  → {fname}")
            else:
                fail += 1
                print(f"  SKIP   {prefix}  (previous download failed)")
            continue

        fname = download_image(img_url)
        seen[img_url] = fname

        if fname:
            ok += 1
            size = os.path.getsize(os.path.join(IMG_DIR, fname))
            print(f"  OK     {prefix}  → {fname}  ({size:,} bytes)")
            time.sleep(0.3)   # polite crawl delay
        else:
            fail += 1
            print(f"  FAIL   {prefix}  ← {img_url}")
            time.sleep(0.5)

    conn.close()
    print(f"\nDone. OK={ok}  REUSE={skip}  FAIL={fail}")
    print(f"Images saved to: {os.path.abspath(IMG_DIR)}")


if __name__ == "__main__":
    main()
