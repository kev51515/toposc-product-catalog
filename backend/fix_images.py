"""
Fix stale image URLs for the 52 products whose images are 404,
update the DB with correct URLs, and download all missing files.

Run from repo root:
  cd ~/coding/OSC/toposc_knowledge_base_v2
  source .venv/bin/activate
  python -u backend/fix_images.py
"""

import sqlite3, os, time, urllib.request

DB_PATH = "data/toposc.db"
IMG_DIR = "data/images"
BASE    = "https://www.toposc.com/storage/architecture/"

# Correct image paths (relative to BASE) for every product with a stale URL
IMAGE_MAP = {
    # ── 3arm ──────────────────────────────────────────────────────────────────
    "3ARM-M3":                  "product~126/product~133/product~145/M3/3arm-m3-2.webp",

    # ── Ingersoll Rand ────────────────────────────────────────────────────────
    "IR-INSIGHTQCX":            "product~126/product~134/product~136/product~192/INSIGHTqcx-TM/insightqxpcmla.webp",
    "IR-BRF30PB-20":            "product~126/product~134/product~139/BRF30PB-20/BRF30PB-20-front.webp",
    "IR-PB2500-SMART":          "product~126/product~134/product~139/PB2500Smart/PB2500smart-main.webp",
    "IR-PROSET-PB2500-S":       "product~126/product~134/product~139/product~148/PB2500.webp",
    "IR-PROSET-PB3400":         "product~126/product~134/product~139/product~150/PB3400.webp",
    "IR-PROSET-XTN20":          "product~126/product~134/product~139/product~151/XTN20-image.webp",
    "IR-PROSET-XT1":            "product~126/product~134/product~139/product~147/1/1558580150.webp",
    "IR-PROSET-XT2":            "product~126/product~134/product~139/product~147/2/1558580223.webp",
    "IR-PROSET-XT3":            "product~126/product~134/product~139/product~147/3/1558580247.webp",
    "IR-PROSET-XT4":            "product~126/product~134/product~139/product~147/4/1558580271.webp",

    # ── STANLEY ───────────────────────────────────────────────────────────────
    "STANLEY-QBE":              "product~126/product~134/product~136/product~159/featured-product-qbe-controllers.webp",
    "STANLEY-EB-ANGLE":         "product~126/product~134/product~136/product~191/2.webp",
    "STANLEY-EB-CROWFOOT":      "product~126/product~134/product~136/product~191/2.webp",
    "STANLEY-EB-PISTOL":        "product~126/product~134/product~136/product~191/EB12PB.webp",
    "STANLEY-EB-STRAIGHT":      "product~126/product~134/product~136/product~191/EB-inline-1.webp",
    "STANLEY-SOCKET-SELECTOR":  "product~126/product~134/product~136/product~159/Alphatool-box.webp",

    # ── HANTAS ────────────────────────────────────────────────────────────────
    "HANTAS-BM-WIRELESS":       "product~126/product~134/product~137/product~168/BM-BMT/BM.webp",
    "HANTAS-BMT":               "product~126/product~134/product~137/product~168/BM-BMT/BM.webp",
    "HANTAS-BMT40":             "product~126/product~134/product~137/product~168/BMT40/BMT40-v2.webp",
    "HANTAS-PARAMONPROX":       "product~126/product~134/product~137/product~168/Paramon/ParaMonPRO-X.webp",
    "HANTAS-ARM-ASSIST":        "product~126/product~134/product~140/product~156/BA-12.webp",
    "HANTAS-EZITORQ-BUILDIN":   "product~126/product~134/product~141/product~180/1.webp",
    "HANTAS-EZITORQ-BLUETOOTH": "product~126/product~134/product~141/product~180/1.webp",
    "HANTAS-EZITORQ-BUILDOUT":  "product~126/product~134/product~141/product~180/product~198/4.webp",

    # ── Crane / BMS ───────────────────────────────────────────────────────────
    "BMS-DIGITAL-WRENCH":       "product~126/product~134/product~141/product~179/BMS.webp",
    "CRANE-TORQUE-WRENCH":      "product~126/product~134/product~141/product~178/product~186/IQWrench3-and-wrench-adapters-334.webp",
    "CRANE-TORQUE-SENSOR":      "product~126/product~134/product~141/product~178/product~187/CheckStar-Multi-Rotary-Torque-Transducer-all334.webp",
    "CRANE-ADAPTER-KIT":        "product~126/product~134/product~141/product~178/product~188/Joint-Kits/Joint-Kits.webp",
    "CRANE-LINESIDE-CTL":       "product~126/product~134/product~141/product~178/product~189/TCI-Multi-cutout-334.webp",
    "CRANE-DATATORK":           "product~126/product~134/product~141/product~178/product~190/TorqueStar-Pro-home-screen-all334.webp",

    # ── 台達 / Delta ──────────────────────────────────────────────────────────
    "DELTA-ESP-S":              "product~126/product~134/product~138/product~152/1684397662.webp",
    "DELTA-ESP-E-SINGLE":       "product~126/product~134/product~138/product~153/ESP_E_image.webp",
    "DELTA-ESP-E-CYLINDER":     "product~126/product~134/product~138/product~153/ESP_E_image.webp",
    "DELTA-ASP-F":              "product~126/product~134/product~138/product~154/delta-electric-servo-press-asp-f.webp",

    # ── DOGA ──────────────────────────────────────────────────────────────────
    "DOGA-BA-R":                "product~126/product~134/product~140/product~156/DOGA/BA-R-1.webp",
    "DOGA-C-SERIES":            "product~126/product~134/product~140/product~156/DOGA/BA-25-100C.webp",
    "DOGA-DMF":                 "product~126/product~134/product~140/product~156/DOGA/DMF-Vertical.webp",
    "DOGA-SLIDER":              "product~126/product~134/product~140/product~156/DOGA/SLIDER-1.webp",
    "DOGA-SLIDER-BAR":          "product~126/product~134/product~140/product~156/DOGA/Slider-BA-R.webp",

    # ── OSC ───────────────────────────────────────────────────────────────────
    "OSC-ARMASSIST-VA2":        "product~126/product~134/product~140/product~156/OSC-VA2-1.webp",

    # ── OHTAKE ────────────────────────────────────────────────────────────────
    "OHTAKE-NJ":    "product~126/product~134/product~140/product~155/NJNJR/NJ_NJR.webp",
    "OHTAKE-NSB":   "product~126/product~134/product~140/product~155/NSB_NSR/NSB_NSR.webp",
    "OHTAKE-NSBI":  "product~126/product~134/product~140/product~155/NSBI_NSRI/NSBI_NSRI.webp",
    "OHTAKE-OM26":  "product~126/product~134/product~140/product~155/om-26m_om-26r/OM26M_26R.webp",
    "OHTAKE-SS":    "product~126/product~134/product~140/product~155/ss/SS_12_23.webp",
    "OHTAKE-BS":    "product~126/product~134/product~140/product~155/bs/BS.webp",
    "OHTAKE-SSI-M": "product~126/product~134/product~140/product~155/ssi/SSI_back.webp",
    "OHTAKE-FM":    "product~126/product~134/product~140/product~155/fm/img_34_FME36-300x300.webp",
    "OHTAKE-LS":    "product~126/product~134/product~140/product~155/ls_lv_lf/LS.webp",

    # ── CASUN ─────────────────────────────────────────────────────────────────
    "CASUN-CCS-21": "product~126/product~135/product~142/casun-ccs-21-1.webp",
    "CASUN-CRMS":   "product~126/product~135/product~142/casun-crms-1.webp",
}

