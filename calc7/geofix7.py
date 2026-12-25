"""좌표 손질: 읍면동 대표점(centers_proxy.csv)에서 8km 넘게 떨어진 결과는 대표점으로 바꾼다. 효돈은 서귀포시 효돈동 대표점"""
import pandas as pd,numpy as np
C=pd.read_csv('centers_geo_nominatim.csv',dtype=str); P=pd.read_csv('centers_proxy.csv',dtype=str); E=pd.read_csv('../v6/emd_points.csv',dtype=str); f=lambda x:x.astype(float)
d=111.2*np.hypot(f(C.lat)-f(P.lat),(f(C.lon)-f(P.lon))*np.cos(np.radians(36.3))); e=P.how=='읍면동'
k=(e&((d>8)|C.lat.isna())); C.loc[k,['lat','lon']]=P.loc[k,['lat','lon']]; C.loc[k,'how']='읍면동'
i=C.index[C['119안전센터명']=='효돈119안전센터'][0]; C.loc[i,['lat','lon','how']]=['33.2531314','126.6163361','읍면동']
g=(~e)&C.lat.isna()&P.lat.notna(); C.loc[g,['lat','lon']]=P.loc[g,['lat','lon']]; C.loc[g,'how']='시군구'
for nm_,st_ in (('동부','영천'),('선단','포천')):
    j=C.index[(C['119안전센터명']==nm_+'119안전센터')&(C['소방서명']==st_+'소방서')]; assert len(j)==1; C.loc[j,['lat','lon']]=np.nan; C.loc[j,'how']='소방서'  # 다른 시로 잡혀 소속 소방서 위치를 쓴다
print(k.sum(),g.sum(),C.lat.isna().sum()); print(C.how.value_counts()); q=(~e)&(d>15); print(C.assign(d=d.round(1))[q&(P.how=='시군구')][['소방서명','119안전센터명','주소','disp','d']].to_string()); C.to_csv('centers_geo.csv',index=False)
