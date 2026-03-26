"""
update_dashboard.py
-------------------
Cập nhật humanoid-supplier-dashboard.html tại chỗ từ file CSV mới.

Cách dùng:
    python3 update_dashboard.py suppliers.csv
    python3 update_dashboard.py suppliers.csv --dashboard path/to/dashboard.html

Không cần Claude, không tạo file mới — chỉ patch file HTML hiện có.
"""

import csv, json, re, sys, os
from pathlib import Path

# ── Scoring database (research-backed) ────────────────────────────────────────
PRICE_DB = {
    'sick ag':(3111,8,0.95),'sick':(3111,8,0.95),
    'xsens':(449,6,0.92),'onrobot':(3938,4,0.90),'on robot':(3938,4,0.90),
    'heidenhain':(200,8,0.97),'basler ag':(850,6,0.93),'baumer group':(350,6,0.90),
    'ati industrial automation':(4500,8,0.95),'tekscan':(380,4,0.88),
    'cognex':(2200,5,0.92),'stereolabs':(699,4,0.88),'orbbec':(100,3,0.80),
    'keli sensing':(280,5,0.82),'minebeamitsumi':(450,6,0.93),
    'minebea mitsumi':(450,6,0.93),'murata manufacturing':(18,4,0.95),
    'lg innotek':(85,6,0.88),'bosch sensortec':(12,5,0.93),'kyocera':(1200,8,0.90),
    'witmotion':(48,2,0.72),'slamtec':(140,3,0.78),'hesai technology':(3500,6,0.82),
    'velodyne lidar':(4000,8,0.85),'dji':(499,3,0.85),'robosense':(2800,5,0.82),
    'arducam':(44,2,0.75),'sony':(68,3,0.93),'logitech':(60,2,0.85),
    'seeedstudio':(36,2,0.78),'waveshare':(24,2,0.72),'hanyoung':(8.2,3,0.85),
    'robotis':(300,4,0.90),'dynamixel (robotis)':(300,4,0.90),
    'feetech':(20,2,0.70),'hiwonder':(48,2,0.72),'kollmorgen':(1200,8,0.92),
    'moog inc.':(3500,10,0.93),'parker hannifin':(800,8,0.90),
    'yaskawa electric':(680,6,0.93),'fanuc':(850,6,0.93),
    'beckhoff automation':(700,6,0.92),'bosch rexroth':(950,8,0.90),
    'schaeffler group':(280,6,0.93),'hyundai mobis':(450,8,0.87),
    'festo':(380,6,0.92),"moons' industries":(1512,4,0.88),
    'maxon group':(380,8,0.95),'faulhaber group':(220,8,0.95),
    'nidec corporation':(85,5,0.90),'leadshine technology':(720,3,0.78),
    'nidec drive technology':(120,6,0.90),'cubemars':(280,3,0.75),
    'harmonic drive systems':(420,8,0.95),'harmonic drive se':(450,8,0.95),
    'harmonic drive llc':(420,8,0.93),'nabtesco':(680,10,0.95),
    'nabtesco corporation':(680,10,0.95),'sumitomo heavy industries':(520,10,0.93),
    'leaderdrive':(280,4,0.82),'hiwin technologies':(350,4,0.87),
    'hiwin technologies corp.':(350,4,0.87),'neugart gmbh':(320,8,0.93),
    'wittenstein':(480,8,0.93),'spinea':(580,10,0.93),'spinea s.r.o.':(580,10,0.93),
    'sbb tech':(260,6,0.83),'spg precision':(240,6,0.83),
    'spg precision co.':(240,6,0.83),'sejin igb':(220,6,0.82),
    'transcyko':(180,5,0.83),'transcyko co.':(180,5,0.83),
    'apex dynamics':(280,5,0.85),'zhaowei machinery':(85,3,0.75),
    'thk':(280,6,0.95),'thk co. ltd':(280,6,0.95),
    'thk manufacturing of vietnam':(280,4,0.90),'nsk':(180,5,0.95),
    'nachi-fujikoshi':(220,6,0.92),'kuroda precision':(190,4,0.90),
    'pmi precision motion':(160,4,0.83),'misumi group':(16,3,0.90),
    'skf':(45,4,0.95),'skf actuation systems':(350,4,0.93),
    'xcc group':(60,4,0.82),'nippon thompson (iko)':(38,5,0.93),
    'nvidia':(500,6,0.93),'adlink technology':(600,5,0.90),
    'renesas electronics':(12,5,0.90),'samsung electro-mechanics':(85,4,0.88),
    'peak system':(280,3,0.92),'moxa':(173,4,0.90),
    'khadas':(120,3,0.75),'beelink':(140,2,0.72),'mediatek':(35,5,0.87),
    'qualcomm':(85,6,0.90),'intel':(200,5,0.90),'rockchip':(22,4,0.78),
    'horizon robotics':(45,5,0.78),'lattice semiconductor':(28,5,0.88),
    'advantech':(180,5,0.88),'catl':(200,4,0.88),'selex':(340,2,0.80),
    'jbd':(28,2,0.72),'samsung sdi':(85,5,0.90),'samsungsdi':(85,5,0.90),
    'panasonic energy':(110,5,0.93),'lg energy solution':(95,5,0.90),
    'mean well':(96,3,0.92),'ips':(120,3,0.85),'delta electronics':(116,3,0.88),
    'phoenix contact':(4,3,0.92),'fotek':(7.2,2,0.82),
    'dinkle':(0.74,2,0.85),'weintek':(126,3,0.88),
    'igus':(60,3,0.90),'tp-link':(8,2,0.75),'xiaomi':(20,2,0.72),
    'coraon':(7.2,2,0.70),'azowie':(33,2,0.70),
    'te connectivity':(45,5,0.90),'analog devices':(28,5,0.90),
    'kistler group':(2800,8,0.93),'hokuyo automatic':(380,6,0.90),
    'pepperl+fuchs vietnam':(280,4,0.90),'tamagawa seiki vietnam':(180,4,0.93),
    'uchiyama vietnam':(55,3,0.87),'schaeffler vietnam':(55,3,0.90),
    'meiko electronics vietnam':(8,3,0.90),
    'young poong electronics vietnam':(9,3,0.87),'sao kim electronics':(6,2,0.78),
    'nidec-shimpo corporation':(150,6,0.90),'nidec shimpo':(150,6,0.90),
    'stober antriebstechnik':(420,8,0.92),'tandler':(380,8,0.90),
    'zero-max':(260,6,0.87),'onvio llc':(240,6,0.85),
}

