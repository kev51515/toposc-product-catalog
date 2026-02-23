"""
Fix stale product URLs and scrape missing rich content.
Run from repo root:
  cd /Users/kevin/coding/OSC/toposc_knowledge_base_v2
  source .venv/bin/activate
  python -u backend/fix_urls_and_scrape.py
"""

import sqlite3, json, re, time, urllib.request

DB_PATH = "data/toposc.db"
BASE = "https://www.toposc.com/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# ── Correct URL mapping: product_id → correct path (no base) ─────────────────
URL_MAP = {
    # Ingersoll Rand — Zero Gravity
    "IR-ZEROGRAV-20":  "product-arm-lifting-solutions-ir-balancers-zero",
    "IR-ZEROGRAV-EA":  "product-arm-lifting-solutions-ir-balancers-ea",
    "IR-ZEROGRAV-B":   "product-arm-lifting-solutions-ir-balancers-b",
    "IR-ZEROGRAV-ZA":  "product-arm-lifting-solutions-ir-balancers-za",
    # Ingersoll Rand — DC / Impact tools
    "IR-W8171":        "product-assembly-solutions-htq-ir-impact-8171-8191",
    "IR-W8191":        "product-assembly-solutions-htq-ir-impact-8171-8191",
    "IR-D1131":        "product-assembly-solutions-htq-ir-impact-d1131",
    "IR-QE2":          "product-assembly-solutions-htq-ir-qe2-series",
    "IR-QE4":          "product-assembly-solutions-htq-ir-qe4-series",
    "IR-QE6":          "product-assembly-solutions-htq-ir-qe6-series",
    "IR-QE8":          "product-assembly-solutions-htq-ir-qe8-series",
    # Ingersoll Rand — Cordless / QX
    "IR-QXXD":         "product-hightorque-coredlesstool-ir-qxxd",
    "IR-QX-LIMITLESS": "product-hightorque-coredlesstool-ir-limitless",
    "IR-QX-TORQUE-MULT":"product-hightorque-coredlesstool-ir-qxm",
    "IR-RTS-CONNECT":  "product-hightorque-coredlesstool-ir-rts",
    "IR-INSIGHTQCX":   "product-hightorque-coredlesstool-ir-insight-mtc",
    # Ingersoll Rand — Rivets
    "IR-BRF30PB-20":   "product-assembly-solutions-rivets-brf30pb-20",
    "IR-PB2500-SMART": "product-assembly-solutions-rivets-pb2500smart",
    "IR-PROSET-XTN20": "product-assembly-solutions-smart-rivet-tools",
    "IR-PROSET-PB3400":"product-assembly-solutions-smart-rivet-tools",
    "IR-PROSET-PB2500-S":"product-assembly-solutions-smart-rivet-tools",
    "IR-PROSET-XT1":   "product-assembly-solutions-smart-rivet-tools",
    "IR-PROSET-XT2":   "product-assembly-solutions-smart-rivet-tools",
    "IR-PROSET-XT3":   "product-assembly-solutions-smart-rivet-tools",
    "IR-PROSET-XT4":   "product-assembly-solutions-smart-rivet-tools",
    # HANTAS
    "HANTAS-PARAMONPROX":        "product-hantas-paramonpro-x",
    "HANTAS-ARM-ASSIST":         "product-torque-reaction-arms-hantas",
    "HANTAS-EZITORQ-BUILDIN":    "product-hantas-eztorqiii-buildintype",
    "HANTAS-EZITORQ-BLUETOOTH":  "product-hantas-eztorqiii-bluetoothtype",
    "HANTAS-EZITORQ-BUILDOUT":   "product-hantas-eztorqiii-buildouttype",
    "HANTAS-MD-CTL":             "product-hantas-md-controller",
    "HANTAS-MD-MINI-CTL":        "product-hantas-mdmini-controller",
    # Crane / BMS
    "CRANE-DATATORK":    "product-crane-torque-data-collectors",
    "CRANE-LINESIDE-CTL":"product-crane-lineside-controllers",
    "CRANE-ADAPTER-KIT": "product-crane-jointkits",
    "CRANE-TORQUE-SENSOR":"product-crane-torque-transducers",
    "CRANE-TORQUE-WRENCH":"product-crane-torque-wrench",
    # BMS/Crane
    "BMS-DIGITAL-WRENCH":"product-torque-measurement-bms",
    # DOGA
    "DOGA-BA-LINEAR":    "product-torque-reaction-arms-doga-ba",
    "DOGA-BA-R":         "product-torque-reaction-arms-doga-ba-r",
    "DOGA-C-SERIES":     "product-torque-reaction-arms-doga-c",
    "DOGA-DPCTOUCH":     "product-torque-reaction-arms-doga-dpctouch",
    "DOGA-DPCTOUCH-ARM": "product-torque-reaction-arms-doga-pc-arm",
    "DOGA-SLIDER-BAR":   "product-torque-reaction-arms-doga-slider-ba-r",
    # 台達/Delta
    "DELTA-ESP-S":         "product-electric-servo-press-esp-s",
    "DELTA-ESP-E-SINGLE":  "product-electric-servo-press-esp-e",
    "DELTA-ESP-E-CYLINDER":"product-electric-servo-press-esp-e",
    "DELTA-ASP-F":         "product-electric-servo-press-asp-f",
    # STANLEY
    "STANLEY-B12LA":         "product-hightorque-coredless-stanley-b12la",
    "STANLEY-B12LB":         "product-hightorque-coredless-stanley-b12lb",
    "STANLEY-B12P":          "product-hightorque-coredless-stanley-b12p",
    "STANLEY-B23LA":         "product-hightorque-coredless-stanley-b23la",
    "STANLEY-B23LB":         "product-hightorque-coredless-stanley-b23-33lb",
    "STANLEY-B33LA":         "product-hightorque-coredless-stanley-b33la",
    "STANLEY-B44L":          "product-hightorque-coredless-stanley-b44l",
    "STANLEY-QBE":           "product-hightorque-coredless-stanley-qbe",
    "STANLEY-EB-STRAIGHT":   "product-assembly-solutions-htq-eb-inline",
    "STANLEY-EB-ANGLE":      "product-assembly-solutions-htq-angle-lever",
    "STANLEY-EB-CROWFOOT":   "product-assembly-solutions-htq-anglecrowfootlever",
    "STANLEY-EB-PISTOL":     "product-assembly-solutions-htq-pistol",
    "STANLEY-SOCKET-SELECTOR":"product-hantas-bit-socket-tray",
    # OSC
    "OSC-ARMASSIST-VA2": "product-torque-reaction-arms-osc",
    # OHTAKE — try common pattern (product page per series)
    "OHTAKE-BS":    "product-134-140-155-product14",
    "OHTAKE-FM":    "product-134-140-155-product15",
    "OHTAKE-LS":    "product-134-140-155-product16",
    "OHTAKE-NJ":    "product-134-140-155-product17",
    "OHTAKE-NSB":   "product-134-140-155-product18",
    "OHTAKE-NSBI":  "product-134-140-155-product19",
    "OHTAKE-OM26":  "product-134-140-155-product20",
    "OHTAKE-SS":    "product-134-140-155-product21",
    "OHTAKE-SSI-M": "product-134-140-155-product22",
    "OHTAKE-HOPPER":"product-134-138-152-product11",
}


