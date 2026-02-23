"""
Flask API for Topo S.C. Product Knowledge Base
Uses SQLite with FTS5 for full-text search + bilingual Chinese-English support.
Serves product images locally (with proxy fallback to toposc.com).
"""
import sqlite3
import json
import os
import hashlib
import urllib.request
import urllib.error
from collections import defaultdict
from flask import Flask, request, jsonify, send_from_directory, Response

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend', 'dist')
IMAGES_DIR = os.path.join(BASE_DIR, '..', 'data', 'images')
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')

DB_PATH = os.path.join(BASE_DIR, '..', 'data', 'toposc.db')

os.makedirs(IMAGES_DIR, exist_ok=True)

ZH_EN_MAP = {
    '螺絲': 'screw', '扭力': 'torque', '扭矩': 'torque', '電動': 'electric',
    '無線': 'cordless wireless', '充電': 'cordless rechargeable', '氣動': 'pneumatic',
    '伺服': 'servo', '精密': 'precision', '手臂': 'arm', '吊車': 'hoist crane',
    '平衡': 'balance', '叉車': 'forklift', '搬運': 'transport handling',
    '自動': 'automatic automated', '智能': 'smart intelligent', '工具': 'tool',
    '控制器': 'controller', '起子': 'screwdriver driver', '扳手': 'wrench',
    '測量': 'measurement', '校驗': 'calibration', '拉釘': 'rivet',
    '鉚釘': 'rivet', '壓床': 'press', '供料': 'feeder feeding',
    '碳纖維': 'carbon fiber', '伸縮': 'telescopic', '懸吊': 'suspension',
    '反作用': 'reaction', '衝擊': 'impact', '無重力': 'zero gravity',
    '汽車': 'automotive', '電子': 'electronics', '航太': 'aerospace',
    '倉儲': 'warehouse', '物流': 'logistics', '製造': 'manufacturing',
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def expand_query(query):
    terms = []
    for word in query.split():
        terms.append(word)
    for zh_key, en_val in ZH_EN_MAP.items():
        if zh_key in query:
            terms.extend(en_val.split())
    unique = list(dict.fromkeys(terms))
    return ' OR '.join(unique)


def row_to_product(row):
    d = dict(row)
    d['specs'] = json.loads(d.pop('specs_json', '{}'))
    d['specs_zh'] = json.loads(d.pop('specs_zh_json', '{}'))
    # Parse scraped rich content fields
    d['features_zh'] = json.loads(d.get('features_zh') or '[]')
    d['specs_table_zh'] = json.loads(d.get('specs_table_zh') or '{}')
    return d


def enrich_products(conn, products):
    if not products:
        return products
    ids = [p['id'] for p in products]
    placeholders = ','.join('?' * len(ids))

    c = conn.execute(f'SELECT product_id, tag, tag_zh FROM product_tags WHERE product_id IN ({placeholders})', ids)
    tags_map = defaultdict(list)
    tags_zh_map = defaultdict(list)
    for r in c.fetchall():
        tags_map[r['product_id']].append(r['tag'])
        tags_zh_map[r['product_id']].append(r['tag_zh'] or r['tag'])

    c = conn.execute(f'SELECT product_id, industry, industry_zh FROM product_industries WHERE product_id IN ({placeholders})', ids)
    ind_map = defaultdict(list)
    ind_zh_map = defaultdict(list)
    for r in c.fetchall():
        ind_map[r['product_id']].append(r['industry'])
        ind_zh_map[r['product_id']].append(r['industry_zh'] or r['industry'])

    for p in products:
        p['tags'] = tags_map.get(p['id'], [])
        p['tags_zh'] = tags_zh_map.get(p['id'], [])
        p['industry_tags'] = ind_map.get(p['id'], [])
        p['industry_tags_zh'] = ind_zh_map.get(p['id'], [])
    return products


def enrich_product(conn, product):
    return enrich_products(conn, [product])[0]


@app.route('/api/search')
def search():
    query = request.args.get('q', '').strip()
    limit = int(request.args.get('limit', 20))
    industry = request.args.get('industry', None)

    if not query:
        return jsonify({'results': [], 'query': '', 'count': 0})

    conn = get_db()
    fts_query = expand_query(query)

    try:
        sql = '''
            SELECT p.*, rank
            FROM products_fts fts
            JOIN products p ON p.id = fts.product_id
            WHERE products_fts MATCH ?
            ORDER BY rank
            LIMIT ?
        '''
        c = conn.execute(sql, (fts_query, limit * 3))
        rows = c.fetchall()
    except Exception:
        like_q = f'%{query}%'
        sql = '''SELECT * FROM products WHERE
            brand LIKE ? OR model LIKE ? OR name_zh LIKE ? OR
            description LIKE ? OR description_zh LIKE ? OR category LIKE ? OR category_en LIKE ?
            LIMIT ?'''
        c = conn.execute(sql, (like_q, like_q, like_q, like_q, like_q, like_q, like_q, limit))
        rows = c.fetchall()

    products = [row_to_product(r) for r in rows]
    products = enrich_products(conn, products)

    if industry:
        products = [p for p in products if industry.lower() in [t.lower() for t in p.get('industry_tags', [])]]

    query_lower = query.lower()
    scored = []
    for p in products:
        boost = 0
        if p.get('brand', '').lower() in query_lower:
            boost += 2
        model_lower = p.get('model', '').lower()
        if model_lower and model_lower in query_lower:
            boost += 5
        scored.append((p, boost))

    scored.sort(key=lambda x: x[1], reverse=True)
    results = [p for p, _ in scored[:limit]]
    conn.close()
    return jsonify({'results': results, 'query': query, 'count': len(results)})


@app.route('/api/brands')
def brands():
    """Return distinct brands. If ?category=X is given, only brands that carry that category."""
    category = request.args.get('category', '').strip() or None
    conn = get_db()
    if category:
        c = conn.execute(
            'SELECT DISTINCT brand FROM products '
            'WHERE LOWER(category) = LOWER(?) OR LOWER(category_en) = LOWER(?) '
            'ORDER BY brand',
            (category, category)
        )
    else:
        c = conn.execute('SELECT DISTINCT brand FROM products ORDER BY brand')
    result = [r['brand'] for r in c.fetchall()]
    conn.close()
    return jsonify({'brands': result})


@app.route('/api/categories')
def categories():
    """Return distinct categories. If ?brand=X is given, only categories that brand carries."""
    brand = request.args.get('brand', '').strip() or None
    conn = get_db()
    if brand:
        c = conn.execute(
            'SELECT DISTINCT category, category_en FROM products '
            'WHERE LOWER(brand) = LOWER(?) '
            'ORDER BY category_en',
            (brand,)
        )
    else:
        c = conn.execute('SELECT DISTINCT category, category_en FROM products ORDER BY category_en')
    result = [{'zh': r['category'], 'en': r['category_en']} for r in c.fetchall()]
    conn.close()
    return jsonify({'categories': result})


@app.route('/api/industries')
def industries():
    conn = get_db()
    c = conn.execute('SELECT DISTINCT industry, industry_zh FROM product_industries ORDER BY industry')
    result = [{'en': r['industry'], 'zh': r['industry_zh']} for r in c.fetchall()]
    conn.close()
    return jsonify({'industries': result})


@app.route('/api/products')
def api_products():
    """Return products, supporting any combination of brand, category, and industry filters."""
    brand = request.args.get('brand', '').strip() or None
    category = request.args.get('category', '').strip() or None
    industry = request.args.get('industry', '').strip() or None
    conn = get_db()

    if industry:
        # Industry requires a JOIN; layer brand/category as additional WHERE conditions
        conditions = ['LOWER(pi.industry) = LOWER(?)']
        params = [industry]
        if brand:
            conditions.append('LOWER(p.brand) = LOWER(?)')
            params.append(brand)
        if category:
            conditions.append('(LOWER(p.category) = LOWER(?) OR LOWER(p.category_en) = LOWER(?))')
            params.extend([category, category])
        sql = (
            'SELECT DISTINCT p.* FROM products p '
            'JOIN product_industries pi ON p.id = pi.product_id '
            'WHERE ' + ' AND '.join(conditions)
        )
        c = conn.execute(sql, params)
    else:
        # No industry — build WHERE clause from brand/category only
        conditions = []
        params = []
        if brand:
            conditions.append('LOWER(brand) = LOWER(?)')
            params.append(brand)
        if category:
            conditions.append('(LOWER(category) = LOWER(?) OR LOWER(category_en) = LOWER(?))')
            params.extend([category, category])
        if conditions:
            sql = 'SELECT * FROM products WHERE ' + ' AND '.join(conditions)
            c = conn.execute(sql, params)
        else:
            c = conn.execute('SELECT * FROM products')

    result = [row_to_product(r) for r in c.fetchall()]
    result = enrich_products(conn, result)
    conn.close()
    return jsonify({'products': result, 'count': len(result)})


@app.route('/api/product')
def product():
    pid = request.args.get('id', '')
    conn = get_db()
    c = conn.execute('SELECT * FROM products WHERE id = ?', (pid,))
    row = c.fetchone()
    if row:
        p = row_to_product(row)
        p = enrich_product(conn, p)
        conn.close()
        return jsonify({'product': p})
    conn.close()
    return jsonify({'error': 'Product not found'}), 404


@app.route('/api/compare')
def compare():
    ids_str = request.args.get('ids', '')
    ids = [i.strip() for i in ids_str.split(',') if i.strip()]
    conn = get_db()
    placeholders = ','.join('?' * len(ids))
    c = conn.execute(f'SELECT * FROM products WHERE id IN ({placeholders})', ids)
    result = [row_to_product(r) for r in c.fetchall()]
    result = enrich_products(conn, result)
    conn.close()
    return jsonify({'products': result, 'count': len(result)})


@app.route('/api/bundle')
def bundle():
    industry = request.args.get('industry', '')
    conn = get_db()
    c = conn.execute('''SELECT p.* FROM products p
        JOIN product_industries pi ON p.id = pi.product_id
        WHERE LOWER(pi.industry) = LOWER(?)''', (industry,))
    prods = [row_to_product(r) for r in c.fetchall()]
    prods = enrich_products(conn, prods)

    bundle_map = {}
    for p in prods:
        cat = p.get('category_en', p.get('category', ''))
        if cat not in bundle_map:
            bundle_map[cat] = p
    result = list(bundle_map.values())
    conn.close()
    return jsonify({'bundle': result, 'industry': industry, 'count': len(result)})


@app.route('/api/stats')
def stats():
    conn = get_db()
    total = conn.execute('SELECT COUNT(*) FROM products').fetchone()[0]
    brands_list = [r['brand'] for r in conn.execute('SELECT DISTINCT brand FROM products ORDER BY brand').fetchall()]
    cats = [{'zh': r['category'], 'en': r['category_en']} for r in conn.execute('SELECT DISTINCT category, category_en FROM products').fetchall()]
    inds = [{'en': r['industry'], 'zh': r['industry_zh']} for r in conn.execute('SELECT DISTINCT industry, industry_zh FROM product_industries ORDER BY industry').fetchall()]
    conn.close()
    return jsonify({
        'total_products': total,
        'brands': brands_list,
        'categories': cats,
        'industries': inds
    })


@app.route('/api/img')
def proxy_image():
    """Serve product images: first try local cache, then fetch from toposc.com."""
    url = request.args.get('url', '')
    if not url or 'toposc.com' not in url:
        return Response('Bad request', status=400)

    # Generate a local filename from the URL
    ext = os.path.splitext(url.split('?')[0])[1] or '.webp'
    fname = hashlib.md5(url.encode()).hexdigest() + ext
    local_path = os.path.join(IMAGES_DIR, fname)

    # Try local cache first
    if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        mime = 'image/webp' if ext == '.webp' else 'image/png' if ext == '.png' else 'image/jpeg'
        return send_from_directory(IMAGES_DIR, fname, mimetype=mime)

    # Fetch from toposc.com with proper headers
    try:
        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        req.add_header('Referer', 'https://www.toposc.com/')
        req.add_header('Accept', 'image/webp,image/apng,image/*,*/*;q=0.8')
        resp = urllib.request.urlopen(req, timeout=15)
        data = resp.read()
        content_type = resp.headers.get('Content-Type', 'image/webp')

        # Cache locally
        with open(local_path, 'wb') as f:
            f.write(data)

        return Response(data, mimetype=content_type)
    except Exception as e:
        return Response(f'Image not found: {e}', status=404)


@app.route('/api/download-images')
def download_all_images():
    """Trigger background download of all product images to local cache."""
    conn = get_db()
    c = conn.execute('SELECT id, image FROM products WHERE image IS NOT NULL AND image != ""')
    results = {'downloaded': 0, 'cached': 0, 'failed': 0, 'errors': []}

    for row in c.fetchall():
        url = row['image']
        if not url:
            continue
        ext = os.path.splitext(url.split('?')[0])[1] or '.webp'
        fname = hashlib.md5(url.encode()).hexdigest() + ext
        local_path = os.path.join(IMAGES_DIR, fname)

        if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
            results['cached'] += 1
            continue

        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
            req.add_header('Referer', 'https://www.toposc.com/')
            req.add_header('Accept', 'image/webp,image/apng,image/*,*/*;q=0.8')
            resp = urllib.request.urlopen(req, timeout=15)
            data = resp.read()
            with open(local_path, 'wb') as f:
                f.write(data)
            results['downloaded'] += 1
        except Exception as e:
            results['failed'] += 1
            results['errors'].append({'id': row['id'], 'url': url, 'error': str(e)[:100]})

    conn.close()
    return jsonify(results)


@app.route('/')
def serve_frontend():
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.errorhandler(404)
def not_found(e):
    if not request.path.startswith('/api/'):
        return send_from_directory(FRONTEND_DIR, 'index.html')
    return jsonify({'error': 'Not found'}), 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8765, debug=True)