HEADERS = {
    "User-Agent":      "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept":          "image/webp,image/avif,image/*,*/*;q=0.8",
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
    "Referer":         "https://www.toposc.com/",
}

os.makedirs(IMG_DIR, exist_ok=True)


def download(url: str) -> tuple[str | None, int]:
    """Download to IMG_DIR. Returns (filename, bytes) or (None, 0)."""
    fname = os.path.basename(url.split("?")[0])
    local = os.path.join(IMG_DIR, fname)
    if os.path.exists(local) and os.path.getsize(local) > 100:
        return fname, os.path.getsize(local)
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        if len(data) < 100:
            return None, 0
        with open(local, "wb") as f:
            f.write(data)
        return fname, len(data)
    except Exception as e:
        print(f"    ↳ error: {e}")
        return None, 0


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    # Find all products with missing image files
    rows = conn.execute("SELECT id, brand, model, image FROM products").fetchall()
    missing = {
        r["id"]: dict(r)
        for r in rows
        if r["image"] and not (
            os.path.exists(p := os.path.join(IMG_DIR, os.path.basename(r["image"])))
            and os.path.getsize(p) > 100
        )
    }

    print(f"Products with missing images: {len(missing)}")
    print(f"IMAGE_MAP covers: {len([k for k in IMAGE_MAP if k in missing])} of them\n")

    ok = skip = fail = not_mapped = 0
    seen: dict[str, str | None] = {}   # img_url → local fname

    for pid, p in sorted(missing.items()):
        brand, model = p["brand"], p["model"]
        prefix = f"  {pid:35s}  ({brand})"

        if pid not in IMAGE_MAP:
            not_mapped += 1
            print(f"  NOMAP  {prefix}")
            continue

        img_url = BASE + IMAGE_MAP[pid]

        if img_url in seen:
            fname = seen[img_url]
            if fname:
                conn.execute("UPDATE products SET image=? WHERE id=?", (img_url, pid))
                skip += 1
                print(f"  REUSE  {prefix}  → {fname}")
            else:
                fail += 1
                print(f"  SKIP   {prefix}  (shared URL failed)")
            continue

        fname, nbytes = download(img_url)
        seen[img_url] = fname

        if fname:
            conn.execute("UPDATE products SET image=? WHERE id=?", (img_url, pid))
            ok += 1
            print(f"  OK     {prefix}  → {fname}  ({nbytes:,} B)")
        else:
            fail += 1
            print(f"  FAIL   {prefix}  ← {img_url}")

        time.sleep(0.25)

    conn.commit()
    conn.close()

    # ── Final tally ───────────────────────────────────────────────────────────
    conn2 = sqlite3.connect(DB_PATH)
    all_rows = conn2.execute("SELECT image FROM products").fetchall()
    cached = sum(
        1 for r in all_rows
        if r[0] and os.path.exists(os.path.join(IMG_DIR, os.path.basename(r[0])))
        and os.path.getsize(os.path.join(IMG_DIR, os.path.basename(r[0]))) > 100
    )
    conn2.close()

    total = len(all_rows)
    print(f"\n{'─'*55}")
    print(f"Done.  OK={ok}  REUSE={skip}  FAIL={fail}  NOMAP={not_mapped}")
    print(f"Images cached: {cached}/{total}  ({100*cached//total}%)")
    if fail or not_mapped:
        print(f"\n⚠  {fail + not_mapped} products still missing images.")


if __name__ == "__main__":
    main()
