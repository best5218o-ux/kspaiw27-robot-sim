"""시군구 수요 단위·소방서 좌표 만들기 (Nominatim, 1.1초 간격, 결과 캐시)"""
import pandas as pd, re, json, os, time, subprocess, urllib.parse

CACHE = 'geocache.json'
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def nom(q):
    if q in cache:
        return cache[q]
    u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
        {'q': q, 'format': 'json', 'limit': 1, 'countrycodes': 'kr', 'accept-language': 'ko'})
    out = subprocess.run(['curl', '-s', '-m', '30', '-A', 'fire-robot-siting-research/1.0', u],
                         capture_output=True, text=True).stdout
    time.sleep(1.1)
    try:
        j = json.loads(out)
        res = [float(j[0]['lat']), float(j[0]['lon']), j[0].get('display_name', '')[:80]] if j else None
    except Exception:
        res = None
    cache[q] = res
    json.dump(cache, open(CACHE, 'w'), ensure_ascii=False)
    return res


def norm_unit(sido, sgg):
    sido = str(sido).strip(); sgg = str(sgg).strip()
    if sgg in ('', 'nan'):
        return sido + '|' + sido
    m = re.match(r'^(\S+?시)\s*\S+구$', sgg)       # 일반시의 구 → 시로 합침 (띄어쓰기 없는 표기 포함)
    if m:
        sgg = m.group(1)
    sgg = {'여주군': '여주시', '김해군': '김해시', '청원군': '청주시'}.get(sgg, sgg)
    return sido + '|' + sgg


if __name__ == '__main__':
    q = pd.read_csv('q_rescue_2025.csv')
    q['unit'] = [norm_unit(a, b) for a, b in zip(q['발생장소_시'], q['발생장소_구'])]
    f = pd.read_csv('q_fire_2020_2024.csv')
    f['unit'] = [norm_unit(a, b) for a, b in zip(f['시도'], f['시군구'])]
    t = pd.read_csv('raw/15081955.csv', encoding='utf-8')
    t = t[t['터널연장'] >= 1000].copy()
    t['unit'] = [norm_unit(a, b) for a, b in zip(t['시도명'], t['시군구명'])]
    units = sorted(set(q['unit']) | set(f['unit']) | set(t['unit']))
    print('units', len(units))
    rows = []
    for u in units:
        sido, sgg = u.split('|')
        g = nom(f'{sido} {sgg}') if sgg != sido else nom(sido)
        if g is None:
            g = nom(sgg)
        rows.append({'unit': u, 'sido': sido, 'sgg': sgg, 'lat': g[0] if g else None, 'lon': g[1] if g else None,
                     'geo': g[2] if g else ''})
    U = pd.DataFrame(rows)
    U['rescue25'] = U['unit'].map(q.groupby('unit').size()).fillna(0).astype(int)
    for k in ['붕괴', '누출', '폭발', '테러', '위험물화재']:
        U['r_' + k] = U['unit'].map(q[q['유형'] == k].groupby('unit').size()).fillna(0).astype(int)
    U['fire5y'] = U['unit'].map(f.groupby('unit').size()).fillna(0).astype(int)
    U['fire_under5y'] = U['unit'].map(f[~f['장소소분류'].isin(['창고, 물품저장소', '냉장, 냉동창고'])].groupby('unit').size()).fillna(0).astype(int)
    U['tunnel1k'] = U['unit'].map(t.groupby('unit').size()).fillna(0).astype(int)
    U['tunnel1k_km'] = U['unit'].map(t.groupby('unit')['터널연장'].sum() / 1000).fillna(0).round(1)
    U.to_csv('units.csv', index=False)
    print(U[['rescue25', 'fire5y', 'fire_under5y', 'tunnel1k']].sum().to_dict(), 'no geo:', U['lat'].isna().sum())

    s = pd.read_csv('raw/15048243.csv', encoding='cp949')
    out = []
    for _, r in s.iterrows():
        addr = str(r['주소']).replace('전남광주특별시', '광주광역시')
        base = re.sub(r'\s*\(.*\)$', '', addr)
        g = nom(base)
        how = 'road'
        if g is None:
            m = re.search(r'\(([^,)]+)', addr)
            parts = base.split()
            if m:
                g = nom(' '.join(parts[:2]) + ' ' + m.group(1)); how = 'dong'
        if g is None:
            g = nom(' '.join(base.split()[:2])); how = 'sgg'
        out.append({'본부': r['본부명'], '소방서': r['소방서'], '주소': addr, 'lat': g[0] if g else None,
                    'lon': g[1] if g else None, 'how': how if g else 'none'})
    S = pd.DataFrame(out)
    S.to_csv('stations.csv', index=False)
    print('stations', len(S), S['how'].value_counts().to_dict())
