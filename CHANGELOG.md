# Topo S.C. 元裝企業 - Product Knowledge Base

## Changelog

### v2.4 — 2026-02-23: Image Proxy & Local Caching
- **Fixed**: Product images were failing due to hotlink blocking from toposc.com
- **Added**: Flask `/api/img?url=` proxy endpoint that fetches images server-side with proper headers (Referer, User-Agent)
- **Added**: Local image cache in `data/images/` — images downloaded once, served locally forever
- **Added**: `download_images.py` script to pre-cache all 81 unique product images
- **Added**: `/api/download-images` API endpoint to trigger batch image download from the running server
- **Updated**: `start.sh` auto-downloads images on first run
- **Updated**: All React components (ProductGrid, ProductModal, CompareView, IndustryView) route images through `imgSrc()` proxy helper
- **Updated**: All font sizes increased by 1px across the entire UI

### v2.3 — 2026-02-23: Full Bilingual Translation (Server-Side)
- **Fixed**: Chinese mode was still showing English product descriptions, spec values, tags, and industry names
- **Added**: `add_zh_data.py` — generates Traditional Chinese translations for all 108 products:
  - `description_zh`: Chinese product descriptions
  - `specs_zh`: Translated spec values
  - `tags_zh`: Translated product tags
  - `industry_tags_zh`: Chinese industry names (19 industries)
- **Updated**: SQLite schema with `description_zh`, `specs_zh_json`, `tag_zh`, `industry_zh` columns
- **Updated**: Flask API returns both `en` and `zh` variants for all product fields
- **Updated**: i18n.js helpers (`productDesc()`, `productSpecs()`, `productTags()`, `productIndustries()`) use server-provided `_zh` fields
- **Updated**: All 5 content components use bilingual helper functions

### v2.2 — 2026-02-23: Language Toggle & i18n System
- **Added**: Language toggle button (EN/中文) in the top-right header bar
- **Added**: `i18n.js` with full UI label translations for zh-TW and en
- **Added**: Traditional Chinese set as primary/default language
- **Updated**: All components pass `lang` prop through the component tree

### v2.1 — 2026-02-23: Virtual Environment Fix
- **Fixed**: `pip install flask` failing on macOS with Homebrew Python (`externally-managed-environment` error)
- **Updated**: `start.sh` auto-creates `.venv` virtual environment

### v2.0 — 2026-02-23: Vite + React + SQLite Migration
- **Migrated**: Frontend from single HTML file to Vite + React SPA with 7 components
- **Migrated**: Backend from in-memory TF-IDF Python server to SQLite with FTS5 full-text search
- **Architecture**: Flask serves both REST API and built frontend static files
- **Features preserved**: Browse, search, compare (side-by-side), industry bundles
- **Components**: Header, Sidebar, SearchBar, ProductGrid, ProductModal, CompareView, IndustryView

---

## Architecture

```
toposc_knowledge_base_v2/
├── backend/
│   ├── app.py           # Flask API server (main)
│   ├── init_db.py       # SQLite database initializer
│   └── add_zh_data.py   # Chinese translation generator
├── frontend/
│   ├── src/
│   │   ├── App.jsx      # Root component
│   │   ├── App.css      # All styles
│   │   ├── i18n.js      # Translations + bilingual helpers
│   │   ├── hooks/useApi.js  # API utilities + imgSrc proxy
│   │   └── components/  # 7 React components
│   ├── dist/            # Built frontend (served by Flask)
│   └── vite.config.js   # Vite config with API proxy
├── data/
│   ├── products.json    # 108 products with bilingual fields
│   ├── toposc.db        # SQLite database
│   └── images/          # Locally cached product images
├── download_images.py   # Image download script
├── start.sh             # One-click start script
└── requirements.txt     # Python dependencies (flask>=3.0)
```

## Quick Start

```bash
cd toposc_knowledge_base_v2
bash start.sh
# Open http://localhost:8765
```

## Key APIs

| Endpoint | Description |
|----------|-------------|
| GET /api/products | Browse products (filter by brand, category, industry) |
| GET /api/search?q= | Full-text search (bilingual, FTS5) |
| GET /api/compare?ids= | Compare products side-by-side |
| GET /api/bundle?industry= | Get recommended tool bundle for an industry |
| GET /api/industries | List all 19 industries (bilingual) |
| GET /api/img?url= | Proxy product images (with local caching) |
| GET /api/download-images | Batch download all product images to local cache |

## Data

- **108 products** across 11 brands and 10 categories
- **19 industry tags** with Chinese translations
- **Bilingual**: Every product has both English and Traditional Chinese descriptions, specs, tags, and industry labels
- **Brands**: 3arm, BMS/Crane, CASUN, Crane/BMS, DOGA, HANTAS, Ingersoll Rand, OHTAKE, OSC, STANLEY, 台達/Delta
