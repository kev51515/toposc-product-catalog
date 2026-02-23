"""
Full-text search helpers: Chinese↔English query expansion for FTS5.
"""

ZH_EN_MAP: dict[str, str] = {
    '螺絲': 'screw',           '扭力': 'torque',          '扭矩': 'torque',
    '電動': 'electric',        '無線': 'cordless wireless','充電': 'cordless rechargeable',
    '氣動': 'pneumatic',       '伺服': 'servo',            '精密': 'precision',
    '手臂': 'arm',             '吊車': 'hoist crane',      '平衡': 'balance',
    '叉車': 'forklift',        '搬運': 'transport handling','自動': 'automatic automated',
    '智能': 'smart intelligent','工具': 'tool',             '控制器': 'controller',
    '起子': 'screwdriver driver','扳手': 'wrench',          '測量': 'measurement',
    '校驗': 'calibration',     '拉釘': 'rivet',            '鉚釘': 'rivet',
    '壓床': 'press',           '供料': 'feeder feeding',   '碳纖維': 'carbon fiber',
    '伸縮': 'telescopic',      '懸吊': 'suspension',       '反作用': 'reaction',
    '衝擊': 'impact',          '無重力': 'zero gravity',   '汽車': 'automotive',
    '電子': 'electronics',     '航太': 'aerospace',        '倉儲': 'warehouse',
    '物流': 'logistics',       '製造': 'manufacturing',
}


def expand_query(query: str) -> str:
    """Expand a search query with Chinese→English translations for FTS5 OR queries."""
    terms = list(query.split())
    for zh_key, en_val in ZH_EN_MAP.items():
        if zh_key in query:
            terms.extend(en_val.split())
    return ' OR '.join(dict.fromkeys(terms))  # deduplicate, preserve order
