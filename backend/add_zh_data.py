"""
Add Traditional Chinese translations to all products:
- description_zh for each product
- Chinese spec values
- Chinese tags
"""
import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

# ====== INDUSTRY TAG TRANSLATIONS ======
INDUSTRY_ZH = {
    'aerospace': '航太工業',
    'assembly': '組裝產業',
    'automation': '自動化產業',
    'automotive': '汽車製造',
    'aviation': '航空工業',
    'delicate assembly': '精密組裝',
    'electronics': '電子組裝',
    'general manufacturing': '一般製造業',
    'heavy handling': '重物搬運',
    'heavy industry': '重工業',
    'high-volume manufacturing': '大量生產製造',
    'industrial assembly': '工業組裝',
    'logistics': '物流業',
    'maintenance': '維修保養',
    'precision': '精密產業',
    'precision assembly': '精密組裝',
    'quality control': '品質管控',
    'specialized manufacturing': '特殊製造',
    'warehouse': '倉儲業',
}

# ====== SPEC VALUE TRANSLATIONS ======
SPEC_VAL_ZH = {
    # type
    'electric': '電動', 'pneumatic': '氣動', 'hydraulic': '液壓',
    'cordless': '無線', 'servo': '伺服', 'manual': '手動',
    'brushless tool': '無刷工具', 'brushless screwdriver': '無刷螺絲起子',
    'impact wrench': '衝擊扳手', 'torque wrench': '扭力扳手',
    'torque multiplier': '扭力倍增器', 'torque calibrator': '扭力校正器',
    'torque sensor': '扭力感測器', 'torque analyzer': '扭力分析儀',
    'torque arm': '扭力臂', 'balance arm': '平衡臂',
    'reaction arm': '反作用臂', 'telescopic arm': '伸縮臂',
    'spring balancer': '彈簧平衡器', 'zero-gravity arm': '無重力手臂',
    'AGV': 'AGV 無人搬運車', 'AGV forklift': 'AGV 無人堆高機',
    'smart management': '智能管理系統', 'screw feeder': '螺絲供料機',
    'screw presenter': '螺絲排列機', 'screw hopper': '螺絲料斗',
    'rivet tool': '拉釘工具', 'servo press': '伺服壓床',
    'controller': '控制器', 'adapter kit': '轉接套件',
    'extension kit': '延伸套件', 'measurement tool': '量測工具',

    # technology
    'smart balance': '智能平衡', 'smart control': '智慧控制',
    'brushless': '無刷馬達', 'digital control': '數位控制',
    'air suction': '氣吸式', 'mechanical assistance': '機械輔助',
    'servo motor': '伺服馬達',

    # application
    'overhead lifting': '高架提升', 'ergonomic handling': '人體工學搬運',
    'precision fastening': '精密鎖固', 'precision assembly': '精密組裝',
    'production line': '生產線', 'manufacturing': '製造業',
    'industrial lifting': '工業提升', 'confined space': '狹窄空間',
    'difficult access': '不易進入區域', 'long fasteners': '長螺絲',

    # capacity / load
    'light': '輕型', 'light-medium': '輕中型', 'medium': '中型',
    'heavy': '重型', 'very heavy': '超重型', 'large': '大型',
    'enhanced': '加強型', 'extreme': '極限型',

    # power
    'DC electric': '直流電動', 'rechargeable': '充電式',
    'lithium-ion': '鋰電池', 'hybrid hydraulic-pneumatic': '油氣混合',

    # speed
    'high': '高速', 'low': '低速',

    # control
    'DPCTouch positioning': 'DPCTouch 定位控制',

    # grade
    'heavy-duty': '重型工業級', 'premium': '高階', 'professional': '專業級',

    # design
    'compact': '緊湊型', 'slim': '輕薄型', 'disc-type': '碟片式',
    'slim disc': '薄型碟片式',

    # style
    'pistol-grip': '槍型', 'straight': '直型',
    'angle-head': '角型', 'crowfoot': '鴉腳型',

    # direction
    'bi-directional': '雙向', 'omnidirectional': '全向',

    # material
    'carbon-fiber': '碳纖維',

    # suspension
    'overhead': '高架懸吊',

    # navigation / guidance
    'laser': '雷射導引',

    # motion
    'linear': '線性', 'sliding': '滑動',

    # generic booleans
    'True': '是', 'true': '是',

    # connectivity
    'Bluetooth': '藍牙', 'connected': '連線型',

    # misc
    'high precision': '高精度',
    'next-gen': '新世代',
    'multi-directional': '多向',
    'comprehensive': '全方位',
    'automatic': '自動',
    'digital': '數位',
    'IoT': '物聯網',
    'data logging': '數據記錄', 'data analytics': '數據分析',
    'data management': '數據管理', 'angle control': '角度控制',
    'documentation': '文件管理', 'counting': '計數',
    'advanced algorithms': '進階演算法',
    'inventory': '庫存管理', 'lineside': '產線旁',
    'warehouse': '倉儲', 'storage and supply': '儲存供料',
    'underbody': '車底', 'stacking': '堆疊',
    'built-in': '內建式', 'external extension': '外接延伸',
}

