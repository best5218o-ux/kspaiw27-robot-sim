"""2차: 시군구 중심에 남은 지점을 새 구 이름·시 이름만으로 다시 찾는다(기록된 시군구의 2018 경계 안일 때만 채택)"""
import pandas as pd,re
from shapely.geometry import Point
import importlib.util,sys
from geo_check import polys
src=open('geo_fix.py',encoding='utf-8').read(); exec(src[src.index('def nom'):src.index("sub=[")],globals().update(__import__('json') and {'json':__import__('json'),'subprocess':__import__('subprocess'),'time':__import__('time'),'urllib':__import__('urllib.parse')}) or globals())
E=pd.read_csv('emd_points.csv'); log=[]
alt={'인천광역시|서구':['인천 검단구','인천 서해구','인천광역시'],'인천광역시|중구':['인천 영종구','인천 제물포구','인천광역시'],'경기도|부천시 오정구':['부천시','경기도 부천시'],'경기도|화성시':['화성시 동탄구','화성시'],'경기도|군포시':['군포시'],'전라남도|여수시':['여수시','전남 여수시'],'울산광역시|중구':['울산 중구','울산'],'전북특별자치도|전주시덕진구':['전주시','전북 전주시']}
for i in E[E.how=='sgg'].index:
    r=E.loc[i]; e=str(r.emd)
    if e=='nan': continue
    P=polys(r.sido,r.gu,r.unit); got=None
    for pre in alt.get(f'{r.sido}|{r.gu}',[]):
        for la,lo,nm in nom(f'{pre} {e}'):
            if any(p.buffer(.004).contains(Point(lo,la)) for p in P) and e[:2] in nm: got=(la,lo,nm); break
        if got: break
    if got: E.loc[i,['lat','lon','how']]=[got[0],got[1],'nominatim2']
    log.append((i,r.gu,e,int(r.n),got[2][:55] if got else '시군구 중심 유지'))
E.to_csv('emd_points.csv',index=False)
for l in log: print(l)
print((E.groupby('how').n.agg(['size','sum'])))
