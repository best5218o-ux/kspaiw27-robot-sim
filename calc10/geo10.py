"""법정동 좌표: Nominatim, 1.1초 간격, 캐시. 이름이 같고 시군구 중심에서 35km 안인 것만 쓴다"""
import pandas as pd,json,os,time,subprocess,urllib.parse
U=pd.read_pickle('/root/claude-science-work/claude-042486f3/.cache/U.pkl'); f='geo10.json'; c=json.load(open(f)) if os.path.exists(f) else {}
R=U[U.src==''].sort_values('n',ascending=False)
def q(s):
    if s in c: return c[s]
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':s,'format':'jsonv2','limit':5,'countrycodes':'kr','accept-language':'ko'})
    for k in range(4):
        o=subprocess.run(['curl','-s','-m','30','-A','kspaiw27-robot-sim/1.0 (best5218@korea.kr)',u],capture_output=True,text=True).stdout; time.sleep(1.1)
        try: j=json.loads(o); break
        except Exception: j=None; time.sleep(20*(k+1))
    if j is None: return []
    c[s]=[[float(x['lat']),float(x['lon']),x.get('name',''),x.get('category',''),x.get('type',''),x.get('display_name','')[:120]] for x in j]; return c[s]
import re
sp=lambda g:re.sub(r'^(\S+시)(\S+구)$',r'\1 \2',g)
for i,r in enumerate(R.itertuples()):
    g='' if r.gk=='세종' else sp(r.gk)
    a=q(f'{r.sd} {g} {r.dong}'.replace('  ',' '))
    if not any(x[2]==r.dong for x in a): q(f'{g} {r.dong}'.strip())
    if i%50==0: json.dump(c,open(f,'w'),ensure_ascii=False); print(i,len(c),flush=True)
json.dump(c,open(f,'w'),ensure_ascii=False); print('done',len(c))
