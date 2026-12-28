"""논문의 두 값: 발화층을 모를 때의 이득과 신고 때 예측의 AUC. 표준 라이브러리만 쓴다. 실행: python3 calc17j.py"""
import os
H=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(H,'verify17.py'),encoding='utf-8').read(); src=src[:src.index("print('표 1')")]
g={'__file__':os.path.join(H,'verify17.py')}; exec(src,g); V,N,D=g['V'],g['N'],g['D']; S=D['plan']['new']; L=D['lamH']['ai']['new']['20']
a=g['simulate'](S,'ai',L); f=g['simulate'](S,'fixed',D['lam']['fix']['new']['20']); ok=[i for i in range(N) if V['ok'][i]]; m=sum(V['sf'][i] for i in ok)/len(ok)
s=src.replace("best=None\n        for r,j in team","best=None; upk=setup+SF*5.27046/stair/60\n        for r,j in team").replace("since,m+up,battery","since,m+upk,battery").replace("since,m+up,rule","since,m+upk,rule")
for x,n in ((m,'평균 층으로 판단'),(0.,'1층으로 보고 판단')):
    q={'__file__':g['__file__'],'SF':x}; exec(s,q); lo,hi=.8,1.3
    for _ in range(9):
        c=(lo+hi)/2; r=q['simulate'](S,'ai',[v*c for v in L]); lo,hi=(c,hi) if r['주행']>a['주행'] else (lo,c)   # 주행시간을 같게
    print(f"발화층을 모름, {n}: 고정 범위보다 {100*(r['활동']/f['활동']-1):.1f}% 김, 20분 안 {r['d20']:.1f}%")
def auc(p,y):
    M=len(p); o=sorted(range(M),key=lambda i:p[i]); k=[0]*M; i=0
    while i<M:
        j=i
        while j+1<M and p[o[j+1]]==p[o[i]]: j+=1
        for z in range(i,j+1): k[o[z]]=(i+j)/2+1
        i=j+1
    n=sum(y); return (sum(k[i] for i in range(M) if y[i])-n*(n+1)/2)/(n*(M-n))
for t,ix in (('활동시간을 계산한 화재(논문 값)',ok),('출동을 모의한 모든 화재',range(N))):
    y=[V['out'][i]>60 for i in ix]; print('신고 때 60분 넘게 탈 화재의 AUC, %s %d건: AI %.4f, 비율표 %.4f'%(t,len(ix),auc([g['call'](i,60) for i in ix],y),auc([g['rate_call'](i,60) for i in ix],y)))
