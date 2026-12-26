"""공개한 자료만으로 논문의 핵심 수치를 다시 계산한다. sim16.c, sim.js와 따로 쓴 코드이며 표준 라이브러리만 쓴다.
사건을 시각 순서로 꺼내는 대기열로 화재마다 판단을 이어 간다. 실행: python3 verify14.py"""
import json,math,heapq,os,sys
H=os.path.dirname(os.path.abspath(__file__)); L=lambda f,p:json.loads(open(os.path.join(H,'..',f),encoding='utf-8').read()[len(p):].rstrip().rstrip(';'))
D=L('data10.js','window.D='); P=L('prob.js','window.PRB='); O=json.load(open(os.path.join(H,'out14.json'),encoding='utf-8')); V=D['ev']; N=len(V['t'])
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
def expected_work(i,k,since,ahead,battery):
    """도달(지금부터 ahead분 뒤)한 때부터 battery분 안에 불이 타고 있을 시간의 기댓값. 10분 간격 사다리꼴 적분"""
    p=[(field(i,k,ahead+10*u) if k else call(i,since+ahead+10*u)) for u in range(round(battery/10)+1)]; return 10*(sum(p)-(p[0]+p[-1])/2)
col=[{j:c for c,j in enumerate(a)} for a in D['hqb']]
def minutes(i,j,slow=1):
    if j==V['own'][i] and V['ov'][i]>=0: return V['ov'][i]/1e4*slow
    x=D['X'][V['g'][i]].get(str(V['h'][i])); x=x[col[V['h'][i]][j]] if x else -1
    return None if x<0 else x/1000*V['mu'][i]/1e6*slow
def simulate(sites,rule,par,setup=5,stair=.1,battery=90,charge=120,slow=1,late=0):
    team={}
    for r,j in enumerate(sites): team.setdefault(D['b']['h'][j],[]).append((r,j))
    free=[-1e18]*len(sites); q=[(V['t'][i]+V['dep'][i]+late,i,0) for i in range(N)]; heapq.heapify(q); work={}; trips=again=0; road=0.
    while q:
        now,i,k=heapq.heappop(q); since=now-V['t'][i]; end=min(V['out'][i],2880); up=setup+V['sf'][i]*5.27046/stair/60
        if k and (not V['ok'][i] or end<=since): continue
        best=None
        for r,j in team.get(V['h'][i],[]):
            if free[r]<=now:
                m=minutes(i,j,slow)
                if m is not None and (best is None or m<best[0]): best=(m,r,j)
        go=False
        if best:
            m,r,j=best; mine=j==V['own'][i]
            if rule=='fixed': go=mine or m<=par
            elif rule=='two': go=(since>=par[1] and m<=par[2]) if k else (mine or m<=par[0])
            else: go=expected_work(i,k,since,m+up,battery)>=par*m
        if not go:
            if rule in('ai','two') and k<P['lc'][i]: heapq.heappush(q,(V['t'][i]+max(max(V['crew'][i],V['dep'][i])+5*(k+1),V['dep'][i]+late),i,k+1))
            continue
        trips+=1; again+=k>0; a=since+m+up
        if V['ok'][i] and a<end: z=min(end,a+battery); work[i]=z-a; free[r]=V['t'][i]+z+m+charge; road+=2*m
        else: b=min(max(end-since,0),m); free[r]=V['t'][i]+max(end,since)+b; road+=2*b
    ok=[i for i in range(N) if V['ok'][i]]; lg=[i for i in ok if V['out'][i]>=60]; sh=[i for i in ok if V['out'][i]<60]; pc=lambda a:100*sum(i in work for i in a)/len(a)
    return dict(출동=trips,재판단=again,주행=road/60,활동=sum(work.values())/60,전체=pc(ok),긴=pc(lg),짧은=pc(sh))
S=D['plan']; A=D['lam']; T=O['표']; bad=0; b='20'
def check(n,w,s,rule,par,**k):
    global bad
    r=simulate(s,rule,par,**k); g=[abs(r['출동']-w['출동'])<=6,abs(r['재판단']-w['재판단'])<=6,abs(r['주행']-w['주행'])<=3,abs(r['활동']-w['활동'])<=3]+[abs(r[m]-w[m])<=.11 for m in ('전체','긴','짧은')]; bad+=not all(g); print(n,{a:round(v,1) for a,v in r.items()},'일치' if all(g) else ('다름',{m:w[m] for m in r}))
for nm,pl in (('제안','new'),('기존','mclp'),('특수','special')):
    for md,k,ru in (('고정','fix','fixed'),('AI','ai','ai')): check(nm+' '+md,T[nm+'|'+md],S[pl],ru,A[k][pl][b])
check('제안 2단계',T['제안|2단계'],S['new'],'two',A['two']['new'][b]); check('제안 한 번',T['제안|한번'],S['new'],'once',A['once']['new'][b]); check('제안 모두',T['제안|모두'],S['new'],'fixed',1e9)
for m in O['예산']:
    for n,k,ru in (('고정','fix','fixed'),('AI','ai','ai')): check(f'하루 {m}분 {n}',O['예산'][m][n],S['new'],ru,A[k]['new'][m])
print('다른 값',bad); sys.exit(bad>0)
