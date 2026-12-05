import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from aws_catalog import CATALOG, BASELINE
METRICS=['cpu','memory','disk','network']

def demo():
    rng=np.random.default_rng(42); rows=[]
    for i,base in enumerate([12,22,45,65,85,30,15,55]):
        for h,t in enumerate(pd.date_range('2026-10-01',periods=336,freq='h')):
            cpu=np.clip(base+10*np.sin(h*2*np.pi/24)+rng.normal(0,4)+(35 if h==300 else 0),0,100)
            rows.append([t,f'vm-{i+1:02}',["t3.xlarge","m5.xlarge","m5.large","c5.large","t3.medium","r5.large","t3.large","m5.large"][i],cpu,np.clip(base*.8+rng.normal(0,5),0,100),40+i*4,np.clip(cpu*.6+rng.normal(0,5),0,100)])
    return pd.DataFrame(rows,columns=['timestamp','instance','type',*METRICS])

def validate(df):
    cols=['timestamp','instance','type',*METRICS]
    if not set(cols)<=set(df): raise ValueError('Required columns: '+', '.join(cols))
    d=df[cols].copy(); d['timestamp']=pd.to_datetime(d.timestamp,errors='raise',utc=True).dt.tz_convert(None)
    if d.empty or d.isna().any().any() or d.duplicated(['instance','timestamp']).any(): raise ValueError('Empty, missing or duplicate observations')
    for c in METRICS:
        d[c]=pd.to_numeric(d[c],errors='raise')
        if not d[c].between(0,100).all(): raise ValueError(c+' must be 0–100')
    if not d.type.isin(CATALOG).all() or (d.groupby('instance').type.nunique()>1).any(): raise ValueError('Use one supported instance type per instance')
    return d.sort_values('timestamp')

def optimize(d,hours=730,headroom=.75,multiplier=1.0):
    rows=[]
    for name,g in d.groupby('instance'):
        old=g.type.iloc[0]; cores,ram,rate=CATALOG[old]; cpu,mem=g[['cpu','memory']].quantile(.95)/100
        candidates=[(k,v) for k,v in CATALOG.items() if v[0]*headroom>=cores*cpu and v[1]*headroom>=ram*mem and (k not in BASELINE or v[0]*BASELINE[k]>=cores*g.cpu.mean()/100)]
        new=min(candidates,key=lambda x:x[1][2])[0] if candidates else old
        action='Review capacity' if not candidates else ('Downsize' if CATALOG[new][2]<rate else 'Upsize' if CATALOG[new][2]>rate else 'Keep')
        rows.append([name,old,new,round(cpu*100,1),round(mem*100,1),action,rate*hours*multiplier,CATALOG[new][2]*hours*multiplier,(rate-CATALOG[new][2])*hours*multiplier])
    return pd.DataFrame(rows,columns=['Instance','Current','Recommended','CPU p95','RAM p95','Action','Current USD','Projected USD','Net savings USD'])

def features(times):
    t=pd.DatetimeIndex(times); return np.column_stack([np.sin(t.hour*2*np.pi/24),np.cos(t.hour*2*np.pi/24),t.dayofweek])

def forecast(g,horizon=24):
    g=g.sort_values('timestamp'); n=len(g); cut=int(n*.8)
    if n<48: raise ValueError('At least 48 hourly observations required')
    if not g.timestamp.diff().dropna().eq(pd.Timedelta(hours=1)).all(): raise ValueError('Forecast requires consecutive hourly observations')
    X=features(g.timestamp); y=g.cpu.to_numpy(); model=RandomForestRegressor(n_estimators=80,min_samples_leaf=3,random_state=42,n_jobs=1).fit(X[:cut],y[:cut]); pred=model.predict(X[cut:]); metrics={'MAE':mean_absolute_error(y[cut:],pred),'RMSE':mean_squared_error(y[cut:],pred)**.5,'R2':r2_score(y[cut:],pred),'Baseline MAE':mean_absolute_error(y[cut:],np.repeat(y[:cut].mean(),n-cut))}
    model.fit(X,y); future=pd.date_range(g.timestamp.iloc[-1]+pd.Timedelta(hours=1),periods=horizon,freq='h'); return pd.DataFrame({'timestamp':future,'cpu':model.predict(features(future))}),metrics

def anomalies(g,contamination=.03):
    if len(g)<20: raise ValueError('At least 20 observations required')
    out=g.copy(); model=IsolationForest(n_estimators=80,contamination=contamination,random_state=42,n_jobs=1); out['flag']=model.fit_predict(g[METRICS])==-1; out['score']=-model.decision_function(g[METRICS]); return out
