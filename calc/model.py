"""4족보행로봇 40대 배치 — MCLP(최대커버리지)·p-median·형평 제약, 비교안 B1·B2 (scipy HiGHS)"""
import pandas as pd, numpy as np, json, sys
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix

S = pd.read_csv('stations.csv'); U = pd.read_csv('units.csv')
T = np.load('tt_min.npy')                       # [소방서, 수요단위] 분
ns, nu = T.shape
FIRE_YEARS = 5


def demand(w_rescue=1.0, w_fire=1.0, w_tunnel=0.0):
    d = w_rescue * U['rescue25'].values + w_fire * U['fire5y'].values / FIRE_YEARS + w_tunnel * U['tunnel1k'].values
    return d.astype(float)


# 본부(18) ↔ 소방서
HQ = sorted(S['본부'].unique())
hq_of = S['본부'].values


def solve_mclp(d, p=40, tcut=30, min_per_hq=0, time_limit=120):
    """x_j(소방서 j 배치 0/1), y_i(수요 i 커버 0/1). max Σ d_i y_i"""
    cover = T <= tcut                             # [j,i]
    nv = ns + nu
    c = np.concatenate([np.zeros(ns), -d])
    rows = []
    A = lil_matrix((nu + 1 + (len(HQ) if min_per_hq else 0), nv))
    lb, ub = [], []
    for i in range(nu):                           # y_i - Σ_{j covers i} x_j ≤ 0
        A[i, ns + i] = 1
        for j in np.where(cover[:, i])[0]:
            A[i, j] = -1
        lb.append(-np.inf); ub.append(0)
    A[nu, :ns] = 1; lb.append(p); ub.append(p)  # Σ x_j = p
    if min_per_hq:
        for k, h in enumerate(HQ):
            for j in np.where(hq_of == h)[0]:
                A[nu + 1 + k, j] = 1
            lb.append(min_per_hq); ub.append(np.inf)
    res = milp(c, constraints=LinearConstraint(csr_matrix(A), lb, ub), integrality=np.ones(nv),
               bounds=Bounds(0, 1), options={'time_limit': time_limit, 'mip_rel_gap': 1e-4})
    x = np.round(res.x[:ns]).astype(int)
    return np.where(x == 1)[0], res


def solve_pmedian(d, p=40, cand=None, time_limit=300):
    """min Σ d_i t_ij z_ij — 후보 소방서·이웃 축소로 크기 줄임"""
    cand = np.arange(ns) if cand is None else np.asarray(cand)
    K = 25                                         # 수요마다 가까운 후보 25곳만 할당 후보
    idx = np.argsort(T[cand], axis=0)[:K]          # [K, nu]
    pairs = [(int(cand[idx[k, i]]), i) for i in range(nu) for k in range(K)]
    m = len(cand); npair = len(pairs)
    col_x = {int(j): t for t, j in enumerate(cand)}
    nv = m + npair
    c = np.concatenate([np.zeros(m), [d[i] * T[j, i] for j, i in pairs]])
    A = lil_matrix((nu + npair + 1, nv)); lb = []; ub = []
    for t, (j, i) in enumerate(pairs):
        A[i, m + t] = 1
    for i in range(nu):
        lb.append(1); ub.append(1)               # 각 수요 한 곳에 할당
    for t, (j, i) in enumerate(pairs):            # z ≤ x
        A[nu + t, m + t] = 1; A[nu + t, col_x[j]] = -1; lb.append(-np.inf); ub.append(0)
    A[nu + npair, :m] = 1; lb.append(p); ub.append(p)
    integ = np.concatenate([np.ones(m), np.zeros(npair)])
    res = milp(c, constraints=LinearConstraint(csr_matrix(A), lb, ub), integrality=integ, bounds=Bounds(0, 1),
               options={'time_limit': time_limit, 'mip_rel_gap': 1e-3})
    x = np.round(res.x[:m]).astype(int)
    return cand[np.where(x == 1)[0]], res


