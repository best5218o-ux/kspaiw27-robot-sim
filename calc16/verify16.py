"""공개한 자료만으로 논문의 핵심 수치를 다시 계산한다. sim20.c, sim.js와 따로 쓴 코드이며 표준 라이브러리만 쓴다.
사건을 시각 순서로 꺼내는 대기열로 화재마다 판단을 이어 간다. 기준은 본부마다 다를 수 있다. 실행: python3 verify16.py"""
import json,math,heapq,os,sys
H=os.path.dirname(os.path.abspath(__file__)); L=lambda f,p:json.loads(open(os.path.join(H,'..',f),encoding='utf-8').read()[len(p):].rstrip().rstrip(';'))
D=L('data10.js','window.D='); P=L('prob.js','window.PRB='); O=json.load(open(os.path.join(H,'out16.json'),encoding='utf-8')); V=D['ev']; N=len(V['t'])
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
RT=D['rt']; NZ=len(Z)
def bucket(v,edges): return sum(v>=e for e in edges)
def rate_call(i,t): return interp(math.log(max(t,7)),G,lambda k:RT['pa'][RT['u0'][i]*len(G)+k]/8000)
def rate_field(i,k,h):
    t=max(V['crew'][i],V['dep'][i])+5*k; c=V['ctl'][i]; x=bucket(t,RT['eb'])-1; z=bucket(t-c,RT['cb']) if 0<c<=t else 0; o=((RT['u'][i]*6+x)*8+z)*NZ
    return interp(math.log(h),Z,lambda j:RT['q'][o+j]/8000)
KAPPA=40
def early_bonus(i,k,since,ahead,rates=False):
    """소방대 도착 30분 안에 도달하면 KAPPA x (도달할 때 불이 타고 있을 확률)분. 신고 때는 소방대가 신고 6분 뒤 도착한다고 본다"""
    if k: return KAPPA*(rate_field if rates else field)(i,k,ahead) if since+ahead<=max(V['crew'][i],V['dep'][i])+30 else 0
    return KAPPA*(rate_call if rates else call)(i,since+ahead) if since+ahead<=36 else 0
def expected_work(i,k,since,ahead,battery,rates=False):
    """도달(지금부터 ahead분 뒤)한 때부터 battery분 안에 불이 타고 있을 시간의 기댓값. 10분 간격 사다리꼴 적분"""
    f1,f0=(rate_field,rate_call) if rates else (field,call); p=[(f1(i,k,ahead+10*u) if k else f0(i,since+ahead+10*u)) for u in range(round(battery/10)+1)]; return 10*(sum(p)-(p[0]+p[-1])/2)
col=[{j:c for c,j in enumerate(a)} for a in D['hqb']]
def minutes(i,j,slow=1):
    if j==V['own'][i] and V['ov'][i]>=0: return V['ov'][i]/1e4*slow
    x=D['X'][V['g'][i]].get(str(V['h'][i])); x=x[col[V['h'][i]][j]] if x else -1
    return None if x<0 else x/1000*V['mu'][i]/1e6*slow
