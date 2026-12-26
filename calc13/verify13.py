"""공개한 자료만으로 논문의 핵심 수치를 다시 계산한다. sim14.c, sim.js와 따로 쓴 코드이며 표준 라이브러리만 쓴다.
사건을 시각 순서로 꺼내는 대기열로 화재마다 판단을 이어 간다. 실행: python3 verify13.py"""
import json,math,heapq,os,sys
H=os.path.dirname(os.path.abspath(__file__)); L=lambda f,p:json.loads(open(os.path.join(H,'..',f),encoding='utf-8').read()[len(p):].rstrip().rstrip(';'))
D=L('data10.js','window.D='); P=L('prob.js','window.PRB='); O=json.load(open(os.path.join(H,'out13.json'))); V=D['ev']; N=len(V['t'])
G,Z=[math.log(x) for x in P['G']],[math.log(x) for x in P['HZ']]; dec=lambda s,j:((ord(s[2*j])-35)*90+ord(s[2*j+1])-35)/8000
start=[0]
for c in P['lc']: start.append(start[-1]+c)
def interp(x,g,f):
    if x<=g[0]: return f(0)
    if x>=g[-1]: return f(len(g)-1)
    lo,hi=0,len(g)-1
    while hi-lo>1:
        m=(lo+hi)//2
        if g[m]<=x: lo=m
        else: hi=m
    u=(x-g[lo])/(g[hi]-g[lo]); return f(lo)*(1-u)+f(hi)*u
call=lambda i,t:interp(math.log(max(t,7)),G,lambda k:dec(P['s'],i*len(G)+k)); field=lambda i,k,h:interp(math.log(h),Z,lambda z:dec(P['q'],(start[i]+k-1)*len(Z)+z))
col=[{j:c for c,j in enumerate(a)} for a in D['hqb']]
def minutes(i,j):
    if j==V['own'][i] and V['ov'][i]>=0: return V['ov'][i]/1e4
    x=D['X'][V['g'][i]].get(str(V['h'][i])); x=x[col[V['h'][i]][j]] if x else -1
    return None if x<0 else x/1000*V['mu'][i]/1e6
def simulate(sites,rule,lam=None,limit=None,setup=5,charge=120):
    team={}
    for r,j in enumerate(sites): team.setdefault(D['b']['h'][j],[]).append((r,j))
    free=[-1e18]*len(sites); q=[(V['t'][i]+V['dep'][i],i,0) for i in range(N)]; heapq.heapify(q); got=set(); trips=again=0; road=0.
    while q:
        now,i,k=heapq.heappop(q); since=now-V['t'][i]; end=min(V['out'][i],2880)
        if k and (not V['ok'][i] or end<=since): continue
        best=None
        for r,j in team.get(V['h'][i],[]):
            if free[r]<=now:
                m=minutes(i,j)
                if m is not None and (best is None or m<best[0]): best=(m,r,j)
        go=False
        if best:
            m,r,j=best; mine=j==V['own'][i] and not k
            if rule=='fixed': go=mine or m<=limit
            else: go=mine or (field(i,k,m+setup) if k else call(i,since+m+setup))>=lam[V['h'][i]]*m
        if not go:
            if rule=='ai' and k<P['lc'][i]: heapq.heappush(q,(V['t'][i]+max(max(V['crew'][i],V['dep'][i])+5*(k+1),V['dep'][i]),i,k+1))
            continue
        trips+=1; again+=k>0
        if V['ok'][i] and since+m+setup<end: got.add(i); free[r]=V['t'][i]+end+m+charge; road+=2*m
        else: b=min(max(end-since,0),m); free[r]=V['t'][i]+max(end,since)+b; road+=2*b
    ok=[i for i in range(N) if V['ok'][i]]; lg=[i for i in ok if V['out'][i]>=60]; sh=[i for i in ok if V['out'][i]<60]; pc=lambda a:100*sum(i in got for i in a)/len(a)
    return dict(출동=trips,재판단=again,주행=road/60,전체=pc(ok),긴=pc(lg),짧은=pc(sh))
S=D['plan']; A=D['lam']; T=O['TB']; bad=0
C=[('제안|20',S['new'],dict(rule='fixed',limit=20)),('제안|한번',S['new'],dict(rule='once',lam=A['once']['new']['20'])),('제안|AI',S['new'],dict(rule='ai',lam=A['ai']['new']['20'])),('특수|20',S['special'],dict(rule='fixed',limit=20)),('특수|AI',S['special'],dict(rule='ai',lam=A['ai']['special']['20'])),('기존|20',S['mclp'],dict(rule='fixed',limit=20)),('기존|AI',S['mclp'],dict(rule='ai',lam=A['ai']['mclp']['20']))]
for n,s,k in C:
    r=simulate(s,**k); w=T[n]; g=[abs(r['출동']-w['출동'])<=3,abs(r['재판단']-w['재판단'])<=3,abs(r['주행']-w['주행'])<=2]+[abs(r[m]-w[m])<=.06 for m in ('전체','긴','짧은')]; bad+=g.count(False); print(n,{a:round(b,2) for a,b in r.items()},'일치' if all(g) else ('다름',w))
for b in ('5.0','10.0','15.0','30.0','60.0'):
    k=str(int(float(b)))
    for n,x in (('고정',dict(rule='fixed',limit=float(b))),('AI',dict(rule='ai',lam=A['ai']['new'][k]))):
        r=simulate(S['new'],**x); w=O['예산'][b][n]; g=all(abs(r[m]-w[m])<=.06 for m in ('전체','긴','짧은')) and abs(r['주행']-w['주행'])<=2; bad+=not g; print('예산',b,n,{a:round(c,2) for a,c in r.items()},'일치' if g else ('다름',w))
print('다른 값',bad); sys.exit(bad>0)
