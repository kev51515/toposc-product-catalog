"""
Scraper: pull rich content from each toposc.com product page and write to DB.

Extracts per product:
  - description_zh_rich  (tab_content_0 – full intro paragraph)
  - features_zh          (tab_content_1 – feature bullet points, stored as JSON list)
  - specs_table_zh       (tab_content_2 – detailed spec table, stored as JSON dict)

Run from the repo root:
  cd /Users/kevin/coding/OSC/toposc_knowledge_base_v2
  source .venv/bin/activate
  python backend/scrape_products.py
"""

import sqlite3
import json
import re
import time
import sys
import urllib.request
import urllib.error

DB_PATH = "data/toposc.db"
BASE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


# ── Minimal HTML helpers ─────────────────────────────────────────────────────

def strip_tags(html: str) -> str:
    """Remove all HTML tags and normalise whitespace."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&#?\w+;", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def get_tab_html(html: str, tab_index: int) -> str:
    """Return the raw HTML of tab_content_N, or '' if not found."""
    marker = f'id="tab_content_{tab_index}"'
    idx = html.find(marker)
    if idx < 0:
        return ""
    # Walk forward to find the opening div's end, then collect until matching close
    # Simple approach: grab a generous chunk (tabs are usually <10 KB each)
    chunk = html[idx: idx + 20000]
    return chunk


def extract_intro(tab_html: str) -> str:
    """Extract the intro paragraph from tab_content_0."""
    text = strip_tags(tab_html)
    # Trim to ~2000 chars of meaningful content
    return text[:2000].strip()


def extract_features(tab_html: str) -> list:
    """
    Extract feature bullet points from tab_content_1.
    The site uses <li> elements or strong/colon patterns like:
      <strong>對場地空間要求低</strong>：寬度僅有854mm...
    """
    features = []

    # Pattern 1: <li> items
    li_items = re.findall(r"<li[^>]*>(.*?)</li>", tab_html, re.DOTALL)
    for li in li_items:
        text = strip_tags(li).strip()
        if len(text) > 5:
            features.append(text)

    if features:
        return features

    # Pattern 2: strong + colon lines
    bold_items = re.findall(r"<strong[^>]*>(.*?)</strong>\s*[：:]\s*([^<]{10,200})", tab_html, re.DOTALL)
    for title, desc in bold_items:
        title_clean = strip_tags(title).strip()
        desc_clean = strip_tags(desc).strip()
        if title_clean:
            features.append(f"{title_clean}：{desc_clean}")

    if features:
        return features

    # Fallback: plain text split by newlines / bullets
    text = strip_tags(tab_html)
    for line in re.split(r"[●•·\n]", text):
        line = line.strip()
        if len(line) > 8:
            features.append(line)

    return features[:30]  # cap at 30 items


def extract_spec_table(tab_html: str) -> dict:
    """
    Extract spec table from tab_content_2.
    Looks for <tr> rows with two <td> cells: key | value.
    """
    specs = {}

    # Find all table rows
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", tab_html, re.DOTALL)
    for row in rows:
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.DOTALL)
        if len(cells) >= 2:
            key = strip_tags(cells[0]).strip()
            val = strip_tags(cells[1]).strip()
            if key and val and key != val and len(key) < 50:
                specs[key] = val

    return specs


# ── DB helpers ───────────────────────────────────────────────────────────────

def ensure_columns(conn):
    """Add new columns to products table if they don't exist."""
    existing = {row[1] for row in conn.execute("PRAGMA table_info(products)").fetchall()}
    to_add = {
        "description_zh_rich": "TEXT DEFAULT ''",
        "features_zh":         "TEXT DEFAULT '[]'",
        "specs_table_zh":      "TEXT DEFAULT '{}'",
    }
    for col, typedef in to_add.items():
        if col not in existing:
            conn.execute(f"ALTER TABLE products ADD COLUMN {col} {typedef}")
            print(f"  Added column: {col}")
    conn.commit()


# ── Fetcher ──────────────────────────────────────────────────────────────────

def fetch_url(url: str) -> str:
    req = urllib.request.Request(url, headers=BASE_HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    print("Ensuring DB columns exist...")
    ensure_columns(conn)

    rows = conn.execute(
        "SELECT id, brand, model, url FROM products WHERE url IS NOT NULL AND url != ''"
    ).fetchall()

    total = len(rows)
    print(f"Scraping {total} products...\n")

    ok = skip = fail = 0

    for i, row in enumerate(rows, 1):
        pid, brand, model, url = row["id"], row["brand"], row["model"], row["url"]
        prefix = f"[{i:3}/{total}] {brand} / {model}"

        # Check if already scraped (description_zh_rich is non-empty)
        existing = conn.execute(
            "SELECT description_zh_rich FROM products WHERE id = ?", (pid,)
        ).fetchone()
        if existing and existing[0] and len(existing[0]) > 50:
            print(f"  SKIP  {prefix}")
            skip += 1
            continue

        try:
            html = fetch_url(url)
        except Exception as e:
            print(f"  FAIL  {prefix}  — {e}")
            fail += 1
            time.sleep(1)
            continue

        # ── Extract ──
        tab0_html = get_tab_html(html, 0)
        tab1_html = get_tab_html(html, 1)
        tab2_html = get_tab_html(html, 2)

        intro    = extract_intro(tab0_html) if tab0_html else ""
        features = extract_features(tab1_html) if tab1_html else []
        specs    = extract_spec_table(tab2_html) if tab2_html else {}

        conn.execute(
            """UPDATE products
               SET description_zh_rich = ?,
                   features_zh         = ?,
                   specs_table_zh      = ?
               WHERE id = ?""",
            (intro, json.dumps(features, ensure_ascii=False),
             json.dumps(specs, ensure_ascii=False), pid),
        )
        conn.commit()

        n_feat = len(features)
        n_spec = len(specs)
        intro_preview = intro[:60].replace("\n", " ")
        print(f'  OK    {prefix}  [{n_feat} features, {n_spec} spec rows]  "{intro_preview}..."')
        ok += 1

        # Polite delay — ~1 req/sec
        time.sleep(1.0)

    conn.close()
    print(f"\nDone. OK={ok}  SKIP={skip}  FAIL={fail}")


if __name__ == "__main__":
    main()