def simulate(sites,rule,par,setup=5,stair=.1,battery=90,charge=120,slow=1,late=0):
    team={}
    for r,j in enumerate(sites): team.setdefault(D['b']['h'][j],[]).append((r,j))
    free=[-1e18]*len(sites); q=[(V['t'][i]+V['dep'][i]+late,i,0) for i in range(N)]; heapq.heapify(q); work={}; s20=set(); soon=set(); trips=again=0; road=want=0.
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
            at=lambda v:v[V['h'][i]] if isinstance(v,list) else v
            if rule=='fixed': go=mine or m<=par
            elif rule=='two': t=max(V['crew'][i],V['dep'][i])+5*k; go=(t>=at(par[1]) and not 0<V['ctl'][i]<=t and m<=at(par[2])) if k else (mine or m<=at(par[0]))
            else: ew=expected_work(i,k,since,m+up,battery,rule=='rates'); go=ew+early_bonus(i,k,since,m+up,rule=='rates')>=at(par)*m; want+=ew*go
        if not go:
            if rule in('ai','two','rates') and k<P['lc'][i]: heapq.heappush(q,(V['t'][i]+max(max(V['crew'][i],V['dep'][i])+5*(k+1),V['dep'][i]+late),i,k+1))
            continue
        trips+=1; again+=k>0; a=since+m+up
        if V['ok'][i] and a<end: z=min(end,a+battery); work[i]=z-a; a<=max(V['crew'][i],V['dep'][i])+30 and soon.add(i); a<=max(V['crew'][i],V['dep'][i])+20 and s20.add(i); free[r]=V['t'][i]+z+m+charge; road+=2*m
        else: b=min(max(end-since,0),m); free[r]=V['t'][i]+max(end,since)+b; road+=2*b
    ok=[i for i in range(N) if V['ok'][i]]; lg=[i for i in ok if V['out'][i]>=60]; sh=[i for i in ok if V['out'][i]<60]; pc=lambda a:100*sum(i in work for i in a)/len(a)
    return dict(출동=trips,재판단=again,주행=road/60,활동=sum(work.values())/60,전체=pc(ok),이른=100*len(soon)/len(ok),이십분=100*len(s20)/len(ok),긴=pc(lg),짧은=pc(sh),예상=want/trips,실제=sum(work.values())/trips)
S=D['plan']; A=D['lam']; AH=D['lamH']; T=O['표']; bad=0; b='20'
def check(n,w,s,rule,par,**k):
    global bad
    r=simulate(s,rule,par,**k); g=[abs(r['출동']-w['출동'])<=8,abs(r['재판단']-w['재판단'])<=8,abs(r['주행']-w['주행'])<=3,abs(r['활동']-w['활동'])<=3]+[abs(r[m]-w[m])<=.11 for m in ('이른','전체','긴','짧은')]; bad+=not all(g); print(n,{a:round(v,1) for a,v in r.items()},'일치' if all(g) else ('다름',{m:w[m] for m in r if m in w}),flush=True); return r
print('표 1'); check('특수 고정',T['특수|고정'],S['special'],'fixed',A['fix']['special'][b]); check('기존 고정',T['기존|고정'],S['mclp'],'fixed',A['fix']['mclp'][b]); f=check('제안 고정',T['제안|고정'],S['new'],'fixed',A['fix']['new'][b])
check('제안 2단계',T['2단계'],S['new'],'two',AH['two']['new'][b]); check('제안 식(1) 비율표',T['표'],S['new'],'rates',AH['tab']['new'][b]); a=check('제안 식(1) AI',T['AI'],S['new'],'ai',AH['ai']['new'][b]); check('제안 식(1) AI 전국',T['전국'],S['new'],'ai',A['ai']['new'][b])
print(f"식(1) AI가 고정 범위보다 {100*(a['활동']/f['활동']-1):.1f}% 김, 이른 도달률 {f['이른']:.1f}%와 {a['이른']:.1f}%, 보낸 화재의 평균 활동시간 예상 {a['예상']:.1f}분, 실제 {a['실제']:.1f}분, 20분 안 도달률 {f['이십분']:.1f}%와 {a['이십분']:.1f}%")
print('본문'); check('한 번만 판단',T['한번'],S['new'],'once',AH['once']['new'][b]); check('모두 보냄',T['모두'],S['new'],'fixed',1e9)
for m in O['예산']:
    check(f'하루 {m}분 고정',O['예산'][m]['고정'],S['new'],'fixed',A['fix']['new'][m]); check(f'하루 {m}분 2단계',O['예산'][m]['2단계'],S['new'],'two',AH['two']['new'][m]); check(f'하루 {m}분 AI',O['예산'][m]['AI'],S['new'],'ai',AH['ai']['new'][m])
print('다른 값',bad); sys.exit(bad>0)
