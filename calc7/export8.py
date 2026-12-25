"""시뮬레이터 자료: 인수 = 자료 폴더"""
import sys,os,json; D=os.path.abspath(sys.argv[1]); H=os.path.dirname(os.path.abspath(__file__)); HERE=H; os.chdir(D); sys.path.insert(0,D)
from model7 import *
PL=np.load('plans8.npz'); E=json.load(open('ext15.json')); O8=json.load(open('out8.json')); sh=lambda h:{'서울소방재난본부':'서울','경기재난안전본부':'경기남부','경기북부소방재난본부':'경기북부','경상소방본부':'경북'}.get(h,h[:4] if h.startswith('전남광주') else h[:2])
hs_=[sh(h) for h in HQ]; hi={h:i for i,h in enumerate(HQ)}; ch=[hi[h] for h in C.hq]; allT=TT; ahq=[hi[h] for h in list(S['본부'])+list(SP['본부'])]; mem=[[j for j in range(len(allT)) if ahq[j]==h] for h in range(len(HQ))]
P=[]
for f in json.load(open('/home/claude/kspaiw27/그림/prov.json'))['features']:
    g=f['geometry']
    for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']): P.append([[round(x,3),round(y,3)] for x,y in q[0]])
nm=[re.sub('소방서$','',s) for s in S['소방서']]+[str(r[1]) for r in SP.itertuples(index=False)]
d={'hq':hs_,'n':nm,'sla':[round(float(v),4) for v in list(S.lat)+list(SP.lat)],'slo':[round(float(v),4) for v in list(S.lon)+list(SP.lon)],'shq':ahq,'ns':ns,'cn':[str(v) for v in C.cen],'cla':[round(v,4) for v in C.lat],'clo':[round(v,4) for v in C.lon],'chq':ch,'mem':mem,'T':[[int(round(min(allT[j,c],999)*1000)) for j in mem[ch[c]]] for c in range(len(C))],'plan':{'new':PL['새'].tolist(),'busy':PL['많은순'].tolist(),'mclp':PL['기존'].tolist(),'special':sorted(int(v) for v in PL['특수40']),'ride':PL['싣기'].tolist()},'mc':[k for k in O8['2025 준비 0,5,10,15,20'] if k.startswith('기존')][0][2:],'poly':P}
import pickle; D=pickle.load(open('events25.pkl','rb')).sort_values('t'); t0=D.t.min()
d['g']=[D.c.tolist(),D.w.astype(int).tolist(),D.dep.astype(int).tolist(),D.out.clip(0,2880).astype(int).tolist(),D.ok.astype(int).tolist(),((D.t-t0).dt.total_seconds()/60).astype(int).tolist(),D.crew.clip(-99,2880).astype(int).tolist()]
d['fleet']=E['fleet']
open(HERE+'/data.js','w').write('window.D='+json.dumps(d,ensure_ascii=False,separators=(',',':'))); print(os.path.getsize(HERE+'/data.js'),hs_,nm[-3:])
