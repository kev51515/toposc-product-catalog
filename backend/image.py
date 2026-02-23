"""
Image caching utilities for the TopoSC product catalog.

Key design decision: cache files are stored using the *original basename* of the
URL (e.g. NJ_NJR.webp), NOT an MD5 hash.  This makes the cache consistent with
the bulk-download scripts and allows direct /api/images/<fname> serving.
"""
import os
import urllib.request
import urllib.error

FETCH_HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
        'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    ),
    'Referer': 'https://www.toposc.com/',
    'Accept':  'image/webp,image/apng,image/*,*/*;q=0.8',
}

EXT_MIME = {
    '.webp': 'image/webp',
    '.png':  'image/png',
    '.jpg':  'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif':  'image/gif',
}


def cache_fname(url: str) -> str:
    """Return the local cache filename for a URL (original basename)."""
    return os.path.basename(url.split('?')[0]) or 'image.webp'


def cache_path(url: str, images_dir: str) -> str:
    """Return the full local cache path for a URL."""
    return os.path.join(images_dir, cache_fname(url))


def mime_for(fname: str) -> str:
    """Return a MIME type for a filename."""
    ext = os.path.splitext(fname)[1].lower()
    return EXT_MIME.get(ext, 'image/webp')


def fetch_image(url: str) -> tuple[bytes, str]:
    """Fetch an image from a remote URL. Returns (data, content_type)."""
    req = urllib.request.Request(url, headers=FETCH_HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read(), resp.headers.get('Content-Type', 'image/webp')


def fetch_and_cache(url: str, images_dir: str) -> tuple[bytes, str]:
    """Fetch a remote image and write it to the local cache. Returns (data, content_type)."""
    data, ct = fetch_image(url)
    local = cache_path(url, images_dir)
    with open(local, 'wb') as f:
        f.write(data)
    return data, ct