def evaluate(sel, d):
    sel = np.asarray(sel)
    tmin = T[sel].min(axis=0)
    tot = d.sum()
    hq_cnt = pd.Series(hq_of[sel]).value_counts()
    return {
        'n': int(len(sel)),
        'cov30': round(100 * d[tmin <= 30].sum() / tot, 1),
        'cov45': round(100 * d[tmin <= 45].sum() / tot, 1),
        'cov60': round(100 * d[tmin <= 60].sum() / tot, 1),
        'mean_t': round(float((d * tmin).sum() / tot), 1),
        'p90_t': round(float(np.quantile(np.repeat(tmin, np.maximum(1, np.round(d).astype(int))), 0.9)), 1),
        'max_t_demand': round(float(tmin[d > 0].max()), 1),
        'hq_zero': int(len(HQ) - (hq_cnt > 0).sum()),
    }


def baseline_equal(d, p=40):
    """B1 시도 균등형: 18개 본부에 2대씩(36) + 수요 상위 4개 본부에 1대씩. 본부 안에서는 자기 시군구 수요가 큰 소방서부터"""
    own = np.array([d[np.argmin(T[j])] for j in range(ns)])   # 소방서가 가장 빨리 닿는 수요단위(자기 관할 근사)의 수요
    hq_d = {h: d[[U.index[k] for k in range(nu) if True]].sum() for h in HQ}
    # 본부 수요 = 그 본부 소방서들이 가장 가까운 수요단위 합
    nearest_station = np.argmin(T, axis=0)
    hq_d = pd.Series(d).groupby(hq_of[nearest_station]).sum()
    alloc = {h: 2 for h in HQ}
    for h in hq_d.sort_values(ascending=False).index[:p - 2 * len(HQ)]:
        alloc[h] += 1
    sel = []
    for h, k in alloc.items():
        js = np.where(hq_of == h)[0]
        sel += list(js[np.argsort(-own[js], kind='stable')][:k])
    return np.array(sel)


def baseline_prop(d, p=40):
    """B2 수요 비례형: 본부별 수요에 비례(최대잉여법, 최소 1대) + 본부 안 자기 관할 수요 큰 소방서부터"""
    own = np.array([d[np.argmin(T[j])] for j in range(ns)])
    nearest_station = np.argmin(T, axis=0)
    hq_d = pd.Series(d).groupby(hq_of[nearest_station]).sum().reindex(HQ).fillna(0)
    alloc = {h: 1 for h in HQ}
    rest = p - len(HQ)
    q = hq_d / hq_d.sum() * rest
    base = np.floor(q).astype(int)
    for h in HQ:
        alloc[h] += int(base[h])
    for h in (q - base).sort_values(ascending=False).index[:rest - int(base.sum())]:
        alloc[h] += 1
    sel = []
    for h, k in alloc.items():
        js = np.where(hq_of == h)[0]
        sel += list(js[np.argsort(-own[js], kind='stable')][:min(k, len(js))])
    return np.array(sel)


if __name__ == '__main__':
    d = demand()
    out = {'demand_total_per_year': round(float(d.sum()), 1)}
    plans = {}
    plans['B1_시도균등'] = baseline_equal(d)
    plans['B2_수요비례'] = baseline_prop(d)
    sel, r = solve_mclp(d, 40, 30); plans['M1_MCLP30'] = sel; out['M1_status'] = r.message
    sel, r = solve_mclp(d, 40, 30, min_per_hq=1); plans['M2_MCLP30_형평'] = sel; out['M2_status'] = r.message
    sel, r = solve_pmedian(d, 40); plans['M3_pmedian'] = sel; out['M3_status'] = r.message
    res = {k: evaluate(v, d) for k, v in plans.items()}
    out['plans'] = res
    out['sel'] = {k: [S['본부'][j] + ' ' + S['소방서'][j] for j in v] for k, v in plans.items()}
    json.dump(out, open('result_main.json', 'w'), ensure_ascii=False, indent=1)
    print(pd.DataFrame(res).T.to_string())
    for k, v in out.items():
        if k.endswith('status'):
            print(k, v)