# ====== TAG TRANSLATIONS ======
TAG_ZH = {
    # General terms
    'electric hoist': '電動吊車', 'pneumatic hoist': '氣動吊車',
    'balance': '平衡', 'smart': '智能', 'ergonomic': '人體工學',
    'lifting': '提升', 'intelligent': '智慧型',
    'electric': '電動', 'pneumatic': '氣動', 'precision': '精密',
    'servo': '伺服', 'cordless': '無線', 'brushless': '無刷',
    'torque': '扭力', 'torque tool': '扭力工具',
    'torque arm': '扭力臂', 'reaction arm': '反作用臂',
    'telescopic arm': '伸縮臂', 'balance arm': '平衡臂',
    'zero-gravity': '無重力', 'spring balancer': '彈簧平衡器',
    'screwdriver': '螺絲起子', 'screw feeder': '螺絲供料機',
    'screw presenter': '螺絲排列機',
    'impact wrench': '衝擊扳手', 'wrench': '扳手',
    'controller': '控制器', 'calibration': '校正',
    'measurement': '量測', 'sensor': '感測器',
    'rivet': '拉釘', 'rivet tool': '拉釘工具',
    'press': '壓床', 'servo press': '伺服壓床',
    'AGV': 'AGV 無人搬運車', 'forklift': '堆高機',
    'automation': '自動化', 'warehouse': '倉儲',
    'logistics': '物流', 'navigation': '導航',
    'heavy-duty': '重型工業', 'lightweight': '輕量型',
    'compact': '緊湊型', 'portable': '可攜式',
    'rechargeable': '充電式', 'lithium': '鋰電池',
    'Bluetooth': '藍牙', 'wireless': '無線',
    'IoT': '物聯網', 'connected': '連線型',
    'data': '數據', 'digital': '數位',
    'high-torque': '高扭力', 'low-torque': '低扭力',
    'carbon fiber': '碳纖維',
    'assembly': '組裝', 'fastening': '鎖固',
    'overhead': '高架式', 'suspension': '懸吊',
    'industrial': '工業用', 'professional': '專業級',
    'adapter': '轉接器', 'accessory': '配件',
    'quality assurance': '品質保證',
    'production line': '產線',
    'automatic feeding': '自動供料',
    'quick change': '快換',
    'multi-axis': '多軸', 'dual-axis': '雙軸',

    # Chinese tags already present (keep as-is)
    '電動平衡吊車': '電動平衡吊車',
    '智能提升': '智能提升',
    '氣動吊車': '氣動吊車',
    '彈簧平衡器': '彈簧平衡器',
}

