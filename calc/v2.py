"""본문 v2 분석 — 좁은 수요 정의(투입 후보 출동) 본분석, 3단 비교안, 용량 민감도, 표본 외 검증. 결과 result_v2.json"""
import numpy as np, pandas as pd, json
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix
import model as M, cap as C
from geo import norm_unit

T, U, S, ns, nu, HQ, hq_of = M.T, M.U, M.S, M.ns, M.nu, M.HQ, M.hq_of
W0 = C.cap_W()                                     # 584 (τ 1.5h, ρ 10%)

# ---- 수요: 좁은 정의 = 4족 로봇 투입 후보 출동 ----
q = pd.read_csv('q_rescue_2025.csv')
q['unit'] = [norm_unit(a, b) for a, b in zip(q['발생장소_시'], q['발생장소_구'])]
KEEP = {'붕괴': ['지반약화', '건설·철거', '산사태', '폭우'], '누출': ['위험물', '유해화학물질', '생물학 물질', '방사능 물질'],
        '폭발': None, '테러': ['폭발물', '화학', '생물'], '위험물화재': None}
m = np.zeros(len(q), bool)
for t, subs in KEEP.items():
    mm = (q['유형'] == t).values.copy()
    if subs is not None:
        mm &= q['사고원인코드명_사고종별'].isin(subs).values
    m |= mm
qn = q[m].copy()
# 구조활동 기록은 구조대마다 한 줄이다. 같은 장소(시·구·동)·신고시각의 기록을 한 사건으로 묶는다(2026-12-24 정정).
_raw = pd.read_csv('raw/15062386.csv', encoding='cp949', usecols=['접수번호', '신고시각'], dtype=str)
qn = qn.merge(_raw, on='접수번호', how='left'); assert qn['신고시각'].notna().all()
n_rows = len(qn)
qn = qn.sort_values('접수번호').drop_duplicates(['발생장소_시', '발생장소_구', '발생장소_동', '신고년월일', '신고시각']).reset_index(drop=True)
cnt = lambda df: U['unit'].map(df.groupby('unit').size()).fillna(0).values.astype(float)
fire_under = U['fire_under5y'].values / 5
dn = cnt(qn) + fire_under                          # 본분석 수요(연)
db = M.demand()                                    # 넓은 정의(v1) — 민감도
by_type = qn.groupby('유형').size().to_dict()
by_sub = qn.groupby(['유형', '사고원인코드명_사고종별']).size().to_dict()


def cmclp_alloc(d, alloc, W, tcut=30, xmax=2):
    """본부별 대수를 alloc 으로 고정하고 본부 안 위치만 최적화(용량 반영)"""
    pairs = [(j, i) for i in range(nu) for j in np.where(T[:, i] <= tcut)[0] if d[i] > 0]
    nv = ns + len(pairs); c = np.concatenate([np.zeros(ns), [-d[i] for j, i in pairs]])
    nrow = nu + ns + len(HQ); A = lil_matrix((nrow, nv)); lb = [-np.inf] * nrow; ub = [np.inf] * nrow
    for t, (j, i) in enumerate(pairs):
        A[i, ns + t] = 1; A[nu + j, ns + t] = d[i]
    for i in range(nu):
        ub[i] = 1
    for j in range(ns):
        A[nu + j, j] = -W; ub[nu + j] = 0
    for k, h in enumerate(HQ):
        for j in np.where(hq_of == h)[0]:
            A[nu + ns + k, j] = 1
        lb[nu + ns + k] = ub[nu + ns + k] = int(alloc.get(h, 0))
    hi = np.concatenate([np.full(ns, xmax), np.ones(len(pairs))])
    res = milp(c, constraints=LinearConstraint(csr_matrix(A), lb, ub),
               integrality=np.concatenate([np.ones(ns), np.zeros(len(pairs))]), bounds=Bounds(np.zeros(nv), hi),
               options={'time_limit': 180, 'mip_rel_gap': 1e-4})
    return np.round(res.x[:ns]).astype(int)


