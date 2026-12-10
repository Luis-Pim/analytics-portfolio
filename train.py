"""Train reproducible credit models on the public HMEQ dataset."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_curve, roc_auc_score, average_precision_score, brier_score_loss
import kagglehub

root = Path(kagglehub.dataset_download("ajay1735/hmeq-data"))
path = next(p for p in root.rglob("*.csv") if "BAD" in pd.read_csv(p,nrows=0).columns)
df = pd.read_csv(path).drop_duplicates()
X = df.drop(columns=["BAD"])
y = df.BAD.astype(int)
Xtr, Xte, ytr, yte = train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
num = X.select_dtypes(include="number").columns.tolist()
cat = X.select_dtypes(exclude="number").columns.tolist()
def pipeline(model):
    prep = ColumnTransformer([("num",make_pipeline(SimpleImputer(strategy="median"),StandardScaler()),num),("cat",make_pipeline(SimpleImputer(strategy="most_frequent"),OneHotEncoder(handle_unknown="ignore")),cat)])
    return make_pipeline(prep,model)
results = {}
for name, model in [("Logistic regression",LogisticRegression(max_iter=1000)),("Random forest",RandomForestClassifier(n_estimators=200,min_samples_leaf=10,random_state=42,n_jobs=-1))]:
    pipe = pipeline(model)
    pipe.fit(Xtr,ytr)
    p = pipe.predict_proba(Xte)[:,1]
    fpr,tpr,_ = roc_curve(yte,p)
    results[name] = dict(auc=roc_auc_score(yte,p),ks=float(max(tpr-fpr)),ap=average_precision_score(yte,p),brier=brier_score_loss(yte,p),roc=list(zip(fpr.tolist(),tpr.tolist())),scores=p.tolist(),actual=yte.tolist())
Path("model-results.json").write_text(json.dumps(dict(train=len(ytr),test=len(yte),models=results)))
