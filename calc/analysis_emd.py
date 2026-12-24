"""본문 v4 분석 — 수요를 읍면동 수요점(약 2,000곳)으로 풀어 다시 계산 (1차 독립 심사 M1: 시군구 집계 오차)
수요점: emd_points.csv(구조출동, 읍면동 좌표) + 시군구 중심의 지하시설 화재(연 30건)
주행시간: tt_emd_min.npy [소방서 242, 수요점 P] (osrm_emd.py)
B1(시도 균등 규칙)·중복금지 기준·M4 대수 기준 순진 배치는 규칙이므로 시군구 판(model.py)의 정의를 그대로 쓰고, 평가만 수요점에서 한다.
결과: result_emd.json"""
import sys, json, numpy as np, pandas as pd, time
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix
sys.argv = ['x']
import model as M, cap as C, v2 as V

S, HQ, hq_of, ns = M.S, M.HQ, M.hq_of, M.ns
W0 = V.W0
E = pd.read_csv('emd_points.csv')
qn = V.qn.copy(); qn['emd'] = qn['발생장소_동'].fillna('').astype(str).str.strip()
qn['gu'] = qn['발생장소_구'].astype(str).where(qn['발생장소_구'].astype(str) != 'nan', '')
key = lambda df: df['unit'] + '|' + df['emd'].astype(str)
E['k'] = E['unit'] + '|' + E['emd'].fillna('').astype(str)
pid = {k: i for i, k in enumerate(E['k'])}
qn['pt'] = key(qn.assign(emd=qn['emd'])).map(pid)
assert qn['pt'].notna().all(), qn[qn['pt'].isna()].head()
U = M.U
fu = U['fire_under5y'].values / 5                      # 지하시설 화재(연) — 시군구 중심점
fu_idx = np.where(fu > 0)[0]
P_r = len(E); P = P_r + len(fu_idx)
TP = np.load('tt_emd_min.npy')                          # [ns, P]
assert TP.shape == (ns, P), TP.shape
TP = np.where(np.isnan(TP), 999, TP)

def dvec(sub, fire_scale=1.0):
    d = np.zeros(P); c = sub.groupby('pt').size()
    d[c.index.astype(int)] = c.values
    d[P_r:] = fu[fu_idx] * fire_scale
    return d
dP = dvec(qn)

def solve(d, p=40, W=W0, tcut=30, min_per_hq=1, xmax=2, fixed=None, alloc=None, time_limit=300):
    """용량 제약 MCLP (수요점). fixed: 배치 고정 평가(LP). alloc: 본부별 대수 고정."""
    ii = np.where(d > 0)[0]
    jj_list = [np.where(TP[:, i] <= tcut)[0] for i in ii]
    pr_i = np.concatenate([np.full(len(j), i) for i, j in zip(ii, jj_list)]) if ii.size else np.array([], int)
    pr_j = np.concatenate(jj_list) if ii.size else np.array([], int)
    npair = len(pr_i); nv = ns + npair
    c = np.concatenate([np.zeros(ns), -d[pr_i]])
    rows, cols, vals, lb, ub = [], [], [], [], []
    r = 0
    # Σ_j z_ij ≤ 1 (수요점별)
    imap = {i: k for k, i in enumerate(ii)}
    rows += [imap[i] for i in pr_i]; cols += list(ns + np.arange(npair)); vals += [1] * npair
    lb += [-np.inf] * len(ii); ub += [1] * len(ii); r = len(ii)
    # Σ_i d_i z_ij - W x_j ≤ 0
    rows += list(r + pr_j); cols += list(ns + np.arange(npair)); vals += list(d[pr_i])
    rows += list(r + np.arange(ns)); cols += list(range(ns)); vals += [-W] * ns
    lb += [-np.inf] * ns; ub += [0] * ns; r += ns
    integ = np.concatenate([np.ones(ns), np.zeros(npair)])
    lo = np.zeros(nv); hi = np.concatenate([np.full(ns, xmax), np.ones(npair)])
    if fixed is not None:
        lo[:ns] = hi[:ns] = fixed; integ[:] = 0
    else:
        rows += [r] * ns; cols += list(range(ns)); vals += [1] * ns; lb.append(p); ub.append(p); r += 1
        for k, h in enumerate(HQ):
            js = np.where(hq_of == h)[0]
            rows += [r] * len(js); cols += list(js); vals += [1] * len(js)
            if alloc is not None:
                v = int(alloc.get(h, 0)); lb.append(v); ub.append(v)
            else:
                lb.append(min_per_hq); ub.append(np.inf)
            r += 1
    A = coo_matrix((vals, (rows, cols)), shape=(r, nv)).tocsr()
    res = milp(c, constraints=LinearConstraint(A, lb, ub), integrality=integ, bounds=Bounds(lo, hi),
               options={'time_limit': time_limit, 'mip_rel_gap': 1e-3})
    x = np.round(res.x[:ns]).astype(int)
    load = np.bincount(pr_j, weights=d[pr_i] * res.x[ns:], minlength=ns)
    return x, round(100 * (-res.fun) / d.sum(), 1), load

