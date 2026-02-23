"""
Flask API for Topo S.C. Product Knowledge Base.

Routes are the only concern here; DB, search, and image logic live in
their own modules (db.py, search.py, image.py).
"""
import sqlite3
import os

from flask import Flask, g, request, jsonify, send_from_directory, Response

from db     import row_to_product, enrich_products, enrich_product
from search import expand_query
from image  import cache_fname, cache_path, mime_for, fetch_and_cache

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend', 'dist')
IMAGES_DIR   = os.path.join(BASE_DIR, '..', 'data', 'images')
DB_PATH      = os.path.join(BASE_DIR, '..', 'data', 'toposc.db')

os.makedirs(IMAGES_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')


# ── DB connection (per-request, auto-closed on teardown) ──────────────────────
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


# ── Image routes ──────────────────────────────────────────────────────────────
@app.route('/api/images/<path:fname>')
def serve_image(fname):
    """Fast path: serve a locally-cached image by its original filename."""
    return send_from_directory(IMAGES_DIR, fname)


@app.route('/api/img')
def proxy_image():
    """Proxy fallback: serve from cache; fetch from toposc.com on miss."""
    url = request.args.get('url', '')
    if not url or 'toposc.com' not in url:
        return Response('Bad request', status=400)

    fname  = cache_fname(url)
    local  = cache_path(url, IMAGES_DIR)

    if os.path.exists(local) and os.path.getsize(local) > 0:
        return send_from_directory(IMAGES_DIR, fname, mimetype=mime_for(fname))

    try:
        data, ct = fetch_and_cache(url, IMAGES_DIR)
        return Response(data, mimetype=ct)
    except Exception as e:
        return Response(f'Image not found: {e}', status=404)


# ── Search ────────────────────────────────────────────────────────────────────
@app.route('/api/search')
def search():
    query   = request.args.get('q', '').strip()
    limit   = int(request.args.get('limit', 20))
    industry= request.args.get('industry') or None

    if not query:
        return jsonify({'results': [], 'query': '', 'count': 0})

    conn      = get_db()
    fts_query = expand_query(query)

    try:
        rows = conn.execute(
            '''SELECT p.*, rank
               FROM products_fts fts
               JOIN products p ON p.id = fts.product_id
               WHERE products_fts MATCH ?
               ORDER BY rank LIMIT ?''',
            (fts_query, limit * 3)
        ).fetchall()
    except Exception:
        like_q = f'%{query}%'
        rows = conn.execute(
            '''SELECT * FROM products WHERE
               brand LIKE ? OR model LIKE ? OR name_zh LIKE ? OR
               description LIKE ? OR description_zh LIKE ? OR
               category LIKE ? OR category_en LIKE ?
               LIMIT ?''',
            (like_q,) * 7 + (limit,)
        ).fetchall()

    products = enrich_products(conn, [row_to_product(r) for r in rows])

    if industry:
        products = [p for p in products
                    if industry.lower() in [t.lower() for t in p.get('industry_tags', [])]]

    # Boost exact brand/model matches to the top
    def boost(p):
        q = query.lower()
        score = 0
        if p.get('brand', '').lower() in q:          score += 2
        if (p.get('model', '').lower() or '') in q:  score += 5
        return score

    products = sorted(products, key=boost, reverse=True)[:limit]
    return jsonify({'results': products, 'query': query, 'count': len(products)})


# ── Metadata endpoints ────────────────────────────────────────────────────────
@app.route('/api/brands')
def brands():
    """All brands; filtered to a category if ?category=X is given."""
    category = request.args.get('category', '').strip() or None
    conn = get_db()
    if category:
        rows = conn.execute(
            'SELECT DISTINCT brand FROM products '
            'WHERE LOWER(category) = LOWER(?) OR LOWER(category_en) = LOWER(?) '
            'ORDER BY brand',
            (category, category)
        ).fetchall()
    else:
        rows = conn.execute('SELECT DISTINCT brand FROM products ORDER BY brand').fetchall()
    return jsonify({'brands': [r['brand'] for r in rows]})


@app.route('/api/categories')
def categories():
    """All categories; filtered to a brand if ?brand=X is given."""
    brand = request.args.get('brand', '').strip() or None
    conn  = get_db()
    if brand:
        rows = conn.execute(
            'SELECT DISTINCT category, category_en FROM products '
            'WHERE LOWER(brand) = LOWER(?) ORDER BY category_en',
            (brand,)
        ).fetchall()
    else:
        rows = conn.execute(
            'SELECT DISTINCT category, category_en FROM products ORDER BY category_en'
        ).fetchall()
    return jsonify({'categories': [{'zh': r['category'], 'en': r['category_en']} for r in rows]})


@app.route('/api/industries')
def industries():
    conn = get_db()
    rows = conn.execute(
        'SELECT DISTINCT industry, industry_zh FROM product_industries ORDER BY industry'
    ).fetchall()
    return jsonify({'industries': [{'en': r['industry'], 'zh': r['industry_zh']} for r in rows]})


# ── Product endpoints ─────────────────────────────────────────────────────────
@app.route('/api/products')
def api_products():
    """Products list with optional brand/category/industry filters."""
    brand    = request.args.get('brand',    '').strip() or None
    category = request.args.get('category', '').strip() or None
    industry = request.args.get('industry', '').strip() or None
    conn     = get_db()

    if industry:
        conditions = ['LOWER(pi.industry) = LOWER(?)']
        params     = [industry]
        if brand:
            conditions.append('LOWER(p.brand) = LOWER(?)')
            params.append(brand)
        if category:
            conditions.append('(LOWER(p.category) = LOWER(?) OR LOWER(p.category_en) = LOWER(?))')
            params.extend([category, category])
        sql = ('SELECT DISTINCT p.* FROM products p '
               'JOIN product_industries pi ON p.id = pi.product_id '
               'WHERE ' + ' AND '.join(conditions))
        rows = conn.execute(sql, params).fetchall()
    else:
        conditions, params = [], []
        if brand:
            conditions.append('LOWER(brand) = LOWER(?)');    params.append(brand)
        if category:
            conditions.append('(LOWER(category) = LOWER(?) OR LOWER(category_en) = LOWER(?))');
            params.extend([category, category])
        sql = 'SELECT * FROM products' + (' WHERE ' + ' AND '.join(conditions) if conditions else '')
        rows = conn.execute(sql, params).fetchall()

    result = enrich_products(conn, [row_to_product(r) for r in rows])
    return jsonify({'products': result, 'count': len(result)})


@app.route('/api/product')
def product():
    pid  = request.args.get('id', '')
    conn = get_db()
    row  = conn.execute('SELECT * FROM products WHERE id = ?', (pid,)).fetchone()
    if row:
        return jsonify({'product': enrich_product(conn, row_to_product(row))})
    return jsonify({'error': 'Product not found'}), 404


@app.route('/api/compare')
def compare():
    ids  = [i.strip() for i in request.args.get('ids', '').split(',') if i.strip()]
    conn = get_db()
    ph   = ','.join('?' * len(ids))
    rows = conn.execute(f'SELECT * FROM products WHERE id IN ({ph})', ids).fetchall()
    result = enrich_products(conn, [row_to_product(r) for r in rows])
    return jsonify({'products': result, 'count': len(result)})


@app.route('/api/bundle')
def bundle():
    industry = request.args.get('industry', '')
    conn     = get_db()
    rows     = conn.execute(
        '''SELECT p.* FROM products p
           JOIN product_industries pi ON p.id = pi.product_id
           WHERE LOWER(pi.industry) = LOWER(?)''',
        (industry,)
    ).fetchall()
    prods = enrich_products(conn, [row_to_product(r) for r in rows])
    # One representative product per category
    seen, bundle = set(), []
    for p in prods:
        cat = p.get('category_en') or p.get('category', '')
        if cat not in seen:
            seen.add(cat)
            bundle.append(p)
    return jsonify({'bundle': bundle, 'industry': industry, 'count': len(bundle)})


@app.route('/api/stats')
def stats():
    conn = get_db()
    return jsonify({
        'total_products': conn.execute('SELECT COUNT(*) FROM products').fetchone()[0],
        'brands': [r['brand'] for r in conn.execute(
            'SELECT DISTINCT brand FROM products ORDER BY brand').fetchall()],
        'categories': [{'zh': r['category'], 'en': r['category_en']} for r in conn.execute(
            'SELECT DISTINCT category, category_en FROM products').fetchall()],
        'industries': [{'en': r['industry'], 'zh': r['industry_zh']} for r in conn.execute(
            'SELECT DISTINCT industry, industry_zh FROM product_industries ORDER BY industry'
        ).fetchall()],
    })


# ── Frontend / SPA fallback ───────────────────────────────────────────────────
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
