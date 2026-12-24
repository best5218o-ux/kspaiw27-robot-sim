"""임무 비중에 따라 어느 배치가 가장 나은가.
세 임무(1대, 교대 L분, 동시)의 도달률(20분과 30분의 평균)을 비중으로 가중평균해 배치안을 견준다. 비중은 1%씩 바꾼다.
경계 1: 1대 임무 비중이 이 값 이상이면 나머지가 무엇이든 1대 맞춤안(S)이 1위
경계 2: 동시 임무 비중이 이 값 이상이면 나머지가 무엇이든 동시 맞춤안(P)이 1위
robot.json이 있어야 한다(약 10초). 조건별 경계는 robot.json의 소수 한 자리 값으로 계산해 1%p쯤 다를 수 있다."""
import json
import robot as RB
from robot import *
O=json.load(open('robot.json')); al={h:2 for h in HQ}; al['경기재난안전본부']=6; KS=('A','B','S','R','P','H'); M3=('1대',f'교대 {LR}분','동시')
W=np.array([(a,b,100-a-b) for a in range(101) for b in range(101-a)]); pref=1e-9*np.array([0,0,1,2,3,0])
def border(M,ks=KS):
    """M: 안×임무 도달률. (경계 1, 경계 2, 안별 1위 넓이 %)"""
    k=np.array(ks)[np.argmax(W/100@M.T+pref[[KS.index(z) for z in ks]],1)]
    f=lambda c,p:next((t for t in range(101) if (k[W[:,c]>=t]==p).all()),None)
    return {'1대 임무 경계':f(0,'S'),'동시 임무 경계':f(2,'P'),'1위 넓이(%)':{z:int(round(100*np.mean(k==z))) for z in ks if (k==z).any()}}
def tab(o,cs): return np.array([[np.mean([o[f'{m} {c}'][k] for c in cs]) for m in M3] for k in KS])
R_={}; C=O['조건별']; base=tab(O['표 1'],(20,30)); R_['기본']=border(base); R_['평균 도달률(1대·교대·동시)']={k:[r1(v) for v in m] for k,m in zip(KS,base)}
CB={'기준 20분만':border(tab(O['표 1'],(20,))),'기준 30분만':border(tab(O['표 1'],(30,)))}
for n,o in C.items(): CB[n]=border(tab(o,sorted({int(k.split()[-1]) for k in o})))
R_['조건별(배치 그대로)']=CB
# 세 임무가 섞인 비중에 직접 맞춰 다시 고른 배치와 견줌(10% 간격), 허용 지연을 바꿔 교대 맞춤안을 다시 고름
GR=[(a,b,100-a-b) for a in range(0,101,10) for b in range(0,101-a,10)]
RB.OBJ={**{L:((L,1.),) for L in range(NL)},**{g:((INF,g[0]/100),(LR,g[1]/100),(0,g[2]/100)) for g in GR}}; RB.ON={k:i for i,k in enumerate(RB.OBJ)}
RB.oi=np.zeros((len(RB.OBJ),3),np.int64); RB.ow=np.zeros((len(RB.OBJ),3))
for i,v in enumerate(RB.OBJ.values()):
    for m,(L,w) in enumerate(v): RB.oi[i,m]=L; RB.ow[i,m]=w
B0=Best(dP,small=2); mv=lambda x,L=LR:np.array([np.mean([reach(first2(x,TP,hqo,home),dP,c,l) for c in (20,30)]) for l in (INF,L,0)])
X={'S':B0.pick(INF,al),'R':B0.pick(LR,al),'P':B0.pick(0,al)}; V={k:mv(x) for k,x in X.items()}
op={g:float(np.array(g)/100@mv(B0.pick(g,al))) for g in GR}; vs={k:{g:op[g]-float(np.array(g)/100@v) for g in GR} for k,v in V.items()}
R_['비중에 직접 맞춘 배치와의 차이']={'세 맞춤안 가운데 나은 것보다 높은 폭의 최대(%p)':r1(max(min(vs[k][g] for k in vs) for g in GR)),'한 안만 쓸 때 가장 큰 손실(%p)':{k:r1(max(v.values())) for k,v in vs.items()}}
R_['허용 지연별']={str(L):border(np.array([mv(X['S'],L),mv(B0.pick(L,al),L),mv(X['P'],L)]),('S','R','P')) for L in range(6,49,3)}
# 1대 맞춤안의 본부별 도달률과 특수대응단안
Hq=O['본부별']; R_['본부별 1대 맞춤안']={f'1대 {c}':{'최소':min((v[f'1대 {c}']['S'],h) for h,v in Hq.items()),'최대':max((v[f'1대 {c}']['S'],h) for h,v in Hq.items()),'절반 미만 본부':sum(v[f'1대 {c}']['S']<50 for v in Hq.values()),'특수대응단안보다 낮은 본부':[f"{h} {v[f'1대 {c}']['S']}<{v[f'1대 {c}']['A']}" for h,v in Hq.items() if v[f'1대 {c}']['S']<v[f'1대 {c}']['A']]} for c in (20,30)}
cap=np.isin(home,['경기재난안전본부','서울소방재난본부']); tA=first2(special(al),TS,hs,home); tS=first2(X['S'],TP,hqo,home); R_['경기남부·서울 밖 1대 20분(특수대응단안, 1대 맞춤안)']=[r1(100*dP[~cap&(t[0]<=20)].sum()/dP[~cap].sum()) for t in (tA,tS)]; R_['경기남부·서울 밖 사건 비중(%)']=r1(100*dP[~cap].sum()/dP.sum())
R_['1대 임무에서 1대 맞춤안이 특수대응단안보다 낮은 조건']=[f'{n} {m}' for n,o in C.items() for m,v in o.items() if m.startswith('1대') and v['S']<=v['A']]
R_['2023~24로 고름 → 2025, 1대']={c:C['2023~24로 고름 → 2025'][f'1대 {c}']['S'] for c in (20,30)}; R_['재현 1대(30분)']=O['신고 순서 재현(30분, 충전 2시간)']['1대']; R_['관할만']=O['소방서 관할만, 1대 임무']
json.dump(R_,open('mix.json','w'),ensure_ascii=False,indent=1,default=float)