cov = lambda x, d, W=W0, tcut=30: solve(d, W=W, fixed=x, tcut=tcut)[1]
def mean_t(x, d):
    sel = np.repeat(np.arange(ns), x); return round(float((d * TP[sel].min(0)).sum() / d.sum()), 1)
def reach_dist(x, d, tcut=30):
    sel = np.repeat(np.arange(ns), x); return round(float(100 * d[TP[sel].min(0) <= tcut].sum() / d.sum()), 1)
alloc_of = V.alloc_of

# 시군구 수요(규칙용): 같은 출동을 시군구로 모은 값
dS = V.cnt(qn) + V.fire_under

def central(d, alloc, W=W0):
    """B1C: 본부마다 한 소방서에 집중, 거점은 좌표하강으로 최선"""
    site = {}
    for h in alloc:
        js = np.where(hq_of == h)[0]; site[h] = js[np.argmax([(d * (TP[j] <= 30)).sum() for j in js])]
    build = lambda s: np.bincount(list(s.values()), weights=[alloc[h] for h in s], minlength=ns).astype(int)
    best = cov(build(site), d, W)
    for _ in range(3):
        changed = False
        for h in alloc:
            for j in np.where(hq_of == h)[0]:
                if j == site[h]: continue
                s2 = dict(site); s2[h] = j; v = cov(build(s2), d, W)
                if v > best + 1e-9: best, site, changed = v, s2, True
        if not changed: break
    return build(site), best

