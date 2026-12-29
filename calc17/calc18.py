"""출동 식 (1)의 효과를 거점 세 가지에서 재고, 1시간 이상 지속된 화재의 완진 전 도달률을 비교한다(v64). 저장소 안에서 python3 calc17/calc18.py. 표준 라이브러리만 쓴다."""
import pathlib,random
R=pathlib.Path(__file__).resolve().parent/'verify17.py'
src=R.read_text(encoding='utf-8'); src=src[:src.index("print('표 1')")].replace('return dict(','WORK.append(dict(work)); return dict(',1)
g={'__file__':str(R),'WORK':[]}; exec(src,g); D,V,N,W=g['D'],g['V'],g['N'],g['WORK']; S,A,AH,b=D['plan'],D['lam'],D['lamH'],'20'
H=sorted(set(V['h'])); lg=[i for i in range(N) if V['ok'][i] and V['out'][i]>=60]; nl={h:sum(V['h'][i]==h for i in lg) for h in H}; hw={}; hl={}
rnd=random.Random(20261229); B=[[rnd.choice(H) for _ in H] for _ in range(2000)]
for s in('new','mclp','special'):
    for k in('fixed','ai'):
        r=g['simulate'](S[s],k,A['fix'][s][b] if k=='fixed' else AH['ai'][s][b]); w=W[-1]; hw[s,k]={h:0. for h in H}; hl[s,k]={h:0 for h in H}
        for i,v in w.items(): hw[s,k][V['h'][i]]+=v
        for i in lg: hl[s,k][V['h'][i]]+=i in w
        print({'new':'제안 거점','mclp':'기존 거점','special':'구조부대 거점'}[s],{'fixed':'고정 범위','ai':'식 (1)'}[k],{a:round(r[a],1) for a in('활동','주행','d20','d30','긴','늦음')})
def ci(f): z=sorted(f(c) for c in B); return '%.1f (%.1f~%.1f)'%(f(H),z[49],z[1949])
gain=lambda x,y:ci(lambda c:100*(sum(hw[x][h] for h in c)/sum(hw[y][h] for h in c)-1)); long=lambda x,y:ci(lambda c:100*sum(hl[x][h]-hl[y][h] for h in c)/sum(nl[h] for h in c))
print('1시간 이상 지속된 화재',len(lg),'건')
for s in('new','mclp','special'): print(s,'식 (1)과 고정 범위의 차이: 활동시간 %',gain((s,'ai'),(s,'fixed')),'/ 1시간 이상 화재의 완진 전 도달률 %p',long((s,'ai'),(s,'fixed')))
print('제안과 기존 방법의 차이: 활동시간 %',gain(('new','ai'),('mclp','fixed')),'/ 1시간 이상 화재 %p',long(('new','ai'),('mclp','fixed')))
