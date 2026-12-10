"""Rebuild embedded data in existing standalone reports from public sources."""
import csv, json, io, re
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parents[1]
SOURCES={
 'commercial':('jbrownlee/Datasets','monthly-car-sales.csv'),
 'market':('vega/vega-datasets','data/stocks.csv'),
 'customer':('IBM/telco-customer-churn-on-icp4d','data/Telco-Customer-Churn.csv'),
 'retention':('IBM/telco-customer-churn-on-icp4d','data/Telco-Customer-Churn.csv'),
 'profitability':('vega/vega-datasets','data/movies.json')}
for name,(repo,path) in SOURCES.items():
    raw=urlopen(f'https://raw.githubusercontent.com/{repo}/master/{path}').read().decode('utf-8-sig')
    if name=='profitability':
        rows=[[r['Title'],r.get('Major Genre') or 'Unknown',r['Production Budget'],r['Worldwide Gross']] for r in json.loads(raw) if r.get('Worldwide Gross') is not None and (r.get('Production Budget') or 0)>0]
    else:
        records=list(csv.reader(io.StringIO(raw)))[1:]
        if name=='commercial': rows=[[r[0],float(r[1])] for r in records]
        elif name=='market': rows=[[r[0],r[1],float(r[2])] for r in records]
        else: rows=[[r[15],r[8],float(r[5]),float(r[18]),int(r[20]=='Yes'),r[17]] for r in records]
    target=ROOT/'relatorios'/f'{name}-intelligence.html'
    payload=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=target.read_text(encoding='utf-8')
    html,n=re.subn(r'const data=.*?;const kind=',lambda m:'const data='+payload+';const kind=',html,count=1,flags=re.S)
    assert n==1
    target.write_text(html,encoding='utf-8')
    print(name,len(rows))
