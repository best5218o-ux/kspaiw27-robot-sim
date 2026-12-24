"""덧붙인 계산: 소방서 242곳에 특수대응단 21곳을 더한 263곳을 모두 후보로 놓고 임무마다 다시 고른다(본부별 대수는 본문과 같음)."""
import robot; from robot import *
d=dP
al={h:2 for h in HQ}; al[[h for h in HQ if h=='경기재난안전본부'][0]]=6
T=TA.astype(np.float64); U={}
nm=np.concatenate([S['소방서'].values if '소방서' in S.columns else S.iloc[:,1].values, np.array(['특수대응단']*len(hs),dtype=object)])
res={}; pl={}
for m,k,cols in (('1대',INF,None),('교대',LR,None),('동시',0,None)):
    x=np.zeros(len(HA),int); pick=[]
    for h in HQ:
        js=np.where(HA==h)[0]; ii=np.where((home==h)&(d>0))[0]; Z=np.ascontiguousarray(T[np.ix_(js,ii)]); 
        b,a=enum(Z,d[ii].astype(np.float64),al[h],np.array([20.,30.]),oi,ow,NL,np.full(Z.shape[1],1e9)); o=ON[k if k!=INF else NL-1]
        for z in a[0,o]: x[js[z]]+=1
        s=x[js[js>=ns]].sum()
        if s: pick.append(f'{h}×{s}')
    t=first2(x,TA,HA,home); res[m]={f'{n} {c}':r1(reach(t,d,c,L)) for n,L in (('1대',INF),('교대 24분',LR),('동시',0)) for c in (20,30)}; pl[m]=pick; U[m]=x
print(json.dumps(res,ensure_ascii=False)); print(json.dumps(pl,ensure_ascii=False))
json.dump({'도달률':res,'특수대응단이 뽑힌 본부':pl},open('union.json','w'),ensure_ascii=False,indent=1); np.savez('union_plans.npz',**U)
