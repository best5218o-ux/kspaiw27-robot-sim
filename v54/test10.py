"""작동검사: 엔진 대조(C와 자바스크립트), 규칙 검사, 화면 조작. 인수: 주소"""
import sys,json,os
from playwright.sync_api import sync_playwright
U=sys.argv[1]; C=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'check.json'))); n=bad=0
def ok(name,c):
    global n,bad; n+=1
    if not c: bad+=1; print('실패',name)
with sync_playwright() as p:
    px=os.environ.get('HTTPS_PROXY'); b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'],proxy={'server':px,'bypass':'127.0.0.1'} if px else None)
    g=b.new_context(viewport={'width':1440,'height':860},ignore_https_errors=True).new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.goto(U); g.wait_for_function('window.APP&&APP.R'); g.wait_for_timeout(5000); J=g.evaluate
    R=J('(()=>{const o={};for(const k in D.plan){const r=SIM.run(D.plan[k],k==="cmd"?{lim:-1}:{});o[k]=[r.h,r.e10,r.go]}let r=SIM.run(D.plan.new,{lim:10});o.new10=[r.h,r.e10,r.go];r=SIM.run(D.plan.new,{q:3,lag:4});o.new_q3_lag4=[r.h,r.e10,r.go];return o})()')
    for k in C:
        for a,c,m in zip(R[k],C[k],('도달','10분내','출동')): ok(f'{k} {m} {a} {c}',abs(a-c)<=2)
    V=J('''(()=>{const r=APP.R,V=D.ev,N=SIM.N;let a=0,b=0,c=0,d=0,e=0,f=0,last={};for(let i=0;i<N;i++){if(i&&V.t[i]<V.t[i-1])a++;const w=r.who[i];if(w<0)continue;if(r.hit[i]&&r.A[i]+r.q>=V.out[i])b++;if(!r.hit[i]&&V.ok[i]&&r.A[i]+r.q<Math.min(V.out[i],2880))c++;if(D.b.h[r.plan[w]]!==V.h[i])d++;const s=V.t[i]+r.S[i];if(last[w]&&s<last[w]-1e-6)e++;const E=V.t[i]+Math.min(V.out[i],2880);last[w]=r.hit[i]?E+r.W[i]+120:Math.max(E,s)}for(const k in ROUTES){const [x,y]=k.split("_");const q=APP.route(+x,+y);if(q.p.some(p=>p[0]<124||p[0]>132||p[1]<32.5||p[1]>39))f++}return[a,b,c,d,e,f]})()''')
    for k,v in zip(('신고 순서','도달인데 완진 뒤','미도달인데 완진 전','다른 본부로 출동','일이 끝나기 전에 다시 출동','경로가 국외'),V): ok(k+f' {v}',v==0)
    ok('배치 대수',J('[D.plan.new,D.plan.special,D.plan.mclp,D.plan.cmd,D.plan.two].every(a=>a.length===40)')); ok('배치 중복 없음',J('new Set(D.plan.new).size===40')); ok('배치 본부 18곳',J('new Set(D.plan.new.map(b=>D.b.h[b])).size===18'))
    for q in (0,2,5,10,20):
        g.evaluate(f'q=>{{const e=document.querySelector("#q");e.value=q;e.dispatchEvent(new Event("input"))}}',q); ok(f'세팅 {q}',J(f'APP.R.q==={q}&&document.querySelector("#qo").textContent==="{q}분"'))
    mono=J('[0,5,10,20].map(q=>SIM.run(D.plan.new,{q}).p)'); ok('세팅이 길수록 낮음',all(x>y for x,y in zip(mono,mono[1:])))
    g.evaluate('()=>{const e=document.querySelector("#q");e.value=5;e.dispatchEvent(new Event("input"))}')
    for l in ('40','20','10','0'): g.click(f'#lim button[data-l="{l}"]'); ok('범위 '+l,J(f'APP.st.lim==={l}'))
    for k in ('two','special','mclp','all','new'): g.select_option('#plan',k); ok('배치 '+k,J(f'APP.R.plan===D.plan["{k}"]'))
    t=J('APP.st.t'); g.click('#play'); g.wait_for_timeout(1500); ok('재생',J('APP.st.t')>t); g.click('#play'); t=J('APP.st.t'); g.wait_for_timeout(600); ok('멈춤',J('APP.st.t')==t)
    for i in range(3): g.select_option('#jump',str(i)); ok(f'시점 {i}',J(f'APP.st.t===D.jump[{i}].t'))
    g.wait_for_timeout(500); s=J('(()=>{const s=APP.snap(APP.st.t);return[s.fires.length,s.trips.length,document.querySelectorAll("#list button").length]})()'); ok('목록 수',s[2]==min(s[0],14)); ok('로봇 수 이하',s[1]<=40)
    g.click('#v4'); g.wait_for_timeout(1500); ok('시공간 보기',J('APP.st.mode4')); g.click('#v4'); g.click('#v3'); g.wait_for_timeout(900); ok('위에서 보기',J('MAP.getPitch()<5')); g.click('#home'); g.wait_for_timeout(900)
    if s[0]: g.click('#list button'); g.wait_for_timeout(1500); ok('목록에서 현장으로',J('!document.querySelector("#site").hidden'))
    g.click('nav button[data-v="site"]')
    for i in J('D.feat'):
        J(f'APP.site.open({i});APP.site.on=false;1'); 
        for f in ('0','APP.site.crew+1','APP.site.o?APP.site.o.e+3:5','APP.site.out','APP.site.max'): J(f'APP.site.t=Math.min({f},APP.site.max);APP.site.draw();1')
        ok(f'현장 {i}',J(f'APP.site.i==={i}&&document.querySelectorAll("#mk span").length>=4')); ok(f'현장 도달 {i}',J(f'!!APP.site.o&&APP.site.o.hit===!!APP.R.hit[{i}]'))
    g.click('nav button[data-v="res"]'); g.wait_for_timeout(800); ok('결과표',J('document.querySelectorAll("#res tbody tr").length>=7')); x=J('[...document.querySelectorAll("#res tr.me td")].at(-2)?.textContent'); ok('결과표와 엔진',x==J('APP.R.p.toFixed(1)+"%"'))
    g.click('nav button[data-v="how"]'); ok('방법',J('document.querySelector("#how").textContent.length>400')); ok('「닿」 없음',J('!document.documentElement.innerHTML.includes("\\ub2ff")'))
    g.set_viewport_size({'width':390,'height':844}); g.click('nav button[data-v="map"]'); g.wait_for_timeout(800); ok('휴대전화 가로 넘침',J('document.documentElement.scrollWidth<=392')); g.screenshot(path='/tmp/s_m.png')
    ok('오류 없음 '+str(er[:2]),not er); b.close()
print(f'{bad} 실패 / {n}')
