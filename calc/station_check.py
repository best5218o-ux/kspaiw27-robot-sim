import pandas as pd,re
from shapely.geometry import Point
from geo_check import load,sk
R=load()
def chk(f,ad):
    D=pd.read_csv(f); bad=[]; miss=[]
    for i,r in D.iterrows():
        a=str(r[ad]).split('(')[0]; s=sk(a.split()[0]); pt=Point(r.lon,r.lat); g=''.join(a.split()[1:3]); g1=a.split()[1] if len(a.split())>1 else ''
        c=[p for x,n,p in R if (x==s or (s=='전남' and x=='광주')) and (n==g or n==g1)] or [p for x,n,p in R if (x==s or (s=='전남' and x=='광주')) and g1 and n.startswith(g1)]
        if s=='세종': c=[p for x,n,p in R if x=='세종']
        if s=='대구' and '군위' in a: c=[p for x,n,p in R if n=='군위군']
        if not c: 
            c2=[p for x,n,p in R if x==s]; d=min(p.distance(pt) for p in c2)*100 if c2 else 99; miss.append((r.iloc[1],a,round(d,1))); continue
        d=min(p.distance(pt) for p in c)*100
        if d>.3: bad.append((r.iloc[0],r.iloc[1],a,round(d,1)))
    print(f,len(D),'경계 밖',bad,'\n 구 이름 대조 불가(시도 경계까지 거리 km)',miss)
chk('stations.csv','주소'); chk('special_units.csv','주소')