if __name__ == '__main__':
    t0 = time.time(); out = {'n_points': int(P), 'n_rescue_points': int(P_r), 'geo_how': E['how'].value_counts().to_dict(),
                             'calls_by_how': {k: int(v) for k, v in E.groupby('how')['n'].sum().items()}}
    xb1 = C.counts_from_sel(M.baseline_equal(dS))
    a_eq = alloc_of(xb1)
    xbf = solve(dP, alloc=a_eq)[0]
    x4 = solve(dP)[0]
    xun = solve(dP, W=1e9)[0]
    xbc, cbc = central(dP, a_eq)
    plans = {'B1': xb1, 'B1C': xbc, 'B1F': xbf, 'M4': x4, 'MCLP_nocap': xun}
    tab = {}
    for k, x in plans.items():
        cv = cov(x, dP)
        tab[k] = {'cov30': cv, 'reach_dist30': reach_dist(x, dP), 'mean_t': mean_t(x, dP),
                  'unreached_calls': round(float(dP.sum() * (1 - cv / 100))), 'hq': {h: int(v) for h, v in alloc_of(x).items() if v}}
    _, _, ld = solve(dP, W=1e9, fixed=xun)
    tab['MCLP_nocap']['max_load_nearest'] = round(float(ld.max()))
    out['main'] = tab; print('main', {k: v['cov30'] for k, v in tab.items()}, round(time.time() - t0), flush=True)
    c1, cf, c4 = tab['B1']['cov30'], tab['B1F']['cov30'], tab['M4']['cov30']
    out['decomp'] = {'total': round(c4 - c1, 1), 'within': round(cf - c1, 1), 'between': round(c4 - cf, 1)}
    # 규칙형 기준(시군구 판 정의 그대로) — 중복금지·M4 대수 순진 배치
    Tg = M.T; home = np.argmin(Tg, axis=1); own = np.array([dS[home[j]] for j in range(ns)])
    def naive(alloc, dedup):
        x = np.zeros(ns, int)
        for h, k in alloc.items():
            js = np.where(hq_of == h)[0]; js = js[np.argsort(-own[js], kind='stable')]; used = set(); n = 0
            for j in js:
                if n >= k: break
                if dedup and home[j] in used: continue
                x[j] += 1; used.add(home[j]); n += 1
            for j in js:
                if n >= k: break
                if x[j] == 0: x[j] += 1; n += 1
        return x
    cd = cov(naive(a_eq, True), dP); cm = cov(naive(alloc_of(x4), False), dP)
    out['dedup_base'] = cd; out['M4alloc_naive'] = cm
    out['decomp_vs_dedup'] = {'within': round(cf - cd, 1), 'between': round(c4 - cf, 1)}
    out['decomp_reverse'] = {'between_first': round(cm - c1, 1), 'within_after': round(c4 - cm, 1)}
    rng = np.random.default_rng(20261221); r = []
    for _ in range(300):
        x = np.zeros(ns, int)
        for h, k in a_eq.items():
            js = np.where(hq_of == h)[0]; x[rng.choice(js, size=min(k, len(js)), replace=False)] += 1
        r.append(cov(x, dP))
    out['random_within'] = {'mean': round(float(np.mean(r)), 1), 'p5': round(float(np.percentile(r, 5)), 1), 'p95': round(float(np.percentile(r, 95)), 1)}
    bw, bb = [], []
    for _ in range(200):
        dd = rng.poisson(dP).astype(float)
        a, b, c = cov(xb1, dd), cov(xbf, dd), cov(x4, dd); bw.append(b - a); bb.append(c - b)
    q = lambda a: [round(float(np.percentile(a, p)), 1) for p in (2.5, 50, 97.5)]
    out['resample_within'] = q(bw); out['resample_between'] = q(bb)
    print('robust', out['dedup_base'], out['random_within'], out['resample_within'], round(time.time() - t0), flush=True)
    need = {}
    for nm, tg in (('B1', c1), ('B1F', cf)):
        for p in range(18, 41):
            if solve(dP, p=p, time_limit=120)[1] >= tg: need[nm] = p; break
    out['robots_needed'] = need
    sens = []
    for rho in (0.05, 0.10, 0.20):
        W = C.cap_W(1.5, rho)
        xf = solve(dP, alloc=a_eq, W=W)[0]; x44 = solve(dP, W=W)[0]
        sens.append({'rho': rho, 'B1': cov(xb1, dP, W), 'B1F': cov(xf, dP, W), 'M4': cov(x44, dP, W)})
    out['rho_sens'] = sens
    ts = []
    for tc in (20, 45):
        xf = solve(dP, alloc=a_eq, tcut=tc)[0]; x44 = solve(dP, tcut=tc)[0]
        ts.append({'T': tc, 'B1': cov(xb1, dP, tcut=tc), 'B1F': cov(xf, dP, tcut=tc), 'M4': cov(x44, dP, tcut=tc)})
    out['t_sens'] = ts
    print('sens', sens, ts, round(time.time() - t0), flush=True)
    mon = pd.to_datetime(qn['신고년월일']).dt.month
    splits = {'H1→H2': (mon <= 6, mon > 6), 'H2→H1': (mon > 6, mon <= 6), 'odd→even': (mon % 2 == 1, mon % 2 == 0), 'even→odd': (mon % 2 == 0, mon % 2 == 1)}
    oos = []
    for nm, (a, b) in splits.items():
        dtr = dvec(qn[a.values], 0.5); dte = dvec(qn[b.values], 0.5); Wh = W0 / 2
        dtrS = V.cnt(qn[a.values]) + V.fire_under / 2
        xb = C.counts_from_sel(M.baseline_equal(dtrS))
        xf = solve(dtr, alloc=alloc_of(xb), W=Wh)[0]; x44 = solve(dtr, W=Wh)[0]
        oos.append({'split': nm, 'B1': cov(xb, dte, Wh), 'B1F': cov(xf, dte, Wh), 'M4': cov(x44, dte, Wh)})
        print(oos[-1], flush=True)
    out['oos'] = oos
    out['sel'] = {k: [f"{S['본부'][j]} {S['소방서'][j]}" + (f' ×{x[j]}' if x[j] > 1 else '') for j in np.where(x > 0)[0]] for k, x in plans.items() if k != 'MCLP_nocap'}
    json.dump(out, open('result_emd.json', 'w'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    np.save('x_emd_plans.npy', np.array([plans[k] for k in ('B1', 'B1C', 'B1F', 'M4', 'MCLP_nocap')]))
    print('done', round(time.time() - t0))
