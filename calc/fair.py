"""덧붙인 계산: 울산 예외의 튼튼함(기준 시간·속도 보정)과, 경기남부 6대를 한 소방서에 모았을 때의 동시 맞춤안"""
from robot import *
Z=np.load('robot_plans.npz'); d=dP; W=d.sum(); h='울산소방본부'; m=home==h; P_=np.where((hqo==h)&(Z['P']>0))[0][0]; s_=np.where(hs==h)[0][0]; w=d[m]; o={}
for nm,f in (('기본',lambda T:T),('속도 보정',corr)):
    p,s=f(TP)[P_][m],f(TS)[s_][m]; o[nm]={c:[r1(100*w[p<=c].sum()/w.sum()),r1(100*w[s<=c].sum()/w.sum())] for c in (15,19,20,21,22,25,30,35)}
k=(TS[s_][m]<=20)&(TP[P_][m]>20); o['20분에서 갈리는 지점']=[[str(E['emd'][i]),r1(d[i]),round(float(TP[P_][i]),1),round(float(TS[s_][i]),1)] for i in np.where(m)[0][k] if d[i]>0][:8]
g='경기재난안전본부'; js=np.where(hqo==g)[0]; mg=home==g; rest=first2(np.where(hqo==g,0,Z['P']),TP,hqo,home)
z=[sum(d[mg][TP[j][mg]<=c].sum() for c in (20,30)) for j in js]; j=js[int(np.argmax(z))]
o['경기남부를 한 소방서에 모은 동시 맞춤안(20분, 30분)']=[r1(100*(d[~mg&(rest[0]<=c)].sum()+d[mg][TP[j][mg]<=c].sum())/W) for c in (20,30)]; o['그 소방서']=str(S['소방서'][j])
o['관할만(1대) 20·30분']=O_=json.load(open('robot.json'))['소방서 관할만, 1대 임무']
print(json.dumps(o,ensure_ascii=False,indent=0)); json.dump(o,open('fair.json','w'),ensure_ascii=False,indent=1)