# ── HTML helpers (same as scrape_products.py) ─────────────────────────────────

def strip_tags(html):
    text = re.sub(r"<[^>]+>", " ", html)
    for ent, rep in [("&amp;","&"),("&lt;","<"),("&gt;",">"),("&nbsp;"," ")]:
        text = text.replace(ent, rep)
    text = re.sub(r"&#?\w+;", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def get_tab_html(html, n):
    marker = f'id="tab_content_{n}"'
    idx = html.find(marker)
    return html[idx: idx+20000] if idx >= 0 else ""

def extract_intro(tab_html):
    return strip_tags(tab_html)[:2000].strip()

def extract_features(tab_html):
    features = []
    li_items = re.findall(r"<li[^>]*>(.*?)</li>", tab_html, re.DOTALL)
    for li in li_items:
        t = strip_tags(li).strip()
        if len(t) > 5:
            features.append(t)
    if features:
        return features
    bold = re.findall(r"<strong[^>]*>(.*?)</strong>\s*[：:]\s*([^<]{10,200})", tab_html, re.DOTALL)
    for title, desc in bold:
        tc = strip_tags(title).strip()
        dc = strip_tags(desc).strip()
        if tc:
            features.append(f"{tc}：{dc}")
    if features:
        return features
    for line in re.split(r"[●•·\n]", strip_tags(tab_html)):
        line = line.strip()
        if len(line) > 8:
            features.append(line)
    return features[:30]

def extract_spec_table(tab_html):
    specs = {}
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", tab_html, re.DOTALL)
    for row in rows:
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.DOTALL)
        if len(cells) >= 2:
            key = strip_tags(cells[0]).strip()
            val = strip_tags(cells[1]).strip()
            if key and val and key != val and len(key) < 50:
                specs[key] = val
    return specs