def alloc_of(x):
    return pd.Series(x).groupby(hq_of).sum().to_dict()


def cov(x, d, W, tcut=30):
    return C.solve_cmclp(d, W=W, fixed=x, tcut=tcut)[1]


def mean_t(x, d):
    sel = np.repeat(np.arange(ns), x)
    return round(float((d * T[sel].min(0)).sum() / d.sum()), 1)


def out30(x, d, W):
    return round(float(d.sum() * (1 - cov(x, d, W) / 100)))


def same_unit_dup(x):
    """같은 시군구 안 로봇이 2대 이상 놓인 경우 수(소방서→가장 가까운 시군구 기준)"""
    home = np.argmin(T, axis=1)
    s = pd.Series(np.repeat(home, x)).value_counts()
    return int((s[s > 1] - 1).sum())


def plans(d, W):
    xb1 = C.counts_from_sel(M.baseline_equal(d))                     # B1 행정형 균등(위치: 자기 관할 수요 큰 소방서)
    xb1f = cmclp_alloc(d, alloc_of(xb1), W)                           # B1F 균등 배분 + 시도 안 위치 최적
    xb2 = C.counts_from_sel(M.baseline_prop(d))
    xb2f = cmclp_alloc(d, alloc_of(xb2), W)                           # B2F 수요 비례 배분 + 시도 안 위치 최적
    xun = C.counts_from_sel(M.solve_mclp(d, 40, 30, min_per_hq=1)[0])  # 용량 무시 MCLP
    x4 = C.solve_cmclp(d, W=W)[0]                                      # M4 전국 최적(용량, 본부 최소 1)
    x4n = C.solve_cmclp(d, W=W, min_per_hq=0)[0]                       # 본부 최소 1대 제약 없음
    return {'B1_균등': xb1, 'B1F_균등+시도안최적': xb1f, 'B2F_비례+시도안최적': xb2f, 'MCLP_용량무시': xun,
            'M4_전국최적': x4, 'M4_제약없음': x4n}


