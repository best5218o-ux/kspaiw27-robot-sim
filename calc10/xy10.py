"""행정동 중심점 + 법정동 검색 결과 → dong_xy.csv. 이름이 같고, 시군구 중심에서 40km 안인 것만"""
import pandas as pd,numpy as np,json,re
U=pd.read_csv('dong.csv'); c=json.load(open('geo10.json')); A=pd.read_pickle('sgg.pkl'); sp=lambda g:re.sub(r'^(\S+시)(\S+구)$',r'\1 \2',g)
km=lambda a,b,p,q:111.2*np.hypot(a-p,(b-q)*np.cos(np.radians(36.3))); st={'행정동':0,'법정동':0,'못찾음':0,'미조회':0}
o=[]
for r in U.itertuples():
    if isinstance(r.src,str) and r.src=='행정동': o.append((r.i,r.lat,r.lon,'행정동')); st['행정동']+=1; continue
    g='' if r.gk=='세종' else sp(r.gk); hit=None; seen=0
    for s in (f'{r.sd} {g} {r.dong}'.replace('  ',' '),f'{g} {r.dong}'.strip()):
        if s not in c: continue
        seen=1
        for x in c[s]:
            if x[2]!=r.dong or x[3] not in ('place','boundary'): continue
            z=A.get((r.sd,r.gk))
            if z is None or km(x[0],x[1],*z)<40: hit=x; break
        if hit: break
    if hit: o.append((r.i,hit[0],hit[1],'법정동')); st['법정동']+=1
    else: st['못찾음' if seen else '미조회']+=1
import os
X=json.load(open('dong_fix.json')) if os.path.exists('dong_fix.json') else {}
o=[(i,*X[str(i)][:2],'보정') if X.get(str(i)) else (i,a,b,c) for i,a,b,c in o]
have={r[0] for r in o}; o+=[(int(k),*v[:2],'보정') for k,v in X.items() if v and int(k) not in have]
pd.DataFrame(o,columns=['i','lat','lon','src']).to_csv('dong_xy.csv',index=False); print(st)
