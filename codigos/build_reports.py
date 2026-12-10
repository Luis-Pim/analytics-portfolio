import json
import re
from pathlib import Path
import pandas as pd
import kagglehub
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
configs = [["credit-risk","Risco de crédito","Credit risk","ajay1735/hmeq-data","BAD","DEBTINC"],["commercial-performance","Desempenho comercial","Commercial performance","rohitsahoo/sales-forecasting","Sales","Category"],["customer-segmentation","Segmentação de clientes","Customer segmentation","vjchoudhary7/customer-segmentation-tutorial-in-python","Annual Income (k$)","Spending Score (1-100)"],["credit-portfolio","Carteira de crédito","Credit portfolio","ajay1735/hmeq-data","LOAN","REASON"],["customer-churn","Retenção de clientes","Customer churn","blastchar/telco-customer-churn","MonthlyCharges","Churn"],["profitability","Rentabilidade comercial","Commercial profitability","vivek468/superstore-dataset-final","Profit","Category"]]
for slug,pt,en,source,value,group in configs:
    try:
        root=Path(kagglehub.dataset_download(source))
        for p in root.rglob("*.csv"):
            try:
                df=pd.read_csv(p,encoding="latin1")
                if {value,group}.issubset(df.columns): break
            except Exception: continue
        else: raise ValueError("Required columns not found")
        df=df.dropna(subset=[value,group]).copy()
        df[value]=pd.to_numeric(df[value],errors="coerce")
        df=df.dropna(subset=[value])
        if slug=="customer-segmentation":
            x=StandardScaler().fit_transform(df[[value,group]])
            km=KMeans(n_clusters=5,n_init=20,random_state=42)
            df["cluster"]=km.fit_predict(x).astype(str)
            score=float(silhouette_score(x,km.labels_))
            scatter=df[[value,group,"cluster"]].values.tolist()
            group="cluster"
        else: score=None; scatter=[]
        if pd.api.types.is_numeric_dtype(df[group]):
            df[group]=pd.qcut(df[group],5,duplicates="drop").astype(str)
        summary=df.groupby(group,observed=True)[value].agg(["count","sum","mean","median"]).reset_index()
        summary.columns=["group","count","sum","mean","median"]
        result=dict(source=source,value=value,group=group,n=len(df),summary=summary.to_dict("records"),hist=df[value].tolist(),silhouette=score,scatter=scatter)
        payload=json.dumps(result,allow_nan=False)
        Path(slug+".json").write_text(payload)
        html=Path(slug+".html")
        source_html=html.read_text()
        pattern=r"fetch\('[^']+\.json'\)\.then\(r=>\{if\(!r.ok\)throw Error\(\);return r.json\(\)\}\)|Promise\.resolve\(.*?\)(?=\.then\(v=>)"
        updated,n=re.subn(pattern,lambda _: "Promise.resolve("+payload.replace("<",r"\u003c")+")",source_html,count=1)
        if not n: raise ValueError("HTML data loader not found")
        html.write_text(updated)
    except Exception as e:
        print(slug,repr(e))
        continue
