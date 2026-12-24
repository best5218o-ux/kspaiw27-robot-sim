"""읍면동 수요점이 기록된 시군구 안에 있는지 경계(통계청 2018, southkorea-maps)로 전수 점검"""
import json,re,sys,numpy as np,pandas as pd
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
def load():
    g=json.load(open('../bnd/skorea-municipalities-2018-geo.json')); R=[]
    CD={'11':'서울','21':'부산','22':'대구','23':'인천','24':'광주','25':'대전','26':'울산','29':'세종','31':'경기','32':'강원','33':'충북','34':'충남','35':'전북','36':'전남','37':'경북','38':'경남','39':'제주'}
    for f in g['features']: R.append((CD[f['properties']['code'][:2]],f['properties']['name'],shape(f['geometry']).buffer(0)))
    return R
SID={'강원':'강원','전북':'전북','전라북':'전북','제주':'제주','세종':'세종','경기':'경기','경상남':'경남','경상북':'경북','충청남':'충남','충청북':'충북','전라남':'전남','서울':'서울','부산':'부산','대구':'대구','인천':'인천','광주':'광주','대전':'대전','울산':'울산','전남광주':'전남'}
def sk(s):
    for k in sorted(SID,key=len,reverse=True):
        if str(s).startswith(k): return SID[k]
    return None
R=load()
def polys(sido,gu,unit):
    s=sk(sido); g=re.sub(r'\s','',str(gu)) if str(gu)!='nan' else ''
    c=[(n,p) for a,n,p in R if a==s or (s=='전남' and a=='광주') or (s=='대구' and n=='군위군')]
    if s=='세종': return [p for n,p in c]
    ex=[p for n,p in c if n==g]
    if ex: return ex
    return [p for n,p in c if g and (n.startswith(g) or g.startswith(n))]
if __name__=='__main__':
    E=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'emd_points.csv'); out=[]; nop=[]
    for i,r in E.iterrows():
        P=polys(r.sido,r.gu,r.unit)
        if not P: nop.append((i,r.sido,r.gu,r.emd,r.n)); continue
        pt=Point(r.lon,r.lat); d=min(p.distance(pt) for p in P)*100
        if d>0: out.append((i,r.sido,r.gu,r.emd,int(r.n),r.how,round(d,1)))
    O=pd.DataFrame(out,columns=['i','sido','gu','emd','n','how','km']).sort_values('km',ascending=False); pd.set_option('display.width',200)
    print('점',len(E),'사건',E.n.sum(),'| 경계 밖',len(O),'곳',O.n.sum(),'건 | 경계 없음',len(nop),sum(x[4] for x in nop)); print(O.to_string(max_rows=120)); print(nop[:40]); O.to_csv('geo_outside.csv',index=False)