COUNTRY_RELIABILITY = {
    'Germany':0.94,'Japan':0.94,'Switzerland':0.94,'Sweden':0.93,'Denmark':0.92,
    'Netherlands':0.91,'USA':0.90,'United States':0.90,'South Korea':0.87,
    'Korea':0.87,'Taiwan':0.85,'France':0.90,'UK':0.88,'United Kingdom':0.88,
    'Israel':0.88,'Norway':0.88,'Italy':0.87,'Spain':0.86,'Portugal':0.86,
    'Slovakia':0.87,'Malaysia':0.83,'Canada':0.88,'Australia':0.85,
    'China':0.74,'Vietnam':0.74,'India':0.74,
}
COUNTRY_LEAD = {
    'Germany':8,'Japan':7,'Switzerland':9,'Sweden':8,'Denmark':8,
    'Netherlands':8,'USA':6,'United States':6,'South Korea':5,'Korea':5,
    'Taiwan':4,'France':8,'UK':7,'United Kingdom':7,'Israel':7,'Norway':9,
    'Italy':8,'Spain':8,'Portugal':8,'Slovakia':8,'Malaysia':5,
    'Canada':6,'Australia':8,'China':3,'Vietnam':2,'India':4,
}
CAT_PRICE_FALLBACK = {
    'Actuators':450,'Assemblies':350,'Battery':180,'Bearings':65,
    'Castings':120,'Computer':280,'Data':0,'Hand Units':280,
    'Integrator':0,'Intelligence':0,'Intelligence Solution':0,'Materials':80,
    'Motors':180,'Other Components':45,'PCBs':25,'PCBs & Logic':180,
    'Periphery':60,'Reducers':320,'Screws':95,'Sensors':280,
}


def get_scoring(name, origin, category):
    """Return (price_usd, lead_time_weeks, reliability) for a supplier."""
    key = name.lower().strip()
    # Exact match
    if key in PRICE_DB:
        return PRICE_DB[key]
    # Partial match
    for db_key, vals in PRICE_DB.items():
        if db_key in key or key in db_key:
            return vals
    # Fallback: heuristics
    price = CAT_PRICE_FALLBACK.get(category, 0)
    lead  = COUNTRY_LEAD.get(origin, 5)
    rel   = round(COUNTRY_RELIABILITY.get(origin, 0.75), 2)
    return (price, lead, rel)


