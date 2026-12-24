"""용량 제약 최대커버리지(CMCLP) — 로봇 1대 연간 감당량 W = ρ_max·8760/τ
x_j: 소방서 j 배치 대수(0~2 정수), z_ij: 수요 i 중 j가 맡는 비율(t_ij ≤ T 인 쌍만)
max Σ d_i z_ij  s.t. Σ_j z_ij ≤ 1,  Σ_i d_i z_ij ≤ W x_j,  Σ x_j = p,  본부별 Σ x_j ≥ 1"""
import numpy as np, pandas as pd, json
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix
import model as M

T, ns, nu, HQ, hq_of = M.T, M.ns, M.nu, M.HQ, M.hq_of


def cap_W(tau_h=1.5, rho=0.10):
    return rho * 8760 / tau_h


def solve_cmclp(d, p=40, tcut=30, W=584, min_per_hq=1, xmax=2, fixed=None, time_limit=180):
    pairs = [(j, i) for i in range(nu) for j in np.where(T[:, i] <= tcut)[0] if d[i] > 0]
    npair = len(pairs)
    nv = ns + npair
    c = np.concatenate([np.zeros(ns), [-d[i] for j, i in pairs]])
    nrow = nu + ns + 1 + len(HQ)
    A = lil_matrix((nrow, nv)); lb = [-np.inf] * nrow; ub = [np.inf] * nrow
    for t, (j, i) in enumerate(pairs):
        A[i, ns + t] = 1                       # Σ_j z_ij ≤ 1
        A[nu + j, ns + t] = d[i]               # Σ_i d_i z_ij - W x_j ≤ 0
    for i in range(nu):
        ub[i] = 1
    for j in range(ns):
        A[nu + j, j] = -W; ub[nu + j] = 0
    A[nu + ns, :ns] = 1; lb[nu + ns] = ub[nu + ns] = p
    for k, h in enumerate(HQ):
        for j in np.where(hq_of == h)[0]:
            A[nu + ns + 1 + k, j] = 1
        lb[nu + ns + 1 + k] = min_per_hq
    lo = np.zeros(nv); hi = np.concatenate([np.full(ns, xmax), np.ones(npair)])
    integ = np.concatenate([np.ones(ns), np.zeros(npair)])
    if fixed is not None:                      # 고정 배치를 같은 기준으로 평가(LP)
        lo[:ns] = hi[:ns] = fixed; integ[:] = 0
        A[nu + ns, :ns] = 0; lb[nu + ns] = -np.inf; ub[nu + ns] = np.inf
        for k in range(len(HQ)):
            lb[nu + ns + 1 + k] = -np.inf
    res = milp(c, constraints=LinearConstraint(csr_matrix(A), lb, ub), integrality=integ, bounds=Bounds(lo, hi),
               options={'time_limit': time_limit, 'mip_rel_gap': 1e-3})
    x = np.round(res.x[:ns]).astype(int)
    z = res.x[ns:]
    load = np.zeros(ns)
    for t, (j, i) in enumerate(pairs):
        load[j] += d[i] * z[t]
    return x, round(100 * (-res.fun) / d.sum(), 1), load, res


def counts_from_sel(sel):
    x = np.zeros(ns, int)
    for j in sel:
        x[j] += 1
    return x


if __name__ == '__main__':
    d = M.demand()
    W = cap_W()
    out = {'W': round(W)}
    xb1 = counts_from_sel(M.baseline_equal(d)); xb2 = counts_from_sel(M.baseline_prop(d))
    xm2 = counts_from_sel(M.solve_mclp(d, 40, 30, min_per_hq=1)[0])
    rows = {}
    for name, x in (('B1_시도균등', xb1), ('B2_수요비례', xb2), ('M2_MCLP형평', xm2)):
        _, cov, load, _ = solve_cmclp(d, W=W, fixed=x)
        rows[name] = {'용량반영_cov30': cov, '최대업무량': round(load.max())}
    x4, cov4, load4, r4 = solve_cmclp(d, W=W)
    rows['M4_용량형평'] = {'용량반영_cov30': cov4, '최대업무량': round(load4.max())}
    out['rows'] = rows; out['M4_status'] = r4.message
    sel4 = np.repeat(np.arange(ns), x4)
    out['M4_plain_eval'] = M.evaluate(sel4, d)
    cnt = pd.Series(hq_of[sel4]).value_counts()
    out['M4_hq'] = cnt.to_dict()
    out['M4_sel'] = [f"{M.S['본부'][j]} {M.S['소방서'][j]}" + (' ×%d' % x4[j] if x4[j] > 1 else '') for j in np.where(x4 > 0)[0]]
    # τ 민감도
    sens = []
    for tau in (1.0, 1.5, 2.0, 3.0):
        Wt = cap_W(tau)
        _, c_opt, _, _ = solve_cmclp(d, W=Wt, time_limit=120)
        _, c_b1, _, _ = solve_cmclp(d, W=Wt, fixed=xb1)
        sens.append({'tau_h': tau, 'W': round(Wt), 'opt': c_opt, 'B1': c_b1, 'gain': round(c_opt - c_b1, 1)})
    out['tau_sens'] = sens
    json.dump(out, open('result_cap.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:5000])
