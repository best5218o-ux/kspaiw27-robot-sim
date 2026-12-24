"""국가·권역 특수구조 조직과 빠졌던 시도 거점 14곳 → 수요점 주행시간 (2026-12-24, 지도 등록 위치). 안 A를 후하게 본 비교용"""
import pandas as pd,numpy as np,json,subprocess,time
from openlocationcode import openlocationcode as olc
R=[('수도권119특수구조대','M4C5+4J',37.67,127.11),('영남119특수구조대(중앙119구조본부)','M96Q+QH',35.66,128.43),('호남119특수구조대','VXFV+HQ',34.87,126.99),('충청강원119특수구조대·충주119화학구조센터','2R75+9Q',37.01,127.81),
('시흥119화학구조센터',None,37.337,126.722),('서산119화학구조센터','X9FR+3P',36.97,126.39),('익산119화학구조센터','2XJ4+R9',36.08,126.96),('여수119화학구조센터','RMGQ+7CH',34.82,127.68),('구미119화학구조센터','5FMP+69',36.18,128.43),('울산119화학구조센터','F8FG+J7',35.47,129.27),
('강원 환동해특수재난대응단','QW62+CR',37.76,128.90),('제주 동홍동',None,33.262,126.567),('제주 표선면',None,33.326,126.832),('제주 대정읍',None,33.225,126.25)]
rows=[]
for n,c,la,lo in R:
    if c: d=olc.decode(olc.recoverNearest(c,la,lo)); la,lo=d.latitudeCenter,d.longitudeCenter
    rows.append([n,round(la,6),round(lo,6),'지도 등록' if c else '동·도로 수준'])
X=pd.DataFrame(rows,columns=['조직','lat','lon','근거']); X.to_csv('national_units.csv',index=False); print(X.to_string())
E=pd.read_csv('emd_points.csv');U=pd.read_csv('units.csv');fu=np.where(U['fire_under5y'].values>0)[0]
lat=np.concatenate([E.lat.values,U.lat.values[fu]]);lon=np.concatenate([E.lon.values,U.lon.values[fu]]);P=len(lat); T=np.full((len(X),P),np.nan)
for j0 in range(0,P,80):
    uj=np.arange(j0,min(j0+80,P)); c=';'.join('%.6f,%.6f'%(a,b) for a,b in zip(X.lon,X.lat))+';'+';'.join('%.6f,%.6f'%(lon[j],lat[j]) for j in uj)
    url='https://router.project-osrm.org/table/v1/driving/%s?sources=%s&destinations=%s&annotations=duration'%(c,';'.join(map(str,range(len(X)))),';'.join(str(len(X)+k) for k in range(len(uj))))
    j={}
    for t in range(5):
        o=subprocess.run(['curl','-s','-m','90',url],capture_output=True,text=True).stdout
        try:
            j=json.loads(o)
            if j.get('code')=='Ok':break
        except Exception:j={}
        time.sleep(5)
    if 'durations' not in j: print('fail',j0,o[:200]); break
    T[:,uj]=np.array([[np.nan if v is None else v for v in r] for r in j['durations']],float)/60; time.sleep(.6)
np.save('tt_national_min.npy',T); print(T.shape,np.isnan(T).sum())
