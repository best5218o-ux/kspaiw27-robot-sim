"""배터리를 논문 [7]의 실측값(4족보행로봇, 평지 74분·계단 44분)으로 바꾼 결과와 늦은 출동을 다시 계산한다. 표준 라이브러리만 쓴다. 실행: python3 calc19.py
par19.json: 조건마다 2021~2024년 화재로 다시 정한 고정 범위(분)와 본부별 λ. battery19.json: 95% 신뢰구간을 포함한 결과. 판단의 적분은 배터리 시간을 10분 단위로 반올림한 70분·40분까지, 활동시간은 74분·44분까지 센다"""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); f=os.path.join(H,'..','calc17','verify17.py')
s=open(f,encoding='utf-8').read(); s=s[:s.index("print('표 1')")]; g={'__file__':f}; exec(s,g)
P=json.load(open(os.path.join(H,'par19.json'),encoding='utf-8')); B=json.load(open(os.path.join(H,'battery19.json'),encoding='utf-8')); X=g['D']['plan']['new']
for nm,cap in(('기본',90),('배터리74',74),('배터리44',44)):
    a=g['simulate'](X,'fixed',P[nm]['고정'],battery=cap); b=g['simulate'](X,'ai',P[nm]['람다'],battery=cap); w=B[nm]
    print(nm,'활동시간',round(a['활동']),round(b['활동']),f"{100*(b['활동']/a['활동']-1):.1f}%",'기록',w['활동'],'| 늦은 출동',[round(x['출동']*x['늦음']/100) for x in(a,b)],'기록',w['늦은수'],w['늦은출동'])