# ====== PRODUCT DESCRIPTION TRANSLATIONS ======
# Map by product ID prefix patterns
DESC_ZH = {
    # IR E-LIFT Series
    'IR-ELIFT-EIS': 'Ingersoll Rand E-LIFT EIS 電動智能平衡吊車，搭載先進負載感應技術，專為製造環境中的人體工學物料搬運而設計。',
    'IR-ELIFT-ERS': 'Ingersoll Rand E-LIFT ERS 電動智能平衡吊車，具備人體工學設計，提供操作者安全舒適的精密負載操控。',
    'IR-ELIFT-ESP': 'Ingersoll Rand E-LIFT ESP 電動智能平衡吊車，整合智慧感測與自動平衡功能，適用於重複性物料搬運作業。',
    'IR-ELIFT-ERP': 'Ingersoll Rand E-LIFT ERP 電動智能平衡吊車，配備可程式化控制系統，可依生產需求客製化搬運流程。',
    # IR Pneumatic Hoists
    'IR-PHOIST-SERIES': 'Ingersoll Rand 氣動吊車系列，適用於各種工業提升作業，具備可靠耐用的氣動驅動系統。',
    # IR Spring Balancers
    'IR-SBAL-SERIES': 'Ingersoll Rand 彈簧平衡器系列，利用彈簧張力平衡工具重量，減輕操作者負擔，提升工作效率。',
    # 3arm Series
    '3ARM-SERIES1': '3arm Series 1 無重力手臂系統，消除工具重量負荷，適用於各種組裝與鎖固作業。',
    '3ARM-SERIES2': '3arm Series 2 無重力手臂系統，進階設計提供更大工作範圍與更靈活的操作角度。',
    '3ARM-SERIES3': '3arm Series 3 無重力手臂系統，重型設計可承載更大工具負載，適合重工業應用。',
    '3ARM-SERIES4': '3arm Series 4 無重力手臂系統，頂級款式具備最大承載力與最廣工作範圍。',
    '3ARM-SPECIAL': '3arm 特殊應用手臂系統，針對特定產業需求客製化設計，滿足各種非標準組裝工位。',
    # IR High Torque
    'IR-IMPACT-W': 'Ingersoll Rand 氣動衝擊扳手，高扭力輸出適用於重工業螺栓鎖固與拆卸作業。',
    'IR-QE2': 'Ingersoll Rand QE2 伺服電動螺絲起子，精密扭力控制適用於電子組裝等低扭力精密鎖固。',
    'IR-QE4': 'Ingersoll Rand QE4 伺服電動螺絲起子，進階型號提供更寬廣的扭力範圍與更多控制模式。',
    'IR-QE6': 'Ingersoll Rand QE6 伺服電動螺絲起子，高扭力精密工具適合嚴苛的組裝品質要求。',
    'IR-QX-MULT': 'Ingersoll Rand QX 扭力倍增器，將輸入扭力放大數倍，適用於大型螺栓的高扭力鎖固作業。',
    'IR-QX-CRDLS': 'Ingersoll Rand QX 無線扭力工具，鋰電池供電免除氣管與電線束縛，提升產線靈活性。',
    'IR-RTS-CONN': 'Ingersoll Rand RTS Connect 連線型扭力系統，即時扭力數據傳輸與品質追溯功能。',
    # STANLEY
    'STAN-B12LA': 'STANLEY B12LA 氣動工具，專業級品質適用於汽車維修與工業組裝。',
    'STAN-B12LB': 'STANLEY B12LB 氣動工具，輕量化設計降低操作者疲勞。',
    'STAN-B12P': 'STANLEY B12P 氣動工具，緊湊型設計適用於狹窄空間作業。',
    'STAN-B23LA': 'STANLEY B23LA 氣動工具，中扭力等級適合多種組裝應用。',
    'STAN-B23LB': 'STANLEY B23LB 氣動工具，進階設計提供更佳的操控性。',
    'STAN-B33LA': 'STANLEY B33LA 氣動工具，高扭力型號適用於重型組裝。',
    'STAN-B33LB': 'STANLEY B33LB 氣動工具，重型設計搭配高輸出動力。',
    'STAN-B44L': 'STANLEY B44L 氣動工具，最高扭力等級適合重工業應用。',
    # HANTAS
    'HANTAS-BM': 'HANTAS BM 系列低扭力精密電動螺絲起子，搭載無刷馬達，適合電子產品與精密組裝。',
    'HANTAS-BMT': 'HANTAS BMT 系列低扭力精密電動螺絲起子，搭載扭力感測技術，確保鎖固品質一致性。',
    'HANTAS-BMT40': 'HANTAS BMT40 系列電動螺絲起子，中扭力範圍適合多種產業組裝需求。',
    'HANTAS-BS': 'HANTAS BS 系列精密電動螺絲起子，基礎型號提供穩定可靠的扭力輸出。',
    'HANTAS-BM-CRDLS': 'HANTAS BM 無線系列精密電動螺絲起子，免除線材束縛，提升操作便利性。',
    # IR Low Torque - Controllers
    'IR-CTRL-MD': 'Ingersoll Rand MD 控制器，可編程多通道扭力控制器，支援多種工具同時管理。',
    'IR-CTRL-MDMINI': 'Ingersoll Rand MD MINI 控制器，緊湊型扭力控制器適合空間受限的產線配置。',
    'IR-CTRL-MDT': 'Ingersoll Rand MDT 控制器，搭載觸控螢幕的進階扭力控制器，操作直覺便利。',
    'IR-CTRL-AD': 'Ingersoll Rand AD 控制器，單通道扭力控制器，適合獨立工位使用。',
    # IR Low Torque - Tools
    'IR-QE-ES': 'Ingersoll Rand QE ES 系列精密電動螺絲起子，外轉子設計提供更高功率密度。',
    'IR-QE-AS': 'Ingersoll Rand QE AS 系列精密電動螺絲起子，角型設計適合難以觸及的鎖固位置。',
    'IR-QE-MICRO': 'Ingersoll Rand QE Micro 微型精密電動螺絲起子，適用於電子及微型元件組裝。',
    # Crane/BMS
    'CRANE-DTORK': 'Crane/BMS DataTork 數位扭力分析儀，提供精密扭力量測與數據記錄功能。',
    'CRANE-TSENSOR': 'Crane/BMS 扭力感測器，高精度扭力量測元件適用於品管系統。',
    'CRANE-TWRENCH': 'Crane/BMS 扭力扳手，專業級手動扭力工具，適合校正與品管用途。',
    'CRANE-TCALIB': 'Crane/BMS 扭力校正器，用於定期校驗扭力工具，確保量測準確度。',
    'CRANE-PB2500': 'Crane/BMS PB2500 Smart 智慧型無線扭力工具，藍牙連線即時數據回傳。',
    # Rivet
    'IR-BRF30': 'Ingersoll Rand BRF30PB-20 氣動拉釘工具，高效率拉釘作業適用於鈑金與結構組裝。',
    # Servo Press
    'IR-ESP-S': 'Ingersoll Rand AM-ESP S 系列伺服壓床，精密壓入力控制適用於軸承、襯套等壓裝作業。',
    'IR-ASP-M': 'Ingersoll Rand AM-ASP M 系列伺服壓床，中型壓力適合多種壓裝應用。',
    # CASUN AGV
    'CASUN-C2-23C': 'CASUN C2-23C AGV 無人搬運車，潛伏牽引型適用於廠內物料運送。',
    'CASUN-C2-36B': 'CASUN C2-36B AGV 無人搬運車，背負型設計適合棧板搬運。',
    'CASUN-C2-22C': 'CASUN C2-22C AGV 無人搬運車，小型潛伏車適合狹窄通道。',
    'CASUN-C5-FOLK': 'CASUN C5 系列 AGV 無人堆高機，自動堆疊與取料減少人力需求。',
    'CASUN-C5-CTR': 'CASUN C5 反平衡式 AGV 無人堆高機，適合較重棧板的自動搬運。',
    'CASUN-SMART': 'CASUN 智能車隊管理系統，中央控制多台 AGV 的路徑規劃與排程調度。',
    # DOGA
    'DOGA-DPCTOUCH': 'DOGA DPCTouch 扭力臂定位控制器，搭載觸控螢幕提供精準的工具位置控制。',
    'DOGA-BA': 'DOGA BA 系列扭力臂，基礎型平衡臂適合一般工具懸吊。',
    'DOGA-BA-TWIN': 'DOGA BA Twin 雙臂扭力臂，雙平行連桿設計提供更穩定的工具支撐。',
    'DOGA-BA-R': 'DOGA BA-R 反作用臂，吸收工具反作用力保護操作者安全。',
    'DOGA-BA-TELE': 'DOGA BA 伸縮型扭力臂，可伸縮設計增加工作範圍覆蓋面。',
    'DOGA-BA-CF': 'DOGA BA 碳纖維扭力臂，輕量碳纖維材質減少慣性提升操作靈敏度。',
    'DOGA-BA-SLIDE': 'DOGA BA 滑軌型扭力臂，滑軌導向設計適用於線性作業流程。',
    'DOGA-BA-SUSP': 'DOGA BA 懸吊型扭力臂，高架懸吊安裝節省地面空間。',
    # OHTAKE
    'OHTAKE-NJ': 'OHTAKE NJ/NJR 系列自動螺絲供料機，振動供料搭配軌道排列，穩定供應螺絲。',
    'OHTAKE-SS': 'OHTAKE SS 系列自動螺絲供料機，適合小型螺絲的自動排列與供應。',
    'OHTAKE-HOPPER': 'OHTAKE 螺絲料斗，大容量螺絲儲存搭配供料機使用，延長無人供料時間。',
    'OHTAKE-OM': 'OHTAKE OM 系列自動螺絲供料機，多軌道設計可同時供應多種螺絲規格。',
    'OHTAKE-QUICK': 'OHTAKE 快換螺絲供料配件，快速切換不同螺絲規格，減少產線換線時間。',
    # OSC / Delta
    'OSC-CUSTOM': 'OSC 客製化整合方案，依據客戶需求整合多品牌工具與系統的完整解決方案。',
    'DELTA-CTRL': '台達 Delta 伺服控制器，高性能伺服驅動器適用於精密定位控制。',
}


