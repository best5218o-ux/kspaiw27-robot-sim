"""덧붙인 계산: 본부별 몫, 동시 임무 비중의 분기점, 기준 시간을 10분·45분으로 두고 다시 고른 간격"""
from robot import *
Z=np.load('robot_plans.npz'); O=json.load(open('robot.json')); d=dP; al={h:2 for h in HQ}; al['경기재난안전본부']=6; W=d.sum(); R_={}
tt={'A':first2(Z['A'],TS,hs,home),**{k:first2(Z[k],TP,hqo,home) for k in 'BSRP'},'H':first2(Z['H'],TA,HA,home)}
for m,L in (('1대',INF),('교대',LR),('동시',0)):
    for c in (20,30):
        f=lambda k:(tt[k][0]<=c)&((L==INF)|(tt[k][1]<=np.maximum(c,tt[k][0]+L))); g={h:100*(d*(f('P').astype(float)-f('A')))[home==h].sum()/W for h in HQ}
        top=sorted(g.items(),key=lambda x:-x[1]); R_[f'{m} {c}']={'P-A(%p)':r1(sum(g.values())),'많은 본부':[(h,round(v,2)) for h,v in top[:3]],'낮은 본부':[(h,round(v,2)) for h,v in top if v<-1e-9]}
mv=lambda k,L:sum(reach(tt[k],d,c,L) for c in (20,30))/2
be={}
for k in 'RS':
    for m,L in (('1대',INF),('교대',LR)):
        a=mv(k,L)-mv('P',L); b=mv('P',0)-mv(k,0); be[f'{k}, 나머지가 {m}']=r1(100*a/(a+b)) if a>0 else None
gp={}
for cs in ((10,),(45,),(15,25),(25,35)):
    B=Best(d,cs=cs,small=2,nmax=6); x=B.pick(LR,al); gp[str(cs)]=r1(gap(x))
q={k:[round(v,1) for v in (mv(k,INF),mv(k,LR),mv(k,0))] for k in tt}
out={'본부별 몫':R_,'교대·1대 맞춤안이 동시 맞춤안과 같아지는 동시 임무 비중(%)':be,'기준 시간별 다시 고른 교대 간격(km)':gp,'20·30분 평균(1대·교대·동시)':q}
json.dump(out,open('more.json','w'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False,indent=0))