def parse_csv(csv_path):
    rows = []
    with open(csv_path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []

        # Detect column name variants
        col = lambda *opts: next((h for h in headers for o in opts if o.lower() in h.lower()), None)
        c_sub    = col('sub_category', 'sub_cat')
        c_stock  = col('stock code', 'stock_code')
        c_tesla  = col('tesla')
        c_figure = col('figure ai', 'figure_ai')
        c_agi    = col('agi bot', 'agi_bot')
        c_unitree= col('unitree')
        c_notes  = col('notes', 'manufactured')
        c_price  = col('price_usd', 'price')
        c_lead   = col('lead_time', 'lead time')
        c_rel    = col('reliability')

        for r in reader:
            if not r.get('name','').strip():
                continue
            yr = r.get('year_established','').strip().rstrip('.')
            name     = r['name'].strip()
            origin   = r.get('origin_country','').strip()
            category = r.get('category','').strip()

            # Use CSV price/lead/reliability if provided and non-zero, else compute
            def gf(col_name, default=0):
                if not col_name: return default
                v = r.get(col_name,'').strip()
                try: return float(v) if v else default
                except: return default

            csv_price = gf(c_price)
            csv_lead  = int(gf(c_lead))
            csv_rel   = gf(c_rel)

            if csv_price > 0 or csv_lead > 0 or csv_rel > 0:
                price, lead, rel = csv_price, csv_lead, csv_rel
            else:
                price, lead, rel = get_scoring(name, origin, category)

            rows.append({
                "name":             name,
                "category":         category,
                "sub_category":     r.get(c_sub,'').strip() if c_sub else '',
                "factory_city":     r.get('factory_city','').strip(),
                "factory_country":  r.get('factory_country','').strip(),
                "origin_country":   origin,
                "year_established": int(float(yr)) if yr.replace('.','').isdigit() else yr,
                "stock_code":       r.get(c_stock,'').strip() if c_stock else '',
                "tesla":            r.get(c_tesla,'').strip() if c_tesla else '',
                "figure_ai":        r.get(c_figure,'').strip() if c_figure else '',
                "agi_bot":          r.get(c_agi,'').strip() if c_agi else '',
                "unitree":          r.get(c_unitree,'').strip() if c_unitree else '',
                "notes":            r.get(c_notes,'').strip() if c_notes else '',
                "price_usd":        price,
                "lead_time_weeks":  lead,
                "reliability":      round(rel, 2),
            })
    return rows


def patch_html(html_path, rows):
    html = Path(html_path).read_text(encoding='utf-8')
    new_json = json.dumps(rows, ensure_ascii=False, separators=(',',':'))
    patched = re.sub(
        r'const LOCKED_DATA = \[.*?\];',
        f'const LOCKED_DATA = {new_json};',
        html,
        flags=re.DOTALL
    )
    if patched == html:
        print("⚠️  LOCKED_DATA not found in HTML — is this the right dashboard file?")
        return False
    Path(html_path).write_text(patched, encoding='utf-8')
    return True


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Update humanoid supplier dashboard from CSV')
    parser.add_argument('csv', help='Path to suppliers CSV file')
    parser.add_argument('--dashboard', default='humanoid-supplier-dashboard.html',
                        help='Path to dashboard HTML (default: humanoid-supplier-dashboard.html)')
    args = parser.parse_args()

    csv_path  = Path(args.csv)
    html_path = Path(args.dashboard)

    if not csv_path.exists():
        print(f"❌  CSV not found: {csv_path}")
        sys.exit(1)
    if not html_path.exists():
        print(f"❌  Dashboard not found: {html_path}")
        print(f"    Put both files in the same folder, or pass --dashboard path/to/file.html")
        sys.exit(1)

    print(f"📖  Reading {csv_path.name} ...")
    rows = parse_csv(csv_path)
    cats = sorted(set(r['category'] for r in rows))
    matched = sum(1 for r in rows if r['price_usd'] > 0 and r['lead_time_weeks'] > 0)

    print(f"✅  {len(rows)} suppliers · {len(cats)} categories")
    print(f"    Scoring: {matched} research-matched · {len(rows)-matched} heuristic")

    print(f"🔧  Patching {html_path.name} ...")
    if patch_html(html_path, rows):
        size_kb = html_path.stat().st_size // 1024
        print(f"✅  Done — {html_path.name} updated in place ({size_kb} KB)")
        print(f"    Open {html_path.name} in Chrome to see the latest data.")
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
