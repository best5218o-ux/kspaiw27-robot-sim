"""원고의 두 값을 공개 자료(data10.js, prob.js)만으로 다시 계산한다.
1) 소방대 도착 5분 뒤에도 꺼지지 않은 화재에서, 1시간 이상 지속될 화재를 가려내는 AUC (신고 정보만 / 현장 보고까지)
2) 그림 1(b): 화재 한 건에서 가장 가까운 로봇의 예상 활동시간(식 (1)의 좌변)과 필요한 활동시간이 시간에 따라 달라지는 모습
실행: python3 calc14/auc14.py"""
import json, math, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = json.loads(open(R + '/data10.js', encoding='utf-8').read().split('=', 1)[1].strip().rstrip(';'))
P = json.loads(open(R + '/prob.js', encoding='utf-8').read().split('=', 1)[1].strip().rstrip(';'))
E, G, H = D['ev'], [math.log(x) for x in P['G']], [math.log(x) for x in P['HZ']]
st = [0]
for x in P['lc']: st.append(st[-1] + x)
dc = lambda s, j: ((ord(s[2*j]) - 35) * 90 + ord(s[2*j+1]) - 35) / 8000
def ip(x, xs, f):
    if x <= xs[0]: return f(0)
    if x >= xs[-1]: return f(len(xs) - 1)
    k = 1
    while xs[k] < x: k += 1
    u = (x - xs[k-1]) / (xs[k] - xs[k-1]); return f(k-1) * (1-u) + f(k) * u
call = lambda i, t: ip(math.log(max(t, 7)), G, lambda k: dc(P['s'], i * len(G) + k))            # 신고 때: t분에 아직 탈 확률
field = lambda i, k, h: ip(math.log(h), H, lambda z: dc(P['q'], (st[i] + k - 1) * len(H) + z))   # k번째 현장 보고 뒤: h분 뒤에도 탈 확률
def auc(s, y):
    o = sorted(range(len(s)), key=lambda i: s[i]); r = [0.] * len(s); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and s[o[j+1]] == s[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    n1 = sum(y); return (sum(a for a, b in zip(r, y) if b) - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))
def crew(i): return max(E['crew'][i], E['dep'][i])
def table(k):
    a, b, y = [], [], []
    for i in range(len(E['t'])):
        t = crew(i) + 5 * k
        if not E['ok'][i] or P['lc'][i] < k or t >= 58: continue
        a.append(call(i, 60.) / max(call(i, t), 1e-6)); b.append(field(i, k, 60. - t)); y.append(E['out'][i] >= 60)
    return len(y), sum(y), round(auc(a, y), 4), round(auc(b, y), 4)
def work(i, d, setup=5., stair=.1, battery=90):
    """[신고 후 분, 그때 판단한 예상 활동시간(분)] 목록. d: 가장 가까운 로봇의 편도 주행시간(분)"""
    up = d + setup + E['sf'][i] * 5.27046 / stair / 60; n = battery // 10; out = []
    for k in range(P['lc'][i] + 1):
        t = crew(i) + 5 * k if k else E['dep'][i]; p = [field(i, k, up + 10 * u) if k else call(i, t + up + 10 * u) for u in range(n + 1)]
        out.append((t, 10 * (sum(p) - (p[0] + p[-1]) / 2)))
    return out
if __name__ == '__main__':
    print('소방대 도착 뒤 분: 화재 수, 60분 이상, AUC(신고 정보만), AUC(현장 보고까지)')
    for k in (1, 2, 4, 6): print(5 * k, table(k))
    i = 8884; h = E['h'][i]; g = E['g'][i]; here = [j for j in D['plan']['new'] if D['b']['h'][j] == h]
    d = min(D['X'][g][str(h)][D['hqb'][h].index(j)] / 1000 * E['mu'][i] / 1e6 for j in here); lam = D['lam']['ai']['new']['20']
    print(D['g']['n'][g], D['pl'][E['pl'][i]], '초진', E['ctl'][i], '완진', E['out'][i], '가장 가까운 로봇 편도', round(d, 1), '필요한 활동시간', round(lam * d, 1)); print([(round(t), round(w, 1)) for t, w in work(i, d)][:14])