def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="replace")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    updated_urls = 0
    ok = skip = fail = 0

    # Step 1 — update stale URLs
    print("=== Step 1: Fixing stale URLs ===")
    for pid, path in URL_MAP.items():
        new_url = BASE + path
        row = conn.execute("SELECT url FROM products WHERE id=?", (pid,)).fetchone()
        if not row:
            print(f"  NOT FOUND  {pid}")
            continue
        if row["url"] == new_url:
            continue
        conn.execute("UPDATE products SET url=? WHERE id=?", (new_url, pid))
        print(f"  URL  {pid}  →  {path}")
        updated_urls += 1
    conn.commit()
    print(f"Updated {updated_urls} URLs\n")

    # Step 2 — scrape all products that still lack rich data
    print("=== Step 2: Scraping missing products ===")
    rows = conn.execute(
        "SELECT id, brand, model, url FROM products "
        "WHERE url IS NOT NULL AND url != '' "
        "AND (description_zh_rich IS NULL OR length(description_zh_rich) < 50)"
    ).fetchall()

    # Deduplicate by URL so we don't fetch the same page twice
    seen_urls = {}   # url → (intro, features, specs)
    total = len(rows)
    print(f"Scraping {total} products...\n")

    for i, row in enumerate(rows, 1):
        pid, brand, model, url = row["id"], row["brand"], row["model"], row["url"]
        prefix = f"[{i:3}/{total}] {brand} / {model}"

        if url in seen_urls:
            intro, features, specs = seen_urls[url]
            print(f"  REUSE {prefix}")
        else:
            try:
                html = fetch(url)
            except Exception as e:
                print(f"  FAIL  {prefix}  — {e}")
                fail += 1
                time.sleep(0.5)
                continue

            tab0 = get_tab_html(html, 0)
            tab1 = get_tab_html(html, 1)
            tab2 = get_tab_html(html, 2)
            intro    = extract_intro(tab0)    if tab0 else ""
            features = extract_features(tab1) if tab1 else []
            specs    = extract_spec_table(tab2) if tab2 else {}
            seen_urls[url] = (intro, features, specs)

            n_feat = len(features)
            n_spec = len(specs)
            preview = intro[:60].replace("\n", " ")
            print(f'  OK    {prefix}  [{n_feat} feat, {n_spec} spec]  "{preview}..."')
            ok += 1
            time.sleep(0.8)

        conn.execute(
            "UPDATE products SET description_zh_rich=?, features_zh=?, specs_table_zh=? WHERE id=?",
            (intro, json.dumps(features, ensure_ascii=False),
             json.dumps(specs, ensure_ascii=False), pid)
        )
        conn.commit()

    conn.close()
    print(f"\nDone. OK={ok}  REUSE={total-ok-fail}  FAIL={fail}")


if __name__ == "__main__":
    main()
