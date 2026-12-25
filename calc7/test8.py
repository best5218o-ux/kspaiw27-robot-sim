"""작동검수: 인수 = 주소, 자료 폴더. 화면을 실제로 누르고 논문 값과 대조"""
import sys,json; from playwright.sync_api import sync_playwright
U,D=sys.argv[1:3]; X=json.load(open(D+'/out8.json')); E=json.load(open(D+'/ext15.json')); bad=n=0; Y=X['2025 준비 0,5,10,15,20']; mk=[k for k in Y if k[:2]=='기존'][0]
def ck(nm,a,b,t=.051):
    global bad,n; n+=1; ok=(abs(a-b)<=t+1e-9) if isinstance(b,(int,float)) and not isinstance(b,bool) else a==b
    if not ok: bad+=1; print('실패',nm,a,b)
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1280,'height':1000}); er=[]; g.on('pageerror',lambda e:er.append(str(e))); g.goto(U,wait_until='load'); g.wait_for_function('window.SIM')
    v=lambda q:float(g.inner_text(q).rstrip('%')); P_=lambda P:g.evaluate("P=>{const r=document.querySelector('#pr');r.value=P;r.dispatchEvent(new Event('input'))}",P)
    for k,nm in {'new':'새','busy':'많은순','special':'특수40대','mclp':mk}.items():
        g.click(f'[data-p={k}]')
        for i,P in enumerate((0,5,10,15,20)): P_(P); ck((k,P),v('#h1'),Y[nm][i]); ck(('특수',P),v('#h0'),Y['특수40대'][i])
    g.click('[data-p=new]')
    for P in range(21): P_(P); ck(('준비',P),v('#h1'),E['준비 분별']['새'][P],.061)
    P_(10); print(g.inner_text('#msg')); t=g.inner_text('#msg'); r=X['싣기']['새 P10 안 실음']; ck('늦음',f"중앙값 {r['늦음중앙']:.0f}분" in t,True); ck('불림','하루 1.6번' in t,True); ck('제때',f"{r['출동중닿음']:.0f}%가" in t,True)
    rows=g.eval_on_selector_all('#hq tr','r=>r.map(x=>[...x.cells].map(c=>c.innerText))')
    for r,h in zip(rows,X['본부별 [새, 특수40]'].values()): ck(('본부',r[0]),float(r[3][:-1]),h[0],.101); ck(('본부 특수',r[0]),float(r[4][:-1]),h[1],.101)
    ck('본부 로봇 합',sum(int(r[2]) for r in rows),40,0)
    g.click('[data-f="30"]'); ck('30분',v('#h1'),X['30분 이상']['새']); ck('30분 특수',v('#h0'),X['30분 이상']['특수40대']); g.click('[data-f="0"]')
    g.click('[data-t="1"]')
    for P in (5,10): P_(P); ck(('도착 뒤',P),v('#h1'),X['도착 뒤 호출'][str(P)])
    g.click('[data-t="0"]'); g.click('[data-p=ride]')
    for P in (5,10): P_(P); q=X['싣기'][f'싣기용 P{P} 실음']; ck(('탑재',P),v('#h1'),q['닿음']); ck(('함께',P),f"{q['대원과함께']}%" in g.inner_text('#msg'),True)
    P_(10); g.click('[data-p=new]'); ck('탑재 꺼짐',v('#h1'),Y['새'][2]); g.click('[data-f="60"]'); ck('분모',('제때' in g.inner_text('#msg')),False); g.click('[data-f="0"]'); g.click('[data-r="1"]'); g.click('[data-t="1"]'); ck('안내','탑재해도 값이 같습니다' in g.inner_text('#msg'),True); g.click('[data-t="0"]'); g.click('[data-r="0"]')
    for i,(k,val) in enumerate(E['fleet 도달'].items()): g.evaluate("i=>{const r=document.querySelector('#fl');r.value=i;r.dispatchEvent(new Event('input'))}",i); ck(('대수',k),float(g.inner_text('#yr').split()[-1][:-1]),val); ck(('대수 이름',k),g.inner_text('#flo'),k+'대')
    g.locator('#map').scroll_into_view_if_needed(); xy=g.evaluate("()=>{const j=SIM.st.set[0],c=document.querySelector('#map').getBoundingClientRect(),k=Math.min(c.width/(3.8*.805),c.height/5.57),ox=(c.width-3.8*.805*k)/2;return [c.left+ox+(SIM.D.slo[j]-125.85)*.805*k,c.top+(38.65-SIM.D.sla[j])*k]}")
    g.mouse.click(*xy); ck('빼기',g.evaluate('SIM.st.set.length'),39,0); ck('이름','직접 고른 배치' in g.inner_text('#h1L'),True); g.mouse.click(*xy); ck('넣기',g.evaluate('SIM.st.set.length'),40,0); ck('되돌림',v('#h1'),Y['새'][2]); g.click('[data-p=new]')
    print('다시 그리는 시간 ms',g.evaluate("()=>{const a=performance.now();SIM.upd();return Math.round(performance.now()-a)}")); g.screenshot(path='/tmp/s1.png',full_page=True)
    m=b.new_page(viewport={'width':390,'height':844},color_scheme='dark'); m.on('pageerror',lambda e:er.append(str(e))); m.goto(U); m.wait_for_function('window.SIM'); ck('가로 넘침',m.evaluate('document.documentElement.scrollWidth'),390,0); m.screenshot(path='/tmp/s2.png',full_page=True); ck('오류',len(er),0,0); print(er[:3]); b.close()
print(bad,'실패 /',n)