def translate_spec_val(val):
    """Translate a spec value to Chinese."""
    if isinstance(val, list):
        return [SPEC_VAL_ZH.get(str(v), str(v)) for v in val]
    s = str(val)
    return SPEC_VAL_ZH.get(s, s)


def translate_tag(tag):
    """Translate a tag to Chinese."""
    tl = tag.lower()
    # Check exact match first
    if tag in TAG_ZH:
        return TAG_ZH[tag]
    # Check lowercase
    for en, zh in TAG_ZH.items():
        if en.lower() == tl:
            return zh
    return tag  # Keep brand names, model numbers etc. as-is


def translate_industry(ind):
    """Translate an industry tag to Chinese."""
    return INDUSTRY_ZH.get(ind.lower(), ind)


def add_translations():
    with open(DATA_PATH, 'r') as f:
        products = json.load(f)

    for p in products:
        pid = p['id']

        # Add description_zh
        if pid in DESC_ZH:
            p['description_zh'] = DESC_ZH[pid]
        else:
            # Fallback: use name_zh + brand info as description
            p['description_zh'] = p.get('name_zh', p.get('model', ''))

        # Add specs_zh (translated spec values)
        specs = p.get('specs', {})
        specs_zh = {}
        for k, v in specs.items():
            specs_zh[k] = translate_spec_val(v)
        p['specs_zh'] = specs_zh

        # Add tags_zh (translated tags)
        p['tags_zh'] = [translate_tag(t) for t in p.get('tags', [])]

        # Add industry_tags_zh
        p['industry_tags_zh'] = [translate_industry(i) for i in p.get('industry_tags', [])]

    with open(DATA_PATH, 'w') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(f"Updated {len(products)} products with zh translations")

    # Sample check
    sample = products[0]
    print(f"\nSample: {sample['id']}")
    print(f"  desc_zh: {sample.get('description_zh', 'MISSING')[:60]}")
    print(f"  specs_zh: {sample.get('specs_zh', {})}")
    print(f"  tags_zh: {sample.get('tags_zh', [])[:5]}")
    print(f"  industry_zh: {sample.get('industry_tags_zh', [])[:3]}")


if __name__ == '__main__':
    add_translations()