if __name__ == '__main__':
    out = {'demand': {'narrow_total': round(float(dn.sum()), 1), 'narrow_rescue': int(len(qn)), 'fire_under_per_yr': round(float(fire_under.sum()), 1),
                      'by_type': by_type, 'by_sub': {f'{a}|{b}': v for (a, b), v in by_sub.items()},
                      'broad_total': round(float(db.sum()), 1), 'per_robot_per_day_narrow': round(float(dn.sum()) / 40 / 365, 2)}}

    # ---- 본분석: 좁은 정의, W0 ----
    P = plans(dn, W0)
    tab = {}
    for k, x in P.items():
        tab[k] = {'cov30': cov(x, dn, W0), 'mean_t': mean_t(x, dn), 'out30_calls': out30(x, dn, W0),
                  'robots_hq': {h: int(v) for h, v in alloc_of(x).items() if v}, 'dup_same_unit': same_unit_dup(x),
                  'two_at_one_station': int((x >= 2).sum())}
    out['main'] = tab
    out['M4_sel'] = [f"{S['본부'][j]} {S['소방서'][j]}" + (' ×2' if P['M4_전국최적'][j] > 1 else '') for j in np.where(P['M4_전국최적'] > 0)[0]]
    out['B1F_sel'] = [f"{S['본부'][j]} {S['소방서'][j]}" + (' ×2' if P['B1F_균등+시도안최적'][j] > 1 else '') for j in np.where(P['B1F_균등+시도안최적'] > 0)[0]]
    c1, cf, c4 = tab['B1_균등']['cov30'], tab['B1F_균등+시도안최적']['cov30'], tab['M4_전국최적']['cov30']
    out['decomp'] = {'total_gain': round(c4 - c1, 1), 'within_province': round(cf - c1, 1), 'between_province': round(c4 - cf, 1)}

    # ---- 대수: M4가 B1·B1F 수준에 닿는 최소 대수 ----
    need = {}
    for target_name, target in (('B1', c1), ('B1F', cf)):
        for p in range(18, 41):
            if C.solve_cmclp(dn, p=p, W=W0, time_limit=60)[1] >= target:
                need[target_name] = p; break
    out['robots_needed'] = need

    # ---- 용량 민감도(ρ) ----
    sens = []
    for rho in (0.02, 0.05, 0.10, 0.20, None):
        W = C.cap_W(1.5, rho) if rho else 1e9
        Pw = {'B1': C.counts_from_sel(M.baseline_equal(dn))}
        Pw['B1F'] = cmclp_alloc(dn, alloc_of(Pw['B1']), W)
        Pw['M4'] = C.solve_cmclp(dn, W=W, time_limit=120)[0]
        sens.append({'rho': rho, 'W': round(W) if rho else '무제한', **{k: cov(x, dn, W) for k, x in Pw.items()}})
    out['rho_sens'] = sens

    # ---- 시간 기준 민감도 ----
    tsens = []
    for tc in (20, 30, 45):
        xb1 = C.counts_from_sel(M.baseline_equal(dn))
        xbf = cmclp_alloc(dn, alloc_of(xb1), W0, tcut=tc)
        x4 = C.solve_cmclp(dn, W=W0, tcut=tc, time_limit=120)[0]
        tsens.append({'T': tc, 'B1': cov(xb1, dn, W0, tc), 'B1F': cov(xbf, dn, W0, tc), 'M4': cov(x4, dn, W0, tc)})
    out['t_sens'] = tsens

    # ---- 넓은 정의(v1)로도 순서가 같은가 ----
    Pb = plans(db, W0)
    out['broad'] = {k: cov(x, db, W0) for k, x in Pb.items() if k in ('B1_균등', 'B1F_균등+시도안최적', 'M4_전국최적')}

    # ---- 표본 외 검증: 2025 상반기 출동으로 배치 → 하반기 출동으로 평가 (반기 용량 W/2) ----
    h1 = qn[qn['신고년월일'] < '2025-07-01']; h2 = qn[qn['신고년월일'] >= '2025-07-01']
    d1 = cnt(h1) + fire_under / 2; d2 = cnt(h2) + fire_under / 2
    Wh = W0 / 2
    x1b = C.counts_from_sel(M.baseline_equal(d1))
    x1f = cmclp_alloc(d1, alloc_of(x1b), Wh)
    x14 = C.solve_cmclp(d1, W=Wh, time_limit=120)[0]
    oracle = C.solve_cmclp(d2, W=Wh, time_limit=120)[1]
    r = np.corrcoef(cnt(h1), cnt(h2))[0, 1]
    out['oos'] = {'n_h1': int(len(h1)), 'n_h2': int(len(h2)), 'corr_h1_h2_by_unit': round(float(r), 2),
                  'B1': cov(x1b, d2, Wh), 'B1F': cov(x1f, d2, Wh), 'M4': cov(x14, d2, Wh), 'oracle_h2': oracle}

    # ---- 30분 밖으로 남는 곳, 해상 구간 의심 ----
    sel4 = np.repeat(np.arange(ns), P['M4_전국최적'])
    tmin = T[sel4].min(0)
    Uo = U.assign(d=dn, tmin=tmin.round(1))
    out['uncovered_top'] = Uo[(Uo.tmin > 30) & (Uo.d > 0)].sort_values('d', ascending=False)[['unit', 'd', 'tmin']].head(12).values.tolist()
    out['over_120min_units'] = Uo[Uo.tmin > 120][['unit', 'd', 'tmin']].values.tolist()

    json.dump(out, open('result_v2.json', 'w'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    print(json.dumps({k: out[k] for k in ('demand', 'decomp', 'robots_needed', 'rho_sens', 't_sens', 'broad', 'oos')}, ensure_ascii=False, indent=0, default=str)[:4000])
    print(pd.DataFrame({k: {kk: vv for kk, vv in v.items() if kk != 'robots_hq'} for k, v in tab.items()}).T.to_string())
    print('over120', out['over_120min_units'])
