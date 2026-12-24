"""경계 밖에 찍힌 지점과 시군구 중심으로 대신한 지점을 다시 찾는다. 새 좌표는 기록된 시군구 경계 안에 있을 때만 쓴다."""
import json,re,subprocess,time,urllib.parse,numpy as np,pandas as pd
from shapely.geometry import Point,shape
from geo_check import polys,sk
E=pd.read_csv('emd_points_before_fix.csv'); O=pd.read_csv('geo_outside.csv')
A=None
def nom(q):
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'format':'json','limit':5,'countrycodes':'kr','accept-language':'ko'})
    for t in range(3):
        r=subprocess.run(['curl','-s','-m','30','-A','kspai-firerobot-research/1.1',u],capture_output=True,text=True).stdout; time.sleep(1.15)
        try: return [(float(j['lat']),float(j['lon']),j['display_name']) for j in json.loads(r)]
        except Exception: time.sleep(3)
    return []
sub=[(f['properties']['name'],shape(f['geometry']).buffer(0)) for f in json.load(open('../bnd/skorea-submunicipalities-2018-geo.json'))['features']]
base=lambda s:re.sub(r'(제?\d+(·\d+)*|[0-9]+가)(동|가)$',r'\3',s)
idx=sorted(set(O[O.km>1].i)|set(E[(E.how=='sgg')].index)); log=[]
for i in idx:
    r=E.loc[i]; P=polys(r.sido,r.gu,r.unit); e=str(r.emd)
    if e in('nan','') or not P: log.append((i,r.sido,r.gu,e,int(r.n),'읍면동 기록 없음')); continue
    inn=lambda la,lo:any(p.buffer(.003).contains(Point(lo,la)) for p in P); got=None
    gu=str(r.gu) if str(r.gu)!='nan' else ''; g2=re.sub(r'(시)(\S+구)$',r'\1 \2',gu)
    for q in (f'{r.sido} {g2} {e}',f'{g2} {e}',f'{g2} {base(e)}',f'{g2} {re.sub(r"[0-9]+가$","",e)}'):
        for la,lo,nm in nom(q.strip()):
            key=re.sub(r'[0-9]+가$','',base(e))
            if inn(la,lo) and key[:2] in nm: got=(la,lo,'nominatim2',nm[:60]); break
        if got: break
    if not got:
        c=[p for n,p in sub if (n==e or base(n)==base(e)) and any(p.centroid.within(z) for z in P)]
        if c: got=(np.mean([p.centroid.y for p in c]),np.mean([p.centroid.x for p in c]),'kostat2018','경계 중심')
    if got: E.loc[i,['lat','lon','how']]=[got[0],got[1],got[2]]; log.append((i,r.sido,r.gu,e,int(r.n),got[2]+' '+got[3]))
    else: log.append((i,r.sido,r.gu,e,int(r.n),'못 찾음(시군구 중심 유지)' if r.how=='sgg' else '★못 찾음'))
E.to_csv('emd_points.csv',index=False); L=pd.DataFrame(log,columns=['i','sido','gu','emd','n','결과']); L.to_csv('geo_fix_log.csv',index=False); print(L.to_string())
print(E.how.value_counts().to_dict(),(E.groupby('how').n.sum()/E.n.sum()).round(4).to_dict())
