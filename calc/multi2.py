import pandas as pd,numpy as np,re,sys,json,time,subprocess,urllib.parse,os
from pyproj import Transformer
from shapely.geometry import Point
from geo_check import polys
Q=pd.read_pickle('Qmulti.pkl'); E0=pd.read_csv('emd_points.csv'); have=set(E0['unit']+'|'+E0['emd'].fillna('').astype(str))
tr=Transformer.from_crs('EPSG:5179','EPSG:4326',always_xy=True); A=pd.read_csv('raw/mdis_admin_centroid.tsv',sep='\t'); A['lon'],A['lat']=tr.transform(A['X'].values,A['Y'].values); A['parts']=A['ADMNM'].str.split(' '); A=A[A['parts'].str.len()>=2].copy()
SIDO={'강원도':'강원','강원특별자치도':'강원','전라북도':'전북','전북특별자치도':'전북','전라남도':'전남','광주광역시':'광주','경상북도':'경북','경상남도':'경남','충청북도':'충북','충청남도':'충남'}; sk=lambda s:SIDO.get(s,s[:2])
A['sk']=A['parts'].str[0].map(sk); A['last']=A['parts'].str[-1]; A['mid']=A['parts'].apply(lambda p:''.join(p[1:-1])); base=lambda s:re.sub(r'(제?\d+(·\d+)*|[0-9]+가)(동|가)$',r'\3',s); A['lb']=A['last'].map(base); G={(a,b):g for (a,b),g in A.groupby(['sk','lb'])}; G2={(a,b):g for (a,b),g in A.groupby(['sk','last'])}
C='nomcache6.json'; cache=json.load(open(C)) if os.path.exists(C) else {}
def nom(q):
    if q in cache: return cache[q]
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'format':'json','limit':5,'countrycodes':'kr','accept-language':'ko'})
    for _ in range(3):
        r=subprocess.run(['curl','-s','-m','30','-A','kspaiw27-robot-sim/1.0 (+https://github.com/best5218o-ux/kspaiw27-robot-sim)',u],capture_output=True,text=True).stdout; time.sleep(1.1)
        try: v=[(float(j['lat']),float(j['lon']),j['display_name']) for j in json.loads(r)]; break
        except Exception: v=None; time.sleep(3)
    if v is not None: cache[q]=v; json.dump(cache,open(C,'w'),ensure_ascii=False)
    return v or []
k=Q['unit']+'|'+Q['emd']; N=Q[~k.isin(have)]; keys=N.groupby(['unit','발생장소_시','gu','emd'],dropna=False).size().reset_index(name='n').sort_values('n',ascending=False); U=pd.read_csv('units.csv').set_index('unit'); rows=[]; t0=time.time()
for _,r in keys.iterrows():
    P=polys(r['발생장소_시'],r.gu,r.unit); inn=lambda la,lo:any(p.buffer(.003).contains(Point(lo,la)) for p in P) if P else False; e=r.emd; got=None; s=sk(str(r['발생장소_시']))
    if e and e!='nan':
        for g in (G2.get((s,e)),G.get((s,e)),G.get((s,base(e)))):
            if g is None: continue
            c=g[[inn(a,b) for a,b in zip(g.lat,g.lon)]]
            if len(c): got=(c.lat.mean(),c.lon.mean(),'mdis'); break
        if not got:
            g2=re.sub(r'(시)(\S+구)$',r'\1 \2',r.gu)
            for q in (f"{r['발생장소_시']} {g2} {e}",f'{g2} {e}',f"{g2} {re.sub(r'[0-9]+가$','',e)}"):
                for la,lo,nm in nom(q.strip()):
                    if inn(la,lo) and re.sub(r'[0-9]+가$','',base(e))[:2] in nm: got=(la,lo,'nominatim'); break
                if got: break
    if not got:
        if r.unit in U.index: got=(U.loc[r.unit,'lat'],U.loc[r.unit,'lon'],'sgg')
        else: got=(np.nan,np.nan,'none')
    rows.append({'unit':r.unit,'sido':r['발생장소_시'],'gu':r.gu,'emd':e,'n':int(r.n),'lat':got[0],'lon':got[1],'how':got[2]})
    if len(rows)%200==0: print(len(rows),len(keys),round(time.time()-t0),pd.Series([x['how'] for x in rows]).value_counts().to_dict(),flush=True)
E=pd.DataFrame(rows); E.to_csv('emd_new.csv',index=False); print(E.how.value_counts().to_dict(),E.groupby('how').n.sum().to_dict()); print(E[E.how.isin(['sgg','none'])].head(25).to_string())
