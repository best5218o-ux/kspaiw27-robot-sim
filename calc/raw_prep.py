"""공공데이터포털에서 받은 원자료를 계산에 쓰는 형태로 바꾼다. raw_v6 폴더에 둘 파일
r2023.csv r2024.csv : 소방청_구조활동현황(15062386)의 2023·2024년 파일, raw/15062386.csv : 같은 자료의 2025년 파일
f2123.csv f2024.csv 15155635.csv : 소방청_화재정보(15155635)의 2021~2023년, 2024년, 2025년 파일"""
import pandas as pd
R='../raw_v6/'; rd=lambda p:pd.read_csv(p,encoding='cp949',dtype=str,encoding_errors='replace',on_bad_lines='skip').rename(columns=str.strip)
A=[]
for p,s in ((R+'r2023.csv','r2023'),(R+'r2024.csv','r2024'),('raw/15062386.csv','r2025')):
    d=rd(p)
    for c in d.columns: d[c]=d[c].str.strip()
    d['src']=s; A.append(d)
A=pd.concat(A,ignore_index=True); A['yr']=A['신고년월일'].str.slice(0,4); A.to_pickle(R+'all_rescue.pkl')
rd(R+'f2123.csv').to_pickle(R+'f2123.pkl'); rd(R+'15155635.csv').to_pickle(R+'fire25.pkl')
D=rd(R+'f2024.csv'); n=lambda c: pd.to_numeric(D[c].str.replace(',',''),errors='coerce')
for c in D.columns: D[c]=D[c].str.strip()
D['kc'],D['ks'],D['kz']=n('119안전센터거리(km)'),n('소방서거리(km)'),n('119지역대거리(km)')
for c in ('출동일시','도착일시','귀소일시'): D[c]=pd.to_datetime(D[c],errors='coerce')
D['mv']=(D['도착일시']-D['출동일시']).dt.total_seconds()/60; D.to_pickle(R+'f2024.pkl')
