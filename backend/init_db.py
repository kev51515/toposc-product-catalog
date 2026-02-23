"""
Initialize SQLite database from products.json
Creates tables for products, specs, tags, and industry_tags with FTS5 full-text search.
Stores both English and Chinese translated fields.
"""
import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'toposc.db')
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Main products table - now with zh fields
    c.execute('''CREATE TABLE products (
        id TEXT PRIMARY KEY,
        brand TEXT NOT NULL,
        category TEXT,
        category_en TEXT,
        subcategory TEXT,
        subcategory_en TEXT,
        model TEXT,
        name_zh TEXT,
        description TEXT,
        description_zh TEXT,
        specs_json TEXT,
        specs_zh_json TEXT,
        url TEXT,
        image TEXT
    )''')

    # Tags table (English + Chinese)
    c.execute('''CREATE TABLE product_tags (
        product_id TEXT NOT NULL,
        tag TEXT NOT NULL,
        tag_zh TEXT,
        FOREIGN KEY (product_id) REFERENCES products(id)
    )''')
    c.execute('CREATE INDEX idx_tags_product ON product_tags(product_id)')

    # Industry tags table (English + Chinese)
    c.execute('''CREATE TABLE product_industries (
        product_id TEXT NOT NULL,
        industry TEXT NOT NULL,
        industry_zh TEXT,
        FOREIGN KEY (product_id) REFERENCES products(id)
    )''')
    c.execute('CREATE INDEX idx_ind_product ON product_industries(product_id)')

    # FTS5 for full-text search (includes both languages)
    c.execute('''CREATE VIRTUAL TABLE products_fts USING fts5(
        product_id,
        brand,
        category_en,
        category_zh,
        model,
        name_zh,
        description,
        description_zh,
        tags_text,
        tags_zh_text,
        industry_text,
        industry_zh_text,
        specs_text
    )''')

    with open(DATA_PATH, 'r') as f:
        products = json.load(f)

    for p in products:
        tags = p.get('tags', [])
        tags_zh = p.get('tags_zh', tags)
        industries = p.get('industry_tags', [])
        industries_zh = p.get('industry_tags_zh', industries)

        c.execute('''INSERT INTO products VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            p['id'], p['brand'],
            p.get('category', ''), p.get('category_en', ''),
            p.get('subcategory', ''), p.get('subcategory_en', ''),
            p.get('model', ''), p.get('name_zh', ''),
            p.get('description', ''), p.get('description_zh', ''),
            json.dumps(p.get('specs', {}), ensure_ascii=False),
            json.dumps(p.get('specs_zh', {}), ensure_ascii=False),
            p.get('url', ''), p.get('image', '')
        ))

        for i, tag in enumerate(tags):
            zh = tags_zh[i] if i < len(tags_zh) else tag
            c.execute('INSERT INTO product_tags VALUES (?,?,?)', (p['id'], tag, zh))

        for i, ind in enumerate(industries):
            zh = industries_zh[i] if i < len(industries_zh) else ind
            c.execute('INSERT INTO product_industries VALUES (?,?,?)', (p['id'], ind, zh))

        # FTS entry with both languages
        c.execute('''INSERT INTO products_fts VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            p['id'], p['brand'],
            p.get('category_en', ''), p.get('category', ''),
            p.get('model', ''), p.get('name_zh', ''),
            p.get('description', ''), p.get('description_zh', ''),
            ' '.join(tags), ' '.join(tags_zh),
            ' '.join(industries), ' '.join(industries_zh),
            ' '.join(f"{k} {v}" if not isinstance(v, list) else f"{k} {' '.join(str(x) for x in v)}" for k, v in p.get('specs', {}).items())
        ))

    conn.commit()
    print(f"Database created: {len(products)} products")

    c.execute("SELECT COUNT(*) FROM products_fts WHERE products_fts MATCH '扭力'")
    print(f"FTS '扭力': {c.fetchone()[0]}")
    c.execute("SELECT COUNT(*) FROM products_fts WHERE products_fts MATCH 'torque'")
    print(f"FTS 'torque': {c.fetchone()[0]}")

    conn.close()

if __name__ == '__main__':
    init_db()
